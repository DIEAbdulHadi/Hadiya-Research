# Reference MIME type parser and serializer written from the WHATWG MIME Sniffing Standard, section 4.4 ("parse a
# MIME type") and 4.5 ("serialize a MIME type"), with "collect an HTTP quoted string" from the Fetch Standard.
# parse_serialize(s) returns the serialization, or None for failure.
WS = "\t\n\r "
TOKEN = set("!#$%&'*+-.^_`|~0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz")
def is_token(s): return all(c in TOKEN for c in s)
def is_qtoken(s): return all(c == "\t" or 0x20 <= ord(c) <= 0x7E or 0x80 <= ord(c) <= 0xFF for c in s)
def lower(s): return "".join(chr(ord(c) + 32) if "A" <= c <= "Z" else c for c in s)  # ASCII lowercase only
def parse(s):
    s = s.strip(WS)
    p, n = 0, len(s)
    def collect(stop):
        nonlocal p
        q = p
        while p < n and s[p] not in stop: p += 1
        return s[q:p]
    typ = collect("/")
    if typ == "" or not is_token(typ) or p >= n: return None
    p += 1
    sub = collect(";").rstrip(WS)
    if sub == "" or not is_token(sub): return None
    params = {}
    while p < n:
        p += 1
        while p < n and s[p] in WS: p += 1
        name = lower(collect(";="))
        if p < n:
            if s[p] == ";": continue
            p += 1
        if p >= n: break
        if s[p] == '"':
            value = ""; p += 1
            while True:
                value += collect('"\\')
                if p >= n: break
                c = s[p]; p += 1
                if c == "\\":
                    if p >= n: value += "\\"; break
                    value += s[p]; p += 1
                else: break
            collect(";")
        else:
            value = collect(";").rstrip(WS)
            if value == "": continue
        if name != "" and is_token(name) and is_qtoken(value) and name not in params: params[name] = value
    return lower(typ), lower(sub), params
def serialize(m):
    typ, sub, params = m
    out = typ + "/" + sub
    for k, v in params.items():
        if v == "" or not is_token(v): v = '"' + v.replace("\\", "\\\\").replace('"', '\\"') + '"'
        out += ";" + k + "=" + v
    return out
def parse_serialize(s):
    m = parse(s)
    return None if m is None else serialize(m)

# Fetch Standard: "get, decode, and split" one header value, and "extract a MIME type" from it. A header value with
# NUL, CR or LF after its leading and trailing HTTP whitespace is removed, or with a code point above U+00FF, cannot be
# set on Headers at all: extract() returns "REFUSED" for it.
def split_header(v):
    p, n, values, tmp = 0, len(v), [], ""
    while True:
        q = p
        while p < n and v[p] not in '",': p += 1
        tmp += v[q:p]
        if p < n and v[p] == '"':
            q = p; p += 1
            while True:
                while p < n and v[p] not in '"\\': p += 1
                if p >= n: break
                c = v[p]; p += 1
                if c == "\\":
                    if p >= n: break
                    p += 1
                else: break
            tmp += v[q:p]
            if p < n: continue
        values.append(tmp.strip("\t ")); tmp = ""
        if p >= n: return values
        p += 1
def extract(v):
    v = v.strip(WS)
    if any(c in "\0\r\n" or ord(c) > 0xFF for c in v): return "REFUSED"
    charset = essence = mime = None
    for value in split_header(v):
        t = parse(value)
        if t is None or (t[0] + "/" + t[1]) == "*/*": continue
        mime = t
        if t[0] + "/" + t[1] != essence:
            charset = t[2].get("charset"); essence = t[0] + "/" + t[1]
        elif "charset" not in t[2] and charset is not None:
            t[2]["charset"] = charset
    return "" if mime is None else serialize(mime)
