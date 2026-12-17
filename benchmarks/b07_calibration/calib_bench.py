"""Benchmark 7 (open problem 6): calibration when the world shifts, on real MNIST.

Shifts follow the standard ones: rotation by 30 and 60 degrees (Ovadia et al., NeurIPS 2019, "Can you trust
your model's uncertainty?"), a 4-pixel translation, and Gaussian noise and blur (as in MNIST-C, Mu and Gilmer
2019, applied here by our own code; the official MNIST-C files cannot be downloaded on this machine).

Setting: the being lives a stream of 7,000 guesses on official MNIST test digits, in seven spells of 1,000:
clean, rotated 30, rotated 60, shifted, noisy, blurred, clean again. After each guess she learns the true label
(the online setting; Ovadia et al. study the offline one, where no labels come back).

Confidence givers (each states a confidence for its top guess):
  raw          the network's own softmax confidence
  temperature  temperature scaling fitted once on clean validation digits (Guo et al. 2017)
  ensemble     mean softmax of 5 independently trained networks (Lakshminarayanan et al. 2017; best under
               shift in Ovadia et al.)
  online_temp  temperature refitted every 50 guesses on the last W outcomes (window tuned)
  online_bins  running accuracy per confidence band (online histogram binning, Zadrozny and Elkan 2001)
  hadiya       her remembered accuracy per kind of moment: oddness band (nearness to lived moments, as in
               benchmark 3) x confidence band, each record fading with a half-life (tuned)
  hadiya2      the fix for her named gap: a temperature refitted on recent outcomes separately for each
               oddness band, so odd moments and familiar moments each keep their own record of fallibility
Scores over the stream: ECE (15 bins), negative log-likelihood of being right, Brier score; lower is better.
Seeds 0-1 tune each giver's one setting (mean ECE); seeds 2-6 are scored. Python 3, numpy, scipy."""
import numpy as np, sys, os, json
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
import lib, report
from scipy.ndimage import rotate, gaussian_filter, shift as nshift
from multiprocessing import Pool
Xtr_all,ytr_all,Xte,yte=lib.load('mnist')
SPELLS=['clean','rot30','rot60','shift4','noise','blur','clean again']; SPELL=1000

def corrupt(x,kind,r):
    im=x.reshape(28,28)
    if kind=='rot30': im=rotate(im,30*r.choice([-1,1]),reshape=False,order=1)
    elif kind=='rot60': im=rotate(im,60*r.choice([-1,1]),reshape=False,order=1)
    elif kind=='shift4': im=nshift(im,(r.integers(-4,5),r.choice([-4,4])),order=0)
    elif kind=='noise': im=im+r.normal(0,0.4,im.shape)
    elif kind=='blur': im=gaussian_filter(im,1.5)
    return np.clip(im,0,1).reshape(784)
def train(X,y,seed,epochs=3):
    m=lib.MLP([784,256,256,10],seed); r=np.random.default_rng(seed)
    for ep in range(epochs):
        idx=r.permutation(len(X))
        for i in range(0,len(X),128): b=idx[i:i+128]; g,_=m.grads(X[b],y[b]); m.step(g)
    return m
def sm(z,T=1.0):
    z=z/T; z=z-z.max(-1,keepdims=True); e=np.exp(z); return e/e.sum(-1,keepdims=True)
TS=np.exp(np.linspace(np.log(0.3),np.log(20),50))
def fit_T(Z,y):
    best,bT=1e18,1.0
    for T in TS:
        nll=-np.mean(np.log(sm(Z,T)[np.arange(len(y)),y]+1e-12))
        if nll<best: best,bT=nll,T
    return bT
def nrm(F): return F/(np.linalg.norm(F,axis=1,keepdims=True)+1e-9)
CACHE='/home/user/b07_cache'
def setup(seed):
    f='%s/seed%d.npz'%(CACHE,seed)
    if os.path.exists(f): d=np.load(f); return {k:d[k] for k in d.files}
    r=np.random.default_rng(1000+seed); idx=r.permutation(len(Xtr_all)); tr,va=idx[:50000],idx[50000:]
    fam=[train(Xtr_all[tr],ytr_all[tr],seed*10+j) for j in range(5)]
    m=fam[0]; T=fit_T(m.forward(Xtr_all[va]),ytr_all[va])
    pick=r.choice(len(Xte),SPELL*len(SPELLS)); kinds=np.repeat(np.arange(len(SPELLS)),SPELL)
    Xs=np.array([corrupt(Xte[i],SPELLS[k],r) for i,k in zip(pick,kinds)]); ys=yte[pick]
    Z=m.forward(Xs); P_ens=np.mean([mm.probs(Xs) for mm in fam],0)
    bank=Xtr_all[tr][:10000]; Fb=nrm(m.features(bank)); Fs=nrm(m.features(Xs)); Fv=nrm(m.features(Xtr_all[va][:2000]))
    odd=lambda F:1-np.sort(F@Fb.T,1)[:,-10]   # distance to the 10th nearest lived moment
    edges=np.quantile(odd(Fv),[0.5,0.9,0.99])
    d=dict(Z=Z,ys=ys,kinds=kinds,T=np.array(T),P_ens=P_ens,oband=np.searchsorted(edges,odd(Fs)))
    os.makedirs(CACHE,exist_ok=True); np.savez(f,**d); return d

def confidences(worker,d,P):
    Z,ys=d['Z'],d['ys']; n=len(ys); conf=np.zeros(n); raw=sm(Z).max(1); pred=Z.argmax(1)
    if worker=='raw': return raw,pred
    if worker=='temperature': return sm(Z,float(d['T'])).max(1),pred
    if worker=='ensemble': return d['P_ens'].max(1),d['P_ens'].argmax(1)
    if worker=='online_temp':
        Tc=float(d['T'])
        for t in range(n):
            if t>=50 and t%50==0: Tc=fit_T(Z[max(0,t-P['win']):t],ys[max(0,t-P['win']):t])
            conf[t]=sm(Z[t],Tc).max()
        return conf,pred
    if worker in ('online_bins','hadiya'):
        cb=np.minimum(4,(raw*5).astype(int)); k=1-0.5**(1/P['h']); rec={}; right=(pred==ys)
        for t in range(n):
            key=(d['oband'][t] if worker=='hadiya' else 0,cb[t])
            if key not in rec: rec[key]=raw[t]
            conf[t]=rec[key]; rec[key]+=k*(right[t]-rec[key])
        return conf,pred
    if worker=='hadiya2':
        ob=d['oband']; Tb={b:float(d['T']) for b in range(4)}; seen={b:[] for b in range(4)}
        for t in range(n):
            b=ob[t]; conf[t]=sm(Z[t],Tb[b]).max(); seen[b].append(t)
            if len(seen[b])>=20 and len(seen[b])%20==0: w=seen[b][-P['win']:]; Tb[b]=fit_T(Z[w],ys[w])
        return conf,pred
def scores(conf,pred,ys):
    right=(pred==ys).astype(float); c=np.clip(conf,1e-6,1-1e-6)
    bins=np.minimum(14,(c*15).astype(int)); ece=sum(abs(right[bins==b].mean()-c[bins==b].mean())*(bins==b).mean() for b in range(15) if (bins==b).any())
    return ece,-np.mean(right*np.log(c)+(1-right)*np.log(1-c)),np.mean((c-right)**2),right.mean()
GRID={'raw':[{}],'temperature':[{}],'ensemble':[{}],'online_temp':[{'win':w} for w in [50,100,300,1000]],
      'online_bins':[{'h':h} for h in [12,25,100,400,1600]],'hadiya':[{'h':h} for h in [6,12,25,100,400]],
      'hadiya2':[{'win':w} for w in [20,50,150,500]]}
def job(a):
    w,P,s=a; d=setup(s); c,p=confidences(w,d,P); return scores(c,p,d['ys'])
if __name__=='__main__':
    pool=Pool(4); pool.map(setup,range(7))
    chosen={}
    for w,g in GRID.items():
        tune=[np.mean([x[0] for x in pool.map(job,[(w,P,s) for s in (0,1)])]) for P in g]
        chosen[w]=g[int(np.argmin(tune))]
    per={k:{} for k in ['ece','nll','brier','acc']}
    for w,P in chosen.items():
        res=pool.map(job,[(w,P,s) for s in range(2,7)])
        for j,k in enumerate(per): per[k][w]=[x[j] for x in res]
    out=['# Benchmark 7: calibration under shift on MNIST, proof tables','','Stream of 7,000 official test digits in 7 spells (clean, rotated 30, rotated 60, shifted 4 px, noise, blur, clean again); the true label follows each guess. Seeds 2-6; settings chosen on seeds 0-1: '+json.dumps(chosen),'']
    out.append(report.report('Expected calibration error (lower is better)',per['ece'],higher_better=False))
    out.append(report.report('Negative log-likelihood (lower is better)',per['nll'],higher_better=False))
    out.append(report.report('Brier score (lower is better)',per['brier'],higher_better=False))
    out.append('Top-guess accuracy over the stream: '+', '.join('%s %.3f'%(w,np.mean(v)) for w,v in per['acc'].items()))
    rows=[]
    for k in per: rows+=report.raw_rows(per[k],range(2,7),{'metric':k})
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    lib.write_csv('results_per_seed.csv',rows); open('results_proof.md','w').write('\n'.join(out)); print('\n'.join(out),flush=True)
