# Expand each case (cases.jl on stdin: {"t", "v"}) with one Python library: uritemplate (python-hyper) or uri-template.
# Prints {"i", "ok", "s"} or {"i", "ok": false, "e"}.
import sys, json
which = sys.argv[1]
if which == "uritemplate":
    from uritemplate import URITemplate
    f = lambda t, v: URITemplate(t).expand(v)
else:
    import uri_template
    def f(t, v):
        r = uri_template.expand(t, **v)
        if r is None: raise ValueError("expand returned None (invalid template)")
        return r
for i, l in enumerate(sys.stdin):
    c = json.loads(l)
    try: rec = {"i": i, "ok": True, "s": str(f(c["t"], c["v"]))}
    except Exception as e: rec = {"i": i, "ok": False, "e": f"{type(e).__name__}: {e}"[:160]}
    print(json.dumps(rec, ensure_ascii=False))
