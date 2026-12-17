# Reference BCP 47 (RFC 5646) well-formedness checker, written from the ABNF in section 2.1.
#   Language-Tag  = langtag / privateuse / grandfathered
#   langtag       = language ["-" script] ["-" region] *("-" variant) *("-" extension) ["-" privateuse]
#   language      = 2*3ALPHA ["-" extlang] / 4ALPHA / 5*8ALPHA
#   extlang       = 3ALPHA *2("-" 3ALPHA)
#   script = 4ALPHA   region = 2ALPHA / 3DIGIT
#   variant = 5*8alphanum / (DIGIT 3alphanum)
#   extension = singleton 1*("-" (2*8alphanum))   singleton = DIGIT / a-w / y-z (not x), case-insensitive
#   privateuse = ("x"/"X") 1*("-" (1*8alphanum))
#   grandfathered = irregular / regular (the fixed lists of RFC 5646)
# well_formed(tag) returns True when tag matches the grammar. Two constraints from the prose of section 2.2 that
# the grammar applies: a singleton may not be "x" inside the extension production (that is private use), and
# an extension or private-use singleton needs at least one following subtag (1*(...)). Duplicate singletons and
# duplicate variants are validity rules (2.2.6, 2.2.5), NOT well-formedness, so they are allowed here. Duplicate *variants* are a
# validity rule, not well-formedness, so they are allowed here. Case and the registry are not checked (that is
# validity). canonical(tag) returns the case-normalized form (language lowercase, script Titlecase, region
# uppercase, everything else lowercase, extension singletons sorted) WITHOUT registry replacement.
import re
IRREGULAR = ["en-GB-oed", "i-ami", "i-bnn", "i-default", "i-enochian", "i-hak", "i-klingon", "i-lux", "i-mingo",
             "i-navajo", "i-pwn", "i-tao", "i-tay", "i-tsu", "sgn-BE-FR", "sgn-BE-NL", "sgn-CH-DE"]
REGULAR = ["art-lojban", "cel-gaulish", "no-bok", "no-nyn", "zh-guoyu", "zh-hakka", "zh-min", "zh-min-nan", "zh-xiang"]
GRANDFATHERED = {t.lower(): t for t in IRREGULAR + REGULAR}
A = lambda s: s.isascii() and s.isalpha()
AN = lambda s: s.isascii() and s.isalnum()
D = lambda s: s.isascii() and s.isdigit()
def _langtag(parts):
    if not parts: return False
    i = 0
    p = parts[0]
    # language
    if A(p) and 2 <= len(p) <= 3:
        i = 1
        # up to 3 extlang (3ALPHA each)
        ext = 0
        while i < len(parts) and A(parts[i]) and len(parts[i]) == 3 and ext < 3:
            i += 1; ext += 1
    elif A(p) and len(p) == 4:
        i = 1
    elif A(p) and 5 <= len(p) <= 8:
        i = 1
    else:
        return False
    # script 4ALPHA
    if i < len(parts) and A(parts[i]) and len(parts[i]) == 4:
        i += 1
    # region 2ALPHA / 3DIGIT
    if i < len(parts) and ((A(parts[i]) and len(parts[i]) == 2) or (D(parts[i]) and len(parts[i]) == 3)):
        i += 1
    # variants: 5*8alphanum or DIGIT+3alphanum
    while i < len(parts):
        v = parts[i]
        if (AN(v) and 5 <= len(v) <= 8) or (len(v) == 4 and D(v[0]) and AN(v[1:])):
            i += 1
        else:
            break
    # extensions: singleton 1*(2*8alphanum); singleton is one char, not x/X
    while i < len(parts):
        s = parts[i]
        if len(s) == 1 and AN(s) and s.lower() != "x":
            i += 1
            n = 0
            while i < len(parts) and AN(parts[i]) and 2 <= len(parts[i]) <= 8:
                i += 1; n += 1
            if n == 0: return False
        else:
            break
    # privateuse
    if i < len(parts) and parts[i].lower() == "x":
        i += 1
        n = 0
        while i < len(parts) and AN(parts[i]) and 1 <= len(parts[i]) <= 8:
            i += 1; n += 1
        if n == 0: return False
    return i == len(parts)
def _privateuse(parts):
    if not parts or parts[0].lower() != "x": return False
    if len(parts) < 2: return False
    return all(AN(p) and 1 <= len(p) <= 8 for p in parts[1:])
def well_formed(tag):
    if not tag or not all(0x20 <= ord(c) < 0x7f for c in tag): return False
    if tag.lower() in GRANDFATHERED: return True
    parts = tag.split("-")
    if any(p == "" for p in parts): return False  # empty subtag (leading/trailing/double hyphen)
    if parts[0].lower() == "x": return _privateuse(parts)
    return _langtag(parts)
def canonical(tag):
    if not well_formed(tag): return None
    if tag.lower() in GRANDFATHERED: return GRANDFATHERED[tag.lower()]
    parts = tag.split("-"); out = []; i = 0
    def is_ext_or_priv(idx):
        return idx < len(parts) and len(parts[idx]) == 1
    # language
    out.append(parts[0].lower()); i = 1
    while i < len(parts) and A(parts[i]) and len(parts[i]) == 3 and len(parts[0]) <= 3 and len(out) <= 3:
        out.append(parts[i].lower()); i += 1
    if i < len(parts) and A(parts[i]) and len(parts[i]) == 4:  # script -> Titlecase
        out.append(parts[i][0].upper() + parts[i][1:].lower()); i += 1
    if i < len(parts) and ((A(parts[i]) and len(parts[i]) == 2)):  # region alpha -> upper
        out.append(parts[i].upper()); i += 1
    elif i < len(parts) and D(parts[i]) and len(parts[i]) == 3:
        out.append(parts[i]); i += 1
    # variants (lowercase)
    while i < len(parts) and len(parts[i]) != 1 and parts[i].lower() != "x":
        out.append(parts[i].lower()); i += 1
    # extensions: collect (singleton, subtags...) groups, sort by singleton
    exts = []
    while i < len(parts) and len(parts[i]) == 1 and parts[i].lower() != "x":
        g = [parts[i].lower()]; i += 1
        while i < len(parts) and len(parts[i]) != 1:
            g.append(parts[i].lower()); i += 1
        exts.append(g)
    for g in sorted(exts): out += g
    if i < len(parts) and parts[i].lower() == "x":
        out += [p.lower() for p in parts[i:]]
    return "-".join(out)
