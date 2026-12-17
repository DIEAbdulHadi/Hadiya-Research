# Score base64 decoders against the strict RFC 4648 reference (tools/ref.py) on cases.jl. For each decoder and the
# alphabet it is for: on inputs the reference accepts (canonical), count accept-with-same-bytes (right), reject, and
# wrong-bytes; on inputs the reference rejects, count reject (right) and accept. Usage: score.py CASES PREFIX
# then LIB:alphabet ... (e.g. go-std-strict:std rust-url-strict:url python:both)
import json, sys, os
sys.path.insert(0, os.path.dirname(__file__)); import ref
cases = [json.loads(l) for l in open(sys.argv[1], encoding="utf-8")]
refd = [ref.decode(c["s"], c["alphabet"]) for c in cases]
print(f"{'decoder':22} {'canon ok':>9} {'canon rej':>10} {'WRONG BYTES':>12} {'noncanon rej':>13} {'noncanon acc':>13}")
for spec in sys.argv[2:]:
    lib, al = spec.split(":")
    rs = [json.loads(l) for l in open(f"g1_{lib}.jl", encoding="utf-8")]
    cok = crej = wrong = nrej = nacc = 0
    for c, rd, r in zip(cases, refd, rs):
        if al != "both" and c["alphabet"] != al: continue
        if rd is not None:
            if r.get("ok") and r.get("hex") == rd.hex(): cok += 1
            elif r.get("ok"): wrong += 1
            else: crej += 1
        else:
            if r.get("ok"): nacc += 1
            else: nrej += 1
    print(f"{lib:22} {cok:>9} {crej:>10} {wrong:>12} {nrej:>13} {nacc:>13}")
