# Usage: python3 -I dec.py < in.jsonl > out.jsonl   (python-semver 3, strict)
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
from semver import Version
for line in sys.stdin:
    if not line.strip():
        continue
    o = json.loads(line); r = {"id": o["id"]}
    try:
        if o["op"] == "parse":
            try:
                v = Version.parse(o["v"])
                r["ok"] = True
                r["norm"] = [str(v.major), str(v.minor), str(v.patch),
                             v.prerelease.split(".") if v.prerelease else [],
                             v.build.split(".") if v.build else []]
            except (ValueError, TypeError):
                r["ok"] = False
        else:
            try:
                a = Version.parse(o["a"]); b = Version.parse(o["b"])
                r["c"] = a.compare(b)
            except (ValueError, TypeError):
                r["c"] = None
    except Exception as e:
        r["err"] = repr(e)[:120]
    sys.stdout.write(json.dumps(r) + "\n")
