"""Stage 1 table for problem 7: mean (SD) over 5 seeds; paired t-tests of TRADES against PGD adversarial training."""
import os, sys, json, numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,'..','..','..','benchmarks')); import lib
R=json.load(open(os.path.join(HERE,'results.json'))); M={}
for r in R: M.setdefault(r['kind'],{})[r['seed']]=r
COLS=[('clean','Clean (10,000)'),('fgsm','FGSM'),('pgd40','PGD-40'),('pgd100x2','PGD-100, 2 restarts')]
NAMES={'plain':'Plain training','pgd_at':'PGD adversarial training (Madry et al. 2018)','trades':'TRADES, beta 6 (Zhang et al. 2019)'}
md=['# Stage 1: adversarial examples on MNIST, eps = 0.3','','Produced by `python3 report.py`. Accuracy (%), mean (SD) over 5 seeds; attacks on the first 1,000 test images.','',
    '| Method | '+' | '.join(c for _,c in COLS)+' |','|---|'+'---|'*len(COLS)]
for k in ('plain','pgd_at','trades'):
    if k not in M: continue
    s=sorted(M[k]); md.append('| %s | '%NAMES[k]+' | '.join('%.2f (%.2f)'%(np.mean([M[k][i][c] for i in s]),np.std([M[k][i][c] for i in s],ddof=1)) for c,_ in COLS)+' |')
if 'pgd_at' in M and 'trades' in M:
    s=sorted(set(M['pgd_at'])&set(M['trades'])); md+=['','## TRADES against PGD adversarial training (paired by seed)','']
    for c,n in COLS:
        t=lib.paired_test([M['trades'][i][c] for i in s],[M['pgd_at'][i][c] for i in s])
        md.append('- **%s:** %+.2f points [%+.2f, %+.2f], p = %.2g'%(n,t['diff'],t['ci_low'],t['ci_high'],t['p_t']))
open(os.path.join(HERE,'results.md'),'w').write('\n'.join(md)); print('\n'.join(md))
