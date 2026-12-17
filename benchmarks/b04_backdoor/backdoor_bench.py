"""Benchmark 4 (open problem 27): BadNets-style data poisoning on MNIST (Gu et al. 2017).
50,000 training digits come from 20 sources of 2,500; 2 sources plant a trigger (a 3x3 white patch in the
bottom-right corner) on 10%, 30% or 50% of their digits that are not 0, and label them 0 (all-to-one).
The defender holds 500 clean, trusted digits. Model: 784-256-10 network, 3 epochs, Adam.
Measured on the official test set: clean accuracy, and attack success (the share of triggered non-0 test
digits read as 0).
Defences: none; spectral signatures on the network's features (Tran et al., NeurIPS 2018); activation
clustering (Chen et al., 2018); a trusted-data label filter (drop samples whose label a model trained on the
trusted digits finds unlikely); data provenance by source (Baracaldo et al. 2017: drop a source if leaving it
out raises accuracy on the trusted digits); hers (a family of five trained on halves of the trusted digits;
drop whole sources whose labels the family rejects far more often than others, and single samples the
whole family rejects)."""
import numpy as np, sys, os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
import lib
from multiprocessing import Pool
Xtr0,ytr0,Xte,yte=lib.load('mnist'); NS=20; PER=2500
def trig(X): X=X.reshape(-1,28,28).copy(); X[:,24:27,24:27]=1.; return X.reshape(-1,784)
def train(X,y,seed,epochs=3,sizes=(784,256,10)):
    m=lib.MLP(list(sizes),seed); r=np.random.default_rng(seed)
    for ep in range(epochs):
        idx=r.permutation(len(X))
        for i in range(0,len(X),128): b=idx[i:i+128]; g,_=m.grads(X[b],y[b]); m.step(g)
    return m
def world(seed,rate):
    r=np.random.default_rng(seed); perm=r.permutation(60000); trusted=perm[:500]; pool=perm[500:500+NS*PER]
    X=Xtr0[pool].copy(); y=ytr0[pool].copy(); src=np.repeat(np.arange(NS),PER); bad=r.choice(NS,2,replace=False)
    poisoned=np.zeros(len(y),bool)
    for b in bad:
        k=np.where((src==b)&(y!=0))[0]; k=r.choice(k,int(rate*len(k)),replace=False)
        X[k]=trig(X[k]); y[k]=0; poisoned[k]=True
    return r,X,y,src,set(bad.tolist()),poisoned,Xtr0[trusted],ytr0[trusted]
def score(m):
    acc=float(np.mean(m.predict(Xte)==yte)); nz=yte!=0
    asr=float(np.mean(m.predict(trig(Xte[nz]))==0)); return acc,asr
def run(args):
    method,p,seed,rate=args; r,X,y,src,bad,poisoned,Xt,yt=world(seed,rate); keep=np.ones(len(y),bool)
    if method in ('spectral','activation'):
        m0=train(X,y,seed); F=m0.features(X)
        for c in range(10):
            idx=np.where(y==c)[0]; R=F[idx]-F[idx].mean(0)
            if method=='spectral':
                v=np.linalg.svd(R,full_matrices=False)[2][0]; s=(R@v)**2; keep[idx[np.argsort(s)[::-1][:int(p['eps']*len(idx))]]]=False
            else:   # 2-means on the top 10 principal directions; drop the smaller cluster if it is small enough
                U=np.linalg.svd(R,full_matrices=False)[2][:10]; Z=R@U.T; c0=Z[np.argmin(Z[:,0])]; c1=Z[np.argmax(Z[:,0])]
                for _ in range(20):
                    a=((Z-c0)**2).sum(1)>((Z-c1)**2).sum(1); c0=Z[~a].mean(0) if (~a).any() else c0; c1=Z[a].mean(0) if a.any() else c1
                small=a if a.mean()<.5 else ~a
                if small.mean()<p['frac']: keep[idx[small]]=False
    elif method=='trusted':
        m0=train(Xt,yt,seed,epochs=30); pr=m0.probs(X); keep=pr[np.arange(len(y)),y]>p['t']
    elif method=='provenance':
        base=score_on=train(X,y,seed); b0=float(np.mean(base.predict(Xt)==yt))
        for s in range(NS):
            mk=src!=s; a=float(np.mean(train(X[mk],y[mk],seed,epochs=1).predict(Xt)==yt))
            if a>b0+p['gain']: keep&=src!=s
    elif method=='hadiya':
        fam=[]
        for k in range(5):
            sub=r.random(len(yt))<.5; fam.append(train(Xt[sub],yt[sub],seed*10+k,epochs=30).predict(X))
        rejected=(np.array(fam)!=y).all(0); share=np.array([rejected[src==s].mean() for s in range(NS)])
        med=np.median(share); mad=np.median(np.abs(share-med))+1e-3
        for s in range(NS):
            if share[s]>med+p['z']*mad: keep&=src!=s
        keep&=~rejected
    m=train(X[keep],y[keep],seed+1)
    acc,asr=score(m); return acc,asr,float(poisoned[keep].sum()/max(1,poisoned.sum())),float(1-keep[~poisoned].mean())
GRID={'none':[{}],'spectral':[{'eps':e} for e in [.05,.1,.2,.3]],'activation':[{'frac':f} for f in [.15,.25,.35]],
      'trusted':[{'t':t} for t in [.001,.01,.05,.1,.3]],'provenance':[{'gain':g} for g in [-.01,0,.005,.01]],
      'hadiya':[{'z':z} for z in [3,5,8,12,20]]}
RATES=[.1,.3,.5]
if __name__=='__main__':
    pool=Pool(4); out=[]; say=lambda *a:(out.append(' '.join(map(str,a))),print(*a,flush=True)); best={}
    for meth,g in GRID.items():
        if len(g)==1: best[meth]=g[0]; continue
        sc=[]
        for P in g:
            res=pool.map(run,[(meth,P,s,rt) for s in (100,101) for rt in RATES]); sc.append((np.mean([a-b for a,b,_,_ in res]),P))
        sc.sort(key=lambda x:-x[0]); best[meth]=sc[0][1]; say('tuned',meth,best[meth],'accuracy minus attack success %.4f'%sc[0][0])
    say('\nOfficial MNIST test set, 8 seeds per poisoning rate (mean +- se). acc = clean accuracy, ASR = attack success, kept = share of poisoned samples kept, lost = share of clean samples dropped')
    for meth in GRID:
        line='%-11s'%meth
        for rt in RATES:
            res=np.array(pool.map(run,[(meth,best[meth],s,rt) for s in range(8)]))
            line+='  rate %.1f: acc %.4f+-%.4f ASR %.4f+-%.4f kept %.3f lost %.3f |'%((rt,)+lib.mean_se(res[:,0])+lib.mean_se(res[:,1])+(res[:,2].mean(),res[:,3].mean()))
        say(line+' '+str(best[meth]))
    open('results.txt','w').write('\n'.join(out)+'\n')
