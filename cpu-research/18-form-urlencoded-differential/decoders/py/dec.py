# Parse each query string with urllib.parse.parse_qsl (keep_blank_values=True, defaults otherwise).
import sys, json, urllib.parse
for i, l in enumerate(sys.stdin):
    q = json.loads(l)["q"]
    try: rec = {"i": i, "ok": True, "pairs": [list(p) for p in urllib.parse.parse_qsl(q, keep_blank_values=True)]}
    except Exception as e: rec = {"i": i, "ok": False, "e": f"{type(e).__name__}: {e}"[:200]}
    print(json.dumps(rec, ensure_ascii=False), flush=True)
