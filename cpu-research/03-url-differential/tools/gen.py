# URL edge-case generator: mutates web-platform-test URL cases with the pieces
# that WHATWG URL parsers handle in special ways. Writes JSON lines {"i","b"}.
import json, random, sys
seed, n = int(sys.argv[1]), int(sys.argv[2])
R = random.Random(seed)
wpt = [x for x in json.load(open("work/urltestdata.json")) if isinstance(x, dict)]
PIECES = ["\\", "/", "//", "%", "%2e", "%2E", "%2e%2e", ".", "..", "@", ":", "::", "[", "]", "#", "?", "\t", "\n", " ", "\x00", "\x1f",
          "ß", "ＡＢ", "­", "xn--", "xn--a", "‮", "%00", "%25", "%zz", "%C3%9F", "%ef%bc%85", "C|", "c:", "|", "^", "`", "{", "}",
          "0x7f.1", "127.1", "0177.0.0.1", "4294967295", "4294967296", "1.2.3.4.", "0x", "09", "[::ffff:1.2.3.4]", "[::1]", "[1:2::3:4:5:6:7]",
          "[v1.x]", ":0", ":65535", ":65536", ":-1", "javascript:", "file:", "file://", "http:", "https://", "blob:", "data:", "foo:",
          "user:pass@", "@@", "a.b.", ".", "ab。cd", "．", "%2F", "%5C", ";", "=", "&", "'", '"', "<", ">", "\u0080"]
def mutate(s):
    for _ in range(R.randint(1, 3)):
        p = R.choice(PIECES); k = R.random(); i = R.randint(0, len(s))
        if k < 0.5: s = s[:i] + p + s[i:]
        elif k < 0.8 and s: j = min(len(s), i + R.randint(1, 3)); s = s[:i] + p + s[j:]
        else: s = s[:i] + s[i + R.randint(1, 3):]
    return s
out = sys.stdout
for _ in range(n):
    c = R.choice(wpt)
    i, b = c["input"], c.get("base")
    r = R.random()
    if r < 0.6: i = mutate(i)
    elif r < 0.8 and b: b = mutate(b)
    else: i = mutate(i); b = mutate(b) if b else b
    try: line = json.dumps({"i": i, "b": b}, ensure_ascii=True)
    except Exception: continue
    out.write(line + "\n")
