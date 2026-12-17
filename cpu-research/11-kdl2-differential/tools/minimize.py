# Shrink a KDL document while one decoder keeps disagreeing with kdl-py, the reference used here.
# Run from the work directory with its venv python. Usage: minimize.py FILE KIND CMD...   KIND: val (both accept, values differ), acc (CMD accepts, kdl-py rejects),
#        rej (CMD rejects, kdl-py accepts). CMD reads a list of paths on stdin like the decoders.
import sys, os, json, subprocess, tempfile
sys.path.insert(0, os.path.dirname(__file__)); import norm
import kdl
cfg = kdl.ParseConfig(nativeUntaggedValues=False, nativeTaggedValues=False, version=2)
src, kind, cmd = sys.argv[1], sys.argv[2], sys.argv[3:]
def ref(text):
    p = tempfile.NamedTemporaryFile("w", suffix=".kdl", delete=False, encoding="utf-8", newline=""); p.write(text); p.close()
    out = subprocess.run([sys.executable, "-I", "py/dec.py", "kdlpy"], input=p.name + "\n", capture_output=True, text=True).stdout
    other = subprocess.run(cmd, input=p.name + "\n", capture_output=True, text=True).stdout
    os.unlink(p.name)
    return json.loads(out), json.loads(other)
def bad(text):
    try: a, b = ref(text)
    except Exception: return False
    if kind == "val": return a["ok"] and b["ok"] and norm.doc(a) != norm.doc(b)
    if kind == "acc": return b["ok"] and not a["ok"]
    return a["ok"] and not b["ok"]
s = open(src, encoding="utf-8", newline="").read()
assert bad(s), "not reproducing"
n = 2
while len(s) >= 2:
    chunk = max(1, len(s) // n); done = False
    for i in range(0, len(s), chunk):
        t = s[:i] + s[i + chunk:]
        if t and bad(t): s = t; n = max(n - 1, 2); done = True; break
    if not done:
        if chunk == 1: break
        n = min(len(s), n * 2)
print(repr(s))
a, b = ref(s)
print("kdl-py:", json.dumps(a.get("v") if a["ok"] else a["e"][:80], ensure_ascii=False))
print("other: ", json.dumps(b.get("v") if b["ok"] else b["e"][:80], ensure_ascii=False))
