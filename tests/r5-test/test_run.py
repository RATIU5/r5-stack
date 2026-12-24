import os
import subprocess
import sys
import tempfile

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


def run(cwd, *args):
    return subprocess.run([sys.executable, "-I", RUN, *args], cwd=cwd, capture_output=True, text=True).stdout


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

    trees = subprocess.run(["git", "worktree", "list"], cwd=repo, capture_output=True, text=True).stdout
    expect("removes its worktrees", len(trees.splitlines()) == 1)

sys.exit(1 if failures else 0)
