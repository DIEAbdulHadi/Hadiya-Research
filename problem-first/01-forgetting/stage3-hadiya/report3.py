"""Stage 3 table for problem 1: Hadiya's way (varied memory, sleep) on top of the stage-2 method, chosen on validation,
then tested on seeds 0-9 against the stage-2 method and against CLS-ER as published, paired by seed. Writes results.md."""
import os, sys, json, numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,'..','..','..','benchmarks')); import lib
sys.path.insert(0,HERE); from h3 import chosen3
SEL=json.load(open(os.path.join(HERE,'select3.json'))); T3=json.load(open(os.path.join(HERE,'test3.json')))
T2=json.load(open(os.path.join(HERE,'..','stage2-our-improvement','test2.json'))); S1=json.load(open(os.path.join(HERE,'..','stage1-state-of-the-art','results.json')))
md=['# Stage 3: Hadiya\'s way on top of the stage-2 method','','Produced by `python3 report3.py`. Final average accuracy (%) over all tasks, test seeds 0-9.','']
summary={}
for bench in ('seq-mnist','rot-mnist','perm-mnist'):
    md+=['## '+bench,'','| Buffer | Chosen on validation | Validation (all settings) | Hadiya | Stage 2 | CLS-ER | Hadiya - stage 2 | Hadiya - CLS-ER |','|---|---|---|---|---|---|---|---|']
    for buf in (200,500,5120):
        if not any(r['job'][0]==bench and r['job'][1]==buf for r in SEL): continue
        g,val=chosen3(SEL,bench,buf)
        h={r['job'][2]:r['acc'] for r in T3 if r['job'][0]==bench and r['job'][1]==buf}
        c1={r['job'][3]:r['acc'] for r in S1 if r['job'][0]==bench and r['job'][1]=='clser' and r['job'][2]==buf}
        c2=c1 if bench=='perm-mnist' else {r['job'][3]:r['acc'] for r in T2 if r['job'][0]==bench and r['job'][1]=='clser_plus' and r['job'][2]==buf}
        s=sorted(set(h)&set(c2)&set(c1))
        if len(s)<10: md.append('| %d | sleep %d, varied %d | | %d of 10 seeds done | | | | |'%(buf,g['sleep'],g['varied'],len(s))); continue
        t2=lib.paired_test([100*h[i] for i in s],[100*c2[i] for i in s]); t1=lib.paired_test([100*h[i] for i in s],[100*c1[i] for i in s])
        vs=', '.join('%s: %.2f'%(k,100*v) for k,v in sorted(val.items()))
        md.append('| %d | sleep %d, varied %d | %s | %.2f | %.2f | %.2f | %+.2f [%+.2f, %+.2f], p = %.2g | %+.2f, p = %.2g |'%(buf,g['sleep'],g['varied'],vs,100*np.mean([h[i] for i in s]),100*np.mean([c2[i] for i in s]),100*np.mean([c1[i] for i in s]),t2['diff'],t2['ci_low'],t2['ci_high'],t2['p_t'],t1['diff'],t1['p_t']))
        summary['%s/%d'%(bench,buf)]=dict(chosen=g,validation=val,hadiya=100*np.mean([h[i] for i in s]),stage2=100*np.mean([c2[i] for i in s]),clser=100*np.mean([c1[i] for i in s]),vs_stage2=t2,vs_clser=t1)
    md.append('')
md.append('On Permuted MNIST stage 2 kept CLS-ER unchanged, so there the stage-2 column is CLS-ER itself.')
json.dump(summary,open(os.path.join(HERE,'summary3.json'),'w'),indent=1)
open(os.path.join(HERE,'results.md'),'w').write('\n'.join(md)); print('\n'.join(md))
