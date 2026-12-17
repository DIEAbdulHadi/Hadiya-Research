# Usage: python3 -I dec.py ciso8601|dateutil|fromisoformat < in.jsonl > out.jsonl
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
from datetime import datetime, timezone, timedelta
which = sys.argv[1]
if which == "ciso8601":
    import ciso8601
    f = ciso8601.parse_rfc3339
elif which == "dateutil":
    from dateutil.parser import isoparse as f
else:
    f = datetime.fromisoformat
EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)
for line in sys.stdin:
    o = json.loads(line); r = {"id": o["id"]}
    try:
        d = f(o["s"])
        if d.tzinfo is None:
            r["ok"] = True; r["naive"] = True
        else:
            r["ok"] = True
            r["ns"] = str((d - EPOCH) // timedelta(microseconds=1) * 1000)
            r["off"] = int(d.utcoffset() // timedelta(minutes=1))
    except (ValueError, OverflowError, TypeError) as e:
        r["ok"] = False
    except Exception as e:
        r["err"] = repr(e)[:120]
    sys.stdout.write(json.dumps(r) + "\n")
