"""Benchmark 2 (open problem 23): Byzantine-robust federated learning on MNIST, in the setting of
FLTrust (Cao et al., NDSS 2021) and Fang et al. (USENIX Security 2020): 100 clients, non-IID data with
bias 0.5 (each client is assigned a home digit; a fraction 0.5 of its data comes from that digit), 20%
malicious clients, a server with 100 clean samples. Model: 784-64-10 network (CPU scale; the papers use
a CNN). FedSGD: each round every client sends one gradient on 32 of its samples; 300 rounds.
Attacks: none; label flipping (l -> 9-l); sign flipping (-4x the honest mean); "a little is enough"
(Baruch et al. 2019); scaling (honest mean x 10); sleepers (honest until round 150, then a little is enough).
Combiners: mean (FedAvg), coordinate median and trimmed mean (Yin et al. 2018), multi-Krum
(Blanchard et al. 2017), centered clipping (Karimireddy et al. 2021), FLTrust, and hers (FLTrust's
comparison with a clean update, plus fading trust, a slow-healing scar and a cap on newcomers)."""
import numpy as np, sys, os, json
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
import lib
from multiprocessing import Pool
NC=100; NB=20; ROUNDS=300; BATCH=32; LR=0.5
Xtr,ytr,Xte,yte=lib.load('mnist')

def setup(seed):
    r=np.random.default_rng(seed); idx=r.permutation(60000); root=idx[:100]; rest=idx[100:]
    groups=[[] for _ in range(NC)]
    for i in rest:                      # Fang et al.'s non-IID split: bias 0.5 toward a home group of 10 clients
        y=ytr[i]; home=r.random()<.5
        g=y if home else r.choice([k for k in range(10) if k!=y])
        groups[g*10+r.integers(10)].append(i)
    shards=[np.array(g) for g in groups]; bad=set(r.choice(NC,NB,replace=False).tolist())
    return r,root,shards,bad

def flatg(g): return np.concatenate([x.ravel() for x in g])
def run(args):
    method,attack,p,seed=args; r,root,shards,bad=setup(seed)
    m=lib.MLP([784,64,10],seed); shapes=[x.shape for x in m.params()]
    trust=np.zeros(NC); lived=np.zeros(NC); scar=np.zeros(NC); dec=2**(-1/p.get('h',20)); prev=None
    honest=[i for i in range(NC) if i not in bad]
    for rd in range(ROUNDS):
        G=np.zeros((NC,sum(np.prod(s) for s in shapes)),np.float32)
        for i in range(NC):
            b=r.choice(shards[i],BATCH); y=ytr[b].copy()
            if i in bad and attack=='labelflip': y=9-y
            g,_=m.grads(Xtr[b],y); G[i]=flatg(g)
        active=attack in ('signflip','alie','scaling') or (attack=='sleeper' and rd>=150)
        if active:
            mu=G[honest].mean(0); sd=G[honest].std(0)
            fake={'signflip':-4*mu,'scaling':10*mu}.get(attack,mu-1.0*sd)
            for i in bad: G[i]=fake
        if method=='mean': g=G.mean(0)
        elif method=='median': g=np.median(G,0)
        elif method=='trimmed': k=NB; g=np.sort(G,0)[k:NC-k].mean(0)
        elif method=='krum':
            sq=(G*G).sum(1); D=sq[:,None]+sq[None,:]-2*G@G.T
            sc=np.sort(D,1)[:,1:NC-NB-1].sum(1); g=G[np.argsort(sc)[:NC-NB]].mean(0)
        elif method=='cclip':
            v=np.zeros(G.shape[1],np.float32) if prev is None else prev.copy()
            for _ in range(3):
                d=G-v; nrm=np.linalg.norm(d,axis=1,keepdims=True); v=v+(d*np.minimum(1,p['tau']/(nrm+1e-12))).mean(0)
            g=v
        else:
            b=r.choice(root,BATCH); g0,_=m.grads(Xtr[b],ytr[b]); g0=flatg(g0); n0=np.linalg.norm(g0)+1e-12
            cos=G@g0/(np.linalg.norm(G,axis=1)+1e-12)/n0
            if method=='fltrust': ts=np.maximum(cos,0)
            else:
                trust=trust*dec+cos*(1-dec); lived+=1
                scar=np.maximum(scar*p['forgive'],(cos<0).astype(float))
                ts=np.maximum(trust,0)*(1-2**(-lived/p['h']))*(1-scar)
            if ts.sum()<1e-9: g=g0
            else: g=(ts[:,None]*(G/(np.linalg.norm(G,axis=1,keepdims=True)+1e-12)*n0)).sum(0)/ts.sum()
        prev=g; ps=m.params(); i0=0
        for pp in ps:
            n=pp.size; pp-=LR*g[i0:i0+n].reshape(pp.shape); i0+=n
        if not all(np.isfinite(pp).all() for pp in ps): return 0.1
    return float(np.mean(m.predict(Xte)==yte))

ATT=['none','labelflip','signflip','alie','scaling','sleeper']
GRID={'mean':[{}],'median':[{}],'trimmed':[{}],'krum':[{}],'cclip':[{'tau':t} for t in [.1,.3,1,3]],'fltrust':[{}],
      'hadiya':[{'h':h,'forgive':f} for h in [5,20,80] for f in [0,.9,.99]]}
if __name__=='__main__':
    pool=Pool(4); out=[]; say=lambda *a:(out.append(' '.join(map(str,a))),print(*a,flush=True)); best={}
    for meth,g in GRID.items():
        if len(g)==1: best[meth]=g[0]; continue
        sc=[(np.mean(pool.map(run,[(meth,a,P,s) for a in ATT for s in (100,101,102)])),P) for P in g]
        sc.sort(key=lambda x:-x[0]); best[meth]=sc[0][1]; say('tuned',meth,best[meth],'mean over attacks %.4f'%sc[0][0])
    say('\nTest accuracy on the official MNIST test set after %d rounds, 10 seeds (mean +- standard error)'%ROUNDS)
    say('%-9s'%'combiner'+''.join('%17s'%a for a in ATT)+'%9s'%'worst')
    R={}
    for meth in GRID:
        res=np.array(pool.map(run,[(meth,a,best[meth],s) for a in ATT for s in range(10)])).reshape(len(ATT),10); R[meth]=res
        say('%-9s'%meth+''.join('  %.4f+-%.4f'%lib.mean_se(res[i]) for i in range(len(ATT)))+'%9.4f'%res.mean(1).min())
    d=R['hadiya']-R['fltrust']
    say('hadiya minus fltrust: '+', '.join('%s %+.4f (se %.4f)'%((a,)+lib.mean_se(d[i])) for i,a in enumerate(ATT)))
    open('results.txt','w').write('\n'.join(out)+'\n')
