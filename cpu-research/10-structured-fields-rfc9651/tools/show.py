# Show a library's failing suite tests. Usage: python3 -I show.py cases.jsonl out.jsonl name [N]
import json, sys
cs = {json.loads(l)["id"]: json.loads(l) for l in open(sys.argv[1])}
o = {json.loads(l)["id"]: json.loads(l) for l in open(sys.argv[2])}
f = json.load(open("failures.json"))[sys.argv[3]]; n = int(sys.argv[4]) if len(sys.argv) > 4 else 15
for i in f["parse"][:n]:
    c = cs[i]; print("P %-18s %-45s %-22s %s" % (c["file"][:18], c["name"][:45], json.dumps(c["raw"], ensure_ascii=False)[:22], ("MUST FAIL " if c["must_fail"] else "") + json.dumps(o[i], ensure_ascii=False)[10:90]))
for i in f["roundtrip"][:n]:
    c = cs[i]; print("R %-18s %-45s %-22s want %r got %r" % (c["file"][:18], c["name"][:45], json.dumps(c["raw"], ensure_ascii=False)[:22], (c.get("canonical", c["raw"]) or [""])[0][:30], str(o[i].get("ser", o[i].get("ser_error")))[:30]))
