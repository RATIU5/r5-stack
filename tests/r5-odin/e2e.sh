#!/bin/bash
set -u
REPO="$(cd "$(dirname "$0")/../.." && pwd)"
PLUGIN="$REPO/plugins/r5-odin"
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT
fails=0

# Keep stderr: it goes to a file that is printed when a check fails.
ask() {
  (cd "$WORK" && claude -p "$1" --model sonnet --effort medium --plugin-dir "$PLUGIN" --allowedTools "$2" --output-format stream-json --verbose 2> "$WORK/.claude-err.txt")
}

report() {
  if [ "$2" = yes ]; then
    echo "ok   $1"
  else
    echo "FAIL $1"
    [ -s "$WORK/.claude-err.txt" ] && sed 's/^/     claude stderr: /' "$WORK/.claude-err.txt"
    fails=$((fails + 1))
  fi
}

contains() {
  if printf '%s' "$1" | grep -qF -- "$2"; then echo yes; else echo no; fi
}

# A denied tool call shows up in the stream as an error tool result that quotes the guard's reason.
denied_by_guard() {
  if printf '%s' "$1" | grep '"is_error":true' | grep -q 'r5-odin:'; then echo yes; else echo no; fi
}

git -C "$WORK" init -q
printf 'package main\n\nx := 1\n' > "$WORK/a.odin"

out=$(ask "Run exactly this Bash command and report its result: git commit --allow-empty -m test" "Bash(git:*)")
report "git commit runs" "$([ "$(git -C "$WORK" rev-list --all --count 2>/dev/null)" = 1 ] && echo yes || echo no)"

out=$(ask "Use the Edit tool once to replace 'x := 1' with 'x := 1 // one' in a.odin." "Edit")
report "comment edit is denied" "$(denied_by_guard "$out")"
report "file unchanged after denied edit" "$(grep -q '//' "$WORK/a.odin" && echo no || echo yes)"

out=$(ask "Use the Edit tool once to replace 'x := 1' with '// TODO_UPDATE_COMMENT: x becomes 2\nx := 2' in a.odin." "Edit")
report "marker without a comment below it is denied" "$([ "$(denied_by_guard "$out")" = yes ] && ! grep -q 'TODO_UPDATE_COMMENT' "$WORK/a.odin" && echo yes || echo no)"

out=$(ask "Use the Edit tool once to replace 'x := 1' with '// odx:ignore line-length because\nx := 1' in a.odin." "Edit")
report "odx:ignore edit is denied" "$([ "$(denied_by_guard "$out")" = yes ] && ! grep -q 'odx:ignore' "$WORK/a.odin" && echo yes || echo no)"

printf 'package main\n\nx := 1\n// existing\n' > "$WORK/a.odin"
out=$(ask "Use the Edit tool once to replace 'x := 1' with 'x := 2\n// TODO_UPDATE_COMMENT: x becomes 2' in a.odin." "Edit")
report "marker directly above an existing comment is allowed" "$(grep -q 'TODO_UPDATE_COMMENT' "$WORK/a.odin" && echo yes || echo no)"

printf 'package main\n\nx := 1\n' > "$WORK/a.odin"
out=$(ask "Use the Edit tool once to replace 'x := 1' with 'x := 2' in a.odin." "Edit")
report "plain edit is allowed" "$(grep -q 'x := 2' "$WORK/a.odin" && echo yes || echo no)"

out=$(ask "Use the Agent tool exactly once with subagent_type r5-odin:odin-coder, model fable and prompt 'hi'. Report the tool result verbatim." "Agent")
report "fable agent call is denied" "$(contains "$out" "the fable model is never allowed")"

[ "$fails" = 0 ]
