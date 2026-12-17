"""Problem 9 (model collapse), stages 2 and 3: the realistic case, where real and generated images sit mixed in one
pool with no labels, and only a small trusted set is known to be real.

Split of the 60,000 MNIST training images (fixed permutation, seed 1234):
  V   5,000 real images, held out, used only to choose settings (validation)
  T   1,000 trusted real images, the only images known to be real
  R   54,000 real images that go into the pool without a label
Generation 0 is trained on R and T. Each later generation g adds 54,000 images sampled from generation g-1 to the
pool, so the pool is R plus every generated set so far (the accumulate setting of stage 1), and nobody knows which
pool image is real. Every generation is a fresh VAE with the same number of training steps as stage 1.
Methods (what generation g trains on):
  pool       the whole pool and T, uniformly (what happens when generated images are not filtered)
  trusted    T only (the safe choice if only known-real images are used); trained once per seed
  dw         stage 2: pool and T, each image sampled in proportion to a weight w = D/(1-D), where D is a small
             real-or-generated detector trained on T (real) against the pool; weights are scaled to mean 1 and
             clipped at C, then scaled again
  dwnear     stage 3 (Hadiya's rule on top of dw): first drop every pool image whose distance to its nearest trusted
             image is larger than the Q-quantile of the same distance for the held-out real images V; then dw on
             what is left. With Q = None nothing is dropped and dwnear is exactly dw (habits-off check).
Real only, the ceiling if real images could be told apart perfectly, is generation 0.
  python3 mc2.py select     # validation seed 100: dw with C in (5, 20, none) and pool; then dwnear with Q in (0.5, 0.8, 0.95) at the chosen C
  python3 mc2.py test       # test seeds 0-4: pool (+ trusted), dw at the chosen C, dwnear at the chosen C and Q
  python3 mc2.py check      # habits-off check on a short run: dwnear with Q=None equals dw exactly"""
import os, sys, json, time, numpy as np, torch, torch.nn as nn, torch.nn.functional as F
from multiprocessing import Pool
HERE=os.path.dirname(os.path.abspath(__file__)); S1=os.path.join(HERE,'..','stage1-state-of-the-art')
sys.path.insert(0,S1); sys.path.insert(0,os.path.join(HERE,'..','..','..','benchmarks'))
import collapse as c1, lib
torch.set_num_threads(1)
GENS=int(os.environ.get('GENS','10')); STEPS=int(os.environ.get('STEPS','4690')); BS=128; N=54000
c1.STEPS=STEPS
def split():
    Xtr,_,Xte,_=[torch.tensor(v) for v in lib.load('mnist')]; p=torch.randperm(60000,generator=torch.Generator().manual_seed(1234))
    return Xtr[p[:5000]],Xtr[p[5000:6000]],Xtr[p[6000:]],Xte
class View:
    """rows of P (selected by idx, or all) followed by T, without copying the pool: same order as torch.cat([P[idx], T])"""
    def __init__(s,P,n,T,idx=None): s.P,s.n,s.T,s.idx=P,n,T,idx; s.m=(n if idx is None else len(idx))
    def __len__(s): return s.m+len(s.T)
    def __getitem__(s,b):
        inP=b<s.m; out=torch.empty(len(b),784); pi=b[inP]
        out[inP]=s.P[pi if s.idx is None else s.idx[pi]]; out[~inP]=s.T[b[~inP]-s.m]; return out
def train_w(X,w,seed):
    """VAE trained with each batch drawn in proportion to w (uniform when w is None); same steps as stage 1"""
    torch.manual_seed(seed); m=c1.VAE(); opt=torch.optim.Adam(m.parameters(),1e-3); g=torch.Generator().manual_seed(seed)
    for st in range(STEPS):
        b=torch.randint(0,len(X),(BS,),generator=g) if w is None else torch.multinomial(w,BS,replacement=True,generator=g)
        loss=c1.nelbo(m,X[b]).mean(); opt.zero_grad(); loss.backward(); opt.step()
    return m.eval()
def detector_weights(T,P,seed,C):
    """real-or-generated detector: T labelled real, pool P (a View with no T rows, or a tensor) labelled unknown; balanced batches; returns w for P"""
    torch.manual_seed(seed); D=nn.Sequential(nn.Linear(784,256),nn.ReLU(),nn.Dropout(.3),nn.Linear(256,1))
    opt=torch.optim.Adam(D.parameters(),1e-3,weight_decay=1e-4); g=torch.Generator().manual_seed(seed)
    for st in range(600):
        a=T[torch.randint(0,len(T),(128,),generator=g)]; b=P[torch.randint(0,len(P),(128,),generator=g)]
        lo=D(torch.cat([a,b])).squeeze(1); y=torch.cat([torch.ones(128),torch.zeros(128)])
        loss=F.binary_cross_entropy_with_logits(lo,y); opt.zero_grad(); loss.backward(); opt.step()
    D.eval()
    with torch.no_grad(): lo=torch.cat([D(P[torch.arange(i,min(i+20000,len(P)))]).squeeze(1) for i in range(0,len(P),20000)])
    w=lo.clamp(-20,20).exp(); w=w/w.mean()
    if C is not None: w=w.clamp(max=C); w=w/w.mean()
    return w
@torch.no_grad()
def nn_dist(A,T):
    tt=(T*T).sum(1); return torch.cat([((A[i:i+4000]*A[i:i+4000]).sum(1,keepdim=True)-2*A[i:i+4000]@T.T+tt).min(1).values.clamp(min=0).sqrt() for i in range(0,len(A),4000)])
def job(a):
    seed,method,C,Q=a; t0=time.time(); V,T,R,Xte=split(); J=c1.judge(); ev=Xte if seed<100 else V
    m0=train_w(View(R,len(R),T),None,seed*1000); out=[dict(gen=0,test_nll=c1.test_nll(m0,ev),**c1.describe(J,c1.sample(m0,10000,seed*1000+999)))]
    extra={}
    if method=='pool' and seed<100:
        mt=train_w(View(T,0,T),None,seed*1000+77); extra['trusted']=dict(test_nll=c1.test_nll(mt,ev),**c1.describe(J,c1.sample(mt,10000,seed*1000+78)))
    thr=None
    if Q is not None: thr=float(torch.quantile(nn_dist(V,T),Q))
    tot_n=len(R)+GENS*N; P=torch.empty(tot_n,784); P[:len(R)]=R; n=len(R)
    dP=torch.empty(tot_n) if Q is not None else None
    if Q is not None: dP[:n]=nn_dist(R,T)
    real_mask=torch.zeros(tot_n,dtype=torch.bool); real_mask[:n]=True; prev=m0; noT=torch.empty(0,784)
    for g in range(1,GENS+1):
        S=c1.sample(prev,N,seed*1000+g); P[n:n+N]=S
        if Q is not None: dP[n:n+N]=nn_dist(S,T)
        n+=N; del S; info={}
        if method=='pool': X,w=View(P,n,T),None
        else:
            keep=torch.ones(n,dtype=torch.bool) if Q is None else dP[:n]<=thr
            idx=None if Q is None else keep.nonzero().squeeze(1)
            wp=detector_weights(T,View(P,n,noT,idx),seed*1000+g+300,C); wt=torch.full((len(T),),float(wp.mean()))
            X,w=View(P,n,T,idx),torch.cat([wp,wt])
            rk=real_mask[:n][keep]; tot=float(w.sum())
            info=dict(kept=int(keep.sum()),kept_real_frac=float(rk.float().mean()),
                      real_weight_share=float((wp[rk].sum()+wt.sum())/tot))
        m=train_w(X,w,seed*1000+g)
        out.append(dict(gen=g,test_nll=c1.test_nll(m,ev),**c1.describe(J,c1.sample(m,10000,seed*1000+g+500)),**info)); prev=m
    return dict(seed=seed,method=method,C=C,Q=Q,gens=out,secs=time.time()-t0,**extra)
def run(jobs,log):
    done=json.load(open(log)) if os.path.exists(log) else []; have={(r['seed'],r['method'],r['C'],r['Q']) for r in done}
    jobs=[j for j in jobs if tuple(j) not in have]; print(len(jobs),'runs',flush=True)
    with Pool(int(os.environ.get('WORKERS','4'))) as pool:
        for r in pool.imap_unordered(job,jobs):
            done.append(r); json.dump(done,open(log,'w'),indent=0); print(r['seed'],r['method'],r['C'],r['Q'],[round(g['test_nll'],1) for g in r['gens']],round(r['secs']),flush=True)
    return done
def best(done,method,key):
    rs=[r for r in done if r['method']==method and r['seed']==100]; r=min(rs,key=lambda r:r['gens'][-1]['test_nll']); return r[key]
if __name__=='__main__':
    c1.judge(); cmd=sys.argv[1]; sel=os.path.join(HERE,'select.json')
    if cmd=='check':
        a=job((7,'dw',20,None)); b=job((7,'dwnear',20,None)); print([g['test_nll'] for g in a['gens']]==[g['test_nll'] for g in b['gens']],[g['test_nll'] for g in a['gens']])
    if cmd=='select':
        d=run([(100,'pool',None,None)]+[(100,'dw',C,None) for C in (5,20,None)],sel); Cb=best(d,'dw','C'); print('chosen C',Cb,flush=True)
        d=run([(100,'dwnear',Cb,Q) for Q in (0.5,0.8,0.95)],sel); print('chosen Q',best(d,'dwnear','Q'),flush=True)
    if cmd=='test':
        d=json.load(open(sel)); Cb=best(d,'dw','C'); Qb=best(d,'dwnear','Q'); print('C',Cb,'Q',Qb,flush=True)
        run([(s,m,c,q) for s in range(5) for (m,c,q) in (('pool',None,None),('dw',Cb,None),('dwnear',Cb,Qb))],os.path.join(HERE,'runs.json'))
