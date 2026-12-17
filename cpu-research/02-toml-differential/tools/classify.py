# Sort every disagreement into a known bucket; print what does not fit any.
import json, sys, re, collections
r = json.load(open(sys.argv[1]))
def bucket(d):
    acc, rej, e = d["accept"], d["reject"], d["errors"]
    gv = e.get("go-toml-v2") or ""
    if rej == ["py-tomllib"]: return "py-tomllib reads TOML 1.0 only; the others read 1.1"
    if acc == ["py-tomllib"]: return "?? python-only accept"
    if acc == ["go-burntsushi"]:
        if "too many quotes" in gv: return "NEW burntsushi: escaped backslash before a quote run"
        if "already" in gv or "exists" in gv: return "known burntsushi: table/key redefinition (skip list, #451, #470)"
        if "offset" in gv: return "known burntsushi: offset +24:00 / :60 (#542)"
    if acc == ["js-smol-toml"]:
        if "impossible date" in gv: return "known smol-toml: impossible dates roll over (#74)"
        if "timezone" in gv: return "NEW smol-toml: colon-less offset at end of file"
    if set(acc) == {"js-smol-toml", "py-tomllib"}:
        if "too large" in gv or "out of range" in gv or "float" in gv: return "spec-allowed: big integers / float overflow in JS and Python"
    if acc == ["rust-toml"] and "invalid datetime" in (e.get("go-burntsushi") or ""): return "spec-unclear: second 60 (leap second) accepted by Rust only"
    if set(acc) == {"js-smol-toml", "py-tomllib", "go-burntsushi"} or set(rej) >= {"rust-toml", "go-toml-v2"}:
        pass
    return "OTHER acc=" + ",".join(acc) + " | v2: " + re.sub(r"\d+", "N", gv)[:60]
c = collections.Counter(); ex = {}
for d in r["accept_disagree"]:
    b = bucket(d); c[b] += 1; ex.setdefault(b, d["f"])
for b, n in c.most_common(): print(n, "|", b, "|", repr(open(ex[b], "rb").read()[:90]) if b.startswith(("OTHER", "??")) else "")
v = collections.Counter(tuple(tuple(g) for g in d["groups"]) for d in r["value_disagree"])
print("VALUE:", v.most_common(5))
