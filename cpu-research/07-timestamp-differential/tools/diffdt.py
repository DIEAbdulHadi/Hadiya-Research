# Compare each parser with the reference RFC 3339 parser.
# Usage: python3 -I diffdt.py cases.jsonl outdir
import json, os, sys, collections, re
cases = {json.loads(l)["id"]: json.loads(l)["s"] for l in open(sys.argv[1])}
d = sys.argv[2]
ref = {json.loads(l)["id"]: json.loads(l) for l in open(os.path.join(d, "ref.jsonl"))}
def why(s, r):
    # coarse reason a string is invalid (or special) under RFC 3339
    if r["ok"]:
        f = r.get("flags", [])
        return "valid:" + (",".join(f) if f else "plain")
    reasons = []
    if s != s.strip(): reasons.append("whitespace")
    m = re.match(r"\A(.{4})-(\d{2})-(\d{2})(.)(\d{2}):(\d{2}):(\d{2})", s)
    if not m: reasons.append("shape")
    else:
        y, mo, dd, sep, h, mi, se = m.groups()
        if sep not in "Tt": reasons.append("separator %r" % sep)
        if not y.isdigit() or not y.isascii(): reasons.append("year")
        elif mo.isdigit() and dd.isdigit() and 1 <= int(mo) <= 12:
            sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
            import ref  # proleptic Gregorian, year 0000 is a leap year
            if int(dd) == 0 or int(dd) > ref.days_in(int(y), int(mo)): reasons.append("day out of range")
        if mo.isdigit() and not 1 <= int(mo) <= 12: reasons.append("month out of range")
        if h.isdigit() and int(h) > 23: reasons.append("hour > 23")
        if mi.isdigit() and int(mi) > 59: reasons.append("minute > 59")
        if se.isdigit() and int(se) > 60: reasons.append("second > 60")
        rest = s[19:]
        if re.match(r"\A[.,]\Z|\A\.[A-Za-z+-]|\A,", rest): reasons.append("bad fraction")
        mo2 = re.search(r"([+-])(\d\d):?(\d\d)?\Z", s)
        if re.search(r"[+-]\d{4}\Z", s): reasons.append("offset without colon")
        elif re.search(r"[+-]\d{2}\Z", s): reasons.append("offset hours only")
        elif mo2 and mo2.group(3) and (int(mo2.group(2)) > 23 or int(mo2.group(3)) > 59): reasons.append("offset out of range")
        if not re.search(r"([Zz]|[+-]\d\d:?\d\d|[+-]\d\d)\Z", s.strip()): reasons.append("no offset")
    return "invalid:" + (",".join(reasons) if reasons else "other")
for f in sorted(os.listdir(d)):
    if not f.endswith(".jsonl") or f == "ref.jsonl": continue
    n = f[:-6]; c = collections.Counter(); ex = {}
    for l in open(os.path.join(d, f)):
        o = json.loads(l); i = o["id"]; r = ref[i]; s = cases[i]
        if "err" in o: k = "CRASH " + o["err"]
        elif o["ok"] and not r["ok"]: k = "accepts " + why(s, r)
        elif r["ok"] and not o["ok"]: k = "refuses " + why(s, r)
        elif r["ok"] and o.get("naive"): k = "naive result " + why(s, r)
        elif r["ok"] and o["ns"] != r["ns"]:
            dn = abs(int(o["ns"]) - int(r["ns"]))
            if dn < 1000 and n in ("ciso8601", "dateutil", "fromisoformat"):
                k = "precision: microseconds only " + why(s, r)
            elif dn < 1000000000 and "more-than-9-fraction-digits" in why(s, r):
                k = "precision: rounds past 9 digits " + why(s, r)
            else:
                k = "different instant " + why(s, r)
        elif r["ok"] and n != "jiff" and o.get("off") != r["off"]: k = "different offset " + why(s, r)
        else: continue
        c[k] += 1; ex.setdefault(k, s)
    print("==", n, sum(c.values()))
    for k, v in c.most_common(): print("   %6d  %-60s %r" % (v, k[:60], ex[k]))
