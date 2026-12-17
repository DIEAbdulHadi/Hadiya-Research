# Generate cookie-date strings to stress RFC 6265 section 5.1.1 parsing: valid dates in many layouts and delimiters,
# 1-2 digit time fields, 2/4-digit years, trailing non-digits on numbers (e.g. "09th"), reordered tokens, extra
# garbage tokens, out-of-range fields, leap second ":60", missing components, and odd delimiters. Usage: gen.py OUT N SEED
import random, sys, json
r = random.Random(int(sys.argv[3]))
MON = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
DOW = ["Mon","Tue","Wed","Thu","Fri","Sat","Sun","Monday","Tuesday","Sunday"]
DELIMS = [" ", "-", "/", ", ", " ", ":", ";", "\t", "  ", " (", ") "]  # subset of the RFC delimiter set
def num(v, pad=None, trail=False):
    s = f"{v:0{pad}d}" if pad else str(v)
    if trail and r.random() < .5: s += r.choice(["th", "st", "x", "ABC", "."])
    return s
def time_tok():
    h, m, s = r.choice([r.randint(0,23), r.randint(0,30)]), r.randint(0,70), r.randint(0,70)
    return f"{num(h,r.choice([1,2]))}:{num(m,r.choice([1,2]))}:{num(s,r.choice([1,2]))}"
def year_tok():
    k = r.random()
    if k < .4: return num(r.randint(1970,2099))
    if k < .7: return num(r.randint(0,99), 2)
    if k < .85: return num(r.randint(0,9999))
    return num(r.choice([1600,1601,1602,0,69,70,99,100]))
def dom_tok(): return num(r.randint(0,35), r.choice([None,2]), trail=True)
def build():
    toks = []
    if r.random() < .6: toks.append(r.choice(DOW))
    parts = [("dom", dom_tok()), ("mon", r.choice(MON) + ("" if r.random()<.7 else r.choice(["uary","tember","x"]))),
             ("year", year_tok()), ("time", time_tok())]
    r.shuffle(parts) if r.random() < .25 else None
    for _, v in parts: toks.append(v)
    if r.random() < .3: toks.append(r.choice(["GMT","UTC","+0000","PST","Z"]))
    if r.random() < .15: toks.insert(r.randint(0,len(toks)), r.choice(["x","foo","42","99999","---"]))
    # join with random delimiters
    s = ""
    for i, t in enumerate(toks):
        s += t
        if i < len(toks)-1: s += r.choice(DELIMS)
    return s
seen = set()
with open(sys.argv[1], "w") as out:
    while len(seen) < int(sys.argv[2]):
        s = build()
        if r.random() < .08: s = s.replace(r.choice([":"," "]), "", 1) if (":" in s) else s  # drop a delim -> maybe break
        if s in seen or s == "": continue
        seen.add(s); out.write(json.dumps({"s": s}, ensure_ascii=False) + "\n")
