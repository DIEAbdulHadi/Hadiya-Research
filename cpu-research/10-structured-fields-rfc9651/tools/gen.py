# Generate Structured Field values (RFC 9651): mostly valid, with random small mutations.
# Usage: python3 -I gen.py N SEED > cases.jsonl   (each line: {"id", "type", "raw": [one or two field lines]})
import base64, json, random, sys
N, SEED = int(sys.argv[1]), int(sys.argv[2]); rnd = random.Random(SEED)
TCHAR = "!#$%&'*+-.^_`|~:/abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
def ows(): return rnd.choice(["", "", "", " ", "  ", "\t", " \t"])
def sp(): return rnd.choice(["", "", " ", "  "])
def integer():
    n = rnd.choice([0, 1, 5, 42, 999, 10**rnd.randint(1, 15) - 1, rnd.randint(0, 10**15 - 1)])
    s = str(n) if rnd.random() > 0.05 else "0" * rnd.randint(1, 3) + str(n)
    return ("-" if rnd.random() < 0.2 else "") + s
def decimal():
    i = str(rnd.choice([0, 1, 12, rnd.randint(0, 10**12 - 1), 10**12 - 1]))
    f = "".join(rnd.choice("0123456789") for _ in range(rnd.choice([1, 1, 2, 3, 3, 4])))
    return ("-" if rnd.random() < 0.2 else "") + i + "." + f
def string():
    out = '"'
    for _ in range(rnd.randint(0, 6)):
        r = rnd.random()
        if r < 0.1: out += '\\"'
        elif r < 0.2: out += "\\\\"
        elif r < 0.23: out += rnd.choice(["\\n", "\\a", "é", "\x7f", "\t"])
        else: out += rnd.choice("abc XYZ019!#$%&'()*+,-./:;<=>?@[]^_`{|}~")
    return out + '"'
def token():
    return rnd.choice("abcxyzABC*") + "".join(rnd.choice(TCHAR) for _ in range(rnd.randint(0, 5)))
def binary():
    b = bytes(rnd.randint(0, 255) for _ in range(rnd.randint(0, 8)))
    e = base64.b64encode(b).decode()
    r = rnd.random()
    if r < 0.05: e = e.rstrip("=")
    elif r < 0.08: e = e.replace("+", "-")
    return ":" + e + ":"
def boolean(): return rnd.choice(["?1", "?0", "?1", "?0", "?2", "?"])
def date(): return "@" + rnd.choice(["0", "1659578233", "-1", "253402214400", "-62135596800", integer(), decimal()])
def dstring():
    out = '%"'
    for _ in range(rnd.randint(0, 5)):
        r = rnd.random()
        if r < 0.3: out += "%" + rnd.choice(["c3%bc", "e2%82%ac", "22", "25", "0a", "7f", "1f", "ff", "c3", "C3%BC", "f0%9f%98%80", "e2%82", "41"])
        elif r < 0.35: out += rnd.choice(['\\"', "\\\\", "é", "%"])
        else: out += rnd.choice("abc XYZ019!#$&'()*+,-./:;<=>?@[]^_`{|}~")
    return out + '"'
def bare():
    return rnd.choice([integer, decimal, string, token, binary, boolean, date, dstring, integer, token, string])()
def key(): return rnd.choice("abcxyz*") + "".join(rnd.choice("abc0129_-.*") for _ in range(rnd.randint(0, 3)))
def params():
    out = ""
    for _ in range(rnd.choice([0, 0, 1, 2])):
        out += ";" + sp() + key() + ("" if rnd.random() < 0.2 else "=" + bare())
    return out
def item(): return bare() + params()
def inner():
    return "(" + sp() + " ".join(item() for _ in range(rnd.randint(0, 3))) + sp() + ")" + params()
def member(): return inner() if rnd.random() < 0.25 else item()
def field(t):
    if t == "item": return item()
    if t == "list": return (ows() + "," + ows()).join(member() for _ in range(rnd.randint(1, 4)))
    out = []
    for _ in range(rnd.randint(1, 4)):
        k = key(); r = rnd.random()
        out.append(k + params() if r < 0.25 else k + "=" + member())
    return (ows() + "," + ows()).join(out)
def mutate(s):
    if not s or rnd.random() > 0.15: return s
    i = rnd.randrange(len(s)); r = rnd.random()
    if r < 0.4: return s[:i] + s[i+1:]
    if r < 0.8: return s[:i] + rnd.choice(' \t,;=()"%@:?*.-\\') + s[i:]
    return s[:i] + s[i+1:i+2] + s[i] + s[i+2:]
for n in range(N):
    t = rnd.choice(["item", "list", "dictionary"])
    raw = [sp() + mutate(field(t)) + sp()]
    if t != "item" and rnd.random() < 0.15: raw.append(mutate(field(t)))
    sys.stdout.write(json.dumps({"id": n, "type": t, "raw": raw}, ensure_ascii=False) + "\n")
