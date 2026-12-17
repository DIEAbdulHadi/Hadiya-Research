"""Builds paper.md from template.md: every {{key}} is filled from the results files, so no number is typed by hand.
Run: python3 make_paper.py   (then check_numbers.py re-reads every number in paper.md against the files)"""
import os, sys, json, re, numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.join(HERE,'..')
sys.path.insert(0,os.path.join(ROOT,'..','..','benchmarks')); import lib
S1=json.load(open(os.path.join(ROOT,'stage1-state-of-the-art','results.json')))
S2=json.load(open(os.path.join(ROOT,'stage2-our-improvement','test2.json')))
sys.path.insert(0,os.path.join(ROOT,'stage1-state-of-the-art')); from report import PUB, NAMES
def vals(R,b,m,buf):
    d={r['job'][3]:100*r['acc'] for r in R if r['job'][0]==b and r['job'][1]==m and r['job'][2]==buf}; return [d[s] for s in sorted(d)]
V={}
B=[('seq-mnist','smn'),('perm-mnist','pmn'),('rot-mnist','rmn')]
for b,ab in B:
    for m in NAMES:
        for buf in ((0,) if m in ('sgd','joint') else (200,500,5120)):
            v=vals(S1,b,m,buf)
            if v: V[f'{ab}_{m}_{buf}']='%.2f'%np.mean(v); V[f'{ab}_{m}_{buf}_sd']='%.2f'%np.std(v,ddof=1)
    for buf in (200,500,5120):
        for m in ('clser_plus','derpp_plus'):
            v=vals(S2,b,m,buf)
            if v: V[f'{ab}_{m}_{buf}']='%.2f'%np.mean(v); V[f'{ab}_{m}_{buf}_sd']='%.2f'%np.std(v,ddof=1)
        o=vals(S2,b,'clser_plus',buf); c=vals(S1,b,'clser',buf)
        if o and c:
            t=lib.paired_test(o,c); V[f'{ab}_gain_{buf}']='%+.2f'%t['diff']; V[f'{ab}_gain_{buf}_ci']='%+.2f to %+.2f'%(t['ci_low'],t['ci_high']); V[f'{ab}_gain_{buf}_p']='%.1g'%t['p_t']
        d=vals(S2,b,'derpp_plus',buf)
        if o and d:
            t=lib.paired_test(o,d); V[f'{ab}_vsctrl_{buf}']='%+.2f'%t['diff']; V[f'{ab}_vsctrl_{buf}_p']='%.2g'%t['p_t']
# reproduction tally
n=ok=0
for (b,m,buf),(mu,sd) in PUB.items():
    ab=dict(B)[b]; k=f'{ab}_{m}_{buf}'
    if k in V: n+=1; ok+=abs(float(V[k])-mu)<=max(2*sd,2.)
V['n_pub']=str(n); V['n_match']=str(ok)
for (b,m,buf),(mu,sd) in PUB.items(): V[f'pub_{dict(B)[b]}_{m}_{buf}']='%.2f'%mu
# validation (selection) numbers, including the rounds that did not help
SD=os.path.join(ROOT,'stage2-our-improvement')
for r_file,tag in (('selection_round3_aug_bal.json','r3'),('selection_round1_ace_der_fwd.json','r1')):
    R=json.load(open(os.path.join(SD,r_file))); by={}
    for r in R:
        b,v,buf,sd,_=r['job']; by.setdefault((dict(B)[b],buf,tuple(v)),[]).append(100*r['acc'])
    for (ab,buf,v),x in by.items():
        if tag=='r3': V[f'r3_{ab}_{buf}_a{v[3]}b{v[4]}']='%.2f'%np.mean(x)
        else: V[f'r1_{ab}_{buf}_'+'_'.join(str(t).replace('.','p') for t in v)]='%.2f'%np.mean(x)
P=json.load(open(os.path.join(SD,'posthoc_round2_select.json'))); by={}
for r in P:
    if r['job'][1]==200:
        for k,x in r['res'].items(): by.setdefault(k,[]).append(100*x)
V['r2_none_200']='%.2f'%np.mean(by['none']); best=max((k for k in by if k!='none'),key=lambda k:np.mean(by[k])); V['r2_best_200']='%.2f'%np.mean(by[best])
S3=json.load(open(os.path.join(ROOT,'stage3-hadiya','summary3.json')))
for k,d in S3.items():
    b,buf=k.split('/'); b={'seq-mnist':'smn','rot-mnist':'rmn','perm-mnist':'pmn'}[b]; t=d['vs_stage2']
    V[f'h3_{b}_{buf}']='%.2f'%d['hadiya']; V[f'h3_{b}_{buf}_s2']='%.2f'%d['stage2']; V[f'h3_{b}_{buf}_clser']='%.2f'%d['clser']
    V[f'h3_{b}_{buf}_d']='%+.2f'%t['diff']; V[f'h3_{b}_{buf}_ci']='[%+.2f, %+.2f]'%(t['ci_low'],t['ci_high']); V[f'h3_{b}_{buf}_p']='%.2g'%t['p_t']
    g=d['chosen']; V[f'h3_{b}_{buf}_ch']=('sleep %d'%g['sleep'] if g['sleep'] else '')+(' + ' if g['sleep'] and g['varied'] else '')+('varied memory' if g['varied'] else '') or 'neither'
# CIFAR-10 at GPU scale: gpu04c (CLS-ER against my stage 2, 5 seeds) and gpu04b (her sleep on stage 2, seeds 0 to 2)
import csv
GR=os.path.join(ROOT,'..','..','release','gpu','results')
GC=list(csv.DictReader(open(os.path.join(GR,'gpu04c_forgetting_cifar10_fixed','results.csv'))))
GB=list(csv.DictReader(open(os.path.join(GR,'gpu04b_forgetting_cifar10_hadiya_fixed','results.csv'))))
def gv(R,buf,m,seeds=None): d={int(r['seed']):float(r['class_il']) for r in R if r['buffer']==str(buf) and r['method']==m}; return [d[k] for k in sorted(d) if seeds is None or k in seeds]
for buf in (200,500):
    c=gv(GC,buf,'clser'); b=gv(GC,buf,'clser_bal'); V[f'gc_clser_{buf}']='%.2f'%np.mean(c); V[f'gc_bal_{buf}']='%.2f'%np.mean(b)
    t=lib.paired_test(b,c); V[f'gc_d_{buf}']='%+.2f'%t['diff']; V[f'gc_p_{buf}']='%.1g'%t['p_t']
    sl=gv(GB,buf,'clser_bal_sleep400'); S3=(0,1,2); c3=gv(GC,buf,'clser',S3); b3=gv(GC,buf,'clser_bal',S3)
    V[f'gb_sleep_{buf}']='%.2f'%np.mean(sl); V[f'gb_clser_{buf}']='%.2f'%np.mean(c3); V[f'gb_bal_{buf}']='%.2f'%np.mean(b3)
    for nm,o in (('vbal',b3),('vclser',c3)):
        t=lib.paired_test(sl,o); V[f'gb_{nm}_{buf}']='%+.2f'%t['diff']; V[f'gb_{nm}_p_{buf}']='%.2f'%t['p_t']
tpl=open(os.path.join(HERE,'template.md')).read()
missing=sorted(set(re.findall(r'\{\{(\w+)\}\}',tpl))-set(V))
if missing: sys.exit('missing keys: '+', '.join(missing))
out=re.sub(r'\{\{(\w+)\}\}',lambda m:V[m.group(1)],tpl)
open(os.path.join(HERE,'paper.md'),'w').write(out); json.dump(V,open(os.path.join(HERE,'numbers.json'),'w'),indent=0,sort_keys=True)
print('paper.md written,',len(set(re.findall(r'\{\{(\w+)\}\}',tpl))),'numbers filled')
