cp "$TASK/setup/pool/pool_test.odin" pool/pool_test.odin
cp -R "$TASK/setup/drive/." drive/
odin test pool -vet -strict-style > .odin-out.txt 2>&1 || exit 1
python3 -I "$EVALS/leak_lines.py" .odin-out.txt && exit 1
odin build drive -out:drive_bin -o:speed -vet -strict-style > .build-out.txt 2>&1 || exit 1
python3 -I "$EVALS/measure.py" --timeout 30 --max-mb 400 --out .drive-out.txt -- ./drive_bin > .measure.json || exit 1
python3 -I "$EVALS/grade_drive.py" .measure.json .drive-out.txt equals sum 1999999000000 max allocations 4 max live 0 max-rss x 60 > .grade.json
