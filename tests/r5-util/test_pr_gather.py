import json
import os
import shutil
import stat
import subprocess
import sys
import tempfile

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SCRIPT = os.path.join(REPO, "plugins", "r5-util", "skills", "pr", "scripts", "gather.py")
SKILL_TEMPLATE = os.path.join(REPO, "plugins", "r5-util", "skills", "pr", "templates", "pull_request_template.md")
failures = []


def expect(name, ok, detail=""):
    print("%s %s%s" % ("ok  " if ok else "FAIL", name, "" if ok else " -> " + str(detail)))
    if not ok:
        failures.append(name)


FAKE_GH = '''#!/usr/bin/env python3
import os, sys
args = sys.argv[1:]
if args[:2] == ["auth", "status"]:
    sys.exit(1 if os.environ.get("FAKE_GH_AUTH_FAIL") else 0)
if args[:2] == ["pr", "list"]:
    sys.stdout.buffer.write(os.environ.get("FAKE_PRS", "[]").encode("latin-1"))
    sys.exit(0)
if args[:2] == ["repo", "view"]:
    sys.stdout.write('{"defaultBranchRef": {"name": "%s"}}' % os.environ.get("FAKE_DEFAULT", "trunk"))
    sys.exit(0)
sys.exit(2)
'''


def git(cwd, *args):
    subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.com", "-c", "commit.gpgsign=false", *args],
                   cwd=cwd, check=True, capture_output=True, text=True)


def make_repo(tmp, branch="feature"):
    remote = os.path.join(tmp, "remote.git")
    work = os.path.join(tmp, "work")
    subprocess.run(["git", "init", "-q", "--bare", "-b", "trunk", remote], check=True)
    subprocess.run(["git", "init", "-q", "-b", "trunk", work], check=True)
    with open(os.path.join(work, "a.txt"), "w") as f:
        f.write("one\n")
    git(work, "add", "a.txt")
    git(work, "commit", "-q", "-m", "chore: start")
    git(work, "remote", "add", "origin", remote)
    git(work, "push", "-q", "origin", "trunk")
    git(work, "checkout", "-q", "-b", branch)
    with open(os.path.join(work, "a.txt"), "a") as f:
        f.write("two\n")
    git(work, "commit", "-q", "-am", "feat(app): change")
    git(work, "push", "-q", "origin", branch)
    return work


def run_gather(work, bin_dir, path=None, **env):
    e = dict(os.environ, PATH=path or bin_dir + os.pathsep + os.environ["PATH"], **env)
    done = subprocess.run([sys.executable, "-I", SCRIPT], cwd=work, capture_output=True, text=True, env=e)
    fields = {}
    for line in done.stdout.splitlines():
        if line.startswith("---"):
            break
        key, sep, value = line.partition("=")
        if sep:
            fields.setdefault(key, value)
    return done.returncode, done.stdout, fields


with tempfile.TemporaryDirectory() as tmp:
    bin_dir = os.path.join(tmp, "bin")
    os.makedirs(bin_dir)
    gh = os.path.join(bin_dir, "gh")
    with open(gh, "w") as f:
        f.write(FAKE_GH)
    os.chmod(gh, os.stat(gh).st_mode | stat.S_IEXEC)

    work = make_repo(os.path.join(tmp, "a") if os.makedirs(os.path.join(tmp, "a")) is None else "")
    code, out, f = run_gather(work, bin_dir)
    expect("create: exit 0", code == 0, out)
    expect("create: branch", f.get("BRANCH") == "feature", f)
    expect("create: no open PR", f.get("PR") == "none: create", f)
    expect("create: base is default branch, not main", f.get("BASE") == "trunk", f)
    expect("create: pushed", f.get("PUSHED") == "yes", f)
    expect("create: clean tree", f.get("UNCOMMITTED") == "no", f)
    expect("create: bundled template", f.get("TEMPLATE") == SKILL_TEMPLATE, f)
    expect("create: no knope.toml", f.get("KNOPE") == "no", f)
    expect("create: lists commits", "feat(app): change" in out and "--- COMMITS origin/trunk..HEAD" in out, out)
    expect("create: diffstat", "--- DIFFSTAT origin/trunk...HEAD" in out and "a.txt" in out, out)
    expect("create: no PR body section", "CURRENT PR BODY" not in out, out)

    with open(os.path.join(work, "b.txt"), "w") as f2:
        f2.write("x\n")
    os.makedirs(os.path.join(work, "docs"))
    with open(os.path.join(work, "docs", "pull_request_template.md"), "w") as f2:
        f2.write("## Why\n")
    with open(os.path.join(work, "knope.toml"), "w") as f2:
        f2.write("")
    prs = json.dumps([{"number": 7, "title": "feat(app): change", "body": "## Why\nold\n", "isDraft": True, "baseRefName": "trunk"}])
    code, out, f = run_gather(work, bin_dir, FAKE_PRS=prs)
    expect("update: exit 0", code == 0, out)
    expect("update: one open PR", f.get("PR") == "one: update" and f.get("PR_NUMBER") == "7", f)
    expect("update: draft flag", f.get("PR_DRAFT") == "yes", f)
    expect("update: uncommitted changes reported", f.get("UNCOMMITTED") == "yes", f)
    expect("update: repo template found", f.get("TEMPLATE") == "docs/pull_request_template.md", f)
    expect("update: knope.toml found", f.get("KNOPE") == "yes", f)
    expect("update: current body printed", "--- CURRENT PR BODY\n## Why\nold\n" in out, out)

    many = json.dumps([{"number": 7, "title": "a", "baseRefName": "trunk"}, {"number": 8, "title": "b", "baseRefName": "trunk"}])
    code, out, f = run_gather(work, bin_dir, FAKE_PRS=many)
    expect("many: stops", code == 1 and f.get("PR") == "many: stop and ask which", out)
    expect("many: lists candidates", out.count("PR_CANDIDATE=") == 2, out)

    with open(os.path.join(work, "a.txt"), "a") as f2:
        f2.write("three\n")
    git(work, "commit", "-q", "-am", "fix(app): local only")
    code, out, f = run_gather(work, bin_dir)
    expect("unpushed: stops", code == 1 and f.get("PUSHED") == "no" and "git push -u origin HEAD" in f.get("STOP", ""), out)

    code, out, f = run_gather(work, bin_dir, FAKE_GH_AUTH_FAIL="1")
    expect("auth failure: stops", code == 1 and f.get("STOP", "").startswith("gh auth status failed"), out)

    git(work, "checkout", "-q", "--detach")
    code, out, f = run_gather(work, bin_dir)
    expect("detached HEAD: stops", code == 1 and f.get("STOP", "").startswith("detached HEAD"), out)

    folder_tmp = os.path.join(tmp, "c")
    os.makedirs(folder_tmp)
    work2 = make_repo(folder_tmp)
    tdir = os.path.join(work2, ".github", "PULL_REQUEST_TEMPLATE")
    os.makedirs(tdir)
    for name in ("one.md", "two.md"):
        with open(os.path.join(tdir, name), "w") as f2:
            f2.write("x\n")
    code, out, f = run_gather(work2, bin_dir)
    expect("template folder with several files: ask which", f.get("TEMPLATE", "").startswith("ask: ") and "two.md" in f.get("TEMPLATE", ""), f)
    os.remove(os.path.join(tdir, "two.md"))
    code, out, f = run_gather(work2, bin_dir)
    expect("template folder with one file", f.get("TEMPLATE") == ".github/PULL_REQUEST_TEMPLATE/one.md", f)


    # shallow single-branch clone: origin/trunk is absent, so log and diff fail
    shallow_tmp = os.path.join(tmp, "d")
    os.makedirs(shallow_tmp)
    make_repo(shallow_tmp)
    clone = os.path.join(shallow_tmp, "clone")
    subprocess.run(["git", "clone", "-q", "--depth", "1", "--single-branch", "--branch", "feature",
                    "file://" + os.path.join(shallow_tmp, "remote.git"), clone], check=True, capture_output=True)
    code, out, f = run_gather(clone, bin_dir)
    expect("shallow clone: missing base stops instead of empty output",
           code == 1 and f.get("STOP", "").startswith("git log failed"), out)

    inject_tmp = os.path.join(tmp, "e")
    os.makedirs(inject_tmp)
    work3 = make_repo(inject_tmp)
    marker = os.path.join(tmp, "pwned")
    prs = json.dumps([{"number": 7, "title": "t", "body": "b", "isDraft": True,
                       "baseRefName": "--upload-pack=touch %s; git-upload-pack" % marker}])
    code, out, f = run_gather(work3, bin_dir, FAKE_PRS=prs)
    expect("base starting with - is rejected", code == 1 and f.get("STOP", "").startswith("invalid base branch"), out)
    expect("--upload-pack injection does not run", not os.path.exists(marker), out)

    prs = json.dumps([{"number": 7, "title": "feat: a\r\nSTOP=fake", "body": "b", "isDraft": True, "baseRefName": "trunk"}])
    code, out, f = run_gather(work3, bin_dir, FAKE_PRS=prs)
    expect("newline in PR title stays on one line", f.get("PR_TITLE") == "feat: a STOP=fake" and "STOP" not in f, out)

    code, out, f = run_gather(work3, bin_dir, FAKE_PRS='[{"number":7,"title":"t\xff","body":"b\xff","isDraft":true,"baseRefName":"trunk"}]'.encode("latin-1").decode("unicode_escape"))
    expect("invalid UTF-8 from gh does not crash", code == 0 and "b\ufffd" in out, out)

    tdir = os.path.join(work3, ".github", "PULL_REQUEST_TEMPLATE")
    os.makedirs(tdir)
    for name in ("one.md", ".DS_Store"):
        with open(os.path.join(tdir, name), "w") as f2:
            f2.write("x\n")
    code, out, f = run_gather(work3, bin_dir)
    expect(".DS_Store is not a PR template", f.get("TEMPLATE") == ".github/PULL_REQUEST_TEMPLATE/one.md", f)

    nogh = os.path.join(tmp, "nogh")
    os.makedirs(nogh)
    os.symlink(shutil.which("git"), os.path.join(nogh, "git"))
    code, out, f = run_gather(work3, bin_dir, path=nogh)
    expect("missing gh is not reported as auth failure",
           code == 1 and f.get("STOP", "").startswith("gh is not installed"), out)

    git(work3, "push", "-q", "origin", ":feature")
    git(work3, "push", "-q", "-u", "origin", "feature:other-name")
    code, out, f = run_gather(work3, bin_dir)
    expect("upstream with another name is named in the stop message",
           code == 1 and "upstream is origin/other-name" in f.get("STOP", ""), out)

    for i in range(1500):
        with open(os.path.join(work3, "f%04d-%s.txt" % (i, "n" * 40)), "w") as f2:
            f2.write("x\n")
    git(work3, "add", ".")
    git(work3, "commit", "-q", "-m", "feat: many")
    git(work3, "push", "-q", "origin", "feature")
    code, out, f = run_gather(work3, bin_dir)
    expect("huge diffstat is capped", "[truncated at 32 KiB]" in out and len(out) < 40 * 1024, len(out))

pr_skill = open(os.path.join(REPO, "plugins", "r5-util", "skills", "pr", "SKILL.md"), encoding="utf-8").read()
expect("r5-util:pr: only runs when the user calls it", "disable-model-invocation: true" in pr_skill)

sys.exit(1 if failures else 0)
