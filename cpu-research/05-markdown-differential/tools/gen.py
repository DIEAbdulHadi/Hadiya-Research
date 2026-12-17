# Generate Markdown documents for differential testing by mutating the
# CommonMark spec examples and by gluing grammar fragments.
# Usage: python3 -I gen.py spec.json N SEED [nocr] > out.jsonl
# Every document ends with a line break; nocr removes carriage returns.
import json, random, sys

spec = [e["markdown"] for e in json.load(open(sys.argv[1]))]
N = int(sys.argv[2]); rnd = random.Random(int(sys.argv[3]))
NO_CR = len(sys.argv) > 4 and sys.argv[4] == "nocr"

ATOMS = ["*", "**", "_", "__", "`", "``", "[", "]", "(", ")", "<", ">", "!", "\\", "&", ";",
         "#", "-", "+", "=", "~", "~~~", "```", "|", ":", "\"", "'", ".", "1.", "1)", " ", "  ",
         "    ", "\t", "\n", "\n\n", "> ", "- ", "* ", "a", "b", "foo", "bar", "http://x.y",
         "<a>", "</a>", "<div>", "</div>", "<!--", "-->", "<?", "?>", "<![CDATA[", "]]>",
         "<!X", "<pre>", "</pre>", "<script>", "&amp;", "&#35;", "&#x22;", "&#0;", "&#x110000;",
         "&nbsp;", "&ouml;", "&MadeUpEntity;", " ", "　", " ", "$", "£", "€",
         "\U0001e2ff", "¿", "—", "“", "ẞ", "ß", "ǅ", "[x]: /u", "[x]",
         "[X]", "[ẞ]", "[SS]", "[ss]", "\"t\"", "'t'", "(t)", "́", "​", "﻿", "\r", "\r\n"]

def mutate(s):
    s = list(s)
    for _ in range(rnd.randint(1, 4)):
        op = rnd.random()
        pos = rnd.randint(0, len(s))
        if op < 0.45:
            s[pos:pos] = list(rnd.choice(ATOMS))
        elif op < 0.65 and s:
            del s[min(pos, len(s) - 1)]
        elif op < 0.8 and s:
            i = min(pos, len(s) - 1); s[i] = rnd.choice(ATOMS)[:1] or s[i]
        else:
            a = rnd.randint(0, len(s)); b = rnd.randint(a, min(len(s), a + 12))
            s[pos:pos] = s[a:b]
    return "".join(s)

def glue():
    return "".join(rnd.choice(ATOMS) for _ in range(rnd.randint(2, 14)))

for i in range(N):
    r = rnd.random()
    if r < 0.55:
        md = mutate(rnd.choice(spec))
    elif r < 0.8:
        md = rnd.choice(spec).rstrip("\n") + rnd.choice(["\n", "\n\n", ""]) + mutate(rnd.choice(spec))
    else:
        md = glue() + "\n"
    if len(md) > 1500:
        md = md[:1500]
    if NO_CR:
        md = md.replace("\r", "")
    if not md.endswith("\n"):
        md += "\n"
    sys.stdout.write(json.dumps({"id": i, "md": md}) + "\n")
