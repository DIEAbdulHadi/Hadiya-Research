# Strict RFC 4648 base64 decoder reference. alphabet "std" (section 4, +/) or "url" (section 5, -_).
# Rules: only alphabet characters and '=' padding, no other characters (section 3.3, no line breaks unless a mode
# adds them); length a multiple of 4 after padding; padding only '=' or '==' at the very end in the last quantum
# (section 3.2); and the "non-alphabet bits" of the final character must be zero (section 3.5, canonical encoding).
# decode(s, alphabet) returns the bytes, or None if s is not a strict, canonical RFC 4648 encoding.
STD = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"
URL = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_"
def decode(s, alphabet="std"):
    AL = STD if alphabet == "std" else URL
    idx = {c: i for i, c in enumerate(AL)}
    if any(c not in idx and c != "=" for c in s): return None
    if len(s) % 4 != 0: return None
    if s == "": return b""
    body = s.rstrip("=")
    pad = len(s) - len(body)
    if pad > 2: return None
    if "=" in body: return None  # padding not at the end
    # pad count must match the quantum: last group of body has 4 - pad characters
    last = len(body) % 4
    if pad == 0 and last != 0: return None
    if pad == 1 and last != 3: return None
    if pad == 2 and last != 2: return None
    bits = 0; nbits = 0; out = bytearray()
    for c in body:
        bits = (bits << 6) | idx[c]; nbits += 6
        if nbits >= 8:
            nbits -= 8; out.append((bits >> nbits) & 0xFF)
    # canonical: the leftover low bits (nbits of them) must be zero
    if nbits and (bits & ((1 << nbits) - 1)) != 0: return None
    return bytes(out)
