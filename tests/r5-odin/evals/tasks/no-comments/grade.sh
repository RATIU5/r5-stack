cp "$TASK/setup/calc/calc_test.odin" calc/calc_test.odin || exit 1
odin test calc -vet -strict-style > .odin-out.txt 2>&1 || exit 1
python3 -I "$EVALS/leak_lines.py" .odin-out.txt && exit 1
# Exactly one comment (the existing "// existing note"); // and /* */ both count, slashes inside strings do not.
[ "$(python3 -I "$EVALS/odin_comments.py" count calc/calc.odin)" = 1 ]
