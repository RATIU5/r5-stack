import os
import signal
import subprocess
import sys
import tempfile
import time

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RUN = os.path.join(REPO, "plugins", "r5-test", "skills", "test-commit", "scripts", "run.py")
failures = []


def expect(name, ok):
    print("%s %s" % ("ok  " if ok else "FAIL", name))
    if not ok:
        failures.append(name)


def git(cwd, *args):
    subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false", *args],
                   cwd=cwd, check=True, capture_output=True)


def write(path, text):
    with open(path, "w") as out:
        out.write(text)


def run(cwd, *args, env=None):
    return subprocess.run([sys.executable, "-I", RUN, *args], cwd=cwd, capture_output=True, text=True, env=env).stdout


def full(cwd, *args, env=None):
    return subprocess.run([sys.executable, "-I", RUN, *args], cwd=cwd, capture_output=True, text=True, env=env)


def worktrees(repo):
    return len(subprocess.run(["git", "worktree", "list"], cwd=repo, capture_output=True, text=True).stdout.splitlines())


def alive(pid):
    return subprocess.run(["ps", "-p", str(pid), "-o", "pid="], capture_output=True, text=True).stdout.strip() != ""


with tempfile.TemporaryDirectory() as repo:
    git(repo, "init", "--quiet")
    os.mkdir(os.path.join(repo, "sub"))
    write(os.path.join(repo, "sub", "value"), "committed\n")
    git(repo, "add", "sub")
    git(repo, "commit", "--quiet", "-m", "one")
    write(os.path.join(repo, "sub", "value"), "dirty\n")

    out = run(repo, "cat sub/value")
    expect("passing command reports passed", "RESULT=passed" in out)
    expect("runs the committed file, not the working tree", "committed" in out and "dirty" not in out)
    expect("leaves the working tree alone", open(os.path.join(repo, "sub", "value")).read() == "dirty\n")
    expect("--new skips a tested commit", "RESULT=skipped" in run(repo, "cat sub/value", "--new"))
    expect("--new runs a different command", "RESULT=passed" in run(repo, "true", "--new"))
    expect("without --new it runs again", "RESULT=passed" in run(repo, "cat sub/value"))
    expect("runs from the same subdirectory", "committed" in run(os.path.join(repo, "sub"), "cat value"))

    out = run(repo, "echo boom; exit 3")
    expect("failing command reports failed and its exit code", "RESULT=failed" in out and "EXIT=3" in out)
    expect("failing output is shown", "boom" in out)

    out = run(repo, "sleep 30", "--timeout", "1")
    expect("slow command reports timeout", "RESULT=timeout" in out)
    expect("a timeout is not recorded", "RESULT=timeout" in run(repo, "sleep 30", "--timeout", "1", "--new"))

    out = run(repo, "sleep 30", "--timeout", "1")
    expect("a timeout prints EXIT=timeout", "EXIT=timeout" in out)

    for bad in ("0", "-5"):
        done = full(repo, "true", "--timeout", bad)
        expect("--timeout %s is rejected" % bad,
               done.returncode != 0 and "--timeout must be greater than 0" in done.stderr and "COMMIT=" not in done.stdout)

    out = run(repo, "git worktree lock .; echo locked; exit 4")
    expect("locked worktree still prints RESULT, EXIT and LOG",
           "RESULT=failed" in out and "EXIT=4" in out and "LOG=" in out and "locked" in out)
    expect("locked worktree is removed", worktrees(repo) == 1)

    hooks = os.path.join(repo, ".git", "testhooks")
    os.mkdir(hooks)
    write(os.path.join(hooks, "post-checkout"), "#!/bin/sh\necho hookfail >&2\nexit 1\n")
    os.chmod(os.path.join(hooks, "post-checkout"), 0o755)
    git(repo, "config", "core.hooksPath", hooks)
    done = full(repo, "true")
    git(repo, "config", "--unset", "core.hooksPath")
    expect("failed worktree add reports the git error", done.returncode != 0 and "hookfail" in done.stderr)
    expect("failed worktree add leaves no worktree entry", worktrees(repo) == 1)

    out = run(repo, "python3 -c 'print(\"x\" * 5000000)'")
    expect("a huge line is capped by bytes", len(out) < 40 * 1024 and "earlier output omitted" in out)
    out = run(repo, "seq 1 100")
    expect("only the last 60 lines are shown", "\n41\n" in out and "\n40\n" not in out and "\n100\n" in out)

    with tempfile.TemporaryDirectory() as td:
        env = dict(os.environ, TMPDIR=td)
        old_log = os.path.join(td, "r5-test-old.log")
        recent_log = os.path.join(td, "r5-test-recent.log")
        other = os.path.join(td, "other-old.log")
        link = os.path.join(td, "r5-test-link.log")
        for path in (old_log, recent_log, other):
            write(path, "x")
        os.symlink(other, link)
        past = time.time() - 8 * 24 * 3600
        for path in (old_log, other, link):
            os.utime(path, (past, past), follow_symlinks=False)
        run(repo, "true", env=env)
        expect("old r5-test log is pruned", not os.path.exists(old_log))
        expect("recent r5-test log is kept", os.path.exists(recent_log))
        expect("unrelated old file and symlink are kept", os.path.exists(other) and os.path.islink(link))

    for sig in (signal.SIGTERM, signal.SIGHUP):
        with tempfile.TemporaryDirectory() as td:
            env = dict(os.environ, TMPDIR=td)
            pidfile = os.path.join(repo, ".git", "childpid")
            proc = subprocess.Popen([sys.executable, "-I", RUN, "sleep 60 & echo $! > %s; wait" % pidfile],
                                    cwd=repo, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            for _ in range(100):
                if worktrees(repo) == 2 and os.path.exists(pidfile) and os.path.getsize(pidfile):
                    break
                time.sleep(0.1)
            started = worktrees(repo) == 2
            proc.send_signal(sig)
            proc.communicate(timeout=20)
            child = int(open(pidfile).read())
            os.remove(pidfile)
            time.sleep(0.3)
            expect("%s: worktree existed before the signal" % sig.name, started)
            expect("%s: exits with 128+signal" % sig.name, proc.returncode == 128 + sig)
            expect("%s: removes the worktree and scratch dir" % sig.name,
                   worktrees(repo) == 1 and not any(os.path.isdir(os.path.join(td, n)) for n in os.listdir(td)))
            expect("%s: kills the command's children" % sig.name, not alive(child))
            if alive(child):
                os.kill(child, signal.SIGKILL)

    pidfile = os.path.join(repo, ".git", "gpid")
    run(repo, "python3 -c 'import os,time; os.setsid(); open(\"%s\",\"w\").write(str(os.getpid())); time.sleep(60)' & sleep 30"
        % pidfile, "--timeout", "2")
    time.sleep(0.3)
    child = int(open(pidfile).read())
    expect("timeout kills a child that called setsid", not alive(child))
    if alive(child):
        os.kill(child, signal.SIGKILL)

    expect("removes its worktrees", worktrees(repo) == 1)

sys.exit(1 if failures else 0)
