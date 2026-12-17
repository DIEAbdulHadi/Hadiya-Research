# Grammar-aware generator of small JSON5 documents aimed at the corners where parsers differ: number forms,
# string escapes and line continuations, identifier keys (Unicode letters, escapes, reserved words), comments,
# every ECMAScript whitespace and line terminator, trailing commas and repeated keys.
# About a quarter of the files get one small random change so near-valid input is covered too.
# Usage: gen.py OUTDIR COUNT SEED
import os, random, sys
out, count, seed = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
R = random.Random(seed)
WS = [" "] * 30 + ["\t"] * 4 + ["\n"] * 10 + ["\r\n"] * 2 + ["\r", "\v", "\f", " ", "﻿", " ", " ",
      " ", " ", " ", " ", " ", "　", "᠎", "​", "\u0085"]
def ws():
    r = R.random()
    if r < 0.5: return ""
    if r < 0.85: return "".join(R.choice(WS) for _ in range(R.randint(1, 2)))
    return R.choice(["// c\n", "/* c */", "/**/", "/***/", "/* a\nb */", "// c\r\n", "// c ", "// c", "/* /* */", "/* unclosed"])
def digits(n=None): return "".join(R.choice("0123456789") for _ in range(n or R.randint(1, 4)))
def number():
    s = R.choice(["", "", "", "-", "+"])
    r = R.random()
    if r < 0.12: return s + R.choice(["0x", "0X"]) + "".join(R.choice("0123456789abcdefABCDEF") for _ in range(R.randint(1, 6)))
    if r < 0.18: return s + R.choice(["Infinity", "NaN", "infinity", "Inf", "-Infinity"])
    if r < 0.22: return s + R.choice(["1" + "0" * R.randint(18, 30), "9007199254740993", "1e400", "1e-400", "4.9e-324", "0x" + "f" * 18, "123456789012345678901234567890"])
    if r < 0.28: return s + R.choice(["0", "0.0", "00", "01", "0e0", "0.", ".0", "08", "0o7", "0b1", "1_000", "0x", ".", "1e", "1.e5", ".e5", "0x1p3", "1n"])
    n = R.choice(["0", digits()]) if R.random() < 0.3 else str(R.randint(1, 9)) + digits(R.randint(0, 3))
    r = R.random()
    if r < 0.15: n = "." + digits()
    elif r < 0.3: n = n + "."
    elif r < 0.5: n = n + "." + digits()
    if R.random() < 0.25: n += R.choice("eE") + R.choice(["", "+", "-"]) + digits(R.randint(1, 3))
    return s + n
ESC = ["\\n", "\\t", "\\r", "\\b", "\\f", "\\v", "\\0", "\\\\", "\\/", "\\'", '\\"', "\\x41", "\\xff", "\\u0041", "\\u00e9",
       "\\ud83d\\ude00", "\\ud800", "\\udc00x", "\\u{41}", "\\a", "\\q", "\\8", "\\9", "\\01", "\\00", "\\x4", "\\u004",
       "\\\n", "\\\r\n", "\\\r", "\\ ", "\\ ", "\\ ", "\\é"]
def string():
    q = R.choice(["'", '"', '"'])
    parts = []
    for _ in range(R.randint(0, 4)):
        r = R.random()
        if r < 0.3: parts.append(R.choice(ESC))
        elif r < 0.37: parts.append(R.choice([" ", " ", "\t", "\x01", "\x7f", "\n", "\r", "'" if q == '"' else '"', "\u0085", "﻿"]))
        else: parts.append("".join(R.choice("abc xyzé日🎉$_-") for _ in range(R.randint(1, 4))))
    return q + "".join(parts) + q
IDS = ["a", "b", "key", "$", "_", "_a1", "$x", "é", "日本", "ǅ", "ⅳ", "à", "a‌", "a‍", "a1", "π", "𝑥", "🎉",
       "\\u0061", "\\u0024b", "a\\u0062", "\\u0031", "\\u{61}", "if", "true", "null", "NaN", "Infinity", "class", "a-b", "1a", "a b",
       "constructor", "__proto__", "toString", "hasOwnProperty"]
def key():
    r = R.random()
    if r < 0.55: return R.choice(IDS)
    if r < 0.9: return string()
    return number()
def value(d):
    r = R.random()
    if d < 3 and r < 0.15: return obj(d + 1)
    if d < 3 and r < 0.27: return arr(d + 1)
    if r < 0.55: return number()
    if r < 0.82: return string()
    return R.choice(["true", "false", "null", "undefined", "True", "nul"])
def arr(d):
    items = [ws() + value(d) + ws() for _ in range(R.randint(0, 3))]
    s = ",".join(items)
    if items and R.random() < 0.3: s += "," + ws()
    if R.random() < 0.04: s += ",,"
    return "[" + ws() + s + "]"
def obj(d):
    items = [ws() + key() + ws() + ":" + ws() + value(d) + ws() for _ in range(R.randint(0, 3))]
    if items and R.random() < 0.15: items.append(items[0])
    s = ",".join(items)
    if items and R.random() < 0.3: s += "," + ws()
    return "{" + ws() + s + "}"
def mutate(s):
    if not s: return s
    i = R.randrange(len(s)); r = R.random()
    ins = R.choice(list("{}[],:'\"\\/*+-.0x#") + WS)
    if r < 0.4: return s[:i] + s[i + 1:]
    if r < 0.8: return s[:i] + ins + s[i:]
    return s[:i] + ins + s[i + 1:]
os.makedirs(out, exist_ok=True)
for k in range(count):
    r = R.random()
    d = ws() + (obj(0) if r < 0.7 else arr(0) if r < 0.85 else value(3)) + ws()
    if R.random() < 0.03: d = "﻿" + d
    if R.random() < 0.25: d = mutate(d)
    with open(os.path.join(out, f"g{seed}_{k:06d}.json5"), "w", encoding="utf-8", newline="") as f: f.write(d)
