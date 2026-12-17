"""Turns the built website (site/html/) into an Astro project (site/astro/), page for page, the way dieabdulhadi.com is built.
Every page keeps its own words and drawings; the head and the script go into one layout.
Run from the repository root:  python3 tools/theory_site/to_astro.py site/html site/astro
Then:  cd site/astro && npm install && npm run build      (the static site is written to site/astro/dist/)"""
import os, sys, re, json, shutil, html
SRC,OUT=sys.argv[1],sys.argv[2]; ROOT=os.getcwd()
for d in ('src/pages','src/bodies','src/layouts','public/assets'): os.makedirs(os.path.join(OUT,d),exist_ok=True)
for d in ('src/pages','src/bodies'):
    for f in os.listdir(os.path.join(OUT,d)): os.remove(os.path.join(OUT,d,f))
json.dump({"name":"hadiya-research-site","type":"module","version":"1.0.0","private":True,
           "scripts":{"dev":"astro dev","build":"astro build","preview":"astro preview"},"dependencies":{"astro":"^5.18.2"}},
          open(os.path.join(OUT,'package.json'),'w'),indent=2)
open(os.path.join(OUT,'astro.config.mjs'),'w').write("""import { defineConfig } from 'astro/config';
// Static pages with the same file names as the plain build (results.html, problem-01.html, ...), so every link keeps working.
export default defineConfig({ site: 'https://research.dieabdulhadi.com', output: 'static', build: { format: 'file' } });
""")
open(os.path.join(OUT,'.gitignore'),'w').write('node_modules/\ndist/\n.astro/\n')
open(os.path.join(OUT,'src/layouts/Page.astro'),'w').write("""---
// One layout for every page: the head, the fonts, the stylesheet and the script that draws and reveals.
const { title, description } = Astro.props;
---
<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content={description}>
<meta name="theme-color" content="#060408">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,400;0,500;0,600;1,400&family=IBM+Plex+Mono:wght@300;400&display=swap" rel="stylesheet">
<link rel="stylesheet" href="assets/theme.css"></head>
<body><slot /><script is:inline src="assets/theme.js"></script></body></html>
""")
for f in os.listdir(os.path.join(SRC,'assets')): shutil.copy2(os.path.join(SRC,'assets',f),os.path.join(OUT,'public','assets',f))
n=0
for f in sorted(os.listdir(SRC)):
    if not f.endswith('.html'): continue
    s=open(os.path.join(SRC,f)).read()
    title=html.unescape(re.search(r'<title>(.*?)</title>',s,re.S).group(1)); desc=html.unescape(re.search(r'<meta name="description" content="(.*?)">',s,re.S).group(1))
    body=re.search(r'<body>(.*)</body>',s,re.S).group(1); body=re.sub(r'<script src="assets/theme.js"></script>\s*$','',body.strip())
    body=body.replace('href="../../documentaries/','href="documentaries/')
    name=f[:-5]
    open(os.path.join(OUT,'src/bodies',name+'.html'),'w').write(body)
    open(os.path.join(OUT,'src/pages',name+'.astro'),'w').write(f"""---
import Page from '../layouts/Page.astro';
import body from '../bodies/{name}.html?raw';
const title = {json.dumps(title)};
const description = {json.dumps(desc)};
---
<Page title={{title}} description={{description}}><Fragment set:html={{body}} /></Page>
""")
    n+=1
# the documentaries are served beside the pages
docs=os.path.join(ROOT,'documentaries'); dst=os.path.join(OUT,'public','documentaries')
if os.path.isdir(docs):
    shutil.rmtree(dst,ignore_errors=True)
    for d in sorted(os.listdir(docs)):
        if os.path.exists(os.path.join(docs,d,'index.html')):
            os.makedirs(os.path.join(dst,d),exist_ok=True)
            for g in os.listdir(os.path.join(docs,d)):
                if g.endswith(('.html','.json','.js','.css','.svg','.png','.md')):
                    t=os.path.join(dst,d,g); shutil.copy2(os.path.join(docs,d,g),t)
                    if g.endswith('.html'):
                        h=open(t).read().replace('../../site/html/','../../').replace('../../site/html/','../../'); open(t,'w').write(h)
print('Astro project written:',n,'pages, documentaries copied')
