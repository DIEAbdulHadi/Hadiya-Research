# Show the shortest examples where one decoder stands alone. Usage: show.py DIFF.json LIB KIND [N]
# KIND: acc (alone accepting), rej (alone rejecting), val (alone on value)
import sys, json
d = json.load(open(sys.argv[1])); lib, kind = sys.argv[2], sys.argv[3]; n = int(sys.argv[4]) if len(sys.argv) > 4 else 8
if kind == "acc": xs = [x for x in d["accept_disagree"] if x["accept"] == [lib]]
elif kind == "rej": xs = [x for x in d["accept_disagree"] if x["reject"] == [lib]]
else: xs = [x for x in d["value_disagree"] if x["groups"][-1] == [lib] and len(x["groups"][-1]) == 1]
xs.sort(key=lambda x: len(open(x["f"], encoding="utf-8", errors="replace", newline="").read()))
for x in xs[:n]:
    print(repr(open(x["f"], encoding="utf-8", errors="replace", newline="").read()), "|", x.get("errs", {}).get(lib, "")[:100])
