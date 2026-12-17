# Generate random well-formed CBOR items (nested definite and indefinite arrays and maps, tags, indefinite strings,
# integers in every head size, floats, simple values) to check that a decoder consumes exactly one whole item.
# Usage: genitems.py OUTFILE COUNT SEED   (writes {"hex", "cat": "well-formed"} lines)
import sys, random, json, struct
out, count, seed = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); R = random.Random(seed)
def head(mt, n, size=None):
    if size is None: size = 0 if n < 24 else 1 if n < 256 else 2 if n < 65536 else 4 if n < 2**32 else 8
    if size == 0: return bytes([mt << 5 | n])
    ai = {1: 24, 2: 25, 4: 26, 8: 27}[size]
    return bytes([mt << 5 | ai]) + n.to_bytes(size, "big")
def item(d):
    k = R.random() if d < 6 else R.random() * 0.55
    if k < 0.12: return head(0, R.choice([0, 5, 23, 24, 255, 256, 65535, 65536, 2**32, 2**64 - 1]))
    if k < 0.2: return head(1, R.choice([0, 23, 24, 1000, 2**63]))
    if k < 0.28: b = bytes(R.randrange(256) for _ in range(R.randint(0, 5))); return head(2, len(b)) + b
    if k < 0.36: t = "".join(R.choice("ab€😀") for _ in range(R.randint(0, 4))).encode(); return head(3, len(t)) + t
    if k < 0.40: return b"\x5f" + b"".join(head(2, 1) + b"x" for _ in range(R.randint(0, 3))) + b"\xff"
    if k < 0.44: return b"\x7f" + b"".join(head(3, 1) + b"y" for _ in range(R.randint(0, 3))) + b"\xff"
    if k < 0.50: return R.choice([b"\xf4", b"\xf5", b"\xf6", b"\xf7", b"\xf0", b"\xf8\x20", b"\xf8\xff", b"\xf9\x3c\x00", b"\xfa" + struct.pack(">f", 1.5), b"\xfb" + struct.pack(">d", -2.25)])
    if k < 0.55: return head(6, R.choice([0, 1, 24, 1000, 2**40])) + item(d + 1)
    n = R.randint(0, 4)
    if k < 0.70: return head(4, n) + b"".join(item(d + 1) for _ in range(n))
    if k < 0.80: return b"\x9f" + b"".join(item(d + 1) for _ in range(n)) + b"\xff"
    if k < 0.90: return head(5, n) + b"".join(item(d + 1) + item(d + 1) for _ in range(n))
    return b"\xbf" + b"".join(item(d + 1) + item(d + 1) for _ in range(n)) + b"\xff"
with open(out, "w") as f:
    for _ in range(count): f.write(json.dumps({"hex": item(0).hex(), "cat": "appendix-a", "note": "generated well-formed"}) + "\n")
