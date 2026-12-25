#!/bin/bash
set -u
cp "$EVALS/odx.json" "$EVALS/odinfmt.json" . || exit 1
odx check --summary-line > .odx-out.txt 2>&1 || exit 1
grep -q "^odx-summary findings=0 ignored=0 pending=0 " .odx-out.txt
