# Generate version strings and pairs for differential testing.
# Usage: python3 -I gen.py N_PARSE N_CMP SEED > out.jsonl
import json, random, sys
NP, NC, SEED = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
rnd = random.Random(SEED)
NUMS = ["0", "1", "2", "9", "10", "11", "01", "00", "007", "99", "100", "999999", "9007199254740991",
        "9007199254740992", "9007199254740993", "18446744073709551615", "18446744073709551616",
        "2147483647", "2147483648", "4294967295", "4294967296", "-1", "+1", "1e3", "٣", "1_0", ""]
IDS = ["alpha", "beta", "rc", "a", "A", "Z", "z", "-", "--", "-1", "1-", "0a", "a0", "x-y", "0", "1", "2",
       "10", "11", "01", "00", "0-0", "9007199254740993", "18446744073709551616", "a.b", "", "é", "a_b",
       "x" * 40, "SNAPSHOT", "rc1", "rc10", "rc2", "1a", "a1", "B", "b"]

def core():
    k = rnd.random()
    if k < 0.8:
        return ".".join(rnd.choice(NUMS[:12]) if rnd.random() < 0.85 else rnd.choice(NUMS) for _ in range(3))
    return ".".join(rnd.choice(NUMS) for _ in range(rnd.choice([1, 2, 3, 4])))

def ids(pool):
    return ".".join(rnd.choice(pool) for _ in range(rnd.randint(1, 4)))

def version():
    v = core()
    if rnd.random() < 0.55:
        v += "-" + ids(IDS)
    if rnd.random() < 0.3:
        v += "+" + ids(IDS + ["001", "sha.5114f85", "build", "20130313144700"])
    r = rnd.random()
    if r < 0.04: v = "v" + v
    elif r < 0.06: v = "=" + v
    elif r < 0.08: v = " " + v
    elif r < 0.10: v = v + " "
    elif r < 0.12: v = v + "\n"
    elif r < 0.14: v = v.replace(".", "..", 1)
    elif r < 0.16: v = v + "+"
    elif r < 0.18: v = v + "-"
    return v

def valid_like():
    # mostly valid versions, for precedence tests
    v = ".".join(rnd.choice(["0", "1", "2", "10", "11"]) for _ in range(3))
    if rnd.random() < 0.7:
        v += "-" + ".".join(rnd.choice(["alpha", "beta", "rc", "a", "A", "-", "--", "-1", "1-", "0a", "a0",
                                         "0", "1", "2", "10", "11", "9007199254740993", "18446744073709551616",
                                         "rc1", "rc10", "rc2", "1a", "B", "b", "x-y"]) for _ in range(rnd.randint(1, 4)))
    if rnd.random() < 0.3:
        v += "+" + rnd.choice(["001", "a", "b.c", "sha.5114f85"])
    return v

i = 0
for _ in range(NP):
    sys.stdout.write(json.dumps({"id": i, "op": "parse", "v": version()}) + "\n"); i += 1
for _ in range(NC):
    a = valid_like(); b = valid_like() if rnd.random() < 0.7 else a.split("+")[0] + rnd.choice(["", "+x", ".1", ".a", "-0"])
    sys.stdout.write(json.dumps({"id": i, "op": "cmp", "a": a, "b": b}) + "\n"); i += 1
