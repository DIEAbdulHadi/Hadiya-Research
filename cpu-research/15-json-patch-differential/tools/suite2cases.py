# Turn json-patch-tests (tests.json, spec_tests.json) into one case file per test: {"doc","patch","expected"|"error"}.
import json, os, sys
src, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True); n = 0
for name in ["spec_tests.json", "tests.json"]:
    for i, t in enumerate(json.load(open(os.path.join(src, name)))):
        if "doc" not in t or "patch" not in t: continue
        c = {"doc": t["doc"], "patch": t["patch"], "comment": t.get("comment", ""), "disabled": t.get("disabled", False)}
        if "expected" in t: c["expected"] = t["expected"]
        elif "error" in t: c["error"] = t["error"]
        else: c["no_expectation"] = True
        json.dump(c, open(os.path.join(out, f"{name[:-5]}_{i:03d}.json"), "w")); n += 1
print(n, "cases")
