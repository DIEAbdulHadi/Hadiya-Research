# Show the documents where one library stands alone. Usage: show.py DIFF.json PREFIX LIB accepting|rejecting|value [N]
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__)); import norm
d = json.load(open(sys.argv[1])); pre, lib, kind = sys.argv[2], sys.argv[3], sys.argv[4]; n = int(sys.argv[5]) if len(sys.argv) > 5 else 5
r = norm.load(f"{pre}_{lib}.jl")
sel = [x for x in d if (kind == "accepting" and x["accept"] == [lib]) or (kind == "rejecting" and x["reject"] == [lib]) or (kind == "value" and lib in x.get("value_odd", []))]
sel.sort(key=lambda x: os.path.getsize(x["f"]))
for x in sel[:n]:
    print("----", os.path.basename(x["f"])); print(repr(open(x["f"], encoding="utf-8", errors="replace", newline="").read()))
    rr = r[x["f"]]; print("  ", lib, ":", json.dumps(rr.get("v"), ensure_ascii=True)[:300] if rr["ok"] else "REJECT " + rr["e"][:150])
    if kind != "accepting":
        o = [k for k in x["accept"] if k != lib][:1]
        if o: print("   other", o[0], ":", json.dumps(norm.load(f"{pre}_{o[0]}.jl")[x["f"]].get("v"), ensure_ascii=True)[:300])
