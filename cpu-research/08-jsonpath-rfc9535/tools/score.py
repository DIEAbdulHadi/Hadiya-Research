# Score JSONPath implementations on the compliance test suite (cts.json).
# Usage: python3 -I score.py cts.json out_cts_*.jsonl
import json, os, sys
from decimal import Decimal
def load(s):
    return json.loads(s, parse_float=Decimal, parse_int=Decimal)
tests = json.load(open(sys.argv[1]), parse_float=Decimal, parse_int=Decimal)["tests"]
fails = {}
for f in sys.argv[2:]:
    name = os.path.basename(f)[len("out_cts_"):-len(".jsonl")]
    ok = 0; bad = []
    for line in open(f):
        o = load(line); t = tests[int(o["id"])]
        if t.get("invalid_selector"):
            good = bool(o.get("invalid"))
        elif "values" not in o:
            good = False
        elif "results" in t:
            good = o["values"] in t["results"]
        else:
            good = o["values"] == t["result"]
        if good: ok += 1
        else: bad.append(int(o["id"]))
    fails[name] = bad
    print("%-20s %d / %d" % (name, ok, len(tests)))
json.dump(fails, open("cts_failures.json", "w"))
