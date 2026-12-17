# RFC 8949 appendix C well-formedness check, written from the RFC's pseudocode. wf(b) is True when b is exactly one
# well-formed data item. No validity checks (UTF-8, tag content, duplicate keys).
class Bad(Exception): pass
def wf(b):
    pos = 0
    def take(n):
        nonlocal pos
        if pos + n > len(b): raise Bad("eof")
        s = b[pos:pos + n]; pos += n; return s
    def item(breakable=False):
        ib = take(1)[0]; mt, ai = ib >> 5, ib & 0x1f; val = ai
        if ai == 24: val = take(1)[0]
        elif ai == 25: val = int.from_bytes(take(2), "big")
        elif ai == 26: val = int.from_bytes(take(4), "big")
        elif ai == 27: val = int.from_bytes(take(8), "big")
        elif ai in (28, 29, 30): raise Bad("reserved ai")
        elif ai == 31: return indef(mt, breakable)
        if mt in (2, 3): take(val)
        elif mt == 4:
            for _ in range(val): item()
        elif mt == 5:
            for _ in range(val * 2): item()
        elif mt == 6: item()
        elif mt == 7 and ai == 24 and val < 32: raise Bad("two-byte simple below 32")
        return mt
    def indef(mt, breakable):
        if mt in (2, 3):
            while True:
                ib = b[pos] if pos < len(b) else None
                if ib is None: raise Bad("eof")
                if ib == 0xff: take(1); return mt
                t = item()
                if t != mt or b[pos - 1:pos] == b"" or ib & 0x1f == 31: raise Bad("bad chunk")
        if mt == 4:
            while item(True) != -1: pass
            return mt
        if mt == 5:
            n = 0
            while item(True) != -1: n += 1
            if n % 2: raise Bad("odd map")
            return mt
        if mt == 7:
            if not breakable: raise Bad("stray break")
            return -1
        raise Bad("indefinite length on major type %d" % mt)
    try:
        item()
        return pos == len(b)
    except Bad:
        return False
