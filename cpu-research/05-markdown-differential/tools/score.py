# Score each renderer on the spec examples.
# Usage: python3 -I score.py spec.json out_spec_*.jsonl
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from normalize import normalize
spec = {e["example"]: e for e in json.load(open(sys.argv[1]))}
fails = {}
for f in sys.argv[2:]:
    name = os.path.basename(f)[len("out_spec_"):-len(".jsonl")]
    ok = 0; bad = []
    for line in open(f):
        o = json.loads(line)
        e = spec[o["id"]]
        if "html" in o and normalize(o["html"]) == normalize(e["html"]):
            ok += 1
        else:
            bad.append(o["id"])
    fails[name] = bad
    print("%-16s %d / %d" % (name, ok, len(spec)))
json.dump(fails, open("spec_failures.json", "w"), indent=0)
