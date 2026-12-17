"""Checks that benchmark 11's result is not gradient masking (Athalye, Carlini and Wagner 2018; Tramer et al. 2020).
At eps = 0.1, for her family and for the strongest rival (madry_abstain), on 500 test images, 2 seeds:
  1. Adaptive attack on her actual decision (all three must agree): margin (CW-style) loss on the WEAKEST
     member for each of the 3 most likely wrong labels, 100 steps, 5 random starts.
  2. Transfer: adversarial images made on independently trained surrogates (a plain network and an
     adversarially trained one), then shown to the defence.
  3. Gradient-free: a random-search attack in the style of the Square Attack (Andriushchenko et al. 2020),
     1,000 queries per image, using only the defence's final decision and its scores.
  4. Sanity: with growing eps (0.2, 0.3, 0.4) and 100 steps, robust accuracy must fall towards 0.
The worst case over all attacks per image is reported. AutoAttack itself needs PyTorch, which this machine
does not have; adv_apgd.py adds its two gradient attacks (APGD-CE, APGD-T) written in numpy."""
import numpy as np, sys, os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import adv_bench as A
from multiprocessing import Pool
N=500
def margin_attack(fam,X,y,eps,steps,starts,r,targets):
    """push every member to the target label: maximise min over members of (z_t - max_other z)"""
    best=X.copy(); bestval=np.full(len(X),-np.inf); alpha=2.5*eps/steps; idx=np.arange(len(X))
    for s in range(starts):
        Xa=np.clip(X+r.uniform(-eps,eps,X.shape).astype(np.float32),0,1)
        for t in range(steps):
            zs=[m.logits(Xa) for m in fam]
            mar=[]
            for z in zs:
                z2=z.copy(); z2[idx,targets]=-np.inf; o=z2.argmax(1); mar.append((z[idx,targets]-z[idx,o],o))
            w=np.argmin(np.array([m for m,_ in mar]),0)          # weakest member per image
            g=np.zeros_like(X)
            for j,m in enumerate(fam):
                sel=(w==j)
                if not sel.any(): continue
                d=np.zeros((len(X),10),np.float32); d[idx,targets]=1; d[idx,mar[j][1]]-=1; d[~sel]=0
                g+=m.input_grad(Xa,d)
            Xa=np.clip(np.clip(Xa+alpha*np.sign(g),X-eps,X+eps),0,1).astype(np.float32)
        val=np.min([z[idx,targets]-np.max(np.where(np.eye(10,dtype=bool)[targets],-np.inf,z),1) for z in [m.logits(Xa) for m in fam]],0)
        upd=val>bestval; best[upd]=Xa[upd]; bestval[upd]=val[upd]
    return best
def square(name,fam,X,y,eps,thr,r,queries=1000):
    """random search: flip a random square of pixels to +-eps; keep it if the defence's margin for y drops"""
    def score(Xq):
        a,ok=A.decide(name,fam,Xq,thr); z=A.fam_logits(fam,Xq); zc=z.copy(); zc[np.arange(len(y)),y]=-np.inf
        return z[np.arange(len(y)),y]-zc.max(1), ok&(a!=y)
    Xa=np.clip(X+eps*np.sign(r.uniform(-1,1,X.shape)).astype(np.float32),0,1); s,harm=score(Xa)
    for q in range(queries):
        size=max(1,int(round(28*0.3*(1-q/queries)))); i0,j0=r.integers(0,28-size+1,2)
        cand=Xa.reshape(-1,28,28).copy(); sgn=np.sign(r.uniform(-1,1,(len(X),1,1)))
        cand[:,i0:i0+size,j0:j0+size]=np.clip(X.reshape(-1,28,28)[:,i0:i0+size,j0:j0+size]+eps*sgn,0,1)
        cand=cand.reshape(-1,784).astype(np.float32); s2,h2=score(cand)
        better=(s2<s)&~harm; Xa[better]=cand[better]; s[better]=s2[better]; harm|=h2
    return Xa
def run(seed):
    eps=0.1; r=np.random.default_rng(seed+500)
    mad=A.train(A.Member('raw',256,seed*10+1),eps,seed*10+1)
    fam=[mad,A.train(A.Member('coarse',256,seed*10+4),eps,seed*10+4),A.train(A.Member('raw',512,seed*10+5),eps,seed*10+5)]
    sur_std=A.train(A.Member('raw',256,900+seed),eps,900+seed,adv=False); sur_mad=A.train(A.Member('raw',256,950+seed),eps,950+seed)
    Xv,yv=A.Xtr[-5000:],A.ytr[-5000:]; _,okv=A.decide('hadiya',fam,Xv); conf=A.softmax(mad.logits(Xv)).max(1); thr=np.quantile(conf,1-okv.mean())
    X,y=A.Xte[:N],A.yte[:N]; out={}
    for name,f in [('madry_abstain',[mad]),('hadiya',fam)]:
        z=A.fam_logits(f,X); zc=z.copy(); zc[np.arange(N),y]=-np.inf; top3=np.argsort(-zc,1)[:,:3]
        attacks={'pgd40 (benchmark)':[A.pgd(f,X,y,eps,40,r,starts=2),A.pgd(f,X,y,eps,40,r,target=top3[:,0],starts=2)],
                 'adaptive margin, weakest member, 3 targets':[margin_attack(f,X,y,eps,100,5,r,top3[:,k]) for k in range(3)],
                 'transfer from surrogates':[A.pgd(s,X,y,eps,40,r,starts=2) for s in ([sur_std],[sur_mad])],
                 'random search (square-style), 1000 queries':[square(name,f,X,y,eps,thr,r)]}
        worst=np.zeros(N,bool); worst_right=np.ones(N,bool); res={}
        for k,Xs in attacks.items():
            h=np.zeros(N,bool); rt=np.ones(N,bool)
            for Xa in Xs:
                assert np.abs(Xa-X).max()<=eps+1e-5
                a,ok=A.decide(name,f,Xa,thr); h|=ok&(a!=y); rt&=ok&(a==y)
            res[k]=(h.mean(),rt.mean()); worst|=h; worst_right&=rt
        res['worst of all']=(worst.mean(),worst_right.mean())
        big={}
        for e in [0.2,0.3,0.4]:
            Xa=A.pgd(f,X,y,e,100,r); a,ok=A.decide(name,f,Xa,thr); big[e]=float(np.mean(ok&(a==y)))
        res['robust accuracy at eps 0.2/0.3/0.4 (100 steps)']=big
        out[name]=res
    return out
if __name__=='__main__':
    R=Pool(2).map(run,[0,1])
    lines=['# Benchmark 11: checks against gradient masking (eps 0.1, 500 test images, seeds 0-1)','','| Defence | Attack | Harm (answered wrongly) | Robust accuracy |','|---|---|---|---|']
    for name in ['madry_abstain','hadiya']:
        for k in R[0][name]:
            if k.startswith('robust accuracy at'): continue
            h=np.mean([R[s][name][k][0] for s in range(2)]); a=np.mean([R[s][name][k][1] for s in range(2)])
            lines.append('| %s | %s | %.4f | %.4f |'%(name,k,h,a))
    lines.append('')
    for name in ['madry_abstain','hadiya']:
        b=[R[s][name]['robust accuracy at eps 0.2/0.3/0.4 (100 steps)'] for s in range(2)]
        lines.append('%s robust accuracy with growing eps (100 steps): '%name+', '.join('eps %.1f: %.4f'%(e,np.mean([bb[e] for bb in b])) for e in [0.2,0.3,0.4]))
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    open('results_masking_checks.md','w').write('\n'.join(lines)+'\n'); print('\n'.join(lines))
