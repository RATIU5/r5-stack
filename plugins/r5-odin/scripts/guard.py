import json
import os
import re
import sys

UPDATE_MARKER = re.compile(r"\s*// TODO_UPDATE_COMMENT: \S")
ODX_IGNORE = "// odx:ignore"


def deny(reason):
    print(json.dumps({
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": "r5-odin: " + reason,
        }
    }))
    sys.exit(0)


def text_of(value):
    return value if isinstance(value, str) else ""


def scan(text, depth=0, quote=None):
    """Comment lines in text, plus the block-comment depth and open quote at its end."""
    found = []
    for line in text.splitlines():
        in_block = depth > 0
        start = None
        i = 0
        while i < len(line):
            c = line[i]
            if depth:
                if line.startswith("/*", i):
                    depth += 1
                    i += 2
                elif line.startswith("*/", i):
                    depth -= 1
                    i += 2
                else:
                    i += 1
            elif quote:
                if c == "\\" and quote != "`":
                    i += 2
                    continue
                if c == quote:
                    quote = None
                i += 1
            elif c in "\"'`":
                quote = c
                i += 1
            elif line.startswith("//", i):
                if start is None:
                    start = i
                break
            elif line.startswith("/*", i):
                if start is None:
                    start = i
                depth += 1
                i += 2
            else:
                i += 1
        if quote and quote != "`":
            quote = None
        if in_block:
            found.append(line.strip())
        elif start is not None:
            found.append(line[start:].strip())
    return found, depth, quote


def comment_lines(text, state=(0, None)):
    return scan(text, state[0], state[1])[0]


def read_file(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            return f.read()
    except (OSError, ValueError):
        return ""


def resolve(path, cwd):
    if path and not os.path.isabs(path) and isinstance(cwd, str) and cwd:
        return os.path.join(cwd, path)
    return path


def locate(disk, old):
    """(state before old, first line after old) when old occurs once in disk, else None."""
    if not disk or not old:
        return None
    at = disk.find(old)
    if at < 0 or disk.find(old, at + 1) >= 0:
        return None
    _, depth, quote = scan(disk[:at])
    end = at + len(old)
    rest = disk[end:]
    at_line_end = disk[end - 1] == "\n" or rest == "" or rest.startswith("\n")
    if not at_line_end:
        return (depth, quote), ""
    if end > 0 and disk[end - 1] != "\n" and not rest.startswith("\n"):
        nl = rest.find("\n")
        rest = rest[nl + 1:] if nl >= 0 else ""
    elif rest.startswith("\n"):
        rest = rest[1:]
    after = rest.split("\n", 1)[0] if rest else ""
    return (depth, quote), after


def without_markers(text, existing, after=""):
    lines = text.splitlines()
    kept = []
    for i, line in enumerate(lines):
        if i + 1 < len(lines):
            below = comment_lines(lines[i + 1])
        else:
            below = comment_lines(after)
        if UPDATE_MARKER.match(line) and any(c in existing for c in below):
            continue
        kept.append(line)
    return "\n".join(kept)


def added_comments(old, new, existing, state=(0, None), after=""):
    added = []
    for comment in comment_lines(without_markers(new, existing, after), state):
        if comment in existing:
            existing.remove(comment)
        else:
            added.append(comment)
    return added


def check_agent(tool_input):
    if "fable" in text_of(tool_input.get("model")).lower():
        deny("the fable model is never allowed; use haiku, sonnet or opus")


def check_edit(tool_name, tool_input, cwd):
    path = text_of(tool_input.get("file_path"))
    if not path.lower().endswith(".odin"):
        return
    disk = read_file(resolve(path, cwd))
    if tool_name == "Write":
        pairs = [(disk, text_of(tool_input.get("content")), None)]
    else:
        if tool_name == "MultiEdit":
            edits = tool_input.get("edits")
            edits = [e for e in edits if isinstance(e, dict)] if isinstance(edits, list) else []
        else:
            edits = [tool_input]
        pairs = []
        for e in edits:
            old = text_of(e.get("old_string"))
            pairs.append((old, text_of(e.get("new_string")), locate(disk, old)))
    existing = comment_lines(disk)
    for old, _, _ in pairs:
        existing += comment_lines(old)
    added = []
    for old, new, where in pairs:
        state, after = where if where else ((0, None), "")
        if tool_name == "Write":
            state, after = (0, None), ""
        added += added_comments(old, new, existing, state, after)
    if any(comment.startswith(ODX_IGNORE) for comment in added):
        deny("odx ignore comments are not allowed (the human adds them); fix the code instead")
    if added:
        deny("new comment lines in .odin code are not allowed (the human writes comments). The one "
             "exception is `// TODO_UPDATE_COMMENT: <reason>` on its own line directly above an "
             "existing comment: " + " | ".join(added[:3]))


def main():
    event = json.load(sys.stdin)
    if not isinstance(event, dict):
        return
    tool_name = text_of(event.get("tool_name"))
    tool_input = event.get("tool_input")
    if not isinstance(tool_input, dict):
        return
    if tool_name in ("Agent", "Task"):
        check_agent(tool_input)
    elif tool_name in ("Edit", "Write", "MultiEdit"):
        check_edit(tool_name, tool_input, event.get("cwd"))


try:
    main()
except Exception:
    sys.exit(0)
