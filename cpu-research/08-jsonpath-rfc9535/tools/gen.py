# Generate JSONPath queries (RFC 9535 grammar, with near-misses) and documents.
# Usage: python3 -I gen.py N SEED > out.jsonl
import json, random, sys
N, SEED = int(sys.argv[1]), int(sys.argv[2]); rnd = random.Random(SEED)
NAMES = ["a", "b", "c", "o", "k", "☺", "a b", "'", '"', "\\", "", "0", "1", "$", "@", "*", "é", "a.b"]
def lit():
    return rnd.choice(['1', '0', '-0', '1.0', '1e0', '10', '-1', '2', '1.5', '0.1', '1E1', '"a"', "'a'", '"b"', "''",
                       '"\\u0061"', 'true', 'false', 'null', '"1"', '01', '1.', '.5', '+1', '1e', '"\\x"'])
def name_sel():
    n = rnd.choice(NAMES)
    q = rnd.choice(["'", '"'])
    esc = n.replace("\\", "\\\\").replace(q, "\\" + q)
    return q + esc + q
def selector(depth):
    r = rnd.random()
    if r < 0.3: return name_sel()
    if r < 0.45: return "*"
    if r < 0.65: return str(rnd.choice([0, 1, 2, -1, -2, -3, 3, 10, -10, 9007199254740991, 9007199254740992]))
    if r < 0.82:
        parts = [rnd.choice(["", "0", "1", "-1", "2", "-2", "3", "10", "-10"]) for _ in range(2)]
        s = ":".join(parts)
        if rnd.random() < 0.6: s += ":" + rnd.choice(["", "1", "2", "-1", "-2", "0", "3"])
        return s
    return "?" + filt(depth + 1)
def rel(depth):
    s = rnd.choice(["@", "$"])
    for _ in range(rnd.randint(0, 3)):
        s += segment(depth)
    return s
def comparable(depth):
    r = rnd.random()
    if r < 0.45: return lit()
    if r < 0.8: return rel(depth)
    f = rnd.choice(["length", "count", "value"])
    return "%s(%s)" % (f, rel(depth) if rnd.random() < 0.8 else lit())
def filt(depth):
    if depth > 3: return "@"
    r = rnd.random()
    if r < 0.35:
        e = "%s %s %s" % (comparable(depth), rnd.choice(["==", "!=", "<", "<=", ">", ">=", "=", "<>"]), comparable(depth))
    elif r < 0.55: e = rel(depth)
    elif r < 0.7:
        e = "%s(%s, %s)" % (rnd.choice(["match", "search"]), rel(depth), rnd.choice(['"a.*"', '"[ab]"', '"^a"', '"a$"', '"."', '"a|b"', '"\\\\d"', '"(a"', '"\\\\p{L}"', '"[^a]"', '""']))
    elif r < 0.8: e = "!" + filt(depth + 1)
    elif r < 0.9: e = "%s %s %s" % (filt(depth + 1), rnd.choice(["&&", "||"]), filt(depth + 1))
    else: e = "(" + filt(depth + 1) + ")"
    return e
def segment(depth):
    r = rnd.random()
    if r < 0.3: return "." + rnd.choice(["a", "b", "c", "o", "k", "☺", "*", "_x", "1", "a-b"])
    if r < 0.4: return ".." + rnd.choice(["a", "b", "*", "[0]", "['a']", "[*]", "[?@]"])
    sels = [selector(depth) for _ in range(rnd.choice([1, 1, 1, 2, 3]))]
    sp = rnd.choice(["", "", " "])
    return "[" + sp + (", " if rnd.random() < 0.5 else ",").join(sels) + sp + "]"
def query():
    q = "$" + "".join(segment(0) for _ in range(rnd.randint(1, 3)))
    if rnd.random() < 0.03: q = q + " "
    if rnd.random() < 0.02: q = " " + q
    return q
def value(depth):
    r = rnd.random()
    if depth > 3 or r < 0.45:
        return rnd.choice([0, 1, -1, 1.0, 1.5, 2, 10, -0.0, 1e300, "a", "b", "", "ab", "^ab", "a$", "1", True, False, None, "é", "ß", "é"])
    if r < 0.7:
        return [value(depth + 1) for _ in range(rnd.randint(0, 4))]
    return {rnd.choice(NAMES): value(depth + 1) for _ in range(rnd.randint(0, 4))}
for i in range(N):
    doc = value(0) if rnd.random() < 0.2 else ({k: value(1) for k in rnd.sample(NAMES, 4)} if rnd.random() < 0.6 else [value(1) for _ in range(4)])
    sys.stdout.write(json.dumps({"id": i, "q": query(), "doc": doc}, ensure_ascii=False) + "\n")
