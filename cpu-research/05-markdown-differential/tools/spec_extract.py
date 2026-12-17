# Extract the examples from the CommonMark spec.txt into JSON.
# Usage: python3 -I spec_extract.py spec.txt out.json
import json, re, sys

text = open(sys.argv[1], encoding="utf-8").read()
fence = "`" * 32
examples = []
section = ""
lines = text.split("\n")
i = 0
n = 0
while i < len(lines):
    line = lines[i]
    m = re.match(r"^#{1,6} (.*)", line)
    if m and not line.startswith(fence):
        section = m.group(1).strip()
    if line.startswith(fence + " example"):
        i += 1
        md = []
        while lines[i] != ".":
            md.append(lines[i]); i += 1
        i += 1
        html = []
        while not lines[i].startswith(fence):
            html.append(lines[i]); i += 1
        n += 1
        md_s = "\n".join(md) + "\n" if md else ""
        html_s = "\n".join(html) + "\n" if html else ""
        examples.append({"example": n, "section": section,
                         "markdown": md_s.replace("→", "\t"),
                         "html": html_s.replace("→", "\t")})
    i += 1
json.dump(examples, open(sys.argv[2], "w"), ensure_ascii=False, indent=0)
print(len(examples), "examples")
