# Score decoders on toml-test's TOML 1.1 cases: valid/*.toml must decode to the .json beside it, invalid/*.toml must fail.
# Usage: score.py TOML_TEST_TESTS_DIR PREFIX lib1 lib2 ...
import sys, os, json, collections
sys.path.insert(0, os.path.dirname(__file__)); import norm
tdir, pre, libs = sys.argv[1], sys.argv[2], sys.argv[3:]
cases = [l.strip() for l in open(os.path.join(tdir, "files-toml-1.1.0")) if l.strip().endswith(".toml")]
res = {k: norm.load(f"{pre}_{k}.jl") for k in libs}
score = collections.Counter(); fails = collections.defaultdict(list)
for c in cases:
    f = os.path.join(tdir, c)
    if c.startswith("valid/"):
        exp = {"ok": True, "v": json.load(open(f[:-5] + ".json", encoding="utf-8"))}
    for k in libs:
        r = res[k].get(f)
        if r is None: fails[k].append((c, "no result")); continue
        if r.get("panic"): fails[k].append((c, "CRASH: " + r["e"][:90])); continue
        if c.startswith("invalid/"):
            if r["ok"]: fails[k].append((c, "accepted invalid"))
            else: score[k] += 1
        elif not r["ok"]: fails[k].append((c, "rejected valid: " + r["e"][:90].replace("\n", " ")))
        elif not norm.agree(r, k, exp, "expected"): fails[k].append((c, "wrong value"))
        else: score[k] += 1
nv = sum(c.startswith("valid/") for c in cases)
print(f"toml-test TOML 1.1 cases: {len(cases)} ({nv} valid, {len(cases) - nv} invalid)")
for k in sorted(libs, key=lambda k: -score[k]): print(f"  {k:20s} {score[k]}/{len(cases)}")
for k in sorted(libs):
    if fails[k]:
        print(f"\n{k} failures ({len(fails[k])}):")
        for n, why in fails[k]: print(f"  {n}: {why}")
