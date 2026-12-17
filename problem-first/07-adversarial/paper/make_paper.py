"""Builds paper.md from template.md: every {{key}} is filled from the results files, so no number is typed by hand.
Run: python3 make_paper.py   (then check_numbers.py confirms the paper matches the files and the code)"""
import os, sys, json, re, numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.join(HERE,'..')
sys.path.insert(0,os.path.join(ROOT,'..','..','benchmarks')); import lib
S1=json.load(open(os.path.join(ROOT,'stage1-state-of-the-art','results.json')))
R2=json.load(open(os.path.join(ROOT,'stage2-our-improvement','runs2.json')))
SEL=json.load(open(os.path.join(ROOT,'stage2-our-improvement','select2.json')))
COLS=('clean','fgsm','pgd40','pgd100x2'); V={}
A={}
for r in S1: A.setdefault(r['kind'],{})[r['seed']]=r
for r in R2:
    for k,v in r.items():
        if isinstance(v,dict): A.setdefault('s2_'+k.replace('+','_'),{})[r['seed']]=v
seeds=lambda k:sorted(A[k])
for k in A:
    for c in COLS:
        v=[A[k][s][c] for s in seeds(k)]; V[f'{k}_{c}']='%.2f'%np.mean(v); V[f'{k}_{c}_sd']='%.2f'%np.std(v,ddof=1)
    if k.startswith('s2_'):
        V[f'{k}_val']='%.2f'%np.mean([A[k][s]['val_pgd40'] for s in seeds(k)])
def test(a,b,name):
    s=sorted(set(A[a])&set(A[b]))
    for c in COLS:
        t=lib.paired_test([A[a][i][c] for i in s],[A[b][i][c] for i in s])
        V[f'{name}_{c}']='%+.2f'%t['diff']; V[f'{name}_{c}_ci']='[%+.2f, %+.2f]'%(t['ci_low'],t['ci_high']); V[f'{name}_{c}_p']='%.2g'%t['p_t']
test('trades','pgd_at','tr_vs_at')
ch='s2_'+SEL['chosen'].replace('+','_'); test(ch,'s2_pgd_at','ch_vs_at')
for k in ('s2_pgd_at_ema','s2_pgd_at_ramp','s2_pgd_at_ramp_ema'): test(k,'s2_pgd_at',k[3:]+'_vs_at')
NAMES={'pgd_at':'PGD adversarial training','pgd_at+ema':'weight averaging','pgd_at_ramp':'the ramped attack budget','pgd_at_ramp+ema':'the ramped budget with weight averaging'}
V['chosen']=NAMES[SEL['chosen']]; V['mins_per_run']='%d'%round(np.mean([r['secs'] for r in R2])/60)
V['same_rerun']='yes' if all(abs(A['pgd_at'][s]['pgd100x2']-A['s2_pgd_at'][s]['pgd100x2'])<1e-9 for s in seeds('pgd_at')) else 'no'
S3P=os.path.join(ROOT,'stage3-hadiya','summary3.json')
if os.path.exists(S3P):
    S3=json.load(open(S3P)); f2=lambda v:'%.2f'%np.mean(v); sd=lambda v:'%.2f'%np.std(v,ddof=1)
    for who,ab in (('family','fam'),('rival','riv')):
        for m,k in (('clean_coverage','cov'),('clean_acc','acc'),('harm','harm'),('refused','ref'),('robust_acc','rob')):
            V[f's3_{ab}_{k}']=f2(S3[who][m]); V[f's3_{ab}_{k}_sd']=sd(S3[who][m])
    V['s3_nr']=f2(S3['stage2_no_refusal_robust_acc']); V['s3_nr_sd']=sd(S3['stage2_no_refusal_robust_acc'])
    for m in ('harm','robust_acc','refused','clean_acc'):
        t=S3['test_'+m]; V[f's3_t_{m}']='%+.2f'%t['diff']; V[f's3_t_{m}_ci']='[%+.2f, %+.2f]'%(t['ci_low'],t['ci_high']); V[f's3_t_{m}_p']='%.2g'%t['p_t']
    T3=json.load(open(os.path.join(ROOT,'stage3-hadiya','train3.json')))
    raw={t['seed']:t['clean'] for t in T3 if t['view']=='raw'}; ramp={r['seed']:r['pgd_at_ramp']['clean'] for r in R2 if 'pgd_at_ramp' in r}
    V['s3_raw_same']='yes' if sorted(raw)==sorted(ramp) and all(abs(raw[s]-ramp[s])<1e-9 for s in raw) else 'no'
    for v in ('coarse','smooth'): V[f's3_{v}_clean']='%.2f'%np.mean([t['clean'] for t in T3 if t['view']==v])
    V['s3_worse_seeds']='%d'%sum(1 for a,b in zip(S3['family']['harm'],S3['rival']['harm']) if a>b)
tpl=open(os.path.join(HERE,'template.md')).read()
missing=sorted(set(re.findall(r'\{\{(\w+)\}\}',tpl))-set(V))
if missing: sys.exit('missing: '+', '.join(missing))
open(os.path.join(HERE,'paper.md'),'w').write(re.sub(r'\{\{(\w+)\}\}',lambda m:V[m.group(1)],tpl))
json.dump(V,open(os.path.join(HERE,'numbers.json'),'w'),indent=0,sort_keys=True)
print('paper.md written,',len(set(re.findall(r'\{\{(\w+)\}\}',tpl))),'numbers filled')
