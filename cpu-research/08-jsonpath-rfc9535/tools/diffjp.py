# Compare JSONPath libraries on generated queries.
# Usage: python3 -I diffjp.py summary.json result_dir
# Each result file: one JSON object per line, {"id":..,"values":[..]} or {"id":..,"invalid":..}.
# Outputs are compared twice: as exact ordered lists, and as sorted multisets
# (RFC 9535 leaves the order of object members, and so of some results, open).
import json, os, sys, collections
from decimal import Decimal
def canon(v):
    if isinstance(v, bool) or v is None: return v
    if isinstance(v, Decimal):
        return ("n", str(v.normalize()) if v != 0 else "0")
    if isinstance(v, list): return ("a", tuple(canon(x) for x in v))
    if isinstance(v, dict): return ("o", tuple(sorted((k, canon(x)) for k, x in v.items())))
    return v
def key(o, ordered):
    if "values" not in o: return "INVALID"
    vals = [canon(x) for x in o["values"]]
    if not ordered: vals = sorted(vals, key=repr)
    return repr(vals)
out, d = sys.argv[1], sys.argv[2]
libs = sorted(f[:-6] for f in os.listdir(d) if f.endswith(".jsonl"))
res = {}
for l in libs:
    res[l] = {}
    for line in open(os.path.join(d, l + ".jsonl")):
        o = json.loads(line, parse_float=Decimal, parse_int=Decimal)
        res[l][int(o["id"])] = o
ids = sorted(set.intersection(*[set(r) for r in res.values()]))
stats = {"total": len(ids), "all_agree": 0, "order_only": 0, "lone": collections.Counter(),
         "lone_invalid": collections.Counter(), "lone_valid": collections.Counter(), "split": 0}
lone_examples = collections.defaultdict(list); split_examples = []
for i in ids:
    ko = {l: key(res[l][i], True) for l in libs}
    ku = {l: key(res[l][i], False) for l in libs}
    if len(set(ko.values())) == 1: stats["all_agree"] += 1; continue
    if len(set(ku.values())) == 1: stats["order_only"] += 1; continue
    c = collections.Counter(ku.values())
    top, n = c.most_common(1)[0]
    odd = [l for l in libs if ku[l] != top]
    if n >= len(libs) - 1 and len(odd) == 1:
        l = odd[0]; stats["lone"][l] += 1
        if ku[l] == "INVALID": stats["lone_invalid"][l] += 1
        elif top == "INVALID": stats["lone_valid"][l] += 1
        lone_examples[l].append(i)
    else:
        stats["split"] += 1; split_examples.append(i)
json.dump({"stats": stats, "lone_examples": lone_examples, "split_examples": split_examples}, open(out, "w"), default=list)
print("queries", stats["total"], "| all agree", stats["all_agree"], "| differ only in order", stats["order_only"], "| split (2+ disagree)", stats["split"])
for l in libs:
    print("  %-22s alone %5d  (alone refusing %d, alone accepting %d)" % (l, stats["lone"][l], stats["lone_invalid"][l], stats["lone_valid"][l]))
