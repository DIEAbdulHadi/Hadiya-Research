# Parse each tag (cases.jl on stdin, {"s"}) with one Python library; report whether it accepts the tag.
#   langcodes: Language.get(tag, normalize=False) raises LanguageTagError on a malformed tag (well-formedness).
#   babel: Locale.parse(tag) accepts a tag it can map to CLDR data; it raises on malformed OR unknown, so it is a
#          validity+data check, not pure well-formedness (recorded, not scored against the reference).
import sys, json
which = sys.argv[1]
if which == "langcodes":
    import langcodes
    def f(s):
        langcodes.Language.get(s, normalize=False); return True
elif which == "babel":
    from babel import Locale, UnknownLocaleError
    def f(s):
        Locale.parse(s.replace("-", "_")); return True
else: raise SystemExit("unknown " + which)
for i, l in enumerate(sys.stdin):
    s = json.loads(l)["s"]
    try: rec = {"i": i, "accept": bool(f(s))}
    except Exception as e: rec = {"i": i, "accept": False, "e": f"{type(e).__name__}: {e}"[:120]}
    print(json.dumps(rec, ensure_ascii=False))
