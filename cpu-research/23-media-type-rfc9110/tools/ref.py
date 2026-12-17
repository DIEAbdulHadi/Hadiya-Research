# Reference media type parser written from RFC 9110, sections 8.3.1 (media-type), 5.6.2 (token), 5.6.4
# (quoted-string), 5.6.6 (parameters) and 5.6.3 (OWS):
#   media-type = type "/" subtype parameters        type = token   subtype = token
#   parameters = *( OWS ";" OWS [ parameter ] )      parameter = parameter-name "=" parameter-value
#   parameter-name = token                           parameter-value = ( token / quoted-string )
#   quoted-string = DQUOTE *( qdtext / quoted-pair ) DQUOTE
#   qdtext = HTAB / SP / %x21 / %x23-5B / %x5D-7E / obs-text        obs-text = %x80-FF
#   quoted-pair = "\" ( HTAB / SP / VCHAR / obs-text )
# The input is a field value: leading and trailing SP and HTAB are not part of it and are removed first.
# Type, subtype and parameter names are case-insensitive and returned in lowercase; values are returned as written
# (unquoted). parse(s) returns (type, subtype, [(name, value), ...]) or None when s does not match the grammar.
TCHAR = set("!#$%&'*+-.^_`|~0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz")
def is_token(s): return s != "" and all(c in TCHAR for c in s)
def qdtext(c): o = ord(c); return c in "\t " or o == 0x21 or 0x23 <= o <= 0x5B or 0x5D <= o <= 0x7E or 0x80 <= o <= 0xFF
def pairable(c): o = ord(c); return c in "\t " or 0x21 <= o <= 0x7E or 0x80 <= o <= 0xFF
def lower(s): return "".join(chr(ord(c) + 32) if "A" <= c <= "Z" else c for c in s)
def parse(s):
    s = s.strip(" \t"); n = len(s); p = 0
    def token():
        nonlocal p
        q = p
        while p < n and s[p] in TCHAR: p += 1
        return s[q:p]
    t = token()
    if not t or p >= n or s[p] != "/": return None
    p += 1
    st = token()
    if not st: return None
    params = []
    while True:
        q = p
        while p < n and s[p] in " \t": p += 1
        if p >= n: return (lower(t), lower(st), params) if q == p else None  # trailing OWS was stripped
        if s[p] != ";": return None
        p += 1
        while p < n and s[p] in " \t": p += 1
        if p >= n or s[p] == ";" or s[p] in " \t": continue
        name = token()
        if not name or p >= n or s[p] != "=": return None
        p += 1
        if p < n and s[p] == '"':
            p += 1; v = ""
            while True:
                if p >= n: return None
                c = s[p]
                if c == '"': p += 1; break
                if c == "\\":
                    if p + 1 >= n or not pairable(s[p + 1]): return None
                    v += s[p + 1]; p += 2; continue
                if not qdtext(c): return None
                v += c; p += 1
        else:
            v = token()
            if not v: return None
        params.append((lower(name), v))
def has_dup(m): names = [k for k, _ in m[2]]; return len(names) != len(set(names))
# A parameter name with "*" is an RFC 2231 / RFC 8187 extended or continued parameter for many parsers (Go, Python's
# email, Werkzeug), which then read it by those rules rather than RFC 9110's alone. score.py sets such cases apart.
def has_ext(m): return any("*" in k for k, _ in m[2])
