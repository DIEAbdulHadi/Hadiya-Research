# Judge every writer's output with the strict RFC 4180 reader and compare with the table it was given.
# Usage: roundtrip.py PREFIX [LIB ...]
import sys, json, collections, os
sys.path.insert(0, os.path.dirname(__file__)); import rfcparse
LIBS = ["python-csv", "papaparse", "csv-stringify", "d3-dsv", "go-csv", "rust-csv", "ruby-csv"]
pre = sys.argv[1]; libs = sys.argv[2:] or LIBS
for k in libs:
    c = collections.Counter(); ex = {}
    for r in map(json.loads, open(f"{pre}_{k}.jl", encoding="utf-8")):
        rows = json.load(open(r["f"], encoding="utf-8"))
        if not r["ok"]: key = "writer error"
        else:
            try: back = rfcparse.parse(r["t"])
            except ValueError as e: key = "not valid RFC 4180: " + str(e).split(" at ")[0]
            else:
                if back == rows: key = "round trip ok"
                elif [x for x in back] == [x for x in rows if x != [""]] : key = "row with one empty field lost"
                else: key = "different table"
        c[key] += 1; ex.setdefault(key, (rows, r.get("t", r.get("e"))))
    print(f"{k}: " + ", ".join(f"{a} {b}" for a, b in c.most_common()))
    for key, (rows, t) in ex.items():
        if key != "round trip ok": print(f"     e.g. {key}: {json.dumps(rows, ensure_ascii=False)[:70]} -> {t!r}"[:200])
