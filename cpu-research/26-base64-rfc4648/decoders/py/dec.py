# Decode each {"s","alphabet"} (cases.jl on stdin) with Python's base64 for the given alphabet, validate=True.
# Prints {"i","ok":true,"hex":...} or {"i","ok":false,"e":...}. validate=True rejects non-alphabet characters but
# (by design) not non-canonical trailing bits.
import sys, json, base64, binascii
for i, l in enumerate(sys.stdin):
    d = json.loads(l); s = d["s"]; al = d["alphabet"]
    try:
        raw = base64.b64decode(s, altchars=(b"-_" if al == "url" else None), validate=True)
        rec = {"i": i, "ok": True, "hex": raw.hex()}
    except (binascii.Error, ValueError) as e:
        rec = {"i": i, "ok": False, "e": type(e).__name__}
    print(json.dumps(rec))
