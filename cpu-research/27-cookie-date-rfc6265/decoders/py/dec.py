# Parse each {"s"} with Python's cookie date parser (http.cookiejar.http2time, used when reading Set-Cookie Expires).
# Prints {"i","ts":epoch-seconds|null}.
import sys, json
from http.cookiejar import http2time
for i, l in enumerate(sys.stdin):
    s = json.loads(l)["s"]
    try: t = http2time(s)
    except Exception: t = None
    print(json.dumps({"i": i, "ts": int(t) if t is not None else None}))
