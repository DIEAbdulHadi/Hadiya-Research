"""Problem 6, stage 2: can an after-training fix keep calibration under rotation, when the kind of shift is known ahead
(rotations) but the test images are not? Everything is fitted on the held-out 5,000 training images, rotated by the same
13 angles; the test images are used once. No network is retrained: all candidates use stage 1's saved logits.
Candidates, each for one network (plain) and for the deep ensemble of 3 (averaged probabilities, then calibrated):
  ts_clean   one temperature fitted on the unrotated held-out images (Guo et al. 2017; stage 1's baseline)
  ts_shift   one temperature fitted on the held-out images at all 13 angles
  ats_shift  a temperature for each input, log T = a + b * (standardised entropy of the uncalibrated prediction), fitted on the rotated
             held-out images (in the spirit of adaptive temperature scaling, e.g. Joy et al. 2023; Balanya et al. 2024)
Choice: the candidate with the lowest ECE averaged over all 13 angles (0 included) on the held-out images, separately for one
network and for three, so that a fix may not buy calibration under shift by spoiling it on clean data.
  python3 cal2.py     # writes select2.json, test2.json and results.md"""
import os, sys, json, numpy as np, torch
HERE=os.path.dirname(os.path.abspath(__file__)); S1=os.path.join(HERE,'..','stage1-state-of-the-art')
sys.path.insert(0,S1); sys.path.insert(0,os.path.join(HERE,'..','..','..','benchmarks')); import lib
from cal import ANGLES, data
import importlib.util as _u
_spec=_u.spec_from_file_location('cal_report',os.path.join(S1,'report.py')); _r=_u.module_from_spec(_spec); _spec.loader.exec_module(_r)
softmax,metrics,load=_r.softmax,_r.metrics,_r.load
def logp_of(kind,seeds,split):
    """log of the (averaged) probabilities: angles x N x 10"""
    P=np.mean([softmax(load(kind,s)[0 if split=='val' else 1]) for s in seeds],0); return np.log(P+1e-12)
def fit(Z,y,adaptive):
    """Z: angles x N x 10 log-probabilities, y: N labels; returns (a,b,mu,sd) for log T = a + b*(H-mu)/sd, H the entropy"""
    Zt=torch.tensor(Z.reshape(-1,10),dtype=torch.float64); yt=torch.tensor(np.tile(y,Z.shape[0]))
    H=-(Zt.exp()*Zt).sum(1); mu,sd=float(H.mean()),float(H.std())+1e-9; u=(H-mu)/sd
    p=torch.zeros(2,dtype=torch.float64,requires_grad=True); opt=torch.optim.LBFGS([p],max_iter=200,line_search_fn='strong_wolfe')
    def closure():
        opt.zero_grad(); T=torch.exp(p[0]+(p[1]*u if adaptive else 0*u)); l=torch.nn.functional.cross_entropy(Zt/T[:,None],yt); l.backward(); return l
    opt.step(closure); a,b=p.detach().tolist(); return (a,b if adaptive else 0.,mu,sd)
def apply(Z,prm):
    a,b,mu,sd=prm; H=-(np.exp(Z)*Z).sum(-1); T=np.exp(a+b*(H-mu)/sd); return softmax(Z/T[...,None])
def score(P,y):
    M=[metrics(P[k],y) for k in range(len(ANGLES))]
    return dict(clean=M[0],shifted={m:float(np.mean([x[m] for x in M[1:]])) for m in M[0]},all={m:float(np.mean([x[m] for x in M])) for m in M[0]},per_angle=M)
def candidates(Zv,yv):
    return {'ts_clean':fit(Zv[:1],yv,False),'ts_shift':fit(Zv,yv,False),'ats_shift':fit(Zv,yv,True)}
if __name__=='__main__':
    _,_,_,yv,_,yt=data(); yv=yv.numpy(); yt=yt.numpy()
    groups={'one':[(k,) for k in range(5)],'ens':[(k,k+5,k+10) for k in range(5)]}
    sel={}; test={}
    for cls,G in groups.items():
        vals={}; tests={}
        for g in G:
            Zv=logp_of('plain',g,'val'); Zt=logp_of('plain',g,'test'); C=candidates(Zv,yv)
            for n,prm in C.items():
                vals.setdefault(n,[]).append(score(apply(Zv,prm),yv)['all']['ece'])
                tests.setdefault(n,[]).append(dict(score(apply(Zt,prm),yt),params=list(prm)))
            tests.setdefault('none',[]).append(score(np.exp(Zt),yt))
        sel[cls]=dict(val_all_angles_ece={n:float(np.mean(v)) for n,v in vals.items()}); sel[cls]['chosen']=min(sel[cls]['val_all_angles_ece'],key=sel[cls]['val_all_angles_ece'].get)
        test[cls]=tests
    json.dump(sel,open(os.path.join(HERE,'select2.json'),'w'),indent=1)
    json.dump({c:{n:[{k:v for k,v in r.items() if k!='per_angle'} for r in R] for n,R in T.items()} for c,T in test.items()},open(os.path.join(HERE,'test2.json'),'w'),indent=0)
    md=['# Stage 2: test results','','Produced by `python3 cal2.py`. Fitted and chosen on the held-out 5,000 images (rotated by the same angles); the test images were used once. Mean (SD) over 5 seeds; ECE in %. The comparison column is a paired t-test on ECE over all 13 angles against one temperature fitted on clean held-out images, the stage-1 baseline of the same cost.','']
    for cls,title in (('one','One network'),('ens','Deep ensemble of 3')):
        md+=['## '+title,'','Held-out ECE over all 13 angles, used for the choice: '+', '.join('%s %.2f'%(n,v) for n,v in sorted(sel[cls]['val_all_angles_ece'].items(),key=lambda t:t[1]))+'. Chosen: **%s**.'%sel[cls]['chosen'],'',
             '| Fix | Clean ECE | Clean NLL | Shifted ECE | Shifted NLL | Shifted Brier | ECE, all 13 angles | All-angle ECE against ts_clean |','|---|---|---|---|---|---|---|---|']
        T=test[cls]; base=[r['all']['ece'] for r in T['ts_clean']]
        for n in sorted(T,key=lambda n:np.mean([r['all']['ece'] for r in T[n]])):
            f=lambda part,m,d=2:'%.*f (%.*f)'%(d,np.mean([r[part][m] for r in T[n]]),d,np.std([r[part][m] for r in T[n]],ddof=1))
            a=[r['all']['ece'] for r in T[n]]
            cmp='baseline' if n=='ts_clean' else (lambda t:'%+.2f [%+.2f, %+.2f], p %.2g'%(t['diff'],t['ci_low'],t['ci_high'],t['p_t']))(lib.paired_test(a,base))
            md.append('| %s%s | %s | %s | %s | %s | %s | %s | %s |'%(n,' (chosen)' if n==sel[cls]['chosen'] else '',f('clean','ece'),f('clean','nll',3),f('shifted','ece'),f('shifted','nll',3),f('shifted','brier',3),f('all','ece'),cmp))
        md.append('')
    open(os.path.join(HERE,'results.md'),'w').write('\n'.join(md)); print('\n'.join(md))
