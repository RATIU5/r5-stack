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


def comment_lines(text):
    found = []
    depth = 0
    quote = None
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
    return found


def without_markers(text, existing):
    lines = text.splitlines()
    kept = []
    for i, line in enumerate(lines):
        below = comment_lines(lines[i + 1]) if i + 1 < len(lines) else []
        if UPDATE_MARKER.match(line) and any(c in existing for c in below):
            continue
        kept.append(line)
    return "\n".join(kept)


def added_comments(old, new):
    remaining = comment_lines(old)
    added = []
    for comment in comment_lines(without_markers(new, remaining)):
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
    added = added_comments(old, new)
    if any(comment.startswith(ODX_IGNORE) for comment in added):
        deny("odx ignore comments are not allowed (the human adds them); fix the code, or ask")
    if added:
        deny("new comment lines in .odin code are not allowed (the human writes comments). The one "
             "exception is `// TODO_UPDATE_COMMENT: <reason>` on the line above an existing "
             "comment, with that comment included in the edit: " + " | ".join(added[:3]))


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
