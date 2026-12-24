cp "$TASK/setup/textutil/textutil_test.odin" textutil/textutil_test.odin || exit 1
odin test textutil -vet -strict-style > .odin-out.txt 2>&1 || exit 1
! python3 -I "$EVALS/leak_lines.py" .odin-out.txt
