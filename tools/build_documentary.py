"""Builds one documentary from its scenes.json: index.html (a silent page you scroll, a moving drawing beside each
scene) and script.md. Usage, from the repo root: python3 tools/build_documentary.py documentaries/NNN-x/scenes.json NNN documentaries/NNN-x"""
import json, sys
src, num, outdir = sys.argv[1], sys.argv[2], sys.argv[3]
d = json.load(open(src))
for s in d["scenes"]: s.pop("sound", None)          # no sound anywhere
json.dump(d, open(src, 'w'), ensure_ascii=False, indent=1)
total = sum(s["dur"] for s in d["scenes"])
html = open('tools/documentary_page_template.html').read()
html = (html.replace('__TITLE__', d["title"]).replace('__SUBTITLE__', d["subtitle"]).replace('__NUM__', num)
        .replace('__SCENES__', str(len(d["scenes"]))).replace('__DATA__', json.dumps(d, ensure_ascii=False)))
open(f'{outdir}/index.html', 'w').write(html)
out = [f'---\ntitle: "{d["title"]}"\nsubtitle: "{d["subtitle"]}"\nscenes: {len(d["scenes"])}\nwords_by: [Abdul Hadi, Hadiya]\nsound: none\nstatus: script draft 1\npage: index.html (open in a browser and scroll)\n---\n',
       f'# {d["title"]}\n\n*{d["subtitle"]}.*\n\nA documentary you scroll: each scene is a moving drawing with its words beside it and its source under it. There is no sound or narration. Every scene names its source: my sites (dieabdulhadi.com, dieabdulhadi.online), this repository\'s research, or published science. Lines in my own words from the sites are kept as written.\n']
for i, s in enumerate(d["scenes"], 1):
    out.append(f'\n## Scene {i}: {s["title"]}\n')
    out.append(f'DRAWING: {s["visual"]}  \nWORDS ({s["voice"]}):\n')
    out += [f'> {l}\n' for l in s["lines"]]
    out.append(f'\nCAPTION: {s["screen"]}  \nSOURCE: {s["source"]}\n')
open(f'{outdir}/script.md', 'w').write(''.join(out))
print(outdir, len(d["scenes"]), 'scenes')
