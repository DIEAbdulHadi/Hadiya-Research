# Make mutated CBOR inputs from well-formed items: each output takes one generated item and applies one to three
# random edits (change a byte, change it to a byte that starts a break, an indefinite or a two-byte head, insert a
# byte, delete a byte, cut the end, repeat a slice). Most results are not well-formed; tools/wellformed.py decides.
# Usage: mutate.py ITEMS OUTFILE COUNT SEED   (writes {"hex", "cat": "mutated"} lines)
import sys, json, random
items = [bytes.fromhex(json.loads(l)["hex"]) for l in open(sys.argv[1])]
out, count, R = open(sys.argv[2], "w"), int(sys.argv[3]), random.Random(int(sys.argv[4]))
SPECIAL = [0xff, 0x1f, 0x3f, 0x5f, 0x7f, 0x9f, 0xbf, 0xdf, 0xf8, 0xf9, 0x18, 0x1c, 0x1d, 0x1e, 0xf4, 0xf5, 0xf6, 0xf7, 0x80, 0xa0, 0xc0, 0x60]
for _ in range(count):
    b = bytearray(R.choice([x for x in R.sample(items, 8) if len(x) < 64] or [items[0]]))
    for _ in range(R.randint(1, 3)):
        op, p = R.randrange(7), R.randrange(len(b)) if b else 0
        if not b: b = bytearray([R.randrange(256)]); continue
        if op == 0: b[p] = R.randrange(256)
        elif op == 1: b[p] = R.choice(SPECIAL)
        elif op == 2: b.insert(p, R.choice(SPECIAL + [R.randrange(256)]))
        elif op == 3 and len(b) > 1: del b[p]
        elif op == 4 and len(b) > 1: del b[R.randrange(1, len(b)):]
        elif op == 5: q = R.randrange(p, len(b) + 1); b[q:q] = b[p:q]
        else: b[p] ^= 1 << R.randrange(8)
    out.write(json.dumps({"hex": bytes(b).hex(), "cat": "mutated"}) + "\n")
