# Score Structured Field parsers on the official test suite.
# Usage: python3 -I score.py cases.jsonl name=out.jsonl ...
# Parsing: a must_fail test passes only on failure; a can_fail test passes on failure or the right value;
# any other test passes on the expected value. Decimals are compared as decimals ("2.50" == 2.5), and
# kept apart from integers, except for libraries whose language has one number type (marked loose=).
# Round trip: where parsing succeeded and the test has a valid outcome, the library's own
# serialisation of what it parsed must equal `canonical` (or `raw` when there is no canonical form).
import json, sys, collections
from decimal import Decimal
def load(s): return json.loads(s, parse_float=Decimal)
def norm(v, loose):
    if isinstance(v, bool) or v is None or isinstance(v, str): return v
    if isinstance(v, dict) and "__decimal" in v: v = Decimal(v["__decimal"])
    if isinstance(v, (int, Decimal)):
        d = Decimal(v).normalize() if v != 0 else Decimal(0)
        if loose: return ("num", str(d))
        return ("dec" if isinstance(v, Decimal) else "int", str(d))
    if isinstance(v, list): return tuple(norm(x, loose) for x in v)
    if isinstance(v, dict): return tuple(sorted((k, norm(x, loose)) for k, x in v.items()))
    return v
cases = {c["id"]: c for c in map(load, open(sys.argv[1]))}
fails = {}
for arg in sys.argv[2:]:
    loose = arg.startswith("loose=")
    name, f = arg.split("=", 1)[-1].split("=", 1) if loose else arg.split("=", 1)
    out = {o["id"]: o for o in map(load, open(f))}
    ok = 0; bad = []; rt_ok = rt_n = 0; rt_bad = []
    for i, c in cases.items():
        o = out[i]; failed = "value" not in o
        if c["must_fail"]: good = failed
        elif failed: good = c["can_fail"]
        else: good = norm(o["value"], loose) == norm(c["expected"], loose)
        ok += good
        if not good: bad.append(i)
        if not c["must_fail"] and not failed and good:
            want = c.get("canonical", c["raw"])
            want = want[0] if want else ""
            rt_n += 1
            # An empty List or Dictionary is "not serialised"; raising for it counts as the empty form.
            if o.get("ser") == want or (want == "" and "ser_error" in o): rt_ok += 1
            else: rt_bad.append(i)
    fails[name] = {"parse": bad, "roundtrip": rt_bad}
    print("%-22s parsing %4d / %d   round trip %4d / %d" % (name, ok, len(cases), rt_ok, rt_n))
json.dump(fails, open("failures.json", "w"))
