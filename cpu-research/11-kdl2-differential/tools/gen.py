# Grammar-aware generator of small KDL 2.0 documents aimed at the corners where parsers differ:
# whitespace and newline kinds, identifiers next to numbers and keywords, escapes, multi-line and
# raw strings with dedent, number syntax, type annotations, slashdash, esclines and comments.
# About a third of the files get one small mutation so that near-valid input is covered too.
# Usage: gen.py OUTDIR COUNT SEED
import os, random, sys
out, count, seed = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
R = random.Random(seed)
WS = [" "] * 60 + ["\t"] * 8 + [" ", " ", " ", " ", " ", " ", " ", "　", "﻿", "​", "᠎"]
NL = ["\n"] * 40 + ["\r\n"] * 6 + ["\r", "\u0085", "\u000b", "\u000c", " ", " "]
IDCH = list("abcxyz_-.:+*!?@$%&|^~") + ["é", "ß", "日", "🎉", "­"] + list("0123456789")
ODD = list("{}[]()<>=;,/\\\"#") + ["\u007f", "\u0000", "‎", "‮", "\ud800" if False else "⁦", "�"]
KW = ["true", "false", "null", "inf", "-inf", "nan", "#true", "#false", "#null", "#inf", "#-inf", "#nan", "#nope", "-", "--", "+", ".", "-.", "+.", ".5", "-.5x", "+0x1"]
def ws(): return "".join(R.choice(WS) for _ in range(R.choice([1, 1, 1, 2, 3])))
def nl(): return R.choice(NL)
def ident():
    r = R.random()
    if r < 0.04: return R.choice(KW)
    if r < 0.05: return R.choice(["a", "node", "x"]) + R.choice(ODD) + "b"
    first = R.choice(IDCH) if R.random() < 0.1 else R.choice("abcdefghxyz_é日🎉-")
    s = first + "".join(R.choice(IDCH) for _ in range(R.randint(0, 4)))
    return s
def esc():
    return R.choice(["\\n", "\\t", "\\\\", "\\\"", "\\b", "\\f", "\\r", "\\s", "\\/", "\\e", "\\x41", "\\'",
                     "\\u{41}", "\\u{1F600}", "\\u{10FFFF}", "\\u{110000}", "\\u{D800}", "\\u{0041}", "\\u{000041}",
                     "\\u{0000041}", "\\u{}", "\\u{zz}", "\\u0041", "\\u{ 41}", "\\" + R.choice(WS) + nl() + R.choice(WS),
                     "\\" + nl(), "\\" + R.choice(WS)])
def qstring():
    parts = []
    for _ in range(R.randint(0, 4)):
        r = R.random()
        if r < 0.2: parts.append(esc())
        elif r < 0.27: parts.append(R.choice(ODD[:15] + ["\t", "\u0085", " ", "\u000b", "\u007f", "\u0001"]))
        else: parts.append("".join(R.choice(IDCH + [" "]) for _ in range(R.randint(1, 4))))
    return '"' + "".join(parts) + '"'
def mlstring(raw):
    h = "#" * (R.randint(1, 2) if raw else 0)
    ind = R.choice(["", "  ", "    ", "\t", " \t"])
    lines = []
    for _ in range(R.randint(0, 3)):
        li = R.choice([ind, ind + "  ", ind[:-1] if ind else "", "", ind + "\t"])
        body = R.choice(["abc", "x y", "", '"', '""', '""""', "\\n" if not raw else "\\n", esc() if not raw else "#", "a" + ws()])
        lines.append(li + body)
    newl = nl()
    s = h + '"""' + newl + newl.join(lines) + (newl if R.random() < 0.95 else "") + R.choice([ind, ind + " ", "", "\t"]) + '"""' + h
    if R.random() < 0.05: s = h + '"""' + "one line" + '"""' + h
    return s
def rawstring():
    h = "#" * R.randint(1, 3)
    body = R.choice(["abc", 'a"b', 'a"#b', '\\n', "", "\"", "x\ny" if R.random() < 0.3 else "x"])
    return h + '"' + body + '"' + "#" * (len(h) if R.random() < 0.9 else len(h) - 1)
def digits(alpha, n=None):
    s = "".join(R.choice(alpha) for _ in range(n or R.randint(1, 4)))
    if R.random() < 0.3:
        i = R.randint(0, len(s)); s = s[:i] + "_" * R.randint(1, 2) + s[i:]
    return s
def number():
    sign = R.choice(["", "", "", "-", "+"])
    r = R.random()
    if r < 0.15: return sign + "0x" + digits("0123456789abcdefABCDEF")
    if r < 0.22: return sign + "0o" + digits("01234567")
    if r < 0.29: return sign + "0b" + digits("01")
    if r < 0.33: return sign + R.choice(["0x", "0o", "0b", "0x_1", "0xg", "0b2", "0o8", "00x1", "0X1", "0B1"])
    if r < 0.38: return sign + R.choice(["1" + "0" * R.randint(18, 40), "9" * R.randint(15, 25), "1e400", "1e-400", "4.9e-324", "2.5e-324", "1.7976931348623157e308", "123456789012345678901234567890.5"])
    s = sign + digits("0123456789")
    if R.random() < 0.4: s += "." + (digits("0123456789") if R.random() < 0.93 else R.choice(["", "_1"]))
    if R.random() < 0.3: s += R.choice("eE") + R.choice(["", "-", "+"]) + (digits("0123456789") if R.random() < 0.93 else R.choice(["", "_1"]))
    if R.random() < 0.05: s = R.choice([".5", "1.", "1.e5", "1._5", "1e", "01", "-0", "+0.0", "1__", "1.5.5", "1e5.5"])
    return s
def tag():
    if R.random() > 0.2: return ""
    inner = R.choice([ident(), qstring(), rawstring(), "", ws() + ident() + ws(), "/* c */" + ident(), ident() + "/* c */"])
    return "(" + inner + ")" + (ws() if R.random() < 0.15 else "")
def value():
    r = R.random()
    if r < 0.30: v = number()
    elif r < 0.50: v = qstring()
    elif r < 0.58: v = mlstring(False)
    elif r < 0.62: v = mlstring(True)
    elif r < 0.68: v = rawstring()
    elif r < 0.74: v = R.choice(KW[6:12])
    elif r < 0.78: v = R.choice(KW)
    else: v = ident()
    return tag() + v
def key():
    r = R.random()
    return qstring() if r < 0.2 else rawstring() if r < 0.25 else ident()
def entry():
    r = R.random()
    sd = ("/-" + (ws() if R.random() < 0.5 else "")) if R.random() < 0.1 else ""
    if r < 0.3:
        eq = R.choice(["=", "=", "=", " =", "= ", " = "])
        return sd + key() + eq + value()
    return sd + value()
def comment():
    return R.choice(["/* c */", "/* /* nested */ */", "/*" + nl() + "*/", "/* unclosed", "/**/", "/***/"])
def sep():
    r = R.random()
    if r < 0.88: return ws()
    if r < 0.93: return ws() + comment() + ws()
    if r < 0.95: return ws() + "\\" + R.choice(["", " ", " // c"]) + nl() + ws()
    return R.choice(["", "/* c */"])
def node(depth):
    s = R.choice(["", "", "", "/-", "/- "]) if R.random() < 0.1 else ""
    s += tag() + key()
    for _ in range(R.randint(0, 3)): s += sep() + entry()
    if depth < 3 and R.random() < 0.3:
        s += (sep() if R.random() < 0.9 else "") + (R.choice(["/-", "/- "]) if R.random() < 0.1 else "") + "{" + doc(depth + 1, inline=R.random() < 0.3) + "}"
        if R.random() < 0.05: s += " {}"
    s += R.choice([";", "", "", " // trailing", ";" + ws()]) if R.random() < 0.4 else ""
    return s
def doc(depth, inline=False):
    n = R.randint(0 if depth else 1, 2)
    parts = []
    for _ in range(n):
        parts.append((ws() if R.random() < 0.3 else "") + node(depth))
    j = (lambda: R.choice([";", "; ", nl()])) if inline else nl
    body = ""
    for p in parts: body += p + j()
    if R.random() < 0.1: body = R.choice(["// lead" + nl(), comment() + nl(), nl()]) + body
    return (nl() if not inline and depth else "") + body
def mutate(s):
    if not s: return s
    i = R.randrange(len(s)); r = R.random()
    ins = R.choice(ODD + WS + NL + ["#", "/-", "\\", "e", "_", ".", "0", "\"", "\"\"\""])
    if r < 0.4: return s[:i] + s[i + 1:]
    if r < 0.8: return s[:i] + ins + s[i:]
    return s[:i] + ins + s[i + 1:]
os.makedirs(out, exist_ok=True)
for k in range(count):
    d = doc(0)
    if R.random() < 0.05: d = "﻿" + d
    if R.random() < 0.25: d = mutate(d)
    with open(os.path.join(out, f"g{seed}_{k:06d}.kdl"), "w", encoding="utf-8", newline="") as f: f.write(d)
