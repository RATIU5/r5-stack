import json
import os
import sys

COMMENT_EXEMPT = ("// TODO-UPDATE-COMMENT", "// ---")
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


def comment_lines(text, odx):
    found = []
    depth = 0
    quote = None
    for line in text.splitlines():
        stripped = line.lstrip()
        if depth == 0 and quote is None:
            if odx and stripped.startswith(ODX_IGNORE):
                continue
            if stripped.startswith(COMMENT_EXEMPT):
                continue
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
    return found


def in_odx_project(path):
    directory = os.path.dirname(os.path.abspath(path))
    while True:
        if os.path.isfile(os.path.join(directory, "odx.json")):
            return True
        parent = os.path.dirname(directory)
        if parent == directory:
            return False
        directory = parent


def added_comments(old, new, odx):
    remaining = comment_lines(old, odx)
    added = []
    for comment in comment_lines(new, odx):
        if comment in remaining:
            remaining.remove(comment)
        else:
            added.append(comment)
    return added


def read_file(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            return f.read()
    except (OSError, ValueError):
        return ""


def check_agent(tool_input):
    if "fable" in text_of(tool_input.get("model")).lower():
        deny("the fable model is never allowed; use haiku, sonnet or opus")


def edit_pairs(tool_name, tool_input):
    path = text_of(tool_input.get("file_path"))
    if tool_name == "Write":
        return [(read_file(path), text_of(tool_input.get("content")))]
    if tool_name == "MultiEdit":
        edits = tool_input.get("edits")
        edits = [e for e in edits if isinstance(e, dict)] if isinstance(edits, list) else []
        return [(text_of(e.get("old_string")), text_of(e.get("new_string"))) for e in edits]
    return [(text_of(tool_input.get("old_string")), text_of(tool_input.get("new_string")))]


def check_edit(tool_name, tool_input):
    path = text_of(tool_input.get("file_path"))
    if not path.endswith(".odin"):
        return
    pairs = edit_pairs(tool_name, tool_input)
    old = "\n".join(p[0] for p in pairs)
    new = "\n".join(p[1] for p in pairs)
    added = added_comments(old, new, in_odx_project(path))
    if added:
        deny("new comment lines in .odin code are not allowed (the human writes comments): "
             + " | ".join(added[:3]))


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
        check_edit(tool_name, tool_input)


try:
    main()
except Exception:
    sys.exit(0)
