# Sort undici's Blob type results against the reference "extract a MIME type" into: match; only case differs (the
# Blob constructor lowercases the type, a difference undici's own WPT expectations already list); Blob empties the
# type because it holds a character outside U+0020-U+007E (also listed there); and other.
# Usage: classify_undici.py CASES RESULTS... [--show N]
import json, sys, collections, os
sys.path.insert(0, os.path.dirname(__file__)); import ref
args = [a for a in sys.argv[1:] if not a.startswith("--")]
show = int(sys.argv[sys.argv.index("--show") + 1]) if "--show" in sys.argv else 0
if show: args = [a for a in args if a != str(show)]
cs = [json.loads(l)["s"] for l in open(args[0], encoding="utf-8")]
for f in args[1:]:
    rs = [json.loads(l) for l in open(f, encoding="utf-8")]
    c = collections.Counter(); ex = []
    for s, r in zip(cs, rs):
        w = ref.extract(s); g = r.get("s") if r.get("ok") else "THREW"
        if g == w or (w is None and g == ""): k = "match"
        elif isinstance(w, str) and w.lower() == g: k = "case only (listed)"
        elif isinstance(w, str) and any(ord(ch) > 0x7E or ord(ch) < 0x20 for ch in w) and g == "": k = "Blob empties type (listed)"
        else: k = "other"; ex.append((s, w, g))
        c[k] += 1
    print(os.path.basename(f), dict(sorted(c.items())))
    for s, w, g in ex[:show]: print("   ", repr(s)[:70], "| ref", repr(w)[:45], "| got", repr(g)[:45])
