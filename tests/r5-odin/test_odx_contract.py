"""Contract test for odx 0.6.0 (rule set 4) against the r5-stack docs and templates.

Skips cleanly (exit 0) when odx is not on PATH or is older than 0.6.0.
Doc/template checks are read-only and skip when the file is missing, since other
changes may be editing them at the same time.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ODX_DOC = os.path.join(REPO, "plugins", "r5-odin", "skills", "odin", "references", "odx.md")
LANG_ODIN = os.path.join(REPO, "plugins", "r5-bootstrap", "skills", "r5-bootstrap", "references", "lang-odin.md")
TEMPLATE_FMT = os.path.join(REPO, "plugins", "r5-bootstrap", "skills", "r5-bootstrap", "templates", "odinfmt.json")
failures = []
temp_dirs = []


def expect(name, ok, detail=""):
    print("%s %s%s" % ("ok  " if ok else "FAIL", name, (" (" + detail + ")") if detail and not ok else ""))
    if not ok:
        failures.append(name)


def skip(name, why):
    print("skip %s (%s)" % (name, why))


def run(args, cwd=None):
    return subprocess.run(args, cwd=cwd, capture_output=True, text=True, timeout=120)


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def temp_dir():
    d = tempfile.mkdtemp()
    temp_dirs.append(d)
    return d


def find_odx():
    """First odx on PATH whose --version runs; skips broken shims (e.g. a mise shim with no version set)."""
    directories = os.environ.get("PATH", "").split(os.pathsep)
    # mise's python shim can drop mise install dirs from PATH; look in mise installs as a fallback.
    installs = os.path.join(os.path.expanduser("~"), ".local", "share", "mise", "installs")
    if os.path.isdir(installs):
        for tool in sorted(os.listdir(installs)):
            if "odx" in tool.lower():
                for version in sorted(os.listdir(os.path.join(installs, tool)), reverse=True):
                    directories.append(os.path.join(installs, tool, version, "bin"))
    for directory in directories:
        candidate = os.path.join(directory or ".", "odx")
        if not (os.path.isfile(candidate) and os.access(candidate, os.X_OK)):
            continue
        try:
            if run([candidate, "--version"]).returncode == 0:
                return candidate
        except (OSError, subprocess.SubprocessError):
            continue
    return None


odx = find_odx()
if not odx:
    print("skip odx contract: odx is not on PATH")
    sys.exit(0)

version = run([odx, "--version"])
match = re.match(r"odx (\d+)\.(\d+)\.(\d+), rule set (\d+), odin (\S+)", version.stdout.strip())
if not match:
    print("skip odx contract: cannot parse 'odx --version' output: %r" % version.stdout.strip())
    sys.exit(0)
release = tuple(int(x) for x in match.group(1, 2, 3))
if release < (0, 6, 0):
    print("skip odx contract: odx %s is older than 0.6.0" % ".".join(map(str, release)))
    sys.exit(0)

expect("odx --version exits 0", version.returncode == 0)
expect("odx 0.6.0 reports rule set 4", release != (0, 6, 0) or match.group(4) == "4", version.stdout.strip())
pinned_odin = match.group(5)


def use_pinned_odin(pinned):
    """Put an odin matching the compiler odx supports first on PATH, if one is installed."""
    candidates = []
    installs = os.path.join(os.path.expanduser("~"), ".local", "share", "mise", "installs", "odin")
    if os.path.isdir(installs):
        candidates += [os.path.join(installs, v) for v in sorted(os.listdir(installs), reverse=True)]
    candidates += os.environ.get("PATH", "").split(os.pathsep)
    for directory in candidates:
        binary = os.path.join(directory, "odin")
        if not os.path.isfile(binary):
            continue
        try:
            if run([binary, "version"]).stdout.strip().split()[-1:] == [pinned]:
                os.environ["PATH"] = directory + os.pathsep + os.environ.get("PATH", "")
                return directory
        except (OSError, subprocess.SubprocessError, IndexError):
            continue
    return None


odin_dir = use_pinned_odin(pinned_odin)
if odin_dir:
    print("info using odin from %s" % odin_dir)

help_text = run([odx, "--help"]).stdout
for flag in ("--sarif", "--summary-line", "--json", "--pending", "--max-findings"):
    expect("odx --help lists %s" % flag, flag in help_text)
for command in ("odx check", "odx test", "odx run", "odx init", "odx rules", "odx explain"):
    expect("odx --help lists %s" % command, re.search(r"^\s+" + re.escape(command) + r"\b", help_text, re.M) is not None)

rules = run([odx, "rules"])
rule_names = [line.split()[0] for line in rules.stdout.splitlines() if line.strip()]
expect("odx rules exits 0 and lists rules", rules.returncode == 0 and len(rule_names) > 0)
expect("odx rules includes format and proc-length", "format" in rule_names and "proc-length" in rule_names)

if os.path.isfile(ODX_DOC):
    doc = read(ODX_DOC)
    expect("odx.md names odx 0.6.0", "0.6.0" in doc)
    expect("odx.md names rule set 4", "rule set 4" in doc)
    for token in ("odx test", "odx run", "--summary-line"):
        expect("odx.md documents %s" % token, token in doc)
    expect("odx.md says odinfmt uses 4 spaces, no tabs", "4 spaces, no tabs" in doc)
else:
    skip("odx.md checks", "file missing")

# odx init writes the version 4 config and the 4-space odinfmt config.
project = temp_dir()
init = run([odx, "init"], cwd=project)
expect("odx init exits 0", init.returncode == 0, (init.stdout + init.stderr).strip())
init_fmt = None
try:
    config = json.loads(read(os.path.join(project, "odx.json")))
    expect("odx init writes odx.json version 4", config.get("version") == 4, repr(config.get("version")))
    expect("odx init pins the compiler odx --version names", config.get("odin") == pinned_odin,
           "%r vs %r" % (config.get("odin"), pinned_odin))
except (OSError, ValueError) as exc:
    expect("odx init writes odx.json", False, str(exc))
try:
    init_fmt_text = read(os.path.join(project, "odinfmt.json"))
    init_fmt = json.loads(init_fmt_text)
    expect("odx init writes odinfmt.json with spaces 4 and tabs false",
           init_fmt.get("spaces") == 4 and init_fmt.get("tabs") is False,
           "spaces=%r tabs=%r" % (init_fmt.get("spaces"), init_fmt.get("tabs")))
    expect("odx init writes odinfmt.json with character_width 100", init_fmt.get("character_width") == 100)
except (OSError, ValueError) as exc:
    expect("odx init writes odinfmt.json", False, str(exc))
    init_fmt_text = None

again = run([odx, "init"], cwd=project)
expect("odx init refuses to overwrite (init-exists, exit 2)",
       again.returncode == 2 and "init-exists" in again.stderr, "exit %d: %s" % (again.returncode, again.stderr.strip()))

if os.path.isfile(TEMPLATE_FMT) and init_fmt_text is not None:
    expect("bootstrap templates/odinfmt.json is byte-identical to odx init output", read(TEMPLATE_FMT) == init_fmt_text)
else:
    skip("bootstrap templates/odinfmt.json check", "template or init output missing")

if os.path.isfile(LANG_ODIN):
    lang = read(LANG_ODIN)
    bad_tabs = re.search(r"odinfmt[^\n]*\btabs?\b[^\n]*\b(indent|default)", lang, re.I) and "tabs: false" not in lang
    expect("lang-odin.md does not prescribe tab indentation for odx projects", not bad_tabs)
    if "odinfmt.json" in lang:
        expect("lang-odin.md mentions 4 spaces for odx odinfmt.json", "4 spaces" in lang)
else:
    skip("lang-odin.md checks", "file missing")

# odinfmt with the init config must agree with odx check's format rule.
odinfmt = os.path.join(os.path.dirname(os.path.realpath(odx)), "odinfmt")
if not os.path.isfile(odinfmt):
    odinfmt = shutil.which("odinfmt")
if not odinfmt or init_fmt_text is None:
    skip("odinfmt agreement", "odinfmt not found beside odx or on PATH")
else:
    src = os.path.join(project, "src")
    os.makedirs(src)
    messy = os.path.join(src, "messy.odin")
    with open(messy, "w") as f:
        f.write("package src\n\nadd :: proc(a: i32,b: i32) -> i32 {\n  return a+b\n}\n")
    formatted = run([odinfmt, "-stdin", "-config:" + os.path.join(project, "odinfmt.json")], cwd=project)
    with open(messy) as f:
        formatted = subprocess.run([odinfmt, "-stdin", "-config:" + os.path.join(project, "odinfmt.json")],
                                   stdin=f, capture_output=True, text=True, timeout=60)
    expect("odinfmt formats with 4 spaces", "\n    return a + b\n" in formatted.stdout, repr(formatted.stdout))
    check = run([odx, "check"], cwd=project)
    expect("odx check reports the unformatted file (format)", "format" in check.stdout, check.stdout.strip()[:200])
    with open(messy, "w") as f:
        f.write(formatted.stdout)
    check = run([odx, "check"], cwd=project)
    expect("odx check accepts the file after odinfmt with odx's odinfmt.json",
           "format" not in check.stdout, check.stdout.strip()[:200])
    with open(messy, "w") as f:
        f.write("package src\n\nadd :: proc(a: i32, b: i32) -> i32 {\n\treturn a + b\n}\n")
    check = run([odx, "check"], cwd=project)
    expect("odx check rejects tab indentation (format)", "format" in check.stdout, check.stdout.strip()[:200])

for d in temp_dirs:
    shutil.rmtree(d, ignore_errors=True)

sys.exit(1 if failures else 0)
