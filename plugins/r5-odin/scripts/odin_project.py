import os

MARKERS = ("ols.json", "odinfmt.json", "odx.json")
MAX_DEPTH = 3


def git_root(directory):
    while True:
        if os.path.exists(os.path.join(directory, ".git")):
            return directory
        parent = os.path.dirname(directory)
        if parent == directory:
            return None
        directory = parent


def has_marker_above(root):
    directory = os.path.abspath(root)
    boundary = git_root(directory)
    while True:
        if any(os.path.isfile(os.path.join(directory, m)) for m in MARKERS):
            return True
        if directory == boundary:
            return False
        parent = os.path.dirname(directory)
        if parent == directory:
            return False
        directory = parent


def has_odin_below(root):
    root = os.path.abspath(root)
    base_depth = root.rstrip(os.sep).count(os.sep)
    for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
        if dirpath != root and os.path.exists(os.path.join(dirpath, ".git")):
            dirnames[:] = []
            continue
        if dirpath.count(os.sep) - base_depth >= MAX_DEPTH:
            dirnames[:] = []
        dirnames[:] = [
            d for d in dirnames
            if not d.startswith(".") and d != "tests" and not os.path.islink(os.path.join(dirpath, d))
        ]
        if os.path.basename(dirpath) == "tests" and dirpath != root:
            continue
        if any(name.lower().endswith(".odin") for name in filenames):
            return True
    return False


def is_odin_project(event):
    cwd = event.get("cwd")
    root = cwd if isinstance(cwd, str) and cwd else os.getcwd()
    return has_marker_above(root) or has_odin_below(root)
