# Generate query strings and the name/value pairs that the WHATWG URL Standard's application/x-www-form-urlencoded
# parser gives: split on "&", drop empty parts, split each at its first "=", turn "+" into a space, percent-decode
# (a "%" not followed by two hex digits stays as it is), then UTF-8 decode with U+FFFD for invalid bytes.
# Category "ascii-valid": every "%" is a valid escape of valid UTF-8 and no part is empty-named in a strange way;
# "invalid-escape": a "%" that is not followed by two hex digits; "invalid-utf8": escapes that decode to invalid UTF-8.
# Usage: gen.py OUTFILE COUNT SEED
import sys, random, json, re
out, count, seed = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); R = random.Random(seed)
TOK = ["a", "b", "x", "1", "=", "=", "&", "&", "+", " ", "%20", "%2B", "%26", "%3D", "%25", "%C3%A9", "%F0%9F%98%80",
       "é", "😀", ";", "?", "/", "[", "]", ".", "~", "-", "_", "*", "'", "%41", "%7e", "%7E", "%00", "%0A", "\t", "%EF%BB%BF"]
BAD_ESC = ["%", "%2", "%zz", "%G1", "%%", "%2%41", "%u0041", "%+1"]
BAD_UTF8 = ["%E9", "%C3", "%FF", "%ED%A0%80", "%C0%AF", "%F4%90%80%80", "%E2%82", "%80"]
def parse(q):
    pairs = []
    for part in q.encode("utf-8").split(b"&"):
        if not part: continue
        n, _, v = part.partition(b"=")
        def dec(b):
            b = b.replace(b"+", b" "); o = bytearray(); i = 0
            while i < len(b):
                if b[i:i+1] == b"%" and i + 2 < len(b) + 0 and re.fullmatch(rb"[0-9A-Fa-f]{2}", b[i+1:i+3] or b""):
                    o.append(int(b[i+1:i+3], 16)); i += 3
                else: o.append(b[i]); i += 1
            return bytes(o).decode("utf-8", errors="replace")
        pairs.append([dec(n), dec(v)])
    return pairs
for _ in range(count):
    toks = [R.choice(TOK) for _ in range(R.randint(1, 10))]; cat = "valid"
    r = R.random()
    if r < 0.2: toks.insert(R.randrange(len(toks) + 1), R.choice(BAD_ESC)); cat = "invalid-escape"
    elif r < 0.4: toks.insert(R.randrange(len(toks) + 1), R.choice(BAD_UTF8)); cat = "invalid-utf8"
    q = "".join(toks)
    if cat == "valid" and re.search(r"%(?![0-9A-Fa-f]{2})", q): cat = "invalid-escape"
    print(json.dumps({"q": q, "cat": cat, "pairs": parse(q)}, ensure_ascii=False), file=open(out, "a"))
