import sys, json, jsonpointer
EOL = getattr(jsonpointer, "EndOfList", None)
for line in sys.stdin:
    line=line.rstrip("\n")
    if not line: continue
    c=json.loads(line); rec={"f":c["f"]}
    try:
        v=jsonpointer.resolve_pointer(c["doc"], c["ptr"])
        if EOL is not None and isinstance(v, EOL):
            rec["ok"]=False; rec["e"]="EndOfList"
        else:
            rec["ok"]=True; rec["v"]=v
    except Exception as e:
        rec["ok"]=False; rec["e"]=type(e).__name__
    print(json.dumps(rec, ensure_ascii=False))
