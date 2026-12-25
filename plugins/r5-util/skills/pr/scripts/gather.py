#!/usr/bin/env python3
import json
import os
import subprocess
import sys

SKILL_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMPLATE_PATHS = (
    ".github/pull_request_template.md",
    ".github/PULL_REQUEST_TEMPLATE.md",
    "docs/pull_request_template.md",
    "pull_request_template.md",
)
TEMPLATE_DIR = ".github/PULL_REQUEST_TEMPLATE"
SECTION_BYTES = 32 * 1024


def run(args, cwd=None):
    try:
        done = subprocess.run(args, cwd=cwd, capture_output=True, encoding="utf-8", errors="replace", timeout=60)
    except FileNotFoundError:
        return 127, "", "%s is not installed or not on PATH" % args[0]
    except (OSError, subprocess.TimeoutExpired) as exc:
        return 127, "", str(exc)
    return done.returncode, done.stdout, done.stderr


def emit(key, value):
    print("%s=%s" % (key, str(value).replace("\r\n", " ").replace("\r", " ").replace("\n", " ")))


def section(title, text):
    print(title)
    data = text.encode()
    if len(data) > SECTION_BYTES:
        text = data[:SECTION_BYTES].decode("utf-8", "ignore")
        cut = text.rfind("\n")
        text = (text[:cut + 1] if cut != -1 else text + "\n") + "[truncated at %d KiB]\n" % (SECTION_BYTES // 1024)
    sys.stdout.write(text)


def stop(reason):
    emit("STOP", reason)
    sys.exit(1)


def find_template(root):
    for rel in TEMPLATE_PATHS:
        if os.path.isfile(os.path.join(root, rel)):
            return rel
    folder = os.path.join(root, TEMPLATE_DIR)
    if os.path.isdir(folder):
        names = sorted(n for n in os.listdir(folder)
                       if not n.startswith(".") and os.path.isfile(os.path.join(folder, n)))
        if len(names) == 1:
            return TEMPLATE_DIR + "/" + names[0]
        if len(names) > 1:
            return "ask: " + ", ".join(TEMPLATE_DIR + "/" + n for n in names)
    return os.path.join(SKILL_DIR, "templates", "pull_request_template.md")


def main():
    code, _, err = run(["gh", "auth", "status"])
    if code == 127 and err.startswith("gh is not installed"):
        stop(err)
    if code != 0:
        stop("gh auth status failed: " + (err.strip().splitlines() or ["gh not available"])[0])
    code, out, err = run(["git", "rev-parse", "--show-toplevel"])
    if code != 0:
        stop("not inside a git repository")
    root = out.strip()
    code, out, _ = run(["git", "branch", "--show-current"], cwd=root)
    branch = out.strip()
    if not branch:
        stop("detached HEAD: git branch --show-current is empty")
    emit("BRANCH", branch)

    _, out, _ = run(["git", "status", "--porcelain"], cwd=root)
    emit("UNCOMMITTED", "yes" if out.strip() else "no")

    code, out, err = run(["gh", "pr", "list", "--head", branch, "--state", "open", "--json",
                          "number,title,body,isDraft,baseRefName"], cwd=root)
    if code != 0:
        stop("gh pr list failed: " + (err.strip().splitlines() or ["unknown error"])[0])
    try:
        prs = json.loads(out or "[]")
    except ValueError:
        stop("gh pr list returned invalid JSON")
    pr = None
    if not prs:
        emit("PR", "none: create")
    elif len(prs) == 1:
        pr = prs[0]
        emit("PR", "one: update")
        emit("PR_NUMBER", pr.get("number"))
        emit("PR_TITLE", pr.get("title", ""))
        emit("PR_DRAFT", "yes" if pr.get("isDraft") else "no")
    else:
        emit("PR", "many: stop and ask which")
        for p in prs:
            print("PR_CANDIDATE=%s %s" % (p.get("number"), p.get("title", "")))
        sys.exit(1)

    base = (pr or {}).get("baseRefName") or ""
    if not base:
        code, out, _ = run(["gh", "repo", "view", "--json", "defaultBranchRef"], cwd=root)
        if code == 0:
            try:
                base = (json.loads(out).get("defaultBranchRef") or {}).get("name") or ""
            except ValueError:
                base = ""
    if not base:
        stop("cannot determine the base branch; ask the user")
    if base.startswith("-") or " " in base:
        stop("invalid base branch name: %s" % base)
    emit("BASE", base)

    code, _, err = run(["git", "fetch", "origin", "--", base], cwd=root)
    if code != 0:
        stop("git fetch origin %s failed: %s" % (base, (err.strip().splitlines() or ["unknown error"])[0]))

    code, out, _ = run(["git", "rev-parse", "HEAD"], cwd=root)
    head = out.strip()
    code, out, _ = run(["git", "ls-remote", "--heads", "origin", "--", branch], cwd=root)
    remote = ""
    for line in out.splitlines() if code == 0 else []:
        sha, _, name = line.partition("\t")
        if name.strip() == "refs/heads/" + branch:
            remote = sha
    if remote != head:
        emit("PUSHED", "no")
        _, out, _ = run(["git", "rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{upstream}"], cwd=root)
        upstream = out.strip()
        if upstream and upstream != "origin/" + branch:
            stop("origin/%s is missing or not at HEAD; the upstream is %s, and the PR head is the branch of the same name"
                 % (branch, upstream))
        stop("origin/%s is missing or not at HEAD; tell the user to run git push -u origin HEAD" % branch)
    emit("PUSHED", "yes")

    emit("TEMPLATE", find_template(root))
    emit("KNOPE", "yes" if os.path.isfile(os.path.join(root, "knope.toml")) else "no")

    sections = []
    for title, args in (("--- COMMITS origin/%s..HEAD" % base, ["git", "log", "--oneline", "origin/%s..HEAD" % base]),
                        ("--- DIFFSTAT origin/%s...HEAD" % base, ["git", "diff", "--stat", "origin/%s...HEAD" % base])):
        code, out, err = run(args, cwd=root)
        if code != 0:
            stop("%s failed: %s" % (" ".join(args[:2]), (err.strip().splitlines() or ["unknown error"])[0]))
        sections.append((title, out))
    if pr is not None:
        body = pr.get("body") or ""
        sections.append(("--- CURRENT PR BODY", body if body.endswith("\n") else body + "\n"))
    for title, text in sections:
        section(title, text)


if __name__ == "__main__":
    main()
