# URL decoder for differential testing (Ada, current release, via ada-url).
import sys, json
from ada_url import URL
F = ["href", "protocol", "username", "password", "hostname", "port", "pathname", "search", "hash"]
for line in sys.stdin:
    d = json.loads(line)
    try:
        u = URL(d["i"], d["b"]) if d["b"] is not None else URL(d["i"])
        rec = {"ok": True, **{f: getattr(u, f) for f in F}}
    except Exception:
        rec = {"ok": False}
    print(json.dumps(rec))
