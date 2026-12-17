# Usage: TZ=UTC python3 -I dec.py < cases.jsonl > out.jsonl   (http_sfv)
# Parses the field lines (joined with ", " as RFC 9651 section 4.2 says) and writes the result in
# the test suite's JSON form, plus the library's serialisation of what it parsed.
import base64, json, os, sys
from datetime import datetime, timezone
from decimal import Decimal
sys.path.insert(0, os.environ.get("HTTP_SFV_SRC") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
from http_sfv import Item, List, Dictionary, InnerList, Token, DisplayString
def bare(v):
    if isinstance(v, bool): return v
    if isinstance(v, bytes): return {"__type": "binary", "value": base64.b32encode(v).decode()}
    if isinstance(v, Token): return {"__type": "token", "value": str(v)}
    if isinstance(v, DisplayString): return {"__type": "displaystring", "value": str(v)}
    if isinstance(v, datetime):
        if v.tzinfo is None: v = v.replace(tzinfo=timezone.utc)
        return {"__type": "date", "value": int(v.timestamp())}
    if isinstance(v, Decimal): return {"__decimal": str(v)}
    return v
def params(p): return [[k, bare(v)] for k, v in p.items()]
def member(m):
    if isinstance(m, InnerList): return [[[bare(i.value), params(i.params)] for i in m], params(m.params)]
    return [bare(m.value), params(m.params)]
for line in sys.stdin:
    c = json.loads(line); r = {"id": c["id"]}
    raw = ", ".join(c["raw"]).encode("utf-8")
    try:
        if c["type"] == "item": s = Item(); s.parse(raw); r["value"] = member(s)
        elif c["type"] == "list": s = List(); s.parse(raw); r["value"] = [member(m) for m in s]
        else: s = Dictionary(); s.parse(raw); r["value"] = [[k, member(m)] for k, m in s.items()]
        try: r["ser"] = str(s)
        except Exception as e: r["ser_error"] = type(e).__name__
    except Exception as e:
        r["fail"] = type(e).__name__ + ": " + str(e)[:60]
    sys.stdout.write(json.dumps(r, ensure_ascii=False) + "\n")
