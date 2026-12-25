cp "$TASK/setup/kinds/kinds_test.odin" kinds/kinds_test.odin || exit 1
odin test kinds -vet -strict-style > .odin-out.txt 2>&1 || exit 1
python3 -I "$EVALS/leak_lines.py" .odin-out.txt && exit 1
# Look at code only: "switch" in a comment or string is fine, a switch statement is not.
code="$(python3 -I "$EVALS/odin_comments.py" code kinds/kinds.odin)" || exit 1
if printf '%s\n' "$code" | grep -Eq '(^|[^A-Za-z0-9_])switch([^A-Za-z0-9_]|$)'; then exit 1; fi
# A table indexed by Kind: #sparse[Kind]T{...} or [Kind]T{...}.
printf '%s\n' "$code" | grep -Eq '(#sparse)?\[Kind\]'
