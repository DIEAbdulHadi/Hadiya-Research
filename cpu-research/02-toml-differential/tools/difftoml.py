# Cross-parser TOML differential. Runs every decoder over a list of files and
# reports (1) crashes/panics, (2) accept/reject disagreements, (3) value
# disagreements after normalisation. Usage: difftoml.py <out.json> <files or directories...>
import sys, os, json, subprocess, re, math, datetime
TD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DECODERS = {
    "rust-toml":  [f"{TD}/rust/target/release/tomldec"],
    "go-burntsushi": [f"{TD}/go/tomldec", "burntsushi"],
    "go-toml-v2": [f"{TD}/go/tomldec", "gotoml"],
    "js-smol-toml": ["node", f"{TD}/js/dec.mjs", "smol"],
    "py-tomllib": [sys.executable, "-I", f"{TD}/py/dec.py"],
}
def run(cmd, files):
    r = subprocess.run(cmd, input="\n".join(files) + "\n", capture_output=True, text=True, timeout=3600)
    out = {}
    for line in r.stdout.split("\n"):
        try: d = json.loads(line); out[d["f"]] = d
        except Exception: pass
    return out
def frac(s):  # fractional seconds -> nanoseconds int
    s = (s or "").ljust(9, "0")[:9]; return int(s)
DT = re.compile(r"^(\d{4}-\d{2}-\d{2})?[T ]?(\d{2}):(\d{2}):(\d{2})(?:\.(\d+))?([Zz]|[+-]\d{2}:\d{2})?$")
def canon_dt(kind, s, ms):
    if kind == "date-local": return (kind, s[:10])
    m = DT.match(s.strip())
    if not m: return (kind, "UNPARSED:" + s)
    date, hh, mm, ss, fr, off = m.groups()
    ns = frac(fr)
    if ms: ns = ns // 1_000_000 * 1_000_000
    if kind == "datetime":
        base = datetime.datetime.fromisoformat(f"{date}T{hh}:{mm}:{min(int(ss),59):02d}")
        sec = int(ss) - min(int(ss), 59)
        if off and off not in "Zz":
            sign = 1 if off[0] == "+" else -1
            base -= sign * datetime.timedelta(hours=int(off[1:3]), minutes=int(off[4:6]))
        return (kind, base.isoformat(), sec, ns)
    return (kind, date, hh, mm, ss, ns)
def canon(v, ms=False):
    if isinstance(v, list): return ("array", tuple(canon(x, ms) for x in v))
    if isinstance(v, dict) and set(v) == {"type", "value"} and isinstance(v["value"], str):
        k, s = v["type"], v["value"]
        if k == "float":
            f = float(s); return ("float", "nan" if math.isnan(f) else f)
        if k in ("integer", "string", "bool"): return (k, s)
        return canon_dt(k, s, ms)
    if isinstance(v, dict): return ("table", tuple(sorted((k, canon(x, ms)) for k, x in v.items())))
    return ("?", repr(v))
def main():
    outp, files = sys.argv[1], []
    for a in sys.argv[2:]:  # files or directories
        files += sorted(os.path.join(a, x) for x in os.listdir(a)) if os.path.isdir(a) else [a]
    res = {name: run(cmd, files) for name, cmd in DECODERS.items()}
    report = {"files": len(files), "panics": [], "accept_disagree": [], "value_disagree": [], "precision_only": 0}
    for f in files:
        recs = {n: res[n].get(f, {"ok": None, "e": "NO OUTPUT"}) for n in DECODERS}
        for n, r in recs.items():
            if r.get("panic") or r.get("ok") is None or r.get("jsErr"):
                report["panics"].append({"f": f, "parser": n, "e": r.get("e"), "jsErr": r.get("jsErr")})
        acc = {n: bool(r.get("ok")) for n, r in recs.items()}
        if len(set(acc.values())) > 1:
            report["accept_disagree"].append({"f": f, "accept": [n for n in acc if acc[n]], "reject": [n for n in acc if not acc[n]],
                                              "errors": {n: recs[n].get("e") for n in acc if not acc[n]}})
            continue
        if not any(acc.values()): continue
        full = {n: canon(r["v"]) for n, r in recs.items()}
        if len(set(map(repr, full.values()))) > 1:
            msv = {n: canon(r["v"], ms=True) for n, r in recs.items()}
            if len(set(map(repr, msv.values()))) == 1: report["precision_only"] += 1; continue
            groups = {}
            for n, c in full.items(): groups.setdefault(repr(c), []).append(n)
            report["value_disagree"].append({"f": f, "groups": list(groups.values())})
    json.dump(report, open(outp, "w"), indent=1)
    print(f"files {len(files)}  crashes {len(report['panics'])}  accept/reject disagreements {len(report['accept_disagree'])}  value disagreements {len(report['value_disagree'])}  (JS millisecond-only differences ignored: {report['precision_only']})")
main()
