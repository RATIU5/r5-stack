"""Read Odin source the way the compiler does: strings and runes are not code or comments."""
import sys


def scan(text):
    """Return (code, comments): code with comments and literal contents blanked, and the comment texts."""
    code = []
    comments = []
    i = 0
    n = len(text)
    raw = chr(96)
    while i < n:
        c = text[i]
        if text.startswith("//", i):
            j = text.find(chr(10), i)
            j = n if j < 0 else j
            comments.append(text[i:j])
            i = j
        elif text.startswith("/*", i):
            depth = 1
            j = i + 2
            while j < n and depth:
                if text.startswith("/*", j):
                    depth += 1
                    j += 2
                elif text.startswith("*/", j):
                    depth -= 1
                    j += 2
                else:
                    j += 1
            comments.append(text[i:j])
            code.append(" ")
            i = j
        elif c in ('"', "'", raw):
            j = i + 1
            while j < n:
                if c != raw and text[j] == chr(92):
                    j += 2
                    continue
                if text[j] == c or (c != raw and text[j] == chr(10)):
                    break
                j += 1
            code.append(c + c)
            i = j + 1
        else:
            code.append(c)
            i += 1
    return "".join(code), comments


if __name__ == "__main__":
    mode, path = sys.argv[1], sys.argv[2]
    with open(path, encoding="utf-8", errors="replace") as f:
        code, comments = scan(f.read())
    if mode == "count":
        print(len(comments))
    elif mode == "code":
        sys.stdout.write(code)
    else:
        sys.exit("usage: odin_comments.py count|code FILE")
