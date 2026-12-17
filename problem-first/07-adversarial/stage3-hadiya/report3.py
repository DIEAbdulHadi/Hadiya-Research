"""Stage 3 table for problem 7: Hadiya's family against the stage-2 network refusing equally often. Writes results.md and
summary3.json. Percentages of the first 1,000 test images under the worst of all attacks; clean numbers on all 10,000."""
import os, sys, json, numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,'..','..','..','benchmarks')); import lib
R=sorted(json.load(open(os.path.join(HERE,'attack3.json'))),key=lambda r:r['seed']); assert len(R)==5
g=lambda who,part,m:[100*r[f'{who}_{part}'][m] for r in R]
md=['# Stage 3: Hadiya\'s family against one network refusing as often','','Produced by `python3 report3.py`. Mean (SD) over 5 seeds, %.','',
    '| | Clean: answered | Clean: right | Attacked: wrong (harm) | Attacked: refused | Attacked: right |','|---|---|---|---|---|---|']
S={}
for who,lab in (('family','Hadiya\'s family (answers only when all three agree)'),('rival','Stage-2 network, refusing below a threshold (equal clean coverage)')):
    row=[g(who,'clean','coverage'),g(who,'clean','acc'),g(who,'attacked','harm'),g(who,'attacked','refused'),g(who,'attacked','robust_acc')]
    md.append('| %s | '%lab+' | '.join('%.2f (%.2f)'%(np.mean(v),np.std(v,ddof=1)) for v in row)+' |')
    S[who]=dict(clean_coverage=row[0],clean_acc=row[1],harm=row[2],refused=row[3],robust_acc=row[4])
nr=[100*r['stage2_no_refusal_robust_acc'] for r in R]; S['stage2_no_refusal_robust_acc']=nr
md+=['','Stage-2 network answering everything (no refusal), right under the same untargeted attacks: %.2f (%.2f).'%(np.mean(nr),np.std(nr,ddof=1)),'','## Family minus rival, paired by seed','']
for m,lab in (('harm','harm'),('robust_acc','right under attack'),('refused','refused under attack'),('clean_acc','right on clean images')):
    t=lib.paired_test(S['family'][m],S['rival'][m]); S['test_'+m]=t
    md.append('- **%s:** %+.2f points [%+.2f, %+.2f], p = %.2g'%(lab,t['diff'],t['ci_low'],t['ci_high'],t['p_t']))
S['val_coverage']=[100*r['val_coverage'] for r in R]
json.dump(S,open(os.path.join(HERE,'summary3.json'),'w'),indent=1)
open(os.path.join(HERE,'results.md'),'w').write('\n'.join(md)); print('\n'.join(md))
