# Generate IP address strings: valid IPv4 and IPv6 forms from the RFC 3986 grammar (every "::" position, embedded
# IPv4, upper and lower case, leading zeros inside a group), then near misses made by small edits (leading zeros in
# a dotted part, a part over 255, five hex digits, a group too many or too few, a second "::", a stray character,
# a zone, brackets, spaces, IPv4 forms with fewer than four parts or in octal and hex). Usage: gen.py OUT COUNT SEED
import sys, json, random
out, count, R = open(sys.argv[1], "w"), int(sys.argv[2]), random.Random(int(sys.argv[3]))
def dec(): return str(R.choice([0, 1, 9, 10, 99, 100, 199, 200, 249, 250, 255, R.randrange(256)]))
def v4(): return ".".join(dec() for _ in range(4))
def h16():
    n = R.choice([0, 0, 1, 0xf, 0xff, 0xfff, 0xffff, R.randrange(65536)])
    t = format(n, "x"); t = t.zfill(R.choice([len(t), len(t), 4]))[-4:] if len(t) < 4 else t
    return t.upper() if R.random() < 0.15 else t
def v6():
    emb = R.random() < 0.25; n = 6 if emb else 8
    g = [h16() for _ in range(n)]
    if R.random() < 0.7:  # compress a run of one or more groups
        i = R.randrange(n); j = R.randrange(i + 1, n + 1)
        s = ":".join(g[:i]) + "::" + ":".join(g[j:])
    else: s = ":".join(g)
    if emb: s = s + (v4() if s.endswith("::") else ":" + v4())
    return s
def mutate(s):
    for _ in range(R.randint(1, 2)):
        op = R.randrange(14)
        if op == 0 and "." in s: p = s.split("."); k = R.randrange(len(p)); p[k] = "0" + p[k]; s = ".".join(p)
        elif op == 1 and "." in s: p = s.split("."); k = R.randrange(len(p)); p[k] = str(R.choice([256, 300, 999, 4294967295])); s = ".".join(p)
        elif op == 2 and ":" in s: s = s.replace(":", ":" + R.choice(["1", "12345", "0000", "00000"]) + ":", 1) if R.random() < 0.5 else s + ":" + h16()
        elif op == 3 and ":" in s: s = s.replace("::", ":", 1) if "::" in s else s.replace(":", "::", 1)
        elif op == 4: s = s + "::" if R.random() < 0.5 else "::" + s
        elif op == 5: i = R.randrange(len(s) + 1); s = s[:i] + R.choice(list("g: .x-+%/[]") + ["١", "１", "\t", "\n", "\x00"]) + s[i:]
        elif op == 6 and s: i = R.randrange(len(s)); s = s[:i] + s[i + 1:]
        elif op == 7: s = s + "%" + R.choice(["eth0", "1", "", "en0%", "%25"])
        elif op == 8: s = "[" + s + "]"
        elif op == 9: s = R.choice([" ", "", "\t"]) + s + R.choice([" ", "\n", ""])
        elif op == 10 and "." in s: p = s.split("."); s = ".".join(p[:R.randrange(1, 4)])
        elif op == 11 and "." in s:
            p = s.split("."); k = R.randrange(len(p)); n = int(p[k]) % 256 if p[k].isdigit() else R.randrange(256)
            p[k] = R.choice(["0x" + format(n, "x"), "0" + oct(n)[2:], "08"]); s = ".".join(p)
        elif op == 12: s = s.upper() if R.random() < 0.5 else s.replace("::", ":0:", 1)
        else: s = str(R.choice([0, 1, 16909060, 4294967295, 4294967296]))
    return s
seen = set()
while len(seen) < count:
    s = v4() if R.random() < 0.3 else v6()
    if R.random() < 0.6: s = mutate(s)
    if s in seen: continue
    seen.add(s); out.write(json.dumps({"s": s}) + "\n")
