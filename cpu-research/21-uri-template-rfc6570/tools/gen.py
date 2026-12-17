# Generate URI templates with variables. Mostly valid level-4 templates (every operator, prefix and explode
# modifiers, dotted and pct-encoded variable names, literals with reserved, non-ASCII and pct-encoded text) and
# values that stress encoding (reserved characters, "%", partial and full pct-encodings, non-ASCII, empty strings,
# empty and one-item lists, dicts with one or two keys, null); a fifth get one edit that may make them invalid.
# Usage: gen.py OUT COUNT SEED   (writes {"t", "v"} lines)
import sys, json, random
out, count, R = open(sys.argv[1], "w"), int(sys.argv[2]), random.Random(int(sys.argv[3]))
NAMES = ["var", "x", "y", "list", "keys", "a.b", "a_1", "%41b", "empty", "undef", "half", "who", "v2"]
CHUNKS = ["a", "b", "Hello", " ", "!", "#", "$", "&", "'", "(", ")", "*", "+", ",", "/", ":", ";", "=", "?", "@", "[", "]",
          "%", "%2", "%20", "%2F", "%zz", "%e2%82%ac", "-", ".", "_", "~", "é", "€", "😀", " ", "<", ">", "\"", "\\", "^", "`", "{", "|", "}"]
def sval(): return "".join(R.choice(CHUNKS) for _ in range(R.choice([0, 1, 1, 2, 3, 5])))
def value():
    k = R.random()
    if k < 0.45: return sval()
    if k < 0.7: return [sval() for _ in range(R.choice([0, 1, 2, 3]))]
    if k < 0.9:
        d = {}
        for _ in range(R.choice([0, 1, 1, 2])): d[R.choice(["a", "b", "semi;", "dot.", "é", "sp ace", ""])] = sval()
        return d
    return None
LIT = ["", "/", "http://ex.com/", "?q=1", "#f", "x", "é", "%20", "€", "'", "a;b", "=", "!", "$", "(", ")", "~"]
def varspec():
    n = R.choice(NAMES); m = R.random()
    if m < 0.25: n += ":" + str(R.choice([1, 2, 3, 5, 10, 9999]))
    elif m < 0.45: n += "*"
    return n
def template():
    parts = []
    for _ in range(R.choice([1, 1, 2, 3])):
        parts.append(R.choice(LIT))
        parts.append("{" + R.choice(["", "+", "#", ".", "/", ";", "?", "&"]) + ",".join(varspec() for _ in range(R.choice([1, 1, 2, 3]))) + "}")
    parts.append(R.choice(LIT))
    return "".join(parts)
EDITS = [lambda t: t.replace("{", "{=", 1), lambda t: t.replace("{", "{|", 1), lambda t: t.replace("}", "", 1),
         lambda t: t + "}", lambda t: t.replace("{", "{{", 1), lambda t: t.replace(":", ":0", 1) if ":" in t else t + "{x:0}",
         lambda t: t.replace("}", ":10000}", 1), lambda t: t.replace("}", ":01}", 1), lambda t: t.replace("}", "*:3}", 1),
         lambda t: t.replace("}", ",}", 1), lambda t: t.replace("{", "{,", 1), lambda t: t.replace("{", "{a..b,", 1),
         lambda t: t.replace("{", "{.a,", 1) if False else t.replace("}", ".}", 1), lambda t: t.replace("{", "{a-b,", 1),
         lambda t: t.replace("{", "{é,", 1), lambda t: t.replace("{", "{%4,", 1), lambda t: t + " ", lambda t: t + "<",
         lambda t: t + "%", lambda t: t + "%g0", lambda t: "{}" + t, lambda t: t.replace("{", "{ x,", 1)]
seen = set()
while len(seen) < count:
    t = template()
    if R.random() < 0.2: t = R.choice(EDITS)(t)
    v = {n: value() for n in NAMES if R.random() < 0.8 and n != "undef"}
    v["empty"] = ""; v["half"] = "50%"
    key = (t, json.dumps(v, sort_keys=True))
    if key in seen: continue
    seen.add(key); out.write(json.dumps({"t": t, "v": v}, ensure_ascii=False) + "\n")
