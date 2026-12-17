# For each fixed library, count the documents whose result changed between two runs, and whether each change
# moved it to the answer most of the other six libraries give (the reference here) or away from it.
# Usage: beforeafter.py BEFORE_PREFIX AFTER_PREFIX LIB...
import sys, os, json, collections
sys.path.insert(0, os.path.dirname(__file__)); import norm
bp, ap, libs = sys.argv[1], sys.argv[2], sys.argv[3:]
ALL = ["kdl-rs", "kdl-py", "ckdl", "kdljs", "bgotink", "gokdl2", "kdl-rb"]
after = {k: norm.load(f"{ap}_{k}.jl") for k in ALL}
for lib in libs:
    before = norm.load(f"{bp}_{lib}.jl")
    c = collections.Counter()
    for f, ra in after[lib].items():
        rb = before[f]
        key = lambda r: json.dumps(norm.doc(r), ensure_ascii=False) if r["ok"] else "REJECT"
        if key(ra) == key(rb): continue
        votes = collections.Counter(key(after[o][f]) for o in ALL if o != lib)
        ref, n = votes.most_common(1)[0]
        if n < 4: c["changed, no clear majority"] += 1
        elif key(ra) == ref: c["changed to the majority"] += 1
        elif key(rb) == ref: c["changed away from the majority"] += 1
        else: c["changed, neither matches the majority"] += 1
    print(f"{lib}: {sum(c.values())} documents changed: " + ", ".join(f"{v} {k}" for k, v in sorted(c.items())))
