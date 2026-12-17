# Targeted check of fractional seconds: COUNT documents, each with one offset date-time, one local date-time and one
# local time whose fraction has 1 to 15 digits, a third of them starting with zeros. Usage: fracgen.py OUTDIR COUNT SEED
import os, sys, random
out, count, seed = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); R = random.Random(seed)
os.makedirs(out, exist_ok=True)
def frac():
    n = R.randint(1, 15); z = R.randint(1, 3) if R.random() < 0.34 else 0
    return ("0" * z + "".join(R.choice("0123456789") for _ in range(n)))[:15]
for i in range(count):
    doc = f"odt = 1979-05-27T00:59:59.{frac()}{R.choice(['Z', '+05:30', '-08:00'])}\nldt = 2024-02-29T23:00:01.{frac()}\nlt = 07:32:00.{frac()}\n"
    open(os.path.join(out, f"f{seed}_{i:05d}.toml"), "w").write(doc)
