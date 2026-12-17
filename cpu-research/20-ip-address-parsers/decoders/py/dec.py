# Parse each string (cases.jl on stdin) with Python's ipaddress.ip_address or socket.inet_pton (glibc).
# Prints {"i", "ok", "b": address bytes in hex, "s": the library's text form} or {"i", "ok": false, "e"}.
import sys, json, ipaddress, socket
which = sys.argv[1]
for i, l in enumerate(sys.stdin):
    s = json.loads(l)["s"]
    try:
        if which == "ipaddress":
            a = ipaddress.ip_address(s); rec = {"i": i, "ok": True, "b": a.packed.hex(), "s": str(a)}
        else:
            fam = socket.AF_INET6 if ":" in s else socket.AF_INET
            b = socket.inet_pton(fam, s); rec = {"i": i, "ok": True, "b": b.hex(), "s": socket.inet_ntop(fam, b)}
    except Exception as e: rec = {"i": i, "ok": False, "e": f"{type(e).__name__}: {e}"[:160]}
    print(json.dumps(rec))
