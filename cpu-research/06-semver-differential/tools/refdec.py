# The reference, with the same input and output format as the library harnesses.
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ref
for line in sys.stdin:
    o = json.loads(line); r = {"id": o["id"]}
    if o["op"] == "parse":
        p = ref.parse(o["v"])
        r["ok"] = p is not None
        if p: r["norm"] = [str(p[0]), str(p[1]), str(p[2]), p[3], p[4]]
    else:
        r["c"] = ref.compare(o["a"], o["b"])
    sys.stdout.write(json.dumps(r) + "\n")
