# Reference URI Template expander written from RFC 6570 (section 2 for the syntax, section 3 and appendix A for
# expansion). expand(template, variables) returns the expansion, or raises TemplateError for a template that is not
# valid. Values are str, list of str, or dict of str to str; None, an empty list and an empty dict are undefined.
# Numbers and booleans are not RFC 6570 types; the test suites use numbers, which are expanded as their decimal text.
import re, itertools
class TemplateError(Exception): pass
FLAGS = set()  # deviations used only by tools/explain.py to name a difference; empty means RFC 6570
UNRESERVED = set("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-._~")
RESERVED = set(":/?#[]@!$&'()*+,;=")
HEX = "0123456789ABCDEFabcdef"
OPS = {  # operator: first, sep, named, ifemp, allow reserved
    "": ("", ",", False, "", False), "+": ("", ",", False, "", True), ".": (".", ".", False, "", False),
    "/": ("/", "/", False, "", False), ";": (";", ";", True, "", False), "?": ("?", "&", True, "=", False),
    "&": ("&", "&", True, "=", False), "#": ("#", ",", False, "", True)}
def pct(ch): return "".join("%%%02X" % b for b in ch.encode("utf-8"))
def encode(s, allow_reserved):
    out, i = [], 0
    while i < len(s):
        c = s[i]
        if allow_reserved and c == "%" and i + 2 < len(s) + 0 and len(s) > i + 2 and s[i + 1] in HEX and s[i + 2] in HEX:
            out.append(s[i:i + 3]); i += 3; continue
        out.append(c if c in UNRESERVED or (allow_reserved and c in RESERVED) else pct(c)); i += 1
    return "".join(out)
def bad_literal(c):
    # Section 2.1 leaves CTL, SP, DQUOTE, "'", "%" (except pct-encoded), "<", ">", "\", "^", "`", "{", "|" and "}" out of
    # literals. The official test suite (uritemplate-test, since 2022) expects "'" to be allowed and copied, so I follow it.
    o = ord(c)
    return o <= 0x20 or o == 0x7f or c in "\"<>\\^`{|}"
VARCHAR = r"(?:[A-Za-z0-9_]|%[0-9A-Fa-f]{2})"
VARSPEC = re.compile(rf"({VARCHAR}+(?:\.{VARCHAR}+)*)(?::([1-9][0-9]{{0,3}})|(\*))?")
def parse(t):
    parts, i = [], 0
    while i < len(t):
        c = t[i]
        if c == "{":
            j = t.find("}", i)
            if j < 0: raise TemplateError("unclosed expression")
            body = t[i + 1:j]
            op = body[:1] if body[:1] in "+#./;?&" and body[:1] != "" else ""
            if body[:1] in "=,!@|": raise TemplateError("reserved operator")
            specs = []
            for vs in body[len(op):].split(","):
                m = VARSPEC.fullmatch(vs)
                if not m: raise TemplateError("bad varspec " + repr(vs))
                specs.append((m.group(1), int(m.group(2)) if m.group(2) else None, bool(m.group(3))))
            parts.append((op, specs)); i = j + 1
        elif c == "}": raise TemplateError("stray }")
        elif c == "%":
            if i + 2 < len(t) + 0 and len(t) > i + 2 and t[i + 1] in HEX and t[i + 2] in HEX: parts.append(t[i:i + 3]); i += 3
            else: raise TemplateError("bad pct-encoding in literal")
        elif bad_literal(c): raise TemplateError("character not allowed in a literal: " + repr(c))
        else: parts.append(c if c in UNRESERVED or c in RESERVED or ("raw-nonascii-literal" in FLAGS and ord(c) > 127) else pct(c)); i += 1
    return parts
def undefined(v): return v is None or (isinstance(v, (list, dict)) and len(v) == 0 and "empty-composite-defined" not in FLAGS)
def text(v):
    if isinstance(v, bool): return "true" if v else "false"
    return v if isinstance(v, str) else str(v)
def expr(op, specs, vars, orders):
    first, sep, named, ifemp, allow = OPS[op]; out, started = [], False
    for name, prefix, explode in specs:
        v = vars.get(name)
        if undefined(v): continue
        out.append(sep if started else first); started = True
        if not isinstance(v, (list, dict)):
            v = text(v)
            if named:
                out.append(encode(name, False) if "encode-name" in FLAGS else name)
                if v == "" and not ("named-empty-equals" in FLAGS and explode): out.append(ifemp); continue
                out.append("=")
            if prefix is not None:
                if "prefix-utf16" in FLAGS: v = v.encode("utf-16-le")[:2 * prefix].decode("utf-16-le", "ignore")
                elif "prefix-keeps-triplets" in FLAGS and allow:
                    out_, j, n_ = "", 0, 0
                    while j < len(v) and n_ < prefix:
                        step = 3 if v[j] == "%" and len(v) > j + 2 and v[j + 1] in HEX and v[j + 2] in HEX else 1
                        out_ += v[j:j + step]; j += step; n_ += 1
                    v = out_
                else: v = v[:prefix]
            out.append(encode(v, allow)); continue
        if prefix is not None and "prefix-on-composite-ignored" not in FLAGS: raise TemplateError("prefix modifier on a composite value")
        items = [(text(k), text(x)) for k, x in orders[name]] if isinstance(v, dict) else [(None, text(x)) for x in v]
        if not explode:
            if named: out.append((encode(name, False) if "encode-name" in FLAGS else name) + "=")
            if not items and "empty-composite-defined" in FLAGS and named and "empty-composite-no-equals" in FLAGS: out[-1] = name + ifemp; continue
            out.append(",".join(encode(x, allow) if k is None else encode(k, allow) + "," + encode(x, allow) for k, x in items))
        else:
            segs = []
            for k, x in items:
                if k is None:
                    segs.append((name + ("=" + encode(x, allow) if (x != "" or "named-empty-equals" in FLAGS) else ifemp)) if named else encode(x, allow))
                else:
                    kname = encode(k, True) if (named and "pair-name-literal" in FLAGS) else encode(k, allow)
                    segs.append(kname + ("=" + encode(x, allow) if (x != "" or not named or "named-empty-equals" in FLAGS) else ifemp))
            out.append(sep.join(segs))
    return "".join(out)
def expand_all(t, vars):
    """Every acceptable expansion: one per order of each dict's keys (RFC 6570 does not fix the order)."""
    parts = parse(t)
    dicts = sorted({n for p in parts if isinstance(p, tuple) for n, _, _ in p[1] if isinstance(vars.get(n), dict)})
    results = set()
    for combo in itertools.product(*[list(itertools.permutations(vars[n].items())) for n in dicts]):
        orders = dict(zip(dicts, combo))
        results.add("".join(p if isinstance(p, str) else expr(p[0], p[1], vars, orders) for p in parts))
    return results
def expand_ok(t, vars):
    """All acceptable expansions (see the comments below). RFC 6570 section 2.4.1 counts a prefix in characters "to avoid splitting ... within a
    pct-encoded triplet", so in reserved expansion (+ and #) a triplet in the value may also count as one character."""
    r = expand_all(t, vars)
    # Appendix A also says to encode the name of a pair in a named explode as a literal (";" stays ";"), where
    # the examples of section 3 use the operator's allowed set; either is accepted.
    for extra in (["prefix-keeps-triplets"], ["pair-name-literal"], ["prefix-keeps-triplets", "pair-name-literal"]):
        FLAGS.update(extra)
        try: r |= expand_all(t, vars)
        finally: FLAGS.difference_update(extra)
    return r
def expand(t, vars):
    return sorted(expand_all(t, vars))[0]
