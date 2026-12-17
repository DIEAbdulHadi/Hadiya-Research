# Parse each CSV file (path per line on stdin) with Python's csv module (default dialect; STRICT=1 for strict=True).
import sys, json, csv, io, os
strict = bool(os.environ.get("STRICT"))
for f in sys.stdin.read().split("\n"):
    if not f: continue
    try:
        t = open(f, encoding="utf-8", newline="").read()
        rec = {"f": f, "ok": True, "v": [r for r in csv.reader(io.StringIO(t, newline=""), strict=strict)]}
    except Exception as e: rec = {"f": f, "ok": False, "e": f"{type(e).__name__}: {e}"[:200]}
    print(json.dumps(rec, ensure_ascii=False), flush=True)
