# Turn the compliance test suite's cts.json into the harness input format.
# Usage: python3 -I cts_to_jsonl.py cts.json > cts.jsonl
import json, sys
for i, t in enumerate(json.load(open(sys.argv[1]))["tests"]):
    sys.stdout.write(json.dumps({"id": i, "q": t["selector"], "doc": t.get("document")}, ensure_ascii=False) + "\n")
