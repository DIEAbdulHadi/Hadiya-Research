# For one fixed library, count the documents whose result changed between two runs and whether each change moved it
# to the answer most of the other libraries give, or away from it. Usage: beforeafter.py BEFORE_PREFIX AFTER_PREFIX LIB
import sys, os, collections
sys.path.insert(0, os.path.dirname(__file__)); import norm
bp, ap, lib = sys.argv[1:4]
ALL = ["tomli", "tomlkit", "rtoml", "js-toml", "toml-eslint-parser", "smol-toml", "burntsushi", "go-toml", "rust-toml", "tomlc17"]
others = [k for k in ALL if k != lib]
after = {k: norm.load(f"{ap}_{k}.jl") for k in ALL}; before = norm.load(f"{bp}_{lib}.jl")
c = collections.Counter(); need = len(others) // 2 + 1
for f, ra in after[lib].items():
    rb = before[f]
    if norm.key(ra, lib) == norm.key(rb, lib): continue
    na = sum(norm.agree(ra, lib, after[o][f], o) for o in others); nb = sum(norm.agree(rb, lib, after[o][f], o) for o in others)
    c["to the majority" if na >= need and nb < need else "away from the majority" if nb >= need and na < need else "no clear majority"] += 1
print(f"{lib}: {sum(c.values())} documents changed: " + ", ".join(f"{v} {k}" for k, v in sorted(c.items())))
