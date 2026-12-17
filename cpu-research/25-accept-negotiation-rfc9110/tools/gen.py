# Generate (Accept header, offers) pairs to stress content negotiation. Headers mix media ranges (exact, type/*,
# */*), weights (q=0, 0.x, 1, and some invalid like 1.5/2/abc), parameters, OWS and duplicates. Offers are small
# sets of concrete media types drawn from the same vocabulary, so ranges often match. Usage: gen.py OUT N SEED
import random, sys, json
r = random.Random(int(sys.argv[3]))
TYPES = ["text", "application", "image", "audio", "x", "*"]
SUBS = {"text": ["html", "plain", "css", "xml", "*"], "application": ["json", "xml", "octet-stream", "ld+json", "*"],
        "image": ["png", "jpeg", "svg+xml", "webp", "*"], "audio": ["mpeg", "ogg", "*"], "x": ["y", "z", "*"], "*": ["*"]}
CONCRETE = [(t, s) for t in TYPES if t != "*" for s in SUBS[t] if s != "*"]
def qval():
    k = r.random()
    if k < .35: return None
    if k < .5: return "0"
    if k < .8: return f"0.{r.randint(0,999)}"
    if k < .9: return "1"
    return r.choice(["1.0", "1.5", "2", "-0.5", "0.1234", "abc", "", "1.000", "0.000"])
def ows(): return r.choice(["", "", " ", "  ", "\t"])
def rng():
    t = r.choice(TYPES)
    s = r.choice(SUBS[t]) if t != "*" else "*"
    seg = f"{t}/{s}"
    if r.random() < .12 and s != "*": seg += ";level=" + str(r.randint(1, 3))
    q = qval()
    if q is not None: seg += ows() + ";" + ows() + "q=" + q
    return seg
def header():
    n = r.choice([1, 1, 2, 2, 3, 3, 4, 5])
    parts = [rng() for _ in range(n)]
    if r.random() < .1: parts.append(parts[0])  # duplicate range
    return (", " if r.random() < .5 else ",").join(ows() + p + ows() for p in parts).strip()
def offers():
    k = r.choice([1, 1, 2, 2, 3])
    return ["/".join(c) for c in r.sample(CONCRETE, k)]
seen = set()
with open(sys.argv[1], "w") as out:
    while len(seen) < int(sys.argv[2]):
        h = header(); off = tuple(offers())
        key = (h, off)
        if key in seen: continue
        seen.add(key); out.write(json.dumps({"h": h, "offers": list(off)}, ensure_ascii=False) + "\n")
