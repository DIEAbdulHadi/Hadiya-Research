# Grammar-aware generator of small, mostly-near-valid TOML documents that
# stress the corners where parsers tend to differ: escapes and backslash runs
# before closing quotes, quote runs, number forms, date-time forms, dotted
# keys mixed with table headers, and TOML 1.1 additions.
# Usage: gen.py <outdir> <count> <seed>
import os, sys, random
out, count, seed = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
R = random.Random(seed)
def ch(*xs): return R.choice(xs)
def digits(n, alpha="0123456789"):
    s = "".join(R.choice(alpha) for _ in range(n))
    if R.random() < 0.3 and len(s) > 1:
        i = R.randrange(1, len(s)); s = s[:i] + ch("_", "_", "__") + s[i:]
    return s
def esc():
    return ch(r"\n", r"\t", r"\\", r'\"', r"\b", r"\f", r"\r", r"\e", r"\x41", r"\xff", r"é", r"é",
              r"\uD800", r"￿", r"\U0001F600", r"\U00110000", r"\u0000", r"\a", r"\ ", r"\'", "\\" * R.randint(1, 5))
def body(multi, basic):
    parts = []
    for _ in range(R.randint(0, 6)):
        r = R.random()
        if r < 0.25 and basic: parts.append(esc())
        elif r < 0.4: parts.append(ch("'", "''", '"', '""', "'''", '"""'[:R.randint(1, 3)]))
        elif r < 0.5 and multi: parts.append(ch("\n", "\r\n", "\\\n", "\\  \n  ", "\\\r\n", " \\\n\n  "))
        elif r < 0.55: parts.append(ch("\t", "\x7f", "é", "😀", " "))
        else: parts.append(R.choice(["a", "b c", "C:", "x=y", "#", "[k]", "1.5"]))
    s = "".join(parts)
    if R.random() < 0.3: s += "\\" * R.randint(1, 4)   # backslash run before the closing quote
    if R.random() < 0.2 and multi: s += ('"' if basic else "'") * R.randint(1, 3)
    return s
def string():
    basic, multi = R.random() < 0.6, R.random() < 0.5
    q = ('"' if basic else "'") * (3 if multi else 1)
    if multi and R.random() < 0.3: q2 = q + "\n"
    else: q2 = q
    return q2 + body(multi, basic) + q
def number():
    k = R.random()
    sign = ch("", "", "+", "-")
    if k < 0.25: return sign + ch("0", digits(R.randint(1, 20)), "0" + digits(R.randint(1, 3)))
    if k < 0.4: return sign + ch("0x", "0o", "0b", "0X") + digits(R.randint(0, 17), ch("0123456789abcdefABCDEF", "01234567", "01"))
    if k < 0.75:
        s = sign + digits(R.randint(1, 4))
        if R.random() < 0.7: s += "." + digits(R.randint(0, 4))
        if R.random() < 0.5: s += ch("e", "E") + ch("", "+", "-", "_") + digits(R.randint(0, 4))
        return s
    return sign + ch("inf", "nan", "Inf", "NaN", "infinity", "in_f")
def dt():
    y = ch("1979", "2000", "2100", "2024", "0000", "9999", "199")
    mo = ch("01", "02", "12", "13", "00", "1"); d = ch("01", "28", "29", "30", "31", "32", "00")
    h = ch("00", "07", "23", "24"); mi = ch("00", "32", "59", "60"); s = ch("00", "59", "60", "61")
    frac = ch("", "", "." + digits(R.randint(0, 12)).replace("_", ""))
    off = ch("", "Z", "z", "+05:30", "-00:00", "+24:00", "+05", "+0530", "+05:60")
    sep = ch("T", "t", " ", "_")
    t = h + ":" + mi + ch(":" + s + frac, ":" + s, "")
    k = R.random()
    if k < 0.3: return f"{y}-{mo}-{d}"
    if k < 0.5: return t + ch("", "", off)
    return f"{y}-{mo}-{d}{sep}{t}{off}"
def bare(): return R.choice(["a", "b", "c", "1", "-", "_", "a-b", "x1"])
def key():
    parts = [ch(bare(), bare(), '"' + R.choice(["a", "", "a.b", "\\n", "é"]) + '"', "'a'") for _ in range(R.randint(1, 3))]
    return ch(".", " . ", ". ", "\t.").join(parts)
def value(depth=0):
    r = R.random()
    if depth < 2 and r < 0.12:
        items = [value(depth + 1) for _ in range(R.randint(0, 3))]
        return "[" + ch(",", ", ", ",\n").join(items) + ch("", ",", ",\n") + "]"
    if depth < 2 and r < 0.22:
        items = [f"{key()} = {value(depth + 1)}" for _ in range(R.randint(0, 3))]
        return "{" + ch(",", ", ", ",\n").join(items) + ch("", "", ",", "\n") + "}"
    return ch(string, number, dt, string, lambda: ch("true", "false", "True"))()
def doc():
    lines = []
    for _ in range(R.randint(1, 6)):
        r = R.random()
        if r < 0.15: lines.append("[" + key() + "]")
        elif r < 0.22: lines.append("[[" + key() + "]]")
        else: lines.append(f"{key()} = {value()}" + ch("", "", " # c", "#"))
    return ch("\n", "\r\n").join(lines) + ch("\n", "", "\r\n")
os.makedirs(out, exist_ok=True)
for i in range(count):
    with open(os.path.join(out, f"g{seed}_{i:06d}.toml"), "w", encoding="utf-8", newline="") as f:
        f.write(doc())
