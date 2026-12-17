# Usage: python3 -I dec.py jsonpath-rfc9535-py|python-jsonpath < in.jsonl > out.jsonl
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
which = sys.argv[1]
if which == "jsonpath-rfc9535-py":
    import jsonpath_rfc9535
    def run(q, d):
        return [n.value for n in jsonpath_rfc9535.find(q, d)]
else:
    from jsonpath import JSONPathEnvironment
    env = JSONPathEnvironment(strict=True)
    def run(q, d):
        return env.findall(q, d)
for line in sys.stdin:
    o = json.loads(line); r = {"id": o["id"]}
    try:
        r["values"] = run(o["q"], o["doc"])
    except Exception as e:
        r["invalid"] = True
        try:
            r["msg"] = type(e).__name__ + ": " + str(e)[:80]
        except Exception as e2:  # the error message itself can fail to build
            r["msg"] = type(e).__name__ + " (str() failed: " + type(e2).__name__ + ")"
            r["str_failed"] = True
    sys.stdout.write(json.dumps(r) + "\n")
