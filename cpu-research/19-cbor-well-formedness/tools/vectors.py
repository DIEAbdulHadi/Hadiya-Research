# Build the CBOR test inputs: every RFC 8949 Appendix A example (well-formed, must decode), the not-well-formed
# examples of RFC 8949 Appendix F (must be refused), invalid-but-well-formed items (text strings with invalid UTF-8,
# which RFC 8949 section 5.3.1 says a decoder must not accept as text unless it does not check validity), trailing
# bytes after one complete item, and truncations of every Appendix A example. Writes cases.jl: {"hex", "cat", "note"}.
import json, sys
A = json.load(open(sys.argv[1]))
out = open(sys.argv[2], "w")
def w(h, cat, note=""): out.write(json.dumps({"hex": h.replace(" ", ""), "cat": cat, "note": note}) + "\n")
for e in A:
    # f818 is simple(24) in RFC 7049, but RFC 8949 section 3.3 makes a two-byte simple value below 32 not well-formed
    w(e["hex"], "rfc7049-only" if e["hex"] == "f818" else "appendix-a", e.get("diagnostic", str(e.get("decoded")))[:60])
# RFC 8949 Appendix F.1: examples of CBOR data items that are not well-formed
F = """18 19 1a 1b 1901 1a0102 1b01020304050607 38 58 78 98 9a01ff00 b8 d8 f8 f900 fa0000 fb000000
41 61 5affffffff00 5bffffffffffffffff010203 7affffffff00 7b7fffffffffffffff010203
81 818181818181818181 8200 a1 a20102 a100 a2000000
5f4100 5f410000ff 7f6100 9f 9f0102 bf bf01020102 819f 9f8000 9f9f9f9f9fffffffff 9f819f819f9fffffff
1c 1d 1e 3c 3d 3e 5c 5d 5e 7c 7d 7e 9c 9d 9e bc bd be dc dd de fc fd fe
f800 f801 f818 f81f
5f00ff 5f21ff 5f6100ff 5f80ff 5fa0ff 5fc000ff 5fe0ff 7f4100ff
5f5f4100ffff 7f7f6100ffff
ff 81ff 8200ff a1ff a1ff00 a100ff a20000ff 9f81ff 9f829f819f9fffffffff
1f 3f df""".split()
for h in F: w(h, "not-well-formed", "RFC 8949 F.1")
# well-formed but invalid: text strings that are not valid UTF-8
for h in ["61ff", "62c328", "63eda080", "64f4908080", "62c0af", "61 80", "7f61ff ff", "a161ff01", "8161fe"]:
    w(h, "invalid-utf8", "text string with invalid UTF-8")
# two complete items: a decoder of one item must refuse the trailing byte or say it is there
for h in ["0000", "01ff", "8000", "6161 61", "f6f6", "a0a0"]: w(h, "trailing-bytes", "second item after the first")
# truncations of every Appendix A example longer than one byte
for e in A:
    hx = e["hex"]
    for k in range(2, len(hx), 2): w(hx[:k], "truncated", "prefix of " + hx)
