cp "$TASK/setup/sim/sim_test.odin" sim/sim_test.odin
cp -R "$TASK/setup/drive/." drive/
odin test sim -vet -strict-style > .odin-out.txt 2>&1 || exit 1
python3 -I "$EVALS/leak_lines.py" .odin-out.txt && exit 1
odin build drive -out:drive_bin -o:speed -vet -strict-style > .build-out.txt 2>&1 || exit 1
python3 -I "$EVALS/measure.py" --timeout 30 --max-mb 400 --out .drive-out.txt -- ./drive_bin > .measure.json || exit 1
expected=$(python3 -I -c "P=10000;F=1000;print(P*(P+1)*F*(F-1)//2+F*P*(P-1))")
python3 -I "$EVALS/grade_drive.py" .measure.json .drive-out.txt equals checksum "$expected" max allocations 50 max live 0 max-rss x 120 > .grade.json
