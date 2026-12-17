# Shrink a document while the target renderer still differs from cmark and
# commonmark.js (which must agree). Keeps long-running renderer processes.
# Usage: python3 -I minimize.py TARGET < ids_and_docs.jsonl > minimized.jsonl
import json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from normalize import normalize

MD = os.environ.get("MD_WORK", os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CMD = {
    "cmark": ["python3", "-I", MD + "/py/dec.py", "cmark"],
    "markdown-it-py": ["python3", "-I", MD + "/py/dec.py", "markdown-it-py"],
    "goldmark": [MD + "/go/mddec"],
    "pulldown-cmark": [MD + "/rust/target/release/mddec", "pulldown-cmark"],
    "comrak": [MD + "/rust/target/release/mddec", "comrak"],
}
for js in ("commonmark", "markdown-it", "micromark", "marked"):
    CMD[js] = ["node", MD + "/js/dec.mjs", js]
CWD = {"commonmark": MD + "/js", "markdown-it": MD + "/js", "micromark": MD + "/js", "marked": MD + "/js"}

class R:
    def __init__(self, name):
        env = dict(os.environ, CMARK_LIB=os.environ.get("CMARK_LIB", ""))
        self.p = subprocess.Popen(CMD[name], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, cwd=CWD.get(name), env=env)
    def __call__(self, md):
        self.p.stdin.write(json.dumps({"id": 0, "md": md}) + "\n"); self.p.stdin.flush()
        o = json.loads(self.p.stdout.readline())
        return normalize(o["html"]) if "html" in o else "ERR"

target = sys.argv[1]
# Modes: a renderer name (it differs while cmark and commonmark.js agree), or
# "ref:commonmark" / "ref:cmark" (that reference differs while the other one,
# pulldown-cmark and markdown-it all agree).
if target.startswith("ref:"):
    odd = target[4:]
    other = "cmark" if odd == "commonmark" else "commonmark"
    cm, cj, tg = R(other), R("pulldown-cmark"), R(odd)
    w3 = R("markdown-it")
    def bad(md):
        if not md.endswith("\n"):
            return False
        a = cm(md)
        return a == cj(md) and a == w3(md) and tg(md) != a
else:
    cm, cj, tg = R("cmark"), R("commonmark"), R(target)
    def bad(md):
        if not md.endswith("\n"):
            return False  # keep the final line break: renderers differ on a last line without one
        a = cm(md)
        return a == cj(md) and tg(md) != a

def shrink(md):
    # delete lines, then chunks of characters, then single characters
    changed = True
    while changed:
        changed = False
        lines = md.split("\n")
        for i in range(len(lines)):
            c = "\n".join(lines[:i] + lines[i + 1:])
            if c != md and bad(c):
                md = c; changed = True; break
        if changed: continue
        for size in (8, 4, 2, 1):
            i = 0
            while i < len(md):
                c = md[:i] + md[i + size:]
                if bad(c):
                    md = c; changed = True
                else:
                    i += size
            if changed: break
    return md

for line in sys.stdin:
    o = json.loads(line)
    if not bad(o["md"]):
        continue
    m = shrink(o["md"])
    sys.stdout.write(json.dumps({"id": o["id"], "md": m, "ref": cm(m), "got": tg(m)}, ensure_ascii=False) + "\n")
    sys.stdout.flush()
