# For each {h, offers} (cases.jl on stdin), report each offer's quality value with a Python negotiation library.
#   webob: create_accept_header(h).acceptable_offers(offers) -> [(offer, q), ...] (its own precedence).
#   werkzeug: parse_accept_header(h, MIMEAccept).quality(offer) for each offer.
# Prints {"i","ok":true,"q":{offer: qvalue}} for offers with q>0 (webob) / q(offer) (werkzeug).
import sys, json
which = sys.argv[1]
if which == "webob":
    from webob.acceptparse import create_accept_header
    def f(h, offers):
        acc = create_accept_header(h)
        return {o: q for o, q in acc.acceptable_offers(offers)}
elif which == "werkzeug":
    from werkzeug.http import parse_accept_header
    from werkzeug.datastructures import MIMEAccept
    def f(h, offers):
        a = parse_accept_header(h, MIMEAccept)
        d = {}
        for o in offers:
            q = a.quality(o)
            if q and q > 0: d[o] = q
        return d
else: raise SystemExit("unknown " + which)
for i, l in enumerate(sys.stdin):
    c = json.loads(l)
    try: rec = {"i": i, "ok": True, "q": f(c["h"], c["offers"])}
    except Exception as e: rec = {"i": i, "ok": False, "e": f"{type(e).__name__}: {e}"[:120]}
    print(json.dumps(rec, ensure_ascii=False))
