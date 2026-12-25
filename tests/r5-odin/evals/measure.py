import argparse
import json
import os
import resource
import signal
import subprocess
import sys
import time

# ru_maxrss is in bytes on macOS and kilobytes on Linux.
RSS_UNIT_BYTES = 1 if sys.platform == "darwin" else 1024


def group_rss_mb(pgid):
    """Current RSS of every process in the group, in MB (live check for the memory limit)."""
    try:
        out = subprocess.run(["ps", "-o", "rss=", "-g", str(pgid)], capture_output=True, text=True, timeout=2).stdout
        return sum(int(v) for v in out.split()) / 1024
    except (subprocess.SubprocessError, ValueError):
        return 0.0


def peak_rss_mb():
    """Peak RSS of terminated, waited-for children, including grandchildren and processes too fast to poll."""
    return resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss * RSS_UNIT_BYTES / (1024 * 1024)


def kill_group(proc):
    try:
        os.killpg(proc.pid, signal.SIGKILL)
    except (ProcessLookupError, PermissionError):
        pass


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--timeout", type=float, default=20)
    parser.add_argument("--max-mb", type=float, default=1024)
    parser.add_argument("--out", default=os.devnull)
    parser.add_argument("command", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    command = args.command[1:] if args.command and args.command[0] == "--" else args.command
    if not command:
        print(json.dumps({"error": "no command"}))
        return 2
    start = time.time()
    killed = None
    with open(args.out, "w") as out:
        proc = subprocess.Popen(command, stdout=out, stderr=subprocess.STDOUT, start_new_session=True)
        while proc.poll() is None:
            if group_rss_mb(proc.pid) > args.max_mb:
                killed = "memory"
            elif time.time() - start > args.timeout:
                killed = "timeout"
            if killed:
                kill_group(proc)
                proc.wait()
                break
            time.sleep(0.02)
    proc.wait()
    peak = peak_rss_mb()
    if killed is None and peak > args.max_mb:
        killed = "memory"
    print(json.dumps({
        "exit": proc.returncode,
        "peak_rss_mb": round(peak, 1),
        "seconds": round(time.time() - start, 2),
        "killed": killed,
    }))
    return 0


sys.exit(main())
