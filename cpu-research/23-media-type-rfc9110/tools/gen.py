# Generate media type strings: about 60% valid by RFC 9110 (token and quoted values with every qdtext and
# quoted-pair kind, OWS around ";", empty parameters, mixed case, obs-text), the rest with one edit that may break
# them (space around "=", a missing quote, a control character, a comma, non-Latin-1 text, an empty value, ...).
# Usage: gen.py OUT N SEED   (writes {"s"} lines)
import random, sys, json
r = random.Random(int(sys.argv[3]))
TC = "!#$%&'*+-.^_`|~0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
COMMON_T = ["text", "application", "image", "multipart", "TEXT", "Application", "x", "*", "vnd.a+b"]
COMMON_S = ["html", "plain", "json", "form-data", "x-www-form-urlencoded", "svg+xml", "HTML", "*", "vnd.api+json"]
NAMES = ["charset", "boundary", "q", "Charset", "CHARSET", "name", "filename", "x", "a", "b", "level", "profile"]
def tok(k=None): return "".join(r.choice(TC) for _ in range(k or r.randint(1, 6)))
def qd():
    k = r.random()
    if k < .5: return r.choice(TC + " \t!(),/:;<=>?@[]{}")
    if k < .6: return chr(r.randint(0x80, 0xFF))
    if k < .8: return "\\" + r.choice(TC + '"\\ \t;,' + chr(0xE9))
    return r.choice([";", ",", "=", " ", "/"])
def value():
    k = r.random()
    if k < .45: return r.choice(["utf-8", "UTF-8", "iso-8859-1", "0.5", "1", tok()])
    return '"' + "".join(qd() for _ in range(r.randint(0, 6))) + '"'
def ows(): return r.choice(["", "", "", " ", "\t", "  ", " \t"])
def valid():
    s = (r.choice(COMMON_T) if r.random() < .6 else tok()) + "/" + (r.choice(COMMON_S) if r.random() < .6 else tok())
    used = set()
    for _ in range(r.choice([0, 1, 1, 2, 2, 3, 4])):
        if r.random() < .08: s += ows() + ";" + ows(); continue
        nm = r.choice(NAMES) if r.random() < .7 else tok()
        if nm.lower() in used and r.random() < .8: continue
        used.add(nm.lower())
        s += ows() + ";" + ows() + nm + "=" + value()
    if r.random() < .1: s += ows() + ";" + ows()
    return ows() + s + ows()
BREAK = ["delete", "insert", "replace", "dup"]
JUNK = [" ", "\t", '"', "\\", ";", "=", ",", "/", "\x00", "\x01", "\x7f", "\r", "\n", "Ā", "é", "(", "@", "{", "﻿", "K"]
def mutate(s):
    k = r.choice(BREAK)
    if k == "dup" and ";" in s:
        i = s.index(";"); return s + s[i:]
    i = r.randint(0, len(s))
    if k == "delete" and s: return s[:max(0, i - 1)] + s[i:]
    if k == "replace" and i < len(s): return s[:i] + r.choice(JUNK) + s[i + 1:]
    return s[:i] + r.choice(JUNK) + s[i:]
seen = set()
with open(sys.argv[1], "w") as out:
    while len(seen) < int(sys.argv[2]):
        s = valid()
        if r.random() < .4: s = mutate(s)
        if s in seen: continue
        seen.add(s); out.write(json.dumps({"s": s}, ensure_ascii=False) + "\n")
