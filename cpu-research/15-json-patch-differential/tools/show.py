# Smallest cases where one library stands alone. Usage: show.py DIFF PREFIX LIB accepting|rejecting|value [N]
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__)); import norm
d = json.load(open(sys.argv[1])); pre, lib, kind = sys.argv[2:5]; n = int(sys.argv[5]) if len(sys.argv) > 5 else 6
r = norm.load(f"{pre}_{lib}.jl")
sel = [x for x in d if (kind == "accepting" and x["accept"] == [lib]) or (kind == "rejecting" and x["reject"] == [lib]) or (kind == "value" and any(g == [lib] for g in x.get("groups", [])))]
sel.sort(key=lambda x: len(open(x["f"]).read()))
for x in sel[:n]:
    print(open(x["f"]).read()[:230]); rr = r[x["f"]]
    print("   ", lib, "->", json.dumps(rr.get("v"))[:120] if rr["ok"] else "REJECT " + rr["e"][:100])
    if kind != "accepting":
        o = [k for k in x["accept"] if k != lib]
        if o: print("    other", o[0], "->", json.dumps(norm.load(f"{pre}_{o[0]}.jl")[x["f"]].get("v"))[:120])
