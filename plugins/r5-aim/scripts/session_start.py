import json
import os
import sys

FILES = (("docs/PRINCIPLES.md", "P<n>"), ("docs/GOALS.md", "G<n>"))


def find_files(start):
    directory = os.path.abspath(start)
    while True:
        found = [(os.path.join(directory, path), tag) for path, tag in FILES
                 if os.path.isfile(os.path.join(directory, path))]
        parent = os.path.dirname(directory)
        if found or os.path.exists(os.path.join(directory, ".git")) or parent == directory:
            return found
        directory = parent


def main():
    raw = sys.stdin.read()
    event = json.loads(raw) if raw.strip() else {}
    cwd = event.get("cwd") if isinstance(event, dict) else None
    found = find_files(cwd if isinstance(cwd, str) and cwd else os.getcwd())
    if not found:
        return
    paths = " and ".join(path for path, _ in found)
    tags = " and ".join(tag for _, tag in found)
    print(json.dumps({
        "hookSpecificOutput": {
            "hookEventName": "SessionStart",
            "additionalContext": "Before deciding a tradeoff or judging a change, read %s. "
                                 "Cite %s for the entries that changed a choice." % (paths, tags),
        }
    }))


try:
    main()
except Exception as exc:
    print("r5-aim session_start: %s" % exc, file=sys.stderr)
    sys.exit(0)
