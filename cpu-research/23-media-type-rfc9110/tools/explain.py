# Name the cause of each difference from the reference by trying known readings one at a time: each reading is a
# change to the reference; the first one that reproduces the library's result names the difference.
# Usage: explain.py CASES PREFIX LIB [--show N]
import sys, json, os, collections, re
sys.path.insert(0, os.path.dirname(__file__)); import ref
TSPECIAL = set('()<>@,;:\\"/[]?=')
def reparse(s, **kw):
    """The reference grammar with one reading changed."""
    saved = dict(ref.__dict__)
    try:
        if kw.get("msie"):  # Go, Django: a backslash before a non-tspecial stays a backslash
            pass
        return ref.parse(s)
    finally: ref.__dict__.update(saved)
def unescape_msie(raw):
    out, i = "", 0
    while i < len(raw):
        if raw[i] == "\\" and i + 1 < len(raw) and raw[i + 1] in TSPECIAL: out += raw[i + 1]; i += 2
        else: out += raw[i]; i += 1
    return out
def unescape_none(raw): return raw
def unescape_quote_backslash(raw): return raw.replace("\\\\", "\\").replace('\\"', '"')
def raw_values(s):
    """(name, raw text between the quotes or the token) for each parameter of a valid s, in order."""
    out = []
    for m in re.finditer(r';[ \t]*([^=;\s]+)=("((?:[^"\\]|\\.)*)"|[^;\s]*)', s):
        out.append((m.group(1).lower(), m.group(3) if m.group(3) is not None else m.group(2), m.group(3) is not None))
    return out
def norm(r): return (r["t"].lower(), (r["st"] or "").lower(), {k.lower(): v for k, v in r["p"]})
READINGS = {
    "backslash kept unless before a tspecial (MSIE paths; Go, Django)": lambda s, m: {k: (unescape_msie(v) if q else v) for k, v, q in raw_values(s)},
    "quoted pairs not unescaped": lambda s, m: {k: v for k, v, q in raw_values(s)},
    "only \\\\ and \\\" unescaped (cgi.parse_header)": lambda s, m: {k: (unescape_quote_backslash(v) if q else v) for k, v, q in raw_values(s)},
    "quotes and spaces stripped, nothing unescaped (requests)": lambda s, m: {k: v.strip(" \"'") for k, v, q in raw_values(s)},
}
def explain(s, r):
    m = ref.parse(s)
    if r.get("ok"):
        got = norm(r)
        if got[:2] != (m[0], m[1]): return "type or subtype differs"
        for name, f in READINGS.items():
            try:
                if f(s, m) == got[2]: return name
            except Exception: pass
        if any(k == "" for k in got[2]) and {k: v for k, v in got[2].items() if k} == dict(m[2]): return "empty parameter reported as name \"\""
        return "OTHER wrong"
    body = s.strip(" \t")
    if re.search(r";[ \t]*;|;[ \t]*$", body): return "refuses an empty parameter (\";;\" or a trailing \";\", allowed since RFC 9110)"
    if "\t" in s: return "refuses a tab (OWS)"
    if re.match(r"[ \t]", s) or re.search(r"[ \t]$", s): return "refuses leading or trailing whitespace"
    if re.search(r"[ \t];", body): return "refuses whitespace before \";\""
    if not (m[0][:1].isalnum() and m[1][:1].isalnum()): return "refuses a type or subtype not starting with a letter or digit (RFC 6838 names)"
    if any(any(ord(c) > 0x7F for c in v) for _, v in m[2]): return "refuses obs-text (0x80-0xFF) in a value"
    return "OTHER refused"
args = [a for a in sys.argv[1:] if not a.startswith("--")]
show = int(sys.argv[sys.argv.index("--show") + 1]) if "--show" in sys.argv else 0
if show: args = args[:3]
cases = [json.loads(l)["s"] for l in open(args[0], encoding="utf-8")]
rs = [json.loads(l) for l in open(f"{args[1]}_{args[2]}.jl", encoding="utf-8")]
c = collections.Counter(); ex = {}
for s, r in zip(cases, rs):
    m = ref.parse(s)
    if m is None or ref.has_dup(m) or ref.has_ext(m): continue
    if r.get("ok") and norm(r) == (m[0], m[1], dict(m[2])): continue
    k = explain(s, r); c[k] += 1; ex.setdefault(k, []).append((s, r))
print(f"== {args[2]}")
for k, v in c.most_common():
    print(f"{v:7}  {k}")
    for s, r in sorted(ex[k], key=lambda x: len(x[0]))[:show]:
        print("           ", repr(s)[:70], "->", (json.dumps([r.get("t"), r.get("st"), r.get("p")], ensure_ascii=True) if r.get("ok") else r["e"])[:90])
