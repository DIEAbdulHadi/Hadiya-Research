"""Problem 8, stage 2: every candidate refusal score, chosen on the held-out 5,000 images, then tested.
Two cost classes are kept apart, because a fair comparison needs the same training cost:
  one network   (baseline: softmax response)          candidates may look at the 5 shifted copies at test time
  three networks (baseline: deep ensemble, softmax response)
  python3 report2.py   # needs probs/ from sel2.py val; writes select2.json, test2.json and results.md
On the test set only the scores without shifted copies are computed, from the stage-1 networks' saved outputs: every
shifted-copy score lost to plain softmax response on validation, so the 15 test networks were not retrained for them."""
import os, sys, json, numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); S1=os.path.join(HERE,'..','stage1-state-of-the-art')
sys.path.insert(0,S1); sys.path.insert(0,os.path.join(HERE,'..','..','..','benchmarks')); import lib
from sel import load, rc
import torch
LAM=(0.5,1.,2.)
def score(P,name):
    """P: members x views x N x 10. Returns (confidence, predicted class)."""
    if name.startswith('one_'): P=P[:1]
    tta='tta' in name
    Q=P if tta else P[:,:1]                       # use all 5 views or only the original image
    flat=Q.reshape(-1,*Q.shape[2:]); m=flat.mean(0); c=m.argmax(1); mc=m[np.arange(len(c)),c]
    base=name.split('_',1)[1].replace('tta_','')
    if base=='sr': return mc,c
    if base=='doctor': return (m**2).sum(1),c
    if base.startswith('std'):
        lam=float(base[3:]); s=flat[:,np.arange(len(c)),c].std(0); return mc-lam*s,c
    if base=='agree':
        a=(flat.argmax(2)==c).mean(0); return 10*a+mc,c
    raise ValueError(name)
NAMES=['one_sr','one_doctor','one_tta_sr','one_tta_doctor','one_tta_agree']+['one_tta_std%g'%l for l in LAM]+\
      ['ens_sr','ens_doctor','ens_agree','ens_tta_sr','ens_tta_agree']+['ens_std%g'%l for l in LAM]+['ens_tta_std%g'%l for l in LAM]
def labels(val):
    x,y=load('train'); g=torch.Generator().manual_seed(1234); p=torch.randperm(len(y),generator=g)
    return y[p[:5000]].numpy() if val else load('test')[1].numpy()
def groups(val):
    """networks grouped as ensembles of 3; for one-network scores every network counts on its own"""
    if val: return [(100,101,102),(103,104,105)]
    return [(k,k+5,k+10) for k in range(5)]
def evaluate(val):
    y=labels(val); tag='val' if val else 'test'; R={n:[] for n in NAMES}
    for grp in groups(val):
        if val: P=np.stack([np.load(os.path.join(HERE,'probs','val_seed%d.npy'%s)) for s in grp])
        else:   # the shifted copies lost on validation, so the test set needs only the stage-1 networks' own outputs
            P=np.stack([np.load(os.path.join(S1,'probs','plain_seed%d.npy'%s))[None] for s in grp])
        for n in NAMES:
            if not val and 'tta' in n: continue
            if n.startswith('one_'):
                if val:   # every validation network counts on its own
                    for i in range(len(grp)):
                        conf,c=score(P[i:i+1],n); R[n].append(rc(conf,(c==y).astype(float)))
                else:     # test seed k: network k, as in stage 1
                    conf,c=score(P,n); R[n].append(rc(conf,(c==y).astype(float)))
            else:
                conf,c=score(P,n); R[n].append(rc(conf,(c==y).astype(float)))
    return R
if __name__=='__main__':
    V=evaluate(True); sel={}
    for cls in ('one','ens'):
        c={n:float(np.mean([r['aurc'] for r in V[n]])) for n in NAMES if n.startswith(cls+'_')}
        sel[cls]=dict(aurc_val=c,chosen=min(c,key=c.get))
    json.dump(sel,open(os.path.join(HERE,'select2.json'),'w'),indent=1)
    for cls in sel: print(cls,'chosen',sel[cls]['chosen'],{k:round(1000*v,3) for k,v in sorted(sel[cls]['aurc_val'].items(),key=lambda t:t[1])})
    T={k:v for k,v in evaluate(False).items() if v}
    md=['# Stage 2: test results','','Produced by `python3 report2.py`. Choices were made on the 5,000 held-out images only (`select2.json`); the test images were used once. AURC x1000 (lower is better), selective error (%), mean (SD) over 5 test seeds; paired t-test and Wilcoxon against the baseline of the same cost.','']
    for cls,base,title in (('one','one_sr','One network'),('ens','ens_sr','Three networks')):
        ch=sel[cls]['chosen']; md+=['## '+title,'','| Score | Chosen on validation | AURC x1000 | Error at 95%% | at 90%% | at 80%% | at 70%% | Against %s |'%base,'|---|---|---|---|---|---|---|---|']
        b=[1000*r['aurc'] for r in T[base]]
        for n in sorted([n for n in T if n.startswith(cls+'_')],key=lambda n:np.mean([r['aurc'] for r in T[n]])):
            a=[1000*r['aurc'] for r in T[n]]; e=lambda k:np.mean([100*r['err@%d'%k] for r in T[n]])
            t=lib.paired_test(a,b) if n!=base else None
            cmp='baseline' if t is None else '%+.3f [%+.3f, %+.3f], p %.2g, Wilcoxon %.2g'%(t['diff'],t['ci_low'],t['ci_high'],t['p_t'],t['p_wilcoxon'])
            md.append('| %s | %s | %.3f (%.3f) | %.2f | %.2f | %.2f | %.2f | %s |'%(n,'**yes**' if n==ch else '',np.mean(a),np.std(a,ddof=1),e(95),e(90),e(80),e(70),cmp))
        md.append('')
    open(os.path.join(HERE,'results.md'),'w').write('\n'.join(md)); print('\n'.join(md))
    json.dump(T,open(os.path.join(HERE,'test2.json'),'w'))
