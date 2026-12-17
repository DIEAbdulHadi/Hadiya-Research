# Score each library's "accepts as well-formed" against the RFC 5646 well-formedness reference (tools/ref.py), on
# cases.jl. For go-xtext accept = parsed OR a ValueError (well-formed but unregistered); for language-tags accept =
# .valid() (its validity check, which should still reject a malformed tag). Prints a row per library:
# right / accepts-malformed / rejects-well-formed. Usage: score.py CASES PREFIX LIB...
import sys, json, os, collections
sys.path.insert(0, os.path.dirname(__file__)); import ref
args = sys.argv[1:]
cases = [json.loads(l)["s"] for l in open(args[0], encoding="utf-8")]
wf = [ref.well_formed(s) for s in cases]
print(f"{'library':22} {'right':>7} {'accepts malformed':>18} {'rejects well-formed':>20}")
for lib in args[2:]:
    rs = [json.loads(l) for l in open(f"{args[1]}_{lib}.jl", encoding="utf-8")]
    am = rwf = right = 0
    for w, r in zip(wf, rs):
        a = bool(r.get("accept"))
        if a == w: right += 1
        elif a and not w: am += 1
        else: rwf += 1
    print(f"{lib:22} {right:>7} {am:>18} {rwf:>20}")
