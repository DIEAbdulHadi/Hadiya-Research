# Shrink a document while a condition holds (ddmin over characters). The condition compares two decoders:
# "LIB_A accepts and LIB_B rejects" (mode acc), "LIB_A rejects and LIB_B accepts" (mode rej), or "both accept with
# different values" (mode val). Usage: minimize.py FILE LIB_A LIB_B MODE
import sys, os, json, subprocess, tempfile
sys.path.insert(0, os.path.dirname(__file__)); import norm
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CMD = {"tomli": [f"{W}/venv/bin/python", "-I", f"{W}/py/dec.py", "tomli"], "tomlkit": [f"{W}/venv/bin/python", "-I", f"{W}/py/dec.py", "tomlkit"],
       "rtoml": [f"{W}/venv/bin/python", "-I", f"{W}/py/dec.py", "rtoml"], "smol-toml": ["node", f"{W}/js/dec.mjs", "smol"],
       "js-toml": ["node", f"{W}/js/dec.mjs", "jstoml"], "toml-eslint-parser": ["node", f"{W}/js/dec.mjs", "eslint"],
       "burntsushi": [f"{W}/go/tomldec", "burntsushi"], "go-toml": [f"{W}/go/tomldec", "gotoml"], "rust-toml": [f"{W}/rust/target/release/tomldec"]}
fn, A, B, mode = sys.argv[1:5]
def run(lib, text):
    with tempfile.NamedTemporaryFile("w", suffix=".toml", delete=False, encoding="utf-8", newline="") as t: t.write(text)
    out = subprocess.run(CMD[lib], input=t.name + "\n", capture_output=True, text=True, env=os.environ).stdout
    os.unlink(t.name); return json.loads(out.strip().split("\n")[-1])
def cond(text):
    try: a, b = run(A, text), run(B, text)
    except Exception: return False
    if mode == "acc": return a["ok"] and not b["ok"]
    if mode == "rej": return not a["ok"] and b["ok"]
    return a["ok"] and b["ok"] and not norm.agree(a, A, b, B)
s = open(fn, encoding="utf-8", newline="").read(); assert cond(s), "condition does not hold"
n = 2
while len(s) >= 2:
    chunk = max(1, len(s) // n); done = False
    for i in range(0, len(s), chunk):
        t = s[:i] + s[i + chunk:]
        if t and cond(t): s = t; n = max(n - 1, 2); done = True; break
    if not done:
        if chunk == 1: break
        n = min(len(s), n * 2)
print(repr(s))
