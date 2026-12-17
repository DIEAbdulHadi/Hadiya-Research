# Flatten the structured-field-tests parsing cases into one input file.
# Usage: python3 -I cts_to_jsonl.py suite_dir > cases.jsonl
# Each line: {"id", "file", "name", "type", "raw": [...], "expected"?, "must_fail", "can_fail", "canonical"?}
import json, os, sys
d = sys.argv[1]; n = 0
for f in sorted(os.listdir(d)):
    if not f.endswith(".json"): continue
    for t in json.load(open(os.path.join(d, f))):
        if "raw" not in t: continue
        o = {"id": n, "file": f, "name": t["name"], "type": t["header_type"], "raw": t["raw"],
             "must_fail": t.get("must_fail", False), "can_fail": t.get("can_fail", False)}
        if "expected" in t: o["expected"] = t["expected"]
        if "canonical" in t: o["canonical"] = t["canonical"]
        sys.stdout.write(json.dumps(o, ensure_ascii=False) + "\n"); n += 1
