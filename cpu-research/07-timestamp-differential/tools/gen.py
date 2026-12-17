# Generate RFC 3339-like timestamps around the edges.
# Usage: python3 -I gen.py N SEED > out.jsonl
import json, random, sys
N, SEED = int(sys.argv[1]), int(sys.argv[2]); rnd = random.Random(SEED)
def pick(common, edge, p=0.85):
    return rnd.choice(common) if rnd.random() < p else rnd.choice(edge)
for i in range(N):
    y = pick(["%04d" % rnd.randint(1, 9999), "1970", "2000", "2024", "1900", "2100", "2400"], ["0000", "10000", "-0001", "+2024", "202", "20240", "٢٠٢٤"])
    mo = pick(["%02d" % rnd.randint(1, 12), "02"], ["00", "13", "1", "001"])
    d = pick(["%02d" % rnd.randint(1, 28), "29", "30", "31"], ["00", "32", "1"])
    h = pick(["%02d" % rnd.randint(0, 23), "00", "23"], ["24", "25", "1"])
    mi = pick(["%02d" % rnd.randint(0, 59), "59"], ["60", "1"])
    se = pick(["%02d" % rnd.randint(0, 59), "59"], ["60", "61", "1"], 0.9)
    frac = pick(["", "", "." + "".join(rnd.choice("0123456789") for _ in range(rnd.randint(1, 9)))],
                [".", "," + "123", "." + "1" * rnd.randint(10, 15), ".٣", ".1e3"], 0.92)
    off = pick(["Z", "+00:00", "+%02d:%02d" % (rnd.randint(0, 23), rnd.choice([0, 15, 30, 45])), "-%02d:%02d" % (rnd.randint(0, 23), rnd.choice([0, 30])), "-00:00"],
               ["z", "+24:00", "+23:60", "+0530", "+05", "", "+5:30", "UTC", " Z", "+99:99", "-24:00"], 0.88)
    sep = pick(["T"], ["t", " ", "_", "TT", ""], 0.9)
    s = "%s-%s-%sT%s:%s:%s%s%s" % (y, mo, d, h, mi, se, frac, off)
    s = s.replace("T", sep, 1) if sep != "T" else s
    r = rnd.random()
    if r < 0.02: s = s + " "
    elif r < 0.03: s = " " + s
    elif r < 0.04: s = s[:16] + s[19:]          # drop seconds
    elif r < 0.05: s = s + "\n"
    sys.stdout.write(json.dumps({"id": i, "s": s}, ensure_ascii=False) + "\n")
