# Run python-jsonpath (strict) from a given source checkout, for before/after checks.
# Usage: python3 -I pyjp_at.py SRC_DIR REGEX_LIB_DIR < in.jsonl > out.jsonl
import json, sys
sys.path.insert(0, sys.argv[1])
sys.path.append(sys.argv[2])  # where the optional `regex` package is installed
from jsonpath import JSONPathEnvironment
env = JSONPathEnvironment(strict=True)
for line in sys.stdin:
    o = json.loads(line); r = {"id": o["id"]}
    try:
        r["values"] = env.findall(o["q"], o["doc"])
    except Exception as e:
        r["invalid"] = True; r["msg"] = type(e).__name__
    sys.stdout.write(json.dumps(r) + "\n")
