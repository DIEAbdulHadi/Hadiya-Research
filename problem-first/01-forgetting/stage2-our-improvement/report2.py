"""Stage 2 tables: ours (CLS-ER + augmented memories, balanced buffer where chosen) against the best published method
rerun in stage 1 (CLS-ER) and against DER++, and the DER++ control with the same additions; paired over seeds 0-9."""
import os, sys, json, numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,'..','..','..','benchmarks'))
import lib
S1=json.load(open(os.path.join(HERE,'..','stage1-state-of-the-art','results.json'))); S2=json.load(open(os.path.join(HERE,'test2.json')))
def vals(R,b,m,buf):
    d={r['job'][3]:100*r['acc'] for r in R if r['job'][0]==b and r['job'][1]==m and r['job'][2]==buf}; return [d[s] for s in sorted(d)] if len(d)==10 else None
md=['# Stage 2: our improvement on the test sets','','Produced by `python3 report2.py`. Accuracy (%) after the last task, mean (SD) over seeds 0-9; differences are paired by seed.','']
for b,title in [('seq-mnist','Seq-MNIST, Class-IL'),('perm-mnist','Permuted MNIST, Domain-IL'),('rot-mnist','Rotated MNIST, Domain-IL')]:
    rows=[]
    for buf in (200,500,5120):
        ours=vals(S2,b,'clser_plus',buf); ctrl=vals(S2,b,'derpp_plus',buf); cls=vals(S1,b,'clser',buf); dpp=vals(S1,b,'derpp',buf)
        if not ours or not cls: continue
        ch=[r['over'] for r in S2 if r['job'][0]==b and r['job'][1]=='clser_plus' and r['job'][2]==buf][0]
        def cmp(a,c):
            t=lib.paired_test(a,c); return '%+.2f [%+.2f, %+.2f], p %.2g'%(t['diff'],t['ci_low'],t['ci_high'],t['p_t'])
        rows.append('| %d | %s | %.2f (%.2f) | %.2f (%.2f) | %s | %s | %s |'%(buf,('aug %d, balanced %s'%(ch['aug'],'yes' if ch['bal'] else 'no')),np.mean(ours),np.std(ours,ddof=1),np.mean(cls),np.std(cls,ddof=1),cmp(ours,cls),cmp(ours,dpp) if dpp else '-',('%.2f; ours %s'%(np.mean(ctrl),cmp(ours,ctrl))) if ctrl else '-'))
    if rows:
        md+=['### '+title,'','| Buffer | Chosen on validation | Ours | CLS-ER (best published, rerun) | Ours minus CLS-ER | Ours minus DER++ | DER++ with the same additions |','|---|---|---|---|---|---|---|']+rows+['']
open(os.path.join(HERE,'results_test.md'),'w').write('\n'.join(md)); print('\n'.join(md))
