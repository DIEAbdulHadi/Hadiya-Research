# Apply each case file ({"doc": ..., "patch": [...]}) with python-json-patch; one JSON line per file.
import sys, json, os, copy
if os.environ.get("JSONPATCH_SRC"): sys.path.insert(0, os.environ["JSONPATCH_SRC"])
import jsonpatch, jsonpointer
CRASH = (RecursionError, MemoryError, AttributeError, KeyError, IndexError, NameError)
for p in sys.stdin.read().split("\n"):
    if not p: continue
    rec = {"f": p}
    try:
        c = json.load(open(p, encoding="utf-8"))
        rec["v"] = jsonpatch.apply_patch(copy.deepcopy(c["doc"]), c["patch"]); rec["ok"] = True; json.dumps(rec["v"])
    except CRASH as e: rec["ok"] = False; rec["e"] = f"CRASH {type(e).__name__}: {e}"[:200]; rec["panic"] = True
    except Exception as e: rec["ok"] = False; rec["e"] = f"{type(e).__name__}: {e}"[:200]
    print(json.dumps(rec), flush=True)
