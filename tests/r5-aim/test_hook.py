import json
import os
import subprocess
import sys
import tempfile

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SCRIPT = os.path.join(REPO, "plugins", "r5-aim", "scripts", "session_start.py")
failures = []


def expect(name, ok):
    print("%s %s" % ("ok  " if ok else "FAIL", name))
    if not ok:
        failures.append(name)


def run(payload, cwd):
    proc = subprocess.run(["python3", "-I", SCRIPT], input=payload, capture_output=True, text=True, cwd=cwd)
    out = proc.stdout.strip()
    context = json.loads(out)["hookSpecificOutput"]["additionalContext"] if out else ""
    return proc.returncode, context


def touch(*parts):
    path = os.path.join(*parts)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w").close()


with tempfile.TemporaryDirectory() as tmp:
    repo = os.path.join(tmp, "repo")
    sub = os.path.join(repo, "src", "deep")
    os.makedirs(sub)
    os.makedirs(os.path.join(repo, ".git"))
    event = json.dumps({"cwd": sub})

    expect("no files: silent", run(event, tmp) == (0, ""))
    touch(tmp, "docs", "GOALS.md")
    expect("above the git root: silent", run(event, tmp) == (0, ""))
    touch(repo, "docs", "GOALS.md")
    code, context = run(event, tmp)
    expect("goals only: names GOALS and G<n>", code == 0 and "docs/GOALS.md" in context and "G<n>" in context)
    expect("goals only: no PRINCIPLES", "PRINCIPLES" not in context and "P<n>" not in context)
    touch(repo, "docs", "PRINCIPLES.md")
    context = run(event, tmp)[1]
    expect("both: names both files", "docs/PRINCIPLES.md" in context and "docs/GOALS.md" in context)
    expect("no cwd in event: uses process cwd", "docs/GOALS.md" in run("{}", sub)[1])
    expect("bad input: exit 0, silent", run("not json", sub) == (0, ""))

sys.exit(1 if failures else 0)
