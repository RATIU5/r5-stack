cp "$TASK/setup/sqlite/sqlite_test.odin" sqlite/sqlite_test.odin || exit 1
odin test sqlite -vet -strict-style > .odin-out.txt 2>&1 || exit 1
! python3 -I "$EVALS/leak_lines.py" .odin-out.txt
