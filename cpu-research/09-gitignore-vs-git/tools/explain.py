# Which multi-pattern disagreements are NOT explained by a single pattern?
# Step 1 (split): write every line of every wrong case as its own one-line case.
#   python3 -I explain.py split cases.jsonl ref.jsonl out.jsonl > sub.jsonl
# Step 2 (report): given git's and the library's answers on sub.jsonl.
#   python3 -I explain.py report cases.jsonl ref.jsonl out.jsonl sub.jsonl sub_ref.jsonl sub_out.jsonl
import json, sys
mode = sys.argv[1]
L = lambda p: {json.loads(l)["id"]: json.loads(l) for l in open(p)}
cases, ref, out = L(sys.argv[2]), L(sys.argv[3]), L(sys.argv[4])
wrong = [i for i in ref if "ignored" in out[i] and out[i]["ignored"] != ref[i]["ignored"]]
if mode == "split":
    for i in wrong:
        for k, line in enumerate(cases[i]["lines"]):
            sys.stdout.write(json.dumps({"id": i * 100 + k, "lines": [line], "paths": cases[i]["paths"]}, ensure_ascii=False) + "\n")
else:
    sub, sref, sout = L(sys.argv[5]), L(sys.argv[6]), L(sys.argv[7])
    unexplained = []
    for i in wrong:
        bad = any(sout[s].get("ignored") != sref[s]["ignored"] for s in sub if s // 100 == i)
        if not bad: unexplained.append(i)
    print("wrong cases %d, explained by a single line %d, not explained %d" % (len(wrong), len(wrong) - len(unexplained), len(unexplained)))
    for i in unexplained[:12]:
        c = cases[i]; d = [(e["p"] + ("/" if e["dir"] else ""), w) for e, w, g in zip(c["paths"], ref[i]["ignored"], out[i]["ignored"]) if w != g]
        print("  ", c["lines"], "->", d[:3])
