# Group one library's differences from the Go+Rust reference by the library's error text.
# Usage: python3 -I sortdiff.py cases.jsonl LIB [N]
import json, re, sys, collections
cs = {json.loads(l)["id"]: json.loads(l) for l in open(sys.argv[1])}
lib = sys.argv[2]; n = int(sys.argv[3]) if len(sys.argv) > 3 else 3
d = json.load(open("diff.json"))["bylib"][lib]
L = {json.loads(l)["id"]: json.loads(l) for l in open("rg_%s.jsonl" % lib)}
R = {json.loads(l)["id"]: json.loads(l) for l in open("rg_sfv.jsonl")}
groups = collections.defaultdict(list)
for i in d:
    o = L[i]
    if "value" not in o: k = "refuses: " + re.sub(r"\d+", "N", re.sub(r'"[^"]*"', "X", o["fail"]))[:70]
    elif "value" not in R[i]: k = "accepts what Go and Rust refuse (" + R[i]["fail"][:40] + ")"
    else: k = "different value"
    groups[k].append(i)
for k, ids in sorted(groups.items(), key=lambda kv: -len(kv[1])):
    print("%5d  %s" % (len(ids), k))
    for i in ids[:n]:
        print("         %s  ->  %s | ref %s" % (json.dumps(cs[i]["raw"], ensure_ascii=False)[:60], json.dumps(L[i], ensure_ascii=False)[9:70], json.dumps(R[i], ensure_ascii=False)[9:70]))
