"""Stage 3 table for problem 8: Hadiya's lived-moments score on top of the deep ensemble of 3, k and w chosen on the
held-out images (two validation ensembles, seeds 100-105), then tested on the 5 test ensembles (seeds k, k+5, k+10, as in
stages 1 and 2) against the deep ensemble's own score (softmax response). Writes select3.json, summary3.json, results.md."""
import os, sys, json, numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); S1=os.path.join(HERE,'..','stage1-state-of-the-art')
sys.path.insert(0,S1); sys.path.insert(0,os.path.join(HERE,'..','..','..','benchmarks')); import lib
from sel import load, rc, split
K=(3,5,10,20,50); W=(0.25,0.5,1.,2.,4.)   # k=3 and w=0.25 added after the first grid chose its edge (k=5, w=0.5) on validation
def ens(grp,tag):
    P=np.stack([np.load(os.path.join(HERE,'nn','%s_seed%d_probs.npy'%(tag,s))) for s in grp]); L=np.stack([np.load(os.path.join(HERE,'nn','%s_seed%d_nnlabels.npy'%(tag,s))) for s in grp])
    m=P.mean(0); c=m.argmax(1); return m,c,L
def score(m,c,L,k,w):
    if k is None: return m.max(1)
    agree=(L[:,:,:k]==c[None,:,None]).mean(2).mean(0); return agree+w*m.max(1)
def evaluate(val):
    y=split(0,True)[3].numpy() if val else load('test')[1].numpy(); tag='val' if val else 'test'
    grps=[(100,101,102),(103,104,105)] if val else [(k,k+5,k+10) for k in range(5)]; R={}
    for g in grps:
        m,c,L=ens(g,tag); ok=(c==y).astype(float)
        R.setdefault('ensemble',[]).append(rc(score(m,c,L,None,0),ok))
        for k in K:
            for w in W: R.setdefault('k%d_w%g'%(k,w),[]).append(rc(score(m,c,L,k,w),ok))
    return R
if __name__=='__main__':
    V=evaluate(True); val={n:1000*float(np.mean([r['aurc'] for r in v])) for n,v in V.items()}
    chosen=min(val,key=lambda n:(round(val[n],3),n!='ensemble'))   # ties go to the plain ensemble
    json.dump(dict(aurc_val_x1000=val,chosen=chosen),open(os.path.join(HERE,'select3.json'),'w'),indent=1)
    T=evaluate(False); h=[1000*r['aurc'] for r in T[chosen]]; e=[1000*r['aurc'] for r in T['ensemble']]
    md=['# Stage 3: Hadiya\'s lived-moments score on top of the deep ensemble','','Produced by `python3 report3.py`. AURC x1000, lower is better.','',
        '## Choice on the held-out images (two ensembles of 3)','','| Score | AURC x1000 |','|---|---|']
    md+=['| %s%s | %.3f |'%(n,' **(chosen)**' if n==chosen else '',v) for n,v in sorted(val.items(),key=lambda t:t[1])]
    md+=['','## Test (5 ensembles of 3, the networks of stages 1 and 2)','','| Score | AURC x1000 | Error at 90% coverage | Error at 80% |','|---|---|---|---|']
    for n in dict.fromkeys([chosen,'ensemble']):
        md.append('| %s | %.3f (%.3f) | %.2f | %.2f |'%(n,np.mean([1000*r['aurc'] for r in T[n]]),np.std([1000*r['aurc'] for r in T[n]],ddof=1),100*np.mean([r['err@90'] for r in T[n]]),100*np.mean([r['err@80'] for r in T[n]])))
    t=lib.paired_test(h,e) if chosen!='ensemble' else None
    if t: md+=['','**%s minus the deep ensemble:** %+.3f [%+.3f, %+.3f], p = %.2g, better on %d of 5 seeds'%(chosen,t['diff'],t['ci_low'],t['ci_high'],t['p_t'],sum(a<b for a,b in zip(h,e)))]
    json.dump(dict(chosen=chosen,val=val,test={n:[1000*r['aurc'] for r in v] for n,v in T.items()},err={n:{c:[100*r[c] for r in v] for c in ('err@90','err@80')} for n,v in T.items()},vs_ensemble=t),open(os.path.join(HERE,'summary3.json'),'w'),indent=1)
    open(os.path.join(HERE,'results.md'),'w').write('\n'.join(md)); print('\n'.join(md))
