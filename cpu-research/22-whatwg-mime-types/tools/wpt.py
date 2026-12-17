# Turn the WPT MIME type data into cases.jl lines {"s", "want", "src"} (want: serialization, or null for failure).
import sys, json
out = open(sys.argv[2], "w")
for f in ["mime-types.json", "generated-mime-types.json"]:
    for t in json.load(open(f"{sys.argv[1]}/{f}")):
        if isinstance(t, dict): out.write(json.dumps({"s": t["input"], "want": t["output"], "src": f}, ensure_ascii=False) + "\n")
