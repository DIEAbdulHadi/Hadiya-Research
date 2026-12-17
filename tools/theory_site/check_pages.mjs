// Loads every page of site/html/ and every documentary in jsdom with its scripts running, and reports
// script errors, sections that never appear, figures without a drawing, and links to files that do not exist.
// Run from the repo root (needs the jsdom package):  node tools/theory_site/check_pages.mjs
import {JSDOM, VirtualConsole} from 'jsdom'; import fs from 'fs'; import path from 'path';
const pages=[...fs.readdirSync('site/html').filter(f=>f.endsWith('.html')).map(f=>'site/html/'+f),
  ...fs.readdirSync('documentaries').filter(d=>fs.existsSync(`documentaries/${d}/index.html`)).map(d=>`documentaries/${d}/index.html`)];
let bad=0;
for(const f of pages){
  const errs=[]; const vc=new VirtualConsole(); vc.on('jsdomError',e=>{ if(!/Not implemented|Could not load link|getContext/.test(e.message)) errs.push(e.message.slice(0,120)); });
  const html=fs.readFileSync(f,'utf8').replace(/<link[^>]+fonts\.g[^>]+>/g,'');
  const dom=new JSDOM(html,{url:'file://'+path.resolve(f),runScripts:'dangerously',resources:'usable',virtualConsole:vc,pretendToBeVisual:true,
    beforeParse(w){ w.matchMedia=()=>({matches:true}); w.IntersectionObserver=undefined; }});
  await new Promise(r=>{ dom.window.addEventListener('load',r); setTimeout(r,3000); });
  const d=dom.window.document;
  const parts=d.querySelectorAll('article').length, figs=[...d.querySelectorAll('figure')];
  const empty=figs.filter(x=>!x.querySelector('svg,canvas,table')).length;
  const hidden=[...d.querySelectorAll('.reveal')].filter(e=>!e.classList.contains('in')).length;
  const missing=[...d.querySelectorAll('a[href]')].map(a=>a.getAttribute('href')).filter(h=>!/^(https?:|#|mailto:)/.test(h)).filter(h=>!fs.existsSync(path.join(path.dirname(f),h.split('#')[0])));
  const nofig=[...d.querySelectorAll('article')].filter(a=>!a.querySelector('figure')).length;
  if(errs.length||missing.length||empty||hidden||!parts){ bad++; console.log('PROBLEM',f,{parts,empty,hidden,errs:errs.slice(0,2),missing:missing.slice(0,3)}); }
  fs.appendFileSync('/tmp/pagecheck.tsv',`${f}\t${parts}\t${figs.length}\t${nofig}\n`);
  dom.window.close();
}
console.log(pages.length,'pages checked,',bad,'with problems');
