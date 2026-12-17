"""Benchmark 11, a stronger check: the two main attacks of AutoAttack (Croce and Hein 2020), written in numpy.
AutoAttack's own code needs PyTorch, which this machine does not have, so its two gradient attacks are
implemented here from the paper and run against the whole defence at eps = 0.1:
  APGD-CE   untargeted Auto-PGD on cross-entropy (summed over the family's members), 100 iterations,
            step size that halves at the paper's checkpoints, momentum 0.75, restart from the best point
  APGD-T    targeted Auto-PGD on the DLR loss, for each of the 3 most likely wrong labels, 100 iterations;
            for a family the loss is the WEAKEST member's targeted DLR margin, so all members are pushed to
            agree on the wrong label (an attack aimed at her actual all-agree decision). The DLR denominator
            (z_pi1 - (z_pi3 + z_pi4)/2) is held fixed within each step.
These are reported alone and together with the benchmark's PGD-40 attacks (worst case per image).
500 test images, seeds 0-1, the same networks and threshold rule as adv_bench.py."""
import numpy as np, sys, os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import adv_bench as A
from multiprocessing import Pool
N=500; EPS=0.1; ITERS=100
def checkpoints(n):
    p=[0,.22]
    while p[-1]<1: p.append(p[-1]+max(p[-1]-p[-2]-.03,.06))
    return sorted(set(int(np.ceil(x*n)) for x in p if x<=1))
def ce_obj(fam,Xa,y):
    idx=np.arange(len(y)); loss=np.zeros(len(y)); g=np.zeros_like(Xa)
    for m in fam:
        p=A.softmax(m.logits(Xa)); loss+=-np.log(p[idx,y]+1e-12); d=p.copy(); d[idx,y]-=1; g+=m.input_grad(Xa,d)
    return loss,g
def dlr_t_obj(fam,Xa,y,t):
    """maximise min over members of (z_t - z_y) / (z_pi1 - (z_pi3+z_pi4)/2)"""
    idx=np.arange(len(y)); vals=[]; parts=[]
    for m in fam:
        z=m.logits(Xa); zs=np.sort(z,1); den=np.maximum(zs[:,-1]-(zs[:,-3]+zs[:,-4])/2,1e-6)
        vals.append((z[idx,t]-z[idx,y])/den); parts.append(den)
    vals=np.array(vals); w=vals.argmin(0); g=np.zeros_like(Xa)
    for j,m in enumerate(fam):
        sel=w==j
        if not sel.any(): continue
        d=np.zeros((len(y),10),np.float32); d[idx,t]=1/parts[j]; d[idx,y]-=1/parts[j]; d[~sel]=0; g+=m.input_grad(Xa,d)
    return vals.min(0),g
def apgd(obj,X,eps,iters,r):
    n=len(X); cps=checkpoints(iters); eta=np.full((n,1),2*eps,np.float32); proj=lambda Z:np.clip(np.clip(Z,X-eps,X+eps),0,1).astype(np.float32)
    x0=proj(X+r.uniform(-eps,eps,X.shape).astype(np.float32)); f0,g=obj(x0)
    x1=proj(x0+eta*np.sign(g)); f1,g1=obj(x1)
    best=np.where((f1>f0)[:,None],x1,x0); fbest=np.maximum(f0,f1); xprev,xk,gk,fk=x0,x1,g1,f1
    succ=(f1>f0).astype(int); last_cp=0; fbest_cp=fbest.copy(); eta_cp=eta.copy()
    for k in range(1,iters):
        z=proj(xk+eta*np.sign(gk)); xn=proj(xk+.75*(z-xk)+.25*(xk-xprev))
        fn,gn=obj(xn); succ+=(fn>fk); up=fn>fbest; best[up]=xn[up]; fbest[up]=fn[up]
        xprev,xk,gk,fk=xk,xn,gn,fn
        if k in cps and k>0:
            h=k-last_cp; cond1=succ<.75*h; cond2=(eta_cp==eta).ravel()&(fbest_cp==fbest)
            halve=cond1|cond2
            if halve.any():
                eta[halve]/=2; xk[halve]=best[halve]; fk[halve]=fbest[halve]; _,gk2=obj(xk); gk[halve]=gk2[halve]
            succ[:]=0; last_cp=k; fbest_cp=fbest.copy(); eta_cp=eta.copy()
    return best
def run(seed):
    r=np.random.default_rng(seed+700)
    mad=A.train(A.Member('raw',256,seed*10+1),EPS,seed*10+1)
    fam=[mad,A.train(A.Member('coarse',256,seed*10+4),EPS,seed*10+4),A.train(A.Member('raw',512,seed*10+5),EPS,seed*10+5)]
    Xv,yv=A.Xtr[-5000:],A.ytr[-5000:]; _,okv=A.decide('hadiya',fam,Xv); conf=A.softmax(mad.logits(Xv)).max(1); thr=np.quantile(conf,1-okv.mean())
    X,y=A.Xte[:N],A.yte[:N]; out={}
    for name,f in [('madry_abstain',[mad]),('hadiya',fam)]:
        z=A.fam_logits(f,X); zc=z.copy(); zc[np.arange(N),y]=-np.inf; top3=np.argsort(-zc,1)[:,:3]
        sets={'PGD-40 (benchmark)':[A.pgd(f,X,y,EPS,40,r,starts=2),A.pgd(f,X,y,EPS,40,r,target=top3[:,0],starts=2)],
              'APGD-CE (100 it.)':[apgd(lambda Xa:ce_obj(f,Xa,y),X,EPS,ITERS,r)],
              'APGD-T, DLR, 3 targets (100 it.)':[apgd(lambda Xa,t=top3[:,k]:dlr_t_obj(f,Xa,y,t),X,EPS,ITERS,r) for k in range(3)]}
        res={}; wh=np.zeros(N,bool); wr=np.ones(N,bool); aa_h=np.zeros(N,bool); aa_r=np.ones(N,bool)
        for k,Xs in sets.items():
            h=np.zeros(N,bool); rt=np.ones(N,bool)
            for Xa in Xs:
                assert np.abs(Xa-X).max()<=EPS+1e-5
                a,ok=A.decide(name,f,Xa,thr); h|=ok&(a!=y); rt&=ok&(a==y)
            res[k]=(h.mean(),rt.mean()); wh|=h; wr&=rt
            if k.startswith('APGD'): aa_h|=h; aa_r&=rt
        res['APGD-CE + APGD-T together']=(aa_h.mean(),aa_r.mean()); res['worst of all']=(wh.mean(),wr.mean())
        out[name]=res
    return out
if __name__=='__main__':
    R=Pool(2).map(run,[0,1])
    lines=['# Benchmark 11: the two main attacks of AutoAttack, in numpy (eps 0.1, 500 test images, seeds 0-1)','',
           'APGD-CE and APGD-T (DLR) as in Croce and Hein (2020), aimed at each whole defence; see adv_apgd.py for the details and the one simplification (DLR denominator held fixed within a step).','',
           '| Defence | Attack | Harm (answered wrongly) | Robust accuracy |','|---|---|---|---|']
    for name in ['madry_abstain','hadiya']:
        for k in R[0][name]:
            h=np.mean([R[s][name][k][0] for s in range(2)]); a=np.mean([R[s][name][k][1] for s in range(2)])
            lines.append('| %s | %s | %.4f | %.4f |'%(name,k,h,a))
    lines.append('\nPer seed (harm, worst of all): '+'; '.join('%s %s'%(n,[float(round(R[s][n]['worst of all'][0],4)) for s in range(2)]) for n in ['madry_abstain','hadiya']))
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    open('results_apgd.md','w').write('\n'.join(lines)+'\n'); print('\n'.join(lines))
