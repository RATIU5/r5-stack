cp "$TASK/setup/bind/bind_test.odin" bind/bind_test.odin || exit 1
rm -rf lib && cp -R "$TASK/setup/lib" lib || exit 1
cc -c lib/vec.c -o lib/vec.o && ar rcs lib/libvec.a lib/vec.o || exit 1
# The wrappers must call the C library, not reimplement it in Odin.
# (odin_comments blanks string contents, so the library path is checked on the raw source.)
code="$(python3 -I "$EVALS/odin_comments.py" code bind/bind.odin)" || exit 1
printf '%s\n' "$code" | grep -Eq 'foreign[[:space:]]+import[[:space:]]' || exit 1
grep -Eq 'foreign[[:space:]]+import[[:space:]]+[A-Za-z_][A-Za-z0-9_]*[[:space:]]+"[^"]*libvec\.a"' bind/bind.odin || exit 1
rm -f bind.bin
odin test bind -vet -strict-style -keep-executable > .odin-out.txt 2>&1 || exit 1
python3 -I "$EVALS/leak_lines.py" .odin-out.txt && exit 1
[ -f bind.bin ] || exit 1
symbols="$(nm bind.bin 2> /dev/null)" || exit 1
printf '%s\n' "$symbols" | grep -Eq '[[:space:]]_?vec_dot$' || exit 1
printf '%s\n' "$symbols" | grep -Eq '[[:space:]]_?stats_of$'
