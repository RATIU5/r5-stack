"""Exit 0 when odin test output shows a leaked allocation or a bad free.

Matches only the tracker's own report lines ("+++ leak ..." / "+++ bad free ..."),
so a test named "..._without_leaking" or a message like "tracked as leak" is not a leak.
"""
import re
import sys

REPORT = re.compile(r"^[ \t]*\+\+\+ (leak|bad free)([ \t]|$)")

with open(sys.argv[1], encoding="utf-8", errors="replace") as f:
    sys.exit(0 if any(REPORT.match(line) for line in f) else 1)
