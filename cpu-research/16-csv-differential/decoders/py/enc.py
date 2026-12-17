# Write each table with Python's csv.writer (default dialect: CRLF, minimal quoting).
import sys, json, csv, io
for f in sys.stdin.read().split("\n"):
    if not f: continue
    try:
        b = io.StringIO(newline=""); csv.writer(b).writerows(json.load(open(f, encoding="utf-8"))); rec = {"f": f, "ok": True, "t": b.getvalue()}
    except Exception as e: rec = {"f": f, "ok": False, "e": f"{type(e).__name__}: {e}"[:200]}
    print(json.dumps(rec, ensure_ascii=False), flush=True)
