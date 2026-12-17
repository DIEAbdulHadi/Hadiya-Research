# Generate MIME type strings that stress the WHATWG parser: quoted strings with escapes, whitespace in odd places,
# duplicate and empty parameters, case, bytes 0x80-0xFF and above, control characters and stray separators.
# Usage: gen.py OUT N SEED   (writes {"s"} lines)
import random, sys, json
r = random.Random(int(sys.argv[3]))
TOK = "!#$%&'*+-.^_`|~0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
WS = ["", "", " ", "\t", "\n", "\r", "  ", "\f", "\v", " "]
ODD = ['"', "\\", ";", "=", "/", ",", "(", ")", "@", "\x00", "\x7f", "\x80", "ÿ", "Ā", "é", " ", "{", "}", "[", "?"]
def tok(n=None): return "".join(r.choice(TOK) for _ in range(n or r.randint(1, 5)))
def piece():
    k = r.random()
    if k < .55: return tok()
    if k < .75: return tok() + r.choice(ODD) + (tok() if r.random() < .5 else "")
    if k < .85: return r.choice(["text", "TEXT", "x", "X", "application", "*"])
    return "".join(r.choice(TOK + "".join(ODD)) for _ in range(r.randint(0, 4)))
def qstr():
    parts = []
    for _ in range(r.randint(0, 4)):
        k = r.random()
        if k < .4: parts.append(tok())
        elif k < .6: parts.append("\\" + r.choice(TOK + '"' + chr(92) + ';'))
        elif k < .75: parts.append(r.choice(ODD + [" ", "\t"]))
        else: parts.append(r.choice([";", " ;", "=", ";x=y"]))
    s = '"' + "".join(parts)
    if r.random() < .85: s += '"'
    if r.random() < .2: s += r.choice(["junk", " ", ";", "\\", '"'])
    return s
def param():
    name = r.choice(["charset", "CHARSET", "x", "x", "a", "b", tok(), piece(), ""])
    k = r.random()
    if k < .35: val = tok()
    elif k < .65: val = qstr()
    elif k < .75: val = ""
    else: val = piece()
    sep = r.choice(["=", "=", "=", "", " =", "= "])
    return r.choice(WS) + name + sep + val + r.choice(WS)
def mime():
    s = r.choice(WS) + piece() + r.choice(["/", "/", "/", "", "//", " /", "/ "]) + piece() + r.choice(WS)
    n = r.choice([0, 1, 1, 2, 2, 3, 4])
    for _ in range(n): s += r.choice([";", ";", ";", ";;", "; ", " ;"]) + param()
    if r.random() < .15: s += r.choice([";", ";;", " ", "\t", ";=", ";x", ";x="])
    return s
seen = set()
with open(sys.argv[1], "w") as out:
    while len(seen) < int(sys.argv[2]):
        s = mime()
        if s in seen: continue
        seen.add(s); out.write(json.dumps({"s": s}, ensure_ascii=False) + "\n")
