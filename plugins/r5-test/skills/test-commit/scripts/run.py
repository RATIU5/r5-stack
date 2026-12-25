import argparse
import hashlib
import os
import signal
import stat
import subprocess
import sys
import tempfile
import time

LOG_MAX_AGE = 7 * 24 * 3600
TAIL_BYTES = 32 * 1024


def git(*args):
    done = subprocess.run(["git", *args], capture_output=True, text=True)
    if done.returncode != 0:
        sys.exit("git %s: %s" % (args[0], done.stderr.strip()))
    return done.stdout.strip()


def prune_logs():
    folder = tempfile.gettempdir()
    cutoff = time.time() - LOG_MAX_AGE
    try:
        names = os.listdir(folder)
    except OSError:
        return
    for name in names:
        if name.startswith("r5-test-") and name.endswith(".log"):
            path = os.path.join(folder, name)
            try:
                info = os.lstat(path)
                if stat.S_ISREG(info.st_mode) and info.st_uid == os.getuid() and info.st_mtime < cutoff:
                    os.unlink(path)
            except OSError:
                pass


def descendants(pid):
    done = subprocess.run(["ps", "-axo", "pid=,ppid="], capture_output=True, text=True)
    children = {}
    for line in done.stdout.splitlines():
        child, parent = map(int, line.split())
        children.setdefault(parent, []).append(child)
    found, todo = [], [pid]
    while todo:
        for child in children.get(todo.pop(), []):
            found.append(child)
            todo.append(child)
    return found


def kill(proc, pids):
    for target in pids:
        try:
            os.kill(target, signal.SIGKILL)
        except (ProcessLookupError, PermissionError):
            pass
    try:
        os.killpg(proc.pid, signal.SIGKILL)
    except (ProcessLookupError, PermissionError):
        pass
    proc.wait()


def run(command, cwd, log, timeout):
    with open(log, "w") as out:
        proc = subprocess.Popen(command, shell=True, cwd=cwd, stdin=subprocess.DEVNULL,
                                stdout=out, stderr=subprocess.STDOUT, start_new_session=True)
        try:
            return proc.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            return None
        finally:
            kill(proc, descendants(proc.pid))


def remove_worktree(tree):
    subprocess.run(["git", "worktree", "remove", "--force", "--force", tree], capture_output=True)
    subprocess.run(["git", "worktree", "prune"], capture_output=True)


def tail(log):
    with open(log, "rb") as src:
        size = src.seek(0, os.SEEK_END)
        src.seek(max(0, size - TAIL_BYTES))
        data = src.read()
    if size > TAIL_BYTES and b"\n" in data[:-1]:
        data = data[data.index(b"\n") + 1:]  # drop the partial first line
    lines = data.decode("utf-8", "replace").splitlines(True)
    kept = lines[-60:]
    if size > TAIL_BYTES or len(kept) < len(lines):
        return "[earlier output omitted; see LOG]\n" + "".join(kept)
    return "".join(kept)


def interrupted(signum, frame):
    raise SystemExit(128 + signum)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("command")
    parser.add_argument("--ref", default="HEAD")
    parser.add_argument("--new", action="store_true")
    parser.add_argument("--timeout", type=int, default=1800)
    args = parser.parse_args()
    if args.timeout <= 0:
        parser.error("--timeout must be greater than 0")
    for sig in (signal.SIGTERM, signal.SIGHUP, signal.SIGINT):
        signal.signal(sig, interrupted)
    prune_logs()

    sha = git("rev-parse", "--verify", args.ref + "^{commit}")
    prefix = git("rev-parse", "--show-prefix")
    state = os.path.join(os.path.abspath(git("rev-parse", "--git-common-dir")), "r5-test")
    key = hashlib.sha256(("%s\n%s\n%s" % (sha, prefix, args.command)).encode()).hexdigest()
    record = os.path.join(state, key)
    print("COMMIT=%s" % sha)
    if args.new and os.path.isfile(record):
        print("RESULT=skipped")
        print("PREVIOUS_EXIT=%s" % open(record).read().strip())
        return

    handle, log = tempfile.mkstemp(prefix="r5-test-", suffix=".log")
    os.close(handle)
    try:
        with tempfile.TemporaryDirectory(prefix="r5-test-") as scratch:
            tree = os.path.join(scratch, "tree")
            try:
                git("worktree", "add", "--quiet", "--detach", tree, sha)
                cwd = os.path.join(tree, prefix)
                if not os.path.isdir(cwd):
                    sys.exit("%s does not exist in %s" % (prefix, sha))
                code = run(args.command, cwd, log, args.timeout)
            finally:
                remove_worktree(tree)
    finally:
        # After the scratch dir is gone, drop an entry left by a failed add or removal.
        subprocess.run(["git", "worktree", "prune"], capture_output=True)

    if code is None:
        print("RESULT=timeout")
        print("EXIT=timeout")
    else:
        os.makedirs(state, exist_ok=True)
        with open(record, "w") as out:
            out.write("%d\n" % code)
        print("RESULT=%s" % ("passed" if code == 0 else "failed"))
        print("EXIT=%d" % code)
    print("LOG=%s" % log)
    sys.stdout.write(tail(log))


main()
