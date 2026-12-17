# Generator of small YAML documents aimed at the syntax corners where YAML
# parsers disagree: block scalars and their indicators, quoted-scalar escapes
# and line folding, flow collections, plain scalars with ':' '#' '-' ',',
# complex keys, anchors, tags, comments and document markers. Plain scalars are
# chosen so they stay strings under both YAML 1.1 and 1.2 type rules.
# Usage: gen.py <outdir> <count> <seed>
import os, sys, random
out, count, seed = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
R = random.Random(seed)
ch = lambda *x: R.choice(x)
WORDS = ["a", "b c", "x-y", "k_1", "foo bar", "é", "日本", "a:b", "a#b", "a -b", "a/b", "a. b", "-a", "a,b", "a]", "a}", "a?b", "a'b", 'a"b', "@a"[1:], "a%b"]
def plain(flow=False):
    w = R.choice(WORDS)
    if flow: w = w.replace(",", "").replace("]", "").replace("}", "")
    return w
def dq():
    parts = []
    for _ in range(R.randint(0, 4)):
        parts.append(ch("x", "\\t", "\\n", "\\x41", "\\u00e9", "\\U0001F600", "\\N", "\\_", "\\L", "\\P", "\\e", "\\0", "\\/", "\\ ", "\\\"", "\\\\",
                        "\\\n  ", "\n", "\n\n", " \n ", "'", "#", ": ", "\t", "\\x", "\\u12", "\\q"))
    return '"' + "".join(parts) + '"'
def sq():
    parts = [ch("x", "''", "\n", "\n\n", " ", "#", ": ", "\\", '"') for _ in range(R.randint(0, 4))]
    return "'" + "".join(parts) + "'"
def block(ind):
    head = ch("|", ">") + ch("", "+", "-") + ch("", "", str(R.randint(1, 4)))
    if R.random() < 0.3: head = ch("|", ">") + str(R.randint(1, 4)) + ch("", "+", "-")
    head += ch("", "", " # c")
    lines = []
    base = " " * (ind + ch(1, 2, 2, 4))
    for _ in range(R.randint(0, 4)):
        lines.append(ch(base + "line", base + "  more", "", base, base + "\tx", base + "x ", base[:-1] + "y" if base else "y", base + "# not comment"))
    return head + "\n" + "\n".join(lines)
def scalar(ind, flow=False):
    r = R.random()
    if r < 0.4: return plain(flow)
    if r < 0.6: return dq()
    if r < 0.75: return sq()
    if not flow and r < 0.9: return block(ind)
    return ch("!!str " + plain(flow), "&a " + plain(flow), "*a", "", "~"[:0] + plain(flow))
def flow(depth=0):
    if depth > 2 or R.random() < 0.4: return scalar(0, True)
    if R.random() < 0.5:
        items = [flow(depth + 1) for _ in range(R.randint(0, 3))]
        if R.random() < 0.2 and items: items[0] = plain(True) + ": " + flow(depth + 1)
        return "[" + ch(", ", ",", " ,").join(items) + ch("", "", ",", " ") + "]"
    items = [plain(True) + ch(": ", ":", " : ") + flow(depth + 1) for _ in range(R.randint(0, 3))]
    return "{" + ch(", ", ",").join(items) + ch("", "", ",") + "}"
def node(ind, depth):
    r = R.random()
    pad = " " * ind
    if depth > 2 or r < 0.35: return " " + scalar(ind)
    if r < 0.5: return " " + flow()
    step = ch(2, 2, 4, 1)
    if r < 0.75:
        lines = []
        for _ in range(R.randint(1, 3)):
            k = ch(plain(), dq(), sq(), plain())
            if R.random() < 0.1: lines.append(pad + "? " + k + "\n" + pad + ":" + node(ind + step, depth + 1))
            else: lines.append(pad + k + ch(":", ": ", " :") + node(ind + step, depth + 1))
        return ch("", " &m", " !!map") + "\n" + "\n".join(lines)
    lines = [pad + ch("-", "- ") + node(ind + step, depth + 1) for _ in range(R.randint(1, 3))]
    return ch("", " &s") + "\n" + "\n".join(lines)
def doc():
    s = ""
    if R.random() < 0.15: s += ch("%YAML 1.2\n", "%YAML 1.1\n", "%TAG ! tag:x,2000:\n") + "---"
    elif R.random() < 0.3: s += "---"
    body = node(0, 0)
    if body.startswith(" ") and not s: body = body[1:]
    s += body
    if R.random() < 0.15: s += ch("\n...", "\n---\n" + plain(), "\n--- " + flow(), "\n# end")
    for _ in range(R.randint(0, 1)):
        i = R.randint(0, len(s)); s = s[:i] + ch(" # c", "\t", "\n", "  ", "#") + s[i:]
    return s + ch("\n", "", "\n\n")
os.makedirs(out, exist_ok=True)
for i in range(count):
    with open(os.path.join(out, f"y{seed}_{i:06d}.yaml"), "w", encoding="utf-8", newline="") as f: f.write(doc())
