import sys, json
NULLISH = {"nil","undefined","none","EndOfList","get"}
ref = {json.loads(l)["f"]: json.loads(l) for l in open(sys.argv[1],encoding="utf-8") if l.strip()}
docs = {json.loads(l)["f"]: json.loads(l) for l in open(sys.argv[2],encoding="utf-8") if l.strip()}
for path in sys.argv[3:]:
    lib={}
    for l in open(path,encoding="utf-8"):
        if l.strip(): lib[json.loads(l)["f"]]=json.loads(l)
    cat={"match":0,"wrong-value":0,"over-accept":0,"over-reject":0,"missing":0}
    ex={"wrong-value":[],"over-accept":[],"over-reject":[]}
    for f,r in ref.items():
        L=lib.get(f)
        if L is None: cat["missing"]+=1; continue
        if r["ok"] and L["ok"]:
            if r["v"]==L["v"]: cat["match"]+=1
            else:
                cat["wrong-value"]+=1
                if len(ex["wrong-value"])<8: ex["wrong-value"].append((docs[f]["ptr"],docs[f]["doc"],r["v"],L["v"]))
        elif (not r["ok"]) and (not L["ok"]): cat["match"]+=1
        elif r["ok"] and not L["ok"]:
            # null-aware: lib signalled absence but the real value is null -> correct
            if r["v"] is None and L.get("e") in NULLISH: cat["match"]+=1
            else:
                cat["over-reject"]+=1
                if len(ex["over-reject"])<10: ex["over-reject"].append((docs[f]["ptr"],docs[f]["doc"],r["v"],L.get("e")))
        else:
            cat["over-accept"]+=1
            if len(ex["over-accept"])<10: ex["over-accept"].append((docs[f]["ptr"],docs[f]["doc"],r["e"],L["v"]))
    print(f"\n=== {path.split('/')[-1]}: {cat}")
    for k in ("over-reject","wrong-value","over-accept"):
        for ptr,doc,a,b in ex[k]:
            print(f"   [{k}] ptr={ptr!r} ref={a!r} lib={b!r} doc={json.dumps(doc,ensure_ascii=False)[:70]}")
