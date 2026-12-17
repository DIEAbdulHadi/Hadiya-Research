# Parse each media type (cases.jl on stdin, {"s"}) with one Python parser. Prints {"i","ok":true,"t","st","p"} or
# {"i","ok":false,"e"}. None of these raise on bad input; "ok" is false only when the result has no type/subtype.
# email-message: email.message.Message get_content_type() and get_params() (the compat32 policy).
# email-policy: email.policy.default's header registry (ContentTypeHeader); ok is false when it records a defect.
# werkzeug: werkzeug.http.parse_options_header (Flask).   django: django.utils.http.parse_header_parameters.
# requests: requests.utils._parse_content_type_header (used for the response encoding).
import sys, json
which = sys.argv[1]
def split(t):
    if t is None or "/" not in t: return None, None
    a, b = t.split("/", 1); return a, b
if which == "email-message":
    import email.message
    def f(s):
        m = email.message.Message(); m["Content-Type"] = s
        ct = m.get("Content-Type"); ps = m.get_params(header="content-type") or []
        t = m.get_content_type()
        # get_content_type() falls back to text/plain when the header is not a valid type/subtype
        raw = (ps[0][0] if ps else "").strip().lower()
        if raw.count("/") != 1: return {"ok": False, "e": "no type/subtype, fell back to " + t}
        return {"ok": True, "t": t.split("/")[0], "st": t.split("/")[1], "p": [[k.lower(), email.utils.collapse_rfc2231_value(v)] for k, v in ps[1:]]}
    import email.utils
elif which == "email-policy":
    import email.policy
    def f(s):
        h = email.policy.default.header_factory("content-type", s)
        if h.defects: return {"ok": False, "e": "; ".join(type(d).__name__ for d in h.defects)[:160]}
        return {"ok": True, "t": h.maintype, "st": h.subtype, "p": [[k, v] for k, v in h.params.items()]}
elif which == "werkzeug":
    from werkzeug.http import parse_options_header
    def f(s):
        v, o = parse_options_header(s); t, st = split(v)
        if t is None: return {"ok": False, "e": "value " + repr(v)[:100]}
        return {"ok": True, "t": t, "st": st, "p": [[k, x] for k, x in o.items()]}
elif which == "django":
    from django.utils.http import parse_header_parameters
    def f(s):
        v, o = parse_header_parameters(s); t, st = split(v)
        if t is None: return {"ok": False, "e": "value " + repr(v)[:100]}
        return {"ok": True, "t": t, "st": st, "p": [[k, x] for k, x in o.items()]}
elif which == "requests":
    from requests.utils import _parse_content_type_header
    def f(s):
        v, o = _parse_content_type_header(s); t, st = split(v)
        if t is None: return {"ok": False, "e": "value " + repr(v)[:100]}
        return {"ok": True, "t": t, "st": st, "p": [[k, x] for k, x in o.items()]}
else: raise SystemExit("unknown " + which)
for i, l in enumerate(sys.stdin):
    s = json.loads(l)["s"]
    try: rec = f(s)
    except Exception as e: rec = {"ok": False, "e": f"{type(e).__name__}: {e}"[:160]}
    rec["i"] = i; print(json.dumps(rec, ensure_ascii=False))
