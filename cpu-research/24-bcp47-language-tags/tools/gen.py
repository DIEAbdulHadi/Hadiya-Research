# Generate BCP 47 language tags: about 65% well-formed by RFC 5646 (languages 2-3/4/5-8 ALPHA, up to 3 extlang,
# script, region alpha-2 or digit-3, variants, extensions with singletons a-w/y-z, private use, grandfathered),
# the rest with one edit that may break them (empty subtag from a double/leading/trailing hyphen, a 9+ char subtag,
# "x" as an extension singleton, a duplicate singleton, a non-alphanumeric character, whitespace, a bare singleton).
# Usage: gen.py OUT N SEED   (writes {"s"} lines)
import random, sys, json
r = random.Random(int(sys.argv[3]))
AL = "abcdefghijklmnopqrstuvwxyz"; DI = "0123456789"; AN = AL + DI
GF = ["en-GB-oed", "i-klingon", "i-ami", "sgn-BE-FR", "art-lojban", "zh-min-nan", "no-bok", "i-default", "zh-xiang"]
def alpha(n): return "".join(r.choice(AL) for _ in range(n))
def alnum(n): return "".join(r.choice(AN) for _ in range(n))
def recase(s): return "".join(c.upper() if r.random() < .4 else c for c in s)
def language():
    k = r.random()
    if k < .75: s = alpha(r.choice([2, 2, 3]))
    elif k < .85: s = alpha(4)
    else: s = alpha(r.randint(5, 8))
    return s
def wf():
    parts = [language()]
    if parts[0] and len(parts[0]) <= 3 and r.random() < .18:
        for _ in range(r.choice([1, 1, 2, 3])): parts.append(alpha(3))
    if r.random() < .45: parts.append(alpha(4))                 # script
    if r.random() < .55: parts.append(alpha(2) if r.random() < .7 else "".join(r.choice(DI) for _ in range(3)))  # region
    for _ in range(r.choice([0, 0, 1, 1, 2])):                  # variants
        if r.random() < .5: parts.append(alnum(r.randint(5, 8)))
        else: parts.append(r.choice(DI) + alnum(3))
    for _ in range(r.choice([0, 0, 0, 1, 2])):                  # extensions
        sgl = r.choice([c for c in AN if c != "x"])
        g = [sgl] + [alnum(r.randint(2, 8)) for _ in range(r.choice([1, 1, 2]))]
        parts += g
    if r.random() < .15:                                        # private use
        parts += ["x"] + [alnum(r.randint(1, 8)) for _ in range(r.choice([1, 1, 2]))]
    return "-".join(recase(p) for p in parts)
def mutate(s):
    k = r.random()
    if k < .25 and "-" in s:                                    # empty subtag
        i = r.randrange(len(s))
        return s[:i] + "-" + s[i:] if s[i] == "-" or r.random() < .5 else s[:i] + "-" + s[i:]
    if k < .35: return "-" + s                                  # leading hyphen
    if k < .45: return s + "-"                                  # trailing hyphen
    if k < .55:                                                 # 9+ char subtag
        return s + "-" + alnum(r.randint(9, 12))
    if k < .62: return s.replace("x", "x", 0) + "-x-" + alnum(2)  # maybe dup private
    if k < .72:                                                 # inject a bad char
        i = r.randrange(len(s) + 1); return s[:i] + r.choice(" _.@/!\t#") + s[i:]
    if k < .8: return s + "-" + alnum(1)                        # dangling singleton
    if k < .9:                                                  # x as extension singleton
        return (s.split("-")[0] if "-" in s else s) + "-x-" + alnum(3) + "-x-" + alnum(3)
    return s.replace("-", "--", 1) if "-" in s else s + "--" + alnum(2)
seen = set()
with open(sys.argv[1], "w") as out:
    while len(seen) < int(sys.argv[2]):
        s = wf() if r.random() < .55 else (mutate(wf()) if r.random() < .85 else r.choice(GF))
        if r.random() < .05: s = recase(r.choice(GF))
        if s in seen or s == "": continue
        seen.add(s); out.write(json.dumps({"s": s}, ensure_ascii=False) + "\n")
