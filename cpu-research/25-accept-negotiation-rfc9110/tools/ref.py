# Reference media-type content negotiation, from RFC 9110 section 12.5.1. An Accept header is a comma-separated list
# of media ranges, each with an optional weight (q, default 1). A representation's media type is matched by every
# range that covers it (type/subtype, type/*, */*, with parameters); the MOST SPECIFIC matching range sets the
# type's quality value. Specificity order: an exact type/subtype beats type/*, which beats */*; among equally
# specific ranges, more matching parameters is more specific. A type is acceptable iff that quality value is > 0.
# acceptable(accept, offers) returns a dict offer -> quality for the offers with q > 0, using the most specific
# matching range for each; q is None (type not matched at all -> not acceptable) when no range matches.
import re
def parse_accept(h):
    ranges = []
    for part in h.split(","):
        part = part.strip()
        if part == "": continue
        segs = [s.strip() for s in part.split(";")]
        mr = segs[0]
        if "/" not in mr: continue
        typ, sub = mr.split("/", 1)
        typ, sub = typ.strip().lower(), sub.strip().lower()
        q = 1.0; params = {}
        for seg in segs[1:]:
            if "=" not in seg: continue
            k, v = seg.split("=", 1); k = k.strip().lower(); v = v.strip()
            if k == "q":
                try: q = float(v)
                except ValueError: q = 1.0
                # a qvalue outside 0..1 is invalid; clamp is an implementation choice, so mark it
                q = max(0.0, min(1.0, q))
            else:
                params[k] = v.lower()
        ranges.append((typ, sub, params, q))
    return ranges
def _specificity(typ, sub, params, otyp, osub, oparams):
    if typ != "*" and typ != otyp: return None
    if sub != "*" and sub != osub: return None
    # parameters in the range (other than q) must match the offer's
    for k, v in params.items():
        if oparams.get(k) != v: return None
    score = (0 if typ == "*" else 1, 0 if sub == "*" else 1, len(params))
    return score
def acceptable(h, offers):
    ranges = parse_accept(h)
    out = {}
    for off in offers:
        otyp, osub = off.split("/", 1); otyp, osub = otyp.lower(), osub.lower()
        best = None  # (specificity, q)
        for (typ, sub, params, q) in ranges:
            sc = _specificity(typ, sub, params, otyp, osub, {})
            if sc is None: continue
            if best is None or sc > best[0]: best = (sc, q)
        if best is not None and best[1] > 0: out[off] = best[1]
    return out

# RFC 9110 12.4.2 qvalue grammar: ( "0" [ "." 0*3DIGIT ] ) / ( "1" [ "." 0*3("0") ] ). valid_header(h) is True when
# every q present is a valid qvalue (so negotiation is unambiguous and a difference from the reference is a real bug).
import re as _re
_QV = _re.compile(r'^(0(\.[0-9]{0,3})?|1(\.0{0,3})?)$')
def valid_q(v): return bool(_QV.match(v))
def valid_header(h):
    for part in h.split(","):
        part = part.strip()
        if part == "": continue
        if "/" not in part.split(";")[0]: return False
        for seg in part.split(";")[1:]:
            if "=" in seg:
                k, v = seg.split("=", 1)
                if k.strip().lower() == "q" and not valid_q(v.strip()): return False
    return True
