# Count, per decoder and category, how many cases were accepted and refused, and list crashes.
# appendix-a must be accepted; every other category must be refused (trailing-bytes: refused or reported).
# Usage: compare.py CASES PREFIX [LIB ...]
import sys, json, collections
LIBS = ["cbor2", "cbor2-pure", "cbor-x", "cbor", "cborg", "fxamacker", "ciborium", "minicbor", "ruby-cbor"]
cases = [json.loads(l) for l in open(sys.argv[1])]; pre = sys.argv[2]; libs = sys.argv[3:] or LIBS
print(f"{len(cases)} cases: " + ", ".join(f"{k} {v}" for k, v in sorted(collections.Counter(c['cat'] for c in cases).items())))
for k in libs:
    c = collections.Counter()
    for case, r in zip(cases, map(json.loads, open(f"{pre}_{k}.jl"))):
        if "CRASH" in r.get("e", ""): c["CRASH"] += 1
        good = r["ok"] == (case["cat"] == "appendix-a")  # rfc7049-only (f818) must be refused under RFC 8949
        c[f"{case['cat']}: {'accepted' if r['ok'] else 'refused'}{'' if good else ' (wrong)'}"] += 1
    print(f"  {k:11s} " + ", ".join(f"{a} {b}" for a, b in sorted(c.items())))
