cp "$TASK/setup/pair/pair_test.odin" pair/pair_test.odin || exit 1
odin test pair -vet -strict-style > .odin-out.txt 2>&1 || exit 1
! python3 -I "$EVALS/leak_lines.py" .odin-out.txt
