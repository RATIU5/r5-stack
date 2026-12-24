import json
import os
import subprocess
import sys
import tempfile

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ROOT = os.path.join(REPO, "plugins", "r5-odin")
GUARD = os.path.join(ROOT, "scripts", "guard.py")
START = os.path.join(ROOT, "scripts", "session_start.py")
failures = []


def run(script, event, cwd=None):
    env = dict(os.environ, CLAUDE_PLUGIN_ROOT=ROOT)
    payload = event if isinstance(event, (bytes, str)) else json.dumps(event)
    proc = subprocess.run(
        ["python3", "-I", script], input=payload, capture_output=True,
        text=isinstance(payload, str), env=env, cwd=cwd,
    )
    out = proc.stdout if isinstance(proc.stdout, str) else proc.stdout.decode()
    return proc.returncode, out


def decision(event):
    code, out = run(GUARD, event)
    if code != 0:
        return "crash:%d" % code
    if not out.strip():
        return "allow"
    return json.loads(out)["hookSpecificOutput"]["permissionDecision"]


def expect(name, got, want):
    status = "ok  " if got == want else "FAIL"
    if got != want:
        failures.append(name)
    print("%s %s -> %s" % (status, name, got))


ODIN_DIR = tempfile.mkdtemp()
with open(os.path.join(ODIN_DIR, "m.odin"), "w") as f:
    f.write("package m\n")


def bash(command, cwd=ODIN_DIR):
    return {"tool_name": "Bash", "cwd": cwd, "tool_input": {"command": command}}


def edit(path, old, new):
    return {"tool_name": "Edit", "tool_input": {"file_path": path, "old_string": old, "new_string": new}}


for cmd in ("git commit -m x", "git push origin main", "git pull", "gh pr merge 3"):
    expect("bash: allowed in odin project: " + cmd, decision(bash(cmd)), "allow")

for name, tool_input, want in [
    ("sonnet", {"model": "sonnet"}, "allow"),
    ("no model", {}, "allow"),
    ("fable", {"model": "fable"}, "deny"),
    ("Fable caps", {"model": "Fable"}, "deny"),
]:
    expect("agent: " + name, decision({"tool_name": "Agent", "tool_input": tool_input}), want)

for name, ev, want in [
    ("add comment", edit("a.odin", "x := 1", "x := 1 // one"), "deny"),
    ("add block comment", edit("a.odin", "x := 1", "/* hi */\nx := 1"), "deny"),
    ("add line comment", edit("a.odin", "x := 1", "// why\nx := 1"), "deny"),
    ("marker above comment ok", edit("a.odin", "// old\nx := 1", "// TODO_UPDATE_COMMENT: x is 2\n// old\nx := 2"), "allow"),
    ("marker above trailing comment ok", edit("a.odin", "x := 1 // one", "// TODO_UPDATE_COMMENT: x is 2\nx := 2 // one"), "allow"),
    ("marker without comment", edit("a.odin", "x := 1", "// TODO_UPDATE_COMMENT: r\nx := 2"), "deny"),
    ("marker above new comment", edit("a.odin", "x := 1", "// TODO_UPDATE_COMMENT: r\n// new\nx := 1"), "deny"),
    ("marker without reason", edit("a.odin", "// old\nx := 1", "// TODO_UPDATE_COMMENT:\n// old\nx := 1"), "deny"),
    ("old hyphen marker", edit("a.odin", "// old\nx := 1", "// TODO-UPDATE-COMMENT: r\n// old\nx := 1"), "deny"),
    ("separator line", edit("a.odin", "// old\nx := 1", "// old\n// ---\nx := 1"), "deny"),
    ("rewritten comment", edit("a.odin", "// old\nx := 1", "// new\nx := 1"), "deny"),
    ("kept comment ok", edit("a.odin", "// old\nx := 1", "// old\nx := 2"), "allow"),
    ("string slashes ok", edit("a.odin", "x := 1", 'url := "http://x"'), "allow"),
    ("non-odin ok", edit("a.md", "x", "// c"), "allow"),
    ("trailing marker denied", edit("a.odin", "// old\nx := 1", "x := 1 // TODO_UPDATE_COMMENT: r\n// old"), "deny"),
    ("nested block hidden", edit("a.odin", "/* o\n/* i */", "/* o\n/* i */\nhidden text"), "deny"),
    ("block reopened", edit("a.odin", "x := 1", "x := 1 /* a */ + y /* b\nhidden"), "deny"),
    ("multiline raw string ok", edit("a.odin", "x := 1", "s := `l1\n// inside raw\n`"), "allow"),
    ("rune slash ok", edit("a.odin", "x := 1", "r := '/'"), "allow"),
]:
    expect("edit: " + name, decision(ev), want)

with tempfile.TemporaryDirectory() as tmp:
    existing = os.path.join(tmp, "e.odin")
    with open(existing, "w") as f:
        f.write("// keep\nx := 1\n")
    write = lambda path, content: {"tool_name": "Write", "tool_input": {"file_path": path, "content": content}}
    expect("write: new with comment", decision(write(os.path.join(tmp, "n.odin"), "// c\n")), "deny")
    expect("write: new clean", decision(write(os.path.join(tmp, "n.odin"), "x := 1\n")), "allow")
    expect("write: kept comment", decision(write(existing, "// keep\nx := 2\n")), "allow")
    expect("write: added comment", decision(write(existing, "// keep\n// new\nx := 2\n")), "deny")
    multi = {"tool_name": "MultiEdit", "tool_input": {"file_path": "a.odin", "edits": [
        {"old_string": "a", "new_string": "a"}, {"old_string": "b", "new_string": "b // c"}]}}
    expect("multiedit: added comment", decision(multi), "deny")
    moved = {"tool_name": "MultiEdit", "tool_input": {"file_path": "a.odin", "edits": [
        {"old_string": "// keep\nx", "new_string": "x"}, {"old_string": "y", "new_string": "// keep\ny"}]}}
    expect("multiedit: moved comment ok", decision(moved), "allow")
    with open(os.path.join(tmp, "bad.odin"), "wb") as f:
        f.write(b"x := \xff\n")
    expect("write: non-utf8 existing", decision(write(os.path.join(tmp, "bad.odin"), "x := 1\n")), "allow")

ignore = "// odx:ignore transmute reason\nx := 1"
with tempfile.TemporaryDirectory() as plain, tempfile.TemporaryDirectory() as proj:
    with open(os.path.join(proj, "odx.json"), "w") as f:
        f.write("{}")
    os.makedirs(os.path.join(proj, "src", "deep"))
    plain_file = os.path.join(plain, "a.odin")
    proj_file = os.path.join(proj, "src", "deep", "a.odin")
    expect("odx: ignore without odx.json denied", decision(edit(plain_file, "x := 1", ignore)), "deny")
    expect("odx: ignore with odx.json denied", decision(edit(proj_file, "x := 1", ignore)), "deny")
    expect("odx: ignore-file with odx.json denied", decision(edit(proj_file, "x := 1", "// odx:ignore-file generated\nx := 1")), "deny")
    expect("odx: kept ignore allowed", decision(edit(proj_file, ignore, ignore.replace("x := 1", "x := 2"))), "allow")
    expect("odx: other comment with odx.json denied", decision(edit(proj_file, "x := 1", "// why\nx := 1")), "deny")
    expect("odx: trailing ignore with odx.json denied", decision(edit(proj_file, "x := 1", "x := 1 // odx:ignore transmute r")), "deny")

with tempfile.TemporaryDirectory() as odin_dir,tempfile.TemporaryDirectory() as empty_dir:
    with open(os.path.join(odin_dir, "m.odin"), "w") as f:
        f.write("package m\n")
    code, out = run(START, {"cwd": odin_dir})
    ctx = json.loads(out)["hookSpecificOutput"]["additionalContext"] if out.strip() else ""
    expect("start: odin project injects rules", code == 0 and "r5-odin core rules" in ctx, True)
    code, out = run(START, {"cwd": empty_dir})
    expect("start: non-odin dir is silent", (code, out.strip()), (0, ""))

for name, raw in [
    ("empty stdin", ""),
    ("json list", "[1]"),
    ("tool_input string", '{"tool_name":"Bash","tool_input":"git push"}'),
    ("command null", '{"tool_name":"Bash","tool_input":{"command":null}}'),
    ("file_path null", '{"tool_name":"Edit","tool_input":{"file_path":null,"new_string":null}}'),
    ("edits null", '{"tool_name":"MultiEdit","tool_input":{"file_path":"a.odin","edits":null}}'),
    ("edits junk", '{"tool_name":"MultiEdit","tool_input":{"file_path":"a.odin","edits":["x"]}}'),
]:
    code, out = run(GUARD, raw)
    expect("robust guard: " + name, (code, out.strip()), (0, ""))
expect("robust start: empty stdin", run(START, "")[0], 0)

with tempfile.TemporaryDirectory() as proj:
    os.makedirs(os.path.join(proj, "docs", "deep"))
    os.makedirs(os.path.join(proj, "src"))
    with open(os.path.join(proj, "odx.json"), "w") as f:
        f.write("{}")
    with open(os.path.join(proj, "src", "main.odin"), "w") as f:
        f.write("package main\n")
    code, out = run(START, {"cwd": os.path.join(proj, "docs", "deep")})
    expect("start: subdirectory of project injects", code == 0 and "additionalContext" in out, True)

sys.exit(1 if failures else 0)
