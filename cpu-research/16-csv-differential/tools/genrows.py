# Generate random tables (lists of rows of strings) for the writer round trip. Usage: genrows.py OUTDIR COUNT SEED
import sys, os, random, json
out, count, seed = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); R = random.Random(seed); os.makedirs(out, exist_ok=True)
CH = list("abc019 ,;\"'#\t") + ["\r", "\n", "\r\n", " ", "é", "😀", " ", "\u0085", "\u000b", "\u000c", "\x00", "=", "-", "+", "@"]
def s(): return "".join(R.choice(CH) for _ in range(R.choice([0, 0, 1, 1, 2, 3, 5])))
for n in range(count):
    nf = R.randint(1, 4); rows = [[s() for _ in range(nf if R.random() < 0.8 else R.randint(1, 4))] for _ in range(R.randint(1, 4))]
    json.dump(rows, open(f"{out}/t{n:06d}.json", "w", encoding="utf-8"), ensure_ascii=False)
