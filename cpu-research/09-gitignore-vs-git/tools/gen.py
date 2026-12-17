# Generate .gitignore test cases: a list of pattern lines and a small tree of
# files and directories to check against them.
# Usage: python3 -I gen.py N SEED [MAX_LINES] > cases.jsonl
import json, random, sys
N, SEED = int(sys.argv[1]), int(sys.argv[2]); rnd = random.Random(SEED)
MAXLINES = int(sys.argv[3]) if len(sys.argv) > 3 else 7  # 1 gives one pattern per case, for finding causes
# Names include characters that mean something in gitignore patterns.
NAMES = ["a", "b", "c", "ab", "ba", "a.log", "b.log", "x.txt", ".a", ".log", "a.b.c", "build", "Build",
         "#a", "!a", " a", "a ", "a  ", "[a]", "a*", "a?", "\\a", "a\\", "**", "*", "a-b", "é", "A", "logs", "a b"]
def segment():
    r = rnd.random()
    if r < 0.35: return rnd.choice(["a", "b", "c", "ab", "build", "logs", "x.txt", "a.log"])
    if r < 0.55: return rnd.choice(["*", "*.log", "a*", "*a", "?", "a?", "?b", "*.*", "[ab]", "[!a]", "[^a]", "[a-c]", "[]a]", "[!]a]", "[a", "a]"])
    if r < 0.7: return rnd.choice(["**", "**", "***", "a**", "**a"])
    if r < 0.8: return rnd.choice(["\\#a", "\\!a", "\\*", "\\?", "\\[a]", "a\\", "\\a", "\\ a", "a\\ ", "é", "A", "Build"])
    return rnd.choice(NAMES)
def pattern():
    n = rnd.choice([1, 1, 1, 2, 2, 3])
    p = "/".join(segment() for _ in range(n))
    r = rnd.random()
    if r < 0.2: p = "/" + p
    elif r < 0.25: p = "**/" + p
    if rnd.random() < 0.25: p = p + "/"
    if rnd.random() < 0.08: p = p + "/**"
    if rnd.random() < 0.25: p = "!" + p
    r = rnd.random()
    if r < 0.05: p = p + " "
    elif r < 0.08: p = p + "  "
    elif r < 0.10: p = p + "\t"
    elif r < 0.12: p = " " + p
    elif r < 0.14: p = "#" + p
    elif r < 0.16: p = ""
    return p
def tree():
    paths = {}  # path -> is_dir
    def add(prefix, depth):
        for _ in range(rnd.randint(1, 4 if depth == 0 else 3)):
            name = rnd.choice(NAMES)
            if name in (".", ".."): continue
            p = prefix + name
            if p in paths: continue
            is_dir = depth < 3 and rnd.random() < 0.4
            paths[p] = is_dir
            if is_dir: add(p + "/", depth + 1)
    add("", 0)
    return [{"p": p, "dir": d} for p, d in sorted(paths.items())]
for i in range(N):
    lines = [pattern() for _ in range(rnd.randint(1, MAXLINES))]
    sys.stdout.write(json.dumps({"id": i, "lines": lines, "paths": tree()}, ensure_ascii=False) + "\n")
