import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ref
for line in sys.stdin:
    o = json.loads(line); p = ref.parse(o["s"])
    r = {"id": o["id"], "ok": p is not None}
    if p: r["ns"] = str(p[0]); r["off"] = p[1]; r["flags"] = p[2]
    sys.stdout.write(json.dumps(r) + "\n")
