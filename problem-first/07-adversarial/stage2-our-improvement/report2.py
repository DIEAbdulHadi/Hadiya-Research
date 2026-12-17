"""Stage 2 table for problem 7: the candidate chosen on held-out data, then its test numbers against PGD adversarial
training, paired by seed. Writes select2.json and results.md."""
import os, sys, json, numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,'..','..','..','benchmarks')); import lib
R=json.load(open(os.path.join(HERE,'runs2.json'))); C={}
for r in R:
    for k,v in r.items():
        if isinstance(v,dict): C.setdefault(k,{})[r['seed']]=v
NAMES={'pgd_at':'PGD adversarial training (stage 1, rerun)','pgd_at+ema':'... with weight averaging',
       'pgd_at_ramp':'... with the attack budget ramped up','pgd_at_ramp+ema':'... ramped up, with weight averaging'}
COLS=[('clean','Clean (10,000)'),('fgsm','FGSM'),('pgd40','PGD-40'),('pgd100x2','PGD-100, 2 restarts')]
seeds=sorted(set.intersection(*[set(v) for v in C.values()])); assert len(seeds)==5, seeds
val={k:float(np.mean([C[k][s]['val_pgd40'] for s in seeds])) for k in NAMES}
best=max(val,key=val.get); json.dump(dict(val_pgd40=val,chosen=best,seeds=seeds),open(os.path.join(HERE,'select2.json'),'w'),indent=1)
m=lambda k,c:(np.mean([C[k][s][c] for s in seeds]),np.std([C[k][s][c] for s in seeds],ddof=1))
md=['# Stage 2: adversarial examples on MNIST, eps = 0.3','','Produced by `python3 report2.py`. Accuracy (%), mean (SD) over 5 seeds.','',
    '## Choice on held-out data (PGD-40 on 1,000 of the 5,000 held-out training images)','','| Candidate | Held-out PGD-40 |','|---|---|']
md+=['| %s | %.2f |'%(NAMES[k]+(' **(chosen)**' if k==best else ''),val[k]) for k in NAMES]
md+=['','## Test numbers (attacks on the first 1,000 test images)','','| Candidate | '+' | '.join(c for _,c in COLS)+' |','|---|'+'---|'*len(COLS)]
md+=['| %s | '%NAMES[k]+' | '.join('%.2f (%.2f)'%m(k,c) for c,_ in COLS)+' |' for k in NAMES]
md+=['','## The chosen candidate against PGD adversarial training (paired by seed)','']
T={}
for c,n in COLS:
    t=lib.paired_test([C[best][s][c] for s in seeds],[C['pgd_at'][s][c] for s in seeds]); T[c]=t
    md.append('- **%s:** %+.2f points [%+.2f, %+.2f], p = %.2g'%(n,t['diff'],t['ci_low'],t['ci_high'],t['p_t']))
json.dump(dict(chosen=best,tests=T),open(os.path.join(HERE,'tests2.json'),'w'),indent=1)
open(os.path.join(HERE,'results.md'),'w').write('\n'.join(md)); print('\n'.join(md))
