"""Open problem 31: knowing when something is unlike anything she has lived.
In-distribution: handwritten digits 0-4 (sklearn digits, 8x8). Out-of-distribution sets:
near (digits 5-9), two digits blended together, inverted images, scrambled patches, and random noise.
Rotated digits are the only out-of-distribution set used for tuning; the rest are never seen before scoring.
Scores: maximum softmax probability (Hendrycks and Gimpel 2017), energy (Liu et al. 2020),
Mahalanobis on features (Lee et al. 2018), k-nearest-neighbour on normalised features (Sun et al. 2022),
deep-ensemble disagreement (Lakshminarayanan et al. 2017), and hers."""
import numpy as np, sys, warnings
from sklearn.datasets import load_digits
from sklearn.neural_network import MLPClassifier
from sklearn.metrics import roc_auc_score
from multiprocessing import Pool
warnings.filterwarnings('ignore')
D=load_digits(); X=D.data/16.; Y=D.target

def feats(m,X):
    h=X
    for W,b in zip(m.coefs_[:-1],m.intercepts_[:-1]): h=np.maximum(h@W+b,0)
    return h
def logits(m,X): return feats(m,X)@m.coefs_[-1]+m.intercepts_[-1]

def make_sets(r):
    idx=r.permutation(len(X)); Xs,Ys=X[idx],Y[idx]
    ind=Ys<5; Xin=Xs[ind]; Yin=Ys[ind]; Xout=Xs[~ind]
    n=len(Xin); tr=int(n*.6); va=int(n*.7)
    Xtr,Ytr,Xva,Xte=Xin[:tr],Yin[:tr],Xin[tr:va],Xin[va:]
    m=len(Xte)
    a=Xtr[r.integers(0,len(Xtr),m)]; b=Xtr[r.integers(0,len(Xtr),m)]
    def scramble(x):
        p=x.reshape(-1,4,2,4,2).transpose(0,1,3,2,4).reshape(-1,16,4); q=p[:,r.permutation(16)]
        return q.reshape(-1,4,4,2,2).transpose(0,1,3,2,4).reshape(-1,64)
    base=Xte[r.integers(0,m,m)]
    ood={'rotated (tuning only)':np.rot90(base.reshape(-1,8,8),1,axes=(1,2)).reshape(-1,64),
         'noise':r.random((m,64))*r.random((m,1)),
         'near (5-9)':Xout[:m],
         'blend of two':(a+b)/2,
         'inverted':1-base,
         'scrambled':scramble(base)}
    return Xtr,Ytr,Xva,Xte,ood

def stats(Xtr,Ytr,fam):
    """per-model class means and shared precision of features; normalised bank for kNN"""
    out=[]
    for m in fam:
        F=feats(m,Xtr); mu=np.array([F[Ytr==c].mean(0) for c in range(5)])
        C=sum(((F[Ytr==c]-mu[c]).T@(F[Ytr==c]-mu[c])) for c in range(5))/len(F)+1e-3*np.eye(F.shape[1])
        Fn=F/ (np.linalg.norm(F,axis=1,keepdims=True)+1e-9)
        out.append((mu,np.linalg.inv(C),Fn))
    return out

def scores(name,fam,st,Xq,P):
    """higher = more ordinary (in-distribution)"""
    m=fam[0]; mu,Pi,Fn=st[0][:3]
    if name=='msp':
        z=logits(m,Xq); z=z-z.max(1,keepdims=True); p=np.exp(z); p/=p.sum(1,keepdims=True); return p.max(1)
    if name=='energy':
        z=logits(m,Xq); T=P.get('T',1.); mx=z.max(1); return T*np.log(np.exp((z-mx[:,None])/T).sum(1))+mx
    if name=='mahalanobis':
        F=feats(m,Xq); d=np.array([np.einsum('ij,jk,ik->i',F-mu[c],Pi,F-mu[c]) for c in range(5)]); return -d.min(0)
    if name=='knn':
        F=feats(m,Xq); F/=np.linalg.norm(F,axis=1,keepdims=True)+1e-9; k=P.get('k',5)
        S=F@Fn.T; return np.sort(S,1)[:,-k]
    if name=='ensemble':   # disagreement of the family: mean predictive probability's max
        ps=[]
        for mm in fam:
            z=logits(mm,Xq); z=z-z.max(1,keepdims=True); p=np.exp(z); p/=p.sum(1,keepdims=True); ps.append(p)
        return np.mean(ps,0).max(1)
    if name=='knn_pixels':   # nearest lived moment in raw pixels (a plain input-space kNN)
        k=P.get('k',5); Xn=Xq/(np.linalg.norm(Xq,axis=1,keepdims=True)+1e-9); return np.sort(Xn@st[0][3].T,1)[:,-k]
    if name=='knn_combo':    # a fair known combination: feature kNN plus pixel kNN, single model
        k=P.get('k',5); F=feats(m,Xq); F/=np.linalg.norm(F,axis=1,keepdims=True)+1e-9
        Xn=Xq/(np.linalg.norm(Xq,axis=1,keepdims=True)+1e-9)
        return np.sort(F@Fn.T,1)[:,-k]+P.get('r',1.)*np.sort(Xn@st[0][3].T,1)[:,-k]
    if name=='hadiya':
        # Her familiarity: how close the new moment is to moments she lived, felt by every member of her
        # family (each sees it through its own features), and how much the family agrees about it.
        k=P.get('k',5); g=P.get('g',1.)
        sims=[]; ps=[]
        for mm,(mu_,Pi_,Fn_,_) in zip(fam,st):
            F=feats(mm,Xq); F/=np.linalg.norm(F,axis=1,keepdims=True)+1e-9
            sims.append(np.sort(F@Fn_.T,1)[:,-k])
            z=logits(mm,Xq); z=z-z.max(1,keepdims=True); p=np.exp(z); p/=p.sum(1,keepdims=True); ps.append(p)
        sims=np.array(sims); ps=np.array(ps)
        near=sims.min(0)                                        # the most doubtful member decides closeness
        agree=1-0.5*np.abs(ps-ps.mean(0)).sum(2).mean(0)        # 1 = all members see the same thing
        # what she sees directly: how much the raw moment resembles any lived moment
        Xn=Xq/(np.linalg.norm(Xq,axis=1,keepdims=True)+1e-9); raw=np.sort(Xn@st[0][3].T,1)[:,-k]
        return near+g*np.log(agree+1e-6)+P.get('r',0.)*raw
    raise ValueError(name)

def fpr95(si,so):
    th=np.quantile(si,.05); return float(np.mean(so>=th))

def run(args):
    seed,cfg=args; r=np.random.default_rng(seed)
    Xtr,Ytr,Xva,Xte,ood=make_sets(r)
    fam=[MLPClassifier((64,32),max_iter=400,random_state=seed*10+j).fit(Xtr,Ytr) for j in range(5)]
    st=stats(Xtr,Ytr,fam)
    Xn=Xtr/(np.linalg.norm(Xtr,axis=1,keepdims=True)+1e-9); st=[s+(Xn,) for s in st]
    res={}
    for name,P in cfg:
        si=scores(name,fam,st,Xte,P); row={}
        for k,Xo in ood.items():
            so=scores(name,fam,st,Xo,P)
            row[k]=(roc_auc_score(np.r_[np.ones(len(si)),np.zeros(len(so))],np.r_[si,so]), fpr95(si,so))
        res[(name,tuple(sorted(P.items())))]=row
    return res

GRIDS={'msp':[{}],'energy':[{'T':T} for T in [.5,1,2,5]],'mahalanobis':[{}],
       'knn':[{'k':k} for k in [1,3,5,10,20,50]],'ensemble':[{}],
       'hadiya':[{'k':k,'g':g,'r':rr} for k in [1,5,20] for g in [0,.1,.3,1] for rr in [0,.5,1,2]]}
SETS=['rotated (tuning only)','noise','near (5-9)','blend of two','inverted','scrambled']
if __name__=='__main__':
    pool=Pool(4); out=[]; say=lambda *a:(out.append(' '.join(map(str,a))),print(*a,flush=True))
    cfg=[(n,P) for n,g in GRIDS.items() for P in g]
    tune=pool.map(run,[(s,cfg) for s in range(5)])
    best={}
    for n,g in GRIDS.items():   # tune on noise only, by AUROC
        sc=[(np.mean([t[(n,tuple(sorted(P.items())))]['rotated (tuning only)'][0] for t in tune]),P) for P in g]
        sc.sort(key=lambda x:-x[0]); best[n]=sc[0][1]; say('tuned on rotated digits only:',n,best[n],'AUROC %.4f'%sc[0][0])
    cfgb=[(n,best[n]) for n in GRIDS]
    test=pool.map(run,[(s,cfgb) for s in range(10,40)])
    say('\nHeld-out seeds 10-39. AUROC (higher is better) | FPR at 95% TPR (lower is better). Rotated digits were the only set seen in tuning; the other five were never seen before scoring.')
    say('%-12s'%'method'+''.join('%22s'%s for s in SETS)+'%12s'%'mean AUROC'+'%10s'%'mean FPR')
    A={}
    for n in GRIDS:
        key=(n,tuple(sorted(best[n].items()))); M=np.array([[t[key][s] for s in SETS] for t in test]); A[n]=M
        say('%-12s'%n+''.join('%12.3f |%7.3f'%(M[:,i,0].mean(),M[:,i,1].mean()) for i in range(len(SETS)))+'%12.3f'%M[:,1:,0].mean()+'%10.3f'%M[:,1:,1].mean())
    for b in ['knn','mahalanobis','ensemble','energy']:
        d=A['hadiya'][:,:,0]-A[b][:,:,0]
        say('AUROC hadiya minus %s: '%b+', '.join('%s %+.3f (se %.3f)'%(s,d[:,i].mean(),d[:,i].std(ddof=1)/np.sqrt(len(test))) for i,s in enumerate(SETS)))
    open(sys.argv[1] if len(sys.argv)>1 else 'results.txt','w').write('\n'.join(out)+'\n')
