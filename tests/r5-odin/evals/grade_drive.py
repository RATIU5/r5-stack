import json
import sys

KINDS = ("equals", "max", "min", "max-rss", "absent")


def fail(message):
    print("grade_drive: " + message, file=sys.stderr)
    return 2


def main():
    if len(sys.argv) < 3:
        return fail("usage: grade_drive.py MEASURE.json OUTPUT.txt [KIND KEY VALUE ...]")
    args = sys.argv[3:]
    if len(args) % 3 != 0:
        return fail("dangling argument: checks come in KIND KEY VALUE triples, got %d extra: %s" % (len(args) % 3, " ".join(args[len(args) - len(args) % 3:])))
    for i in range(0, len(args), 3):
        if args[i] not in KINDS:
            return fail("unknown check kind %r (known: %s)" % (args[i], ", ".join(KINDS)))
    try:
        measure = json.load(open(sys.argv[1]))
        raw = open(sys.argv[2]).read()
    except (OSError, ValueError) as exc:
        return fail("cannot read measurement: %s" % exc)
    output = {}
    for line in raw.splitlines():
        key, _, value = line.partition(" ")
        output[key] = value.strip()
    ok = measure["exit"] == 0 and measure["killed"] is None
    for i in range(0, len(args), 3):
        kind, key, value = args[i], args[i + 1], args[i + 2]
        try:
            if kind == "equals":
                ok = ok and output.get(key) == value
            elif kind == "max":
                ok = ok and key in output and float(output[key]) <= float(value)
            elif kind == "min":
                ok = ok and key in output and float(output[key]) >= float(value)
            elif kind == "max-rss":
                ok = ok and measure["peak_rss_mb"] <= float(value)
            elif kind == "absent":
                ok = ok and value not in raw
        except ValueError:
            return fail("check %s %s %s: value is not a number" % (kind, key, value))
    print(json.dumps({"measure": measure, "output": output, "ok": ok}))
    return 0 if ok else 1


sys.exit(main())
