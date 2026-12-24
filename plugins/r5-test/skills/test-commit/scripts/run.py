import argparse
import hashlib
import os
import signal
import subprocess
import sys
import tempfile


def git(*args):
    done = subprocess.run(["git", *args], capture_output=True, text=True)
    if done.returncode != 0:
        sys.exit("git %s: %s" % (args[0], done.stderr.strip()))
    return done.stdout.strip()


def run(command, cwd, log, timeout):
    with open(log, "w") as out:
        proc = subprocess.Popen(command, shell=True, cwd=cwd, stdin=subprocess.DEVNULL,
                                stdout=out, stderr=subprocess.STDOUT, start_new_session=True)
        try:
            return proc.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            return None
        finally:
            try:
                os.killpg(proc.pid, signal.SIGKILL)
            except (ProcessLookupError, PermissionError):
                pass
            proc.wait()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("command")
    parser.add_argument("--ref", default="HEAD")
    parser.add_argument("--new", action="store_true")
    parser.add_argument("--timeout", type=int, default=1800)
    args = parser.parse_args()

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
    with tempfile.TemporaryDirectory(prefix="r5-test-") as scratch:
        tree = os.path.join(scratch, "tree")
        git("worktree", "add", "--quiet", "--detach", tree, sha)
        try:
            cwd = os.path.join(tree, prefix)
            if not os.path.isdir(cwd):
                sys.exit("%s does not exist in %s" % (prefix, sha))
            code = run(args.command, cwd, log, args.timeout)
        finally:
            git("worktree", "remove", "--force", tree)

    if code is None:
        print("RESULT=timeout")
    else:
        os.makedirs(state, exist_ok=True)
        with open(record, "w") as out:
            out.write("%d\n" % code)
        print("RESULT=%s" % ("passed" if code == 0 else "failed"))
        print("EXIT=%d" % code)
    print("LOG=%s" % log)
    with open(log, errors="replace") as out:
        print("".join(out.readlines()[-60:]), end="")


main()
