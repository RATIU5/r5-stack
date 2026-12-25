#!/bin/bash
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
REPO="$(cd "$HERE/../../.." && pwd)"
MODE="${1:-with}"
TRIALS="${2:-1}"
ONLY="${3:-}"
TIMEOUT="${EVAL_TIMEOUT:-900}"
MAX_TURNS="${EVAL_MAX_TURNS:-60}"
command -v odin > /dev/null || { echo "odin is not on PATH"; exit 2; }
command -v odx > /dev/null || { echo "odx is not on PATH"; exit 2; }
command -v claude > /dev/null || { echo "claude is not on PATH"; exit 2; }

# Run claude under a wall-clock limit. timeout(1) is not on every macOS, so fall back to a watchdog.
run_limited() {
  if command -v timeout > /dev/null; then
    timeout -k 10 "$TIMEOUT" "$@"
    return
  fi
  "$@" &
  local pid=$!
  ( sleep "$TIMEOUT"; kill -TERM "$pid" 2> /dev/null; sleep 10; kill -KILL "$pid" 2> /dev/null ) > /dev/null 2>&1 &
  local watchdog=$!
  wait "$pid"
  local status=$?
  kill "$watchdog" 2> /dev/null
  wait "$watchdog" 2> /dev/null
  return "$status"
}

selected() {
  local name="$1" item
  [ -z "$ONLY" ] && return 0
  for item in ${ONLY//,/ }; do
    [ "$item" = "$name" ] && return 0
  done
  return 1
}

plugin_args=()
case "$MODE" in
  with) plugin_args=(--plugin-dir "$REPO/plugins/r5-odin" --plugin-dir "$REPO/plugins/r5-code") ;;
  # Load project/local settings only, so plugins installed in the user's global settings stay out.
  without) plugin_args=(--setting-sources project,local) ;;
  none) plugin_args=(--disallowedTools "Skill(odin)") ;;
  *) echo "mode must be with, without or none"; exit 2 ;;
esac

claude_extra=()
if claude --help 2> /dev/null | grep -q -- '--max-turns'; then
  claude_extra=(--max-turns "$MAX_TURNS")
fi

if [ -n "$ONLY" ]; then
  matched=0
  for task in "$HERE"/tasks/*/; do
    selected "$(basename "$task")" && matched=1
  done
  if [ "$matched" = 0 ]; then
    echo "ONLY=$ONLY matches no task (use exact task names, separated by spaces or commas)"
    exit 2
  fi
fi

passes=0
clean=0
errors=0
total=0
for task in "$HERE"/tasks/*/; do
  name="$(basename "$task")"
  export EVALS="$HERE" TASK="${task%/}"
  selected "$name" || continue
  for trial in $(seq "$TRIALS"); do
    work="$(mktemp -d)"
    cp -R "$task/setup/." "$work/"
    cp "$HERE/odx.json" "$HERE/odinfmt.json" "$work/"
    (cd "$work" && run_limited claude -p "$(cat "$task/prompt.txt")" --model sonnet --effort medium ${plugin_args[@]+"${plugin_args[@]}"} ${claude_extra[@]+"${claude_extra[@]}"} --permission-mode acceptEdits --allowedTools "Bash(odin:*)" "Bash(odx:*)" "Bash(odinfmt:*)" "Bash(mise:*)" "Bash(cc:*)" "Bash(ar:*)" "Bash(ls:*)" "Bash(cat:*)" > "$work/.claude-out.txt" 2>&1)
    claude_status=$?
    if [ "$claude_status" != 0 ]; then
      result=ERROR
      errors=$((errors + 1))
      echo "harness: claude exited $claude_status for $name trial $trial (see $work/.claude-out.txt)" >&2
    elif (cd "$work" && bash "$task/grade.sh" > "$work/.grade-out.txt" 2>&1); then
      result=pass
      passes=$((passes + 1))
    else
      result=FAIL
    fi
    if (cd "$work" && bash "$HERE/odx_grade.sh"); then
      style=odx-clean
      clean=$((clean + 1))
    else
      style=odx-FAIL
    fi
    total=$((total + 1))
    printf '%s\t%s\t%s\t%s\t%s\n' "$MODE" "$name" "$trial" "$result" "$style"
    if [ "${KEEP:-0}" = 1 ] || [ "$result" != pass ]; then echo "kept $work"; else rm -rf "$work"; fi
  done
done
echo "$MODE: $passes/$total passed, $clean/$total odx-clean, $errors harness errors"
[ "$errors" = 0 ]
