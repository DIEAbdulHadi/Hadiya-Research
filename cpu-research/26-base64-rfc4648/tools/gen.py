# Generate base64-ish strings to stress decoders: canonical std and url encodings of random bytes; non-canonical
# final characters (the unused low bits set); wrong or extra padding; whitespace and newlines inside; non-alphabet
# characters; and mixed std/url alphabets. Each line is {"s": string, "alphabet": "std"|"url"} (the alphabet the
# string is meant for; decoders are still run with both). Usage: gen.py OUT N SEED
import random, sys, json, base64
r = random.Random(int(sys.argv[3]))
STD = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"
URL = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_"
def canon(al):
    n = r.randint(0, 9); data = bytes(r.randrange(256) for _ in range(n))
    e = base64.b64encode(data).decode() if al == "std" else base64.urlsafe_b64encode(data).decode()
    return e
def noncanon(al):
    # a valid-length encoding whose final char has nonzero unused bits
    A = STD if al == "std" else URL
    q = r.choice([2, 3])  # 2 chars -> 1 byte (4 unused bits), 3 chars -> 2 bytes (2 unused bits)
    chars = [r.choice(A) for _ in range(q)]
    # force the last char to have a nonzero low bit
    chars[-1] = A[r.choice([i for i in range(64) if (i & (0xF if q == 2 else 0x3))])]
    return "".join(chars) + "=" * (4 - q)
def mutate(s, al):
    A = STD if al == "std" else URL
    k = r.random()
    if k < .2 and s: i = r.randrange(len(s)); return s[:i] + r.choice(" \n\r\t") + s[i:]           # whitespace
    if k < .4: return s.rstrip("=") + "=" * r.choice([0, 1, 3, 4])                                   # wrong padding
    if k < .55 and s: i = r.randrange(len(s)); return s[:i] + r.choice("!@#*.$%") + s[i:]            # non-alphabet
    if k < .7: return (s.replace("+", "-").replace("/", "_") if al == "std" else s.replace("-", "+").replace("_", "/"))  # swap alphabet
    if k < .82 and len(s) >= 1: return s[:-1]                                                        # drop a char (length%4!=0)
    if k < .92: return s + r.choice(A)                                                               # add a char
    return noncanon(al)
seen = set()
with open(sys.argv[1], "w") as out:
    while len(seen) < int(sys.argv[2]):
        al = r.choice(["std", "url"])
        s = canon(al)
        k = r.random()
        if k < .45: pass
        elif k < .6: s = noncanon(al)
        else: s = mutate(s, al)
        if (s, al) in seen: continue
        seen.add((s, al)); out.write(json.dumps({"s": s, "alphabet": al}) + "\n")
