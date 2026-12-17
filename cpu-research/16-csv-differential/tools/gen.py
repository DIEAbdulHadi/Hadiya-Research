# Generate CSV files with their expected records. Valid files follow RFC 4180 (plus LF line ends and any non-ASCII
# character in fields, which every parser here accepts); the expected records come from the grammar, not from any
# parser. About a quarter of the files are broken on purpose (category "broken"): those have no expected value.
# Usage: gen.py OUTDIR COUNT SEED
import sys, os, random, json
out, count, seed = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); R = random.Random(seed); os.makedirs(out, exist_ok=True)
PLAIN = list("abcxyz019 -_.;:'#/\\|!?()[]{}<>=+*&%$@^~`") + ["\t", "é", "ü", "ß", "中", "😀", " ", "​"]
INQ = PLAIN + [",", '"', "\r", "\n", "\r\n", " ", ",,", '""']
def plain(k): return "".join(R.choice(PLAIN) for _ in range(k))
def field():
    k = R.choice([0, 0, 1, 1, 2, 3, 5, 8])
    if R.random() < 0.45:
        v = "".join(R.choice(INQ) for _ in range(k))
        return v, '"' + v.replace('"', '""') + '"'
    v = plain(k)
    return v, v
def valid(term, trailing, nrec, nf):
    rows, text = [], []
    for i in range(nrec):
        while True:
            fs = [field() for _ in range(nf)]
            if not (nf == 1 and fs[0][1] == ""): break  # a record that is one empty unquoted field is an empty line
        rows.append([v for v, _ in fs]); text.append(",".join(t for _, t in fs))
    s = term.join(text) + (term if trailing else "")
    return s, rows
def broken():
    s, _ = valid(R.choice(["\r\n", "\n"]), R.random() < 0.5, R.randint(1, 4), R.randint(1, 4))
    kind = R.choice(["quote-in-plain", "unclosed", "after-close", "lone-cr", "space-quote", "bare-quote-line"])
    if kind == "quote-in-plain": i = R.randrange(len(s) + 1); s = s[:i] + 'a"b' + s[i:]
    elif kind == "unclosed": s = s + ',"abc'
    elif kind == "after-close": s = '"a"b,' + s
    elif kind == "lone-cr": i = R.randrange(len(s) + 1); s = s[:i] + "x\ry" + s[i:]
    elif kind == "space-quote": s = ' "a,b",c\n' + s
    else: s = '"\n' + s
    return s, kind
for n in range(count):
    r = R.random(); meta = {}
    if r < 0.75:
        term = R.choice(["\r\n", "\n"]); nf = R.randint(1, 5)
        s, rows = valid(term, R.random() < 0.5, R.randint(1, 5), nf); meta = {"cat": "valid", "rows": rows}
    elif r < 0.80:
        # extras the RFC allows but parsers treat differently: an empty line (a record with one empty field)
        term = R.choice(["\r\n", "\n"]); s1, r1 = valid(term, False, R.randint(1, 3), 1); s2, r2 = valid(term, R.random() < 0.5, R.randint(1, 3), 1)
        s = s1 + term + term + s2; meta = {"cat": "empty-line", "rows": r1 + [[""]] + r2}
    else:
        s, kind = broken(); meta = {"cat": "broken", "kind": kind}
    with open(f"{out}/c{n:06d}.csv", "w", encoding="utf-8", newline="") as f: f.write(s)
    with open(f"{out}/c{n:06d}.exp.json", "w") as f: json.dump(meta, f, ensure_ascii=False)
