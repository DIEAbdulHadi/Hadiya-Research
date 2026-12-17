# Reference IP address parser written from the ABNF in RFC 3986 section 3.2.2 (IPv6address, IPv4address, dec-octet),
# which is the textual form of RFC 4291 section 2.2 with dotted decimal that has no leading zeros, and RFC 5952
# section 4 for the canonical IPv6 text. No zone IDs, no brackets, no prefixes. parse(s) -> bytes (4 or 16) or None.
import re
DEC = r"(?:25[0-5]|2[0-4][0-9]|1[0-9][0-9]|[1-9][0-9]|[0-9])"
V4 = re.compile(rf"{DEC}\.{DEC}\.{DEC}\.{DEC}")
H16 = re.compile(r"[0-9A-Fa-f]{1,4}")
def v4(s):
    if not V4.fullmatch(s): return None
    return bytes(int(p) for p in s.split("."))
def v6(s):
    if s.count("::") > 1 or ":::" in s: return None
    tail = b""
    if "." in s:  # ls32 may be a dotted IPv4 address in place of the last two groups
        i = s.rfind(":")
        tail = v4(s[i + 1:])
        if tail is None: return None
        s = s[:i + 1] if s[:i + 1].endswith("::") else s[:i]
    need = 8 - len(tail) // 2
    def groups(part):
        if part == "": return []
        g = part.split(":")
        if not all(H16.fullmatch(x) for x in g): return None
        return [int(x, 16) for x in g]
    if "::" in s:
        a, b = s.split("::")
        ga, gb = groups(a), groups(b)
        if ga is None or gb is None or len(ga) + len(gb) > need - 1: return None  # "::" stands for one group or more
        g = ga + [0] * (need - len(ga) - len(gb)) + gb
    else:
        g = groups(s)
        if g is None or len(g) != need: return None
    return b"".join(x.to_bytes(2, "big") for x in g) + tail
def parse(s):
    return v4(s) if ":" not in s else v6(s)
def canon(b):
    if b is None: return None
    if len(b) == 4: return ".".join(map(str, b))
    if b[:12] == b"\0" * 10 + b"\xff\xff":  # IPv4-mapped: RFC 5952 section 5 writes the last 32 bits as dotted decimal
        return "::ffff:" + ".".join(map(str, b[12:]))
    g = [int.from_bytes(b[i:i + 2], "big") for i in range(0, 16, 2)]
    best, bl, i = -1, 1, 0  # longest run of two or more zero groups, first one on a tie (RFC 5952 4.2)
    while i < 8:
        if g[i] == 0:
            j = i
            while j < 8 and g[j] == 0: j += 1
            if j - i > bl: best, bl = i, j - i
            i = j
        else: i += 1
    h = [format(x, "x") for x in g]
    if best < 0: return ":".join(h)
    return ":".join(h[:best]) + "::" + ":".join(h[best + bl:])
