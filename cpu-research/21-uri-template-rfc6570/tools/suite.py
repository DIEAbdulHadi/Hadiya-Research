# Turn the uritemplate-test JSON files into cases.jl lines: {"t", "v", "want": [acceptable strings] or false, "src"}.
import sys, json
out = open(sys.argv[2], "w")
for f in ["spec-examples.json", "spec-examples-by-section.json", "extended-tests.json", "negative-tests.json"]:
    d = json.load(open(f"{sys.argv[1]}/{f}"))
    for grp, g in d.items():
        for t, exp in g["testcases"]:
            out.write(json.dumps({"t": t, "v": g["variables"], "want": exp if exp is False else ([exp] if isinstance(exp, str) else exp), "src": f"{f}: {grp}"}, ensure_ascii=False) + "\n")
