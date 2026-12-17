# Cross-parser YAML differential. Usage: diffyaml.py <out.json> <files or directories...>
import sys, os, json, subprocess, re
TD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEC = {
    "js-yaml(eemeli)": ["node", f"{TD}/js/dec.mjs"],
    "py-ruamel": ["env", f"PYTHONPATH={TD}/py/lib", sys.executable, f"{TD}/py/dec.py", "ruamel"],
    "py-pyyaml": [sys.executable, f"{TD}/py/dec.py", "pyyaml"],
    "c-libyaml": [sys.executable, f"{TD}/py/dec.py", "libyaml"],
    "go-yaml.v3": [f"{TD}/go/yamldec", "v3"],
    "go-goccy": [f"{TD}/go/yamldec", "goccy"],
    "rust-saphyr": [f"{TD}/rust/target/release/yamldec"],
}
def run(cmd, files):
    r = subprocess.run(cmd, input="\n".join(files) + "\n", capture_output=True, text=True)
    out = {}
    for line in r.stdout.split("\n"):
        try: d = json.loads(line); out[d["f"]] = d
        except Exception: pass
    return out
NUM = re.compile(r"^!(int|uint64|int64|number|float|float64):(.*)$")
def canon(v):
    if isinstance(v, list): return ["L"] + [canon(x) for x in v]
    if isinstance(v, dict) and "map" in v: return ["M"] + [[canon(k), canon(x)] for k, x in v["map"]]
    if isinstance(v, str):
        m = NUM.match(v)
        if m:
            try: return "!num:" + repr(float(m.group(2)))
            except ValueError: return v
        if v.startswith("!bool:"): return "!bool:" + v[6:].lower()
        if v in ("!NoneType:None", "!NoneType:null", "!object:null"): return "!null"
    return v
def main():
    outp, files = sys.argv[1], []
    for a in sys.argv[2:]:
        files += sorted(os.path.join(a, x) for x in os.listdir(a)) if os.path.isdir(a) else [a]
    res = {n: run(c, files) for n, c in DEC.items()}
    rep = {"files": len(files), "crashes": [], "accept_disagree": [], "value_disagree": []}
    for f in files:
        recs = {n: res[n].get(f, {"ok": None, "e": "NO OUTPUT", "crash": True}) for n in DEC}
        for n, r in recs.items():
            if r.get("crash"): rep["crashes"].append({"f": f, "parser": n, "e": r.get("e")})
        acc = {n: bool(r.get("ok")) for n, r in recs.items()}
        if len(set(acc.values())) > 1:
            rep["accept_disagree"].append({"f": f, "accept": [n for n in acc if acc[n]], "reject": [n for n in acc if not acc[n]],
                                           "errors": {n: recs[n].get("e") for n in acc if not acc[n]}})
        groups = {}
        for n, r in recs.items():
            if r.get("ok"): groups.setdefault(json.dumps(canon(r["v"]), ensure_ascii=False), []).append(n)
        if len(groups) > 1: rep["value_disagree"].append({"f": f, "groups": list(groups.values())})
    json.dump(rep, open(outp, "w"), indent=0, ensure_ascii=False)
    print(f"files {len(files)}  crashes {len(rep['crashes'])}  accept/reject disagreements {len(rep['accept_disagree'])}  value disagreements {len(rep['value_disagree'])}")
main()
