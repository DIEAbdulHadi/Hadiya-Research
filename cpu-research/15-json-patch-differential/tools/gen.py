# Generator of JSON Patch cases ({"doc","patch"}) aimed at the corners of RFC 6902 / RFC 6901: array indexes
# ("-", leading zeros, signs, exponents, spaces, out of range), ~0/~1 escapes and bad escapes, empty-string keys,
# the root path, paths through strings/numbers/null, move into its own child, move/copy onto itself, test with
# numbers of the same value written differently, nested key order, null values, missing or extra members.
# Usage: gen.py OUTDIR COUNT SEED
import json, os, random, sys
out, count, seed = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); R = random.Random(seed); os.makedirs(out, exist_ok=True)
KEYS = ["a", "b", "", "~", "/", "a/b", "m~n", "0", "1", "01", "-", " ", "é", "foo"]
def leaf(): return R.choice([0, 1, -1, 1.0, 2.5, 1e20, True, False, None, "", "x", "1", [], {}])
def value(d=0):
    r = R.random()
    if d < 3 and r < 0.25: return [value(d + 1) for _ in range(R.randint(0, 4))]
    if d < 3 and r < 0.5: return {R.choice(KEYS): value(d + 1) for _ in range(R.randint(0, 4))}
    return leaf()
def esc(k): return k.replace("~", "~0").replace("/", "~1")
def paths(v, pre=""):
    yield pre
    if isinstance(v, dict):
        for k, x in v.items(): yield from paths(x, pre + "/" + esc(k))
    elif isinstance(v, list):
        for i, x in enumerate(v): yield from paths(x, pre + "/" + str(i))
def mutate_token(tok, cont):
    r = R.random()
    if isinstance(cont, list) or r < 0.3:
        return R.choice(["-", "0", "00", "01", "-1", "+1", "1e0", " 1", "1 ", "0x1", str(len(cont) if isinstance(cont, list) else 1), str((len(cont) if isinstance(cont, list) else 0) + 1), "99999999999999999999", "", "~2", "~", "~01", "a~1b"])
    return R.choice(KEYS + [esc(k) for k in KEYS] + ["~2", "~", "~10", "x~"])
def path(doc):
    ps = list(paths(doc)); p = R.choice(ps)
    r = R.random()
    if r < 0.55 and p != "" or r < 0.15: return p
    # extend or alter the last token
    parent = p
    try:
        cont = doc
        for t in [x for x in parent.split("/")[1:]]:
            t = t.replace("~1", "/").replace("~0", "~")
            cont = cont[int(t)] if isinstance(cont, list) else cont[t]
    except Exception: cont = None
    np = parent + "/" + mutate_token("", cont)
    if R.random() < 0.05: np = np.lstrip("/")  # no leading slash
    return np
def op(doc):
    name = R.choice(["add", "add", "remove", "replace", "move", "copy", "test", "test"])
    o = {"op": name, "path": path(doc)}
    if name in ("add", "replace", "test"):
        if name == "test" and R.random() < 0.6:
            # test against the current value, maybe written differently
            try:
                cur = doc
                for t in o["path"].split("/")[1:]:
                    t = t.replace("~1", "/").replace("~0", "~"); cur = cur[int(t)] if isinstance(cur, list) else cur[t]
                v = json.loads(json.dumps(cur))
                if isinstance(v, (int, float)) and not isinstance(v, bool) and R.random() < 0.5: v = float(v) if isinstance(v, int) else (int(v) if v == int(v) and abs(v) < 1e15 else v)
                if isinstance(v, dict) and R.random() < 0.5: v = dict(reversed(list(v.items())))
                o["value"] = v
            except Exception: o["value"] = value()
        else: o["value"] = value()
    if name in ("move", "copy"):
        o["from"] = path(doc)
        if R.random() < 0.2: o["path"] = o["from"] + "/" + R.choice(["a", "0", "-"])  # into its own child
        if R.random() < 0.1: o["path"] = o["from"]
    r = R.random()
    if r < 0.03: del o["path"]
    elif r < 0.05 and "value" in o: del o["value"]
    elif r < 0.07: o["path"] = R.choice([None, 1, ["a"]])
    elif r < 0.09: o["op"] = R.choice(["Add", "ADD", "_get", "", "add "])
    elif r < 0.11: o["extra"] = 1
    elif r < 0.12 and "from" in o: o["from"] = None
    return o
for i in range(count):
    doc = value() if R.random() < 0.15 else {R.choice(KEYS): value(1) for _ in range(R.randint(0, 5))}
    patch, cur = [], doc
    for _ in range(R.randint(1, 4)): patch.append(op(doc))
    json.dump({"doc": doc, "patch": patch}, open(os.path.join(out, f"p{seed}_{i:06d}.json"), "w"))
