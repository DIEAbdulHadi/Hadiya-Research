# Strict RFC 6901 JSON Pointer reference evaluator.
# resolve(doc, pointer) -> {"ok":True,"v":value} or {"ok":False,"e":reason}
# Rules implemented exactly from RFC 6901:
#  - "" => whole document.
#  - A non-empty pointer MUST begin with "/". Otherwise it is not a valid JSON Pointer (error).
#  - Split on "/". The first piece (before the first "/") is empty and dropped.
#  - Each reference-token: decode escapes by FIRST replacing "~1" with "/", THEN "~0" with "~".
#  - After decoding, the ONLY legal remaining "~" are those that came from "~0"; the RFC says
#    a "~" not part of "~0"/"~1" is an error ("~" followed by anything other than 0 or 1).
#    We detect that on the RAW token before decoding.
#  - Object: token is a member name (post-decode). Missing member => error.
#  - Array: token MUST be "0" or [1-9][0-9]* (no leading zeros, no sign, no "+"), in range => element.
#           token "-" => references the (nonexistent) element after the last => error on retrieval.
#           anything else against an array => error.
#  - Descending into a scalar => error.
import re, json, sys

ARRAY_INDEX = re.compile(r"0|[1-9][0-9]*$")

def bad_tilde(raw):
    # True if there is a '~' not immediately followed by '0' or '1'
    i = 0
    while i < len(raw):
        if raw[i] == '~':
            if i+1 >= len(raw) or raw[i+1] not in '01':
                return True
            i += 2
        else:
            i += 1
    return False

def decode(raw):
    # RFC 6901 order: ~1 -> / first, then ~0 -> ~
    return raw.replace("~1", "/").replace("~0", "~")

def resolve(doc, pointer):
    if pointer == "":
        return {"ok": True, "v": doc}
    if not pointer.startswith("/"):
        return {"ok": False, "e": "no-leading-slash"}
    cur = doc
    # drop the leading "" from the first split
    for raw in pointer.split("/")[1:]:
        if bad_tilde(raw):
            return {"ok": False, "e": "bad-escape"}
        tok = decode(raw)
        if isinstance(cur, dict):
            if tok in cur:
                cur = cur[tok]
            else:
                return {"ok": False, "e": "missing-key"}
        elif isinstance(cur, list):
            if tok == "-":
                return {"ok": False, "e": "dash-end"}
            if not ARRAY_INDEX.match(tok) or ARRAY_INDEX.match(tok).group(0) != tok:
                return {"ok": False, "e": "bad-index"}
            idx = int(tok)
            if idx < len(cur):
                cur = cur[idx]
            else:
                return {"ok": False, "e": "index-range"}
        else:
            return {"ok": False, "e": "descend-scalar"}
    return {"ok": True, "v": cur}

if __name__ == "__main__":
    for line in sys.stdin:
        line = line.rstrip("\n")
        if not line: continue
        c = json.loads(line)
        r = resolve(c["doc"], c["ptr"])
        print(json.dumps({"f": c["f"], **r}))
