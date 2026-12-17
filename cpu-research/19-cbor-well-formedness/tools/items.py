# For generated well-formed items: how many each decoder accepts, and its two commonest reasons for refusing
# (mostly validity rules or features a library leaves out on purpose). Usage: items.py PREFIX LIB...
import sys, json, collections, re
pre = sys.argv[1]
for k in sys.argv[2:]:
    r = [json.loads(l) for l in open(f"{pre}_{k}.jl")]
    c = collections.Counter(re.sub(r"\d+", "N", x["e"])[:70] for x in r if not x["ok"])
    print(f"  {k:15s} accepted {sum(x['ok'] for x in r):6d} of {len(r)}  " + "; ".join(f"{n} x {e}" for e, n in c.most_common(2)))
