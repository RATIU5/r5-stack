import json
import os
import re
import sys
from collections import Counter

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
        with open(path, "rb") as f:
            return f.read().decode("utf-8", "surrogateescape")
    except OSError:
        return ""


def plain(text):
    """Map bytes that are not UTF-8 to U+FFFD, as a tool that replaces them would show them."""
    return "".join("\ufffd" if "\udc80" <= c <= "\udcff" else c for c in text)


def resolve(path, cwd):
    if path and not os.path.isabs(path):
        return os.path.join(cwd if isinstance(cwd, str) and cwd else os.getcwd(), path)
    return path


def locate(disk, old):
    """(state before old, first line after old); None when old is not in disk."""
    if not disk or not old:
        return None
    starts = []
    at = disk.find(old)
    while at >= 0:
        starts.append(at)
        at = disk.find(old, at + 1)
    if not starts:
        return None
    if len(starts) > 1:
        # Ambiguous: assume a block comment if any occurrence is inside one.
        inside = any(scan(disk[:at])[1] for at in starts)
        return (1 if inside else 0, None), ""
    at = starts[0]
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


def without_markers(text, known, after=""):
    lines = text.splitlines()
    kept = []
    for i, line in enumerate(lines):
        if i + 1 < len(lines):
            below = comment_lines(lines[i + 1])
        else:
            below = comment_lines(after)
        if UPDATE_MARKER.match(line) and any(c in known for c in below):
            continue
        kept.append(line)
    return "\n".join(kept)


def added_comments(pairs, known):
    """Comments that the edits add beyond the copies they replace, counted per comment text."""
    before, after = Counter(), Counter()
    for old, new, where in pairs:
        state, line_after = where if where else ((0, None), "")
        before.update(comment_lines(old, state))
        after.update(comment_lines(without_markers(new, known, line_after), state))
    added = []
    for comment, count in after.items():
        added += [comment] * max(0, count - before[comment])
    return added


def check_edit(tool_name, tool_input, cwd):
    path = resolve(text_of(tool_input.get("file_path")), cwd)
    if not path.lower().endswith(".odin") and not os.path.realpath(path).lower().endswith(".odin"):
        return
    disk = plain(read_file(path))
    if tool_name == "Write":
        pairs = [(disk, plain(text_of(tool_input.get("content"))), None)]
    else:
        if tool_name == "MultiEdit":
            edits = tool_input.get("edits")
            edits = [e for e in edits if isinstance(e, dict)] if isinstance(edits, list) else []
        else:
            edits = [tool_input]
        pairs = []
        for e in edits:
            old = plain(text_of(e.get("old_string")))
            pairs.append((old, plain(text_of(e.get("new_string"))), locate(disk, old)))
    known = set(comment_lines(disk))
    for old, _, _ in pairs:
        known.update(comment_lines(old))
    added = added_comments(pairs, known)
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
    if tool_name in ("Edit", "Write", "MultiEdit"):
        check_edit(tool_name, tool_input, event.get("cwd"))


try:
    main()
except Exception:
    sys.exit(0)
