"""Benchmark 3 (open problem 31): out-of-distribution detection on the standard small-image pairs.
In-distribution MNIST against Fashion-MNIST, and the harder reverse, Fashion-MNIST against MNIST,
plus uniform noise. Networks: five 784-256-256-10 members, 5 epochs each.
Scores: maximum softmax probability (Hendrycks and Gimpel 2017), energy (Liu et al. 2020), Mahalanobis
(Lee et al. 2018), deep-ensemble confidence (Lakshminarayanan et al. 2017), kNN on normalised features
(Sun et al. 2022, bank of 10,000 training images), kNN on raw pixels, feature kNN plus pixel kNN (a known
combination), and hers (the most doubtful family member's feature kNN plus pixel kNN, plus family agreement).
Settings are tuned only on rotated in-distribution images; the real OOD sets are never seen before scoring.
Five seeds; AUROC and FPR at 95% TPR on the official test sets."""
import numpy as np, sys, os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
import lib
from sklearn.metrics import roc_auc_score
from multiprocessing import Pool
D={k:lib.load(k) for k in ['mnist','fashion']}

def train(X,y,seed,epochs=5):
    m=lib.MLP([784,256,256,10],seed); r=np.random.default_rng(seed)
    for ep in range(epochs):
        idx=r.permutation(len(X))
        for i in range(0,len(X),128): b=idx[i:i+128]; g,_=m.grads(X[b],y[b]); m.step(g)
    return m
def nrm(F): return F/(np.linalg.norm(F,axis=1,keepdims=True)+1e-9)
def knn(Q,B,k,bs=2000):
    out=[]
    for i in range(0,len(Q),bs): S=Q[i:i+bs]@B.T; out.append(np.partition(S,-k,1)[:,-k])
    return np.concatenate(out)
def score_all(fam,bankX,bankY,Xq,cfgs):
    m=fam[0]; z=m.forward(Xq); zs=z-z.max(1,keepdims=True); p=np.exp(zs); p/=p.sum(1,keepdims=True)
    out={}; F0=m.features(Xq); Fb=m.features(bankX)
    mu=np.array([Fb[bankY==c].mean(0) for c in range(10)]); C=sum((Fb[bankY==c]-mu[c]).T@(Fb[bankY==c]-mu[c]) for c in range(10))/len(Fb)+1e-3*np.eye(Fb.shape[1]); Pi=np.linalg.inv(C)
    for name,P in cfgs:
        key=(name,tuple(sorted(P.items())))
        if name=='msp': out[key]=p.max(1)
        elif name=='energy': T=P['T']; out[key]=T*np.log(np.exp(zs/T).sum(1))+z.max(1)
        elif name=='mahalanobis': out[key]=-np.min([np.einsum('ij,jk,ik->i',F0-mu[c],Pi,F0-mu[c]) for c in range(10)],0)
        elif name=='ensemble': out[key]=np.mean([mm.probs(Xq) for mm in fam],0).max(1)
        elif name=='knn': out[key]=knn(nrm(F0),nrm(Fb),P['k'])
        elif name=='knn_pixels': out[key]=knn(nrm(Xq),nrm(bankX),P['k'])
        elif name=='knn_combo': out[key]=knn(nrm(F0),nrm(Fb),P['k'])+P['r']*knn(nrm(Xq),nrm(bankX),P['k'])
        elif name=='hadiya':
            sims=np.min([knn(nrm(mm.features(Xq)),nrm(mm.features(bankX)),P['k']) for mm in fam],0)
            ps=np.array([mm.probs(Xq) for mm in fam]); agree=1-.5*np.abs(ps-ps.mean(0)).sum(2).mean(0)
            out[key]=sims+P['g']*np.log(agree+1e-6)+P['r']*knn(nrm(Xq),nrm(bankX),P['k'])
    return out
def fpr95(si,so): th=np.quantile(si,.05); return float(np.mean(so>=th))
def run(args):
    idn,seed,cfgs=args; Xtr,ytr,Xte,yte=D[idn]; ood_name='fashion' if idn=='mnist' else 'mnist'
    r=np.random.default_rng(seed); fam=[train(Xtr,ytr,seed*10+j) for j in range(5)]
    b=r.choice(60000,10000,replace=False); bankX,bankY=Xtr[b],ytr[b]
    sets={'rotated (tuning only)':np.rot90(Xte[:2000].reshape(-1,28,28),1,axes=(1,2)).reshape(-1,784).copy(),
          ood_name:D[ood_name][2], 'uniform noise':r.random((2000,784)).astype(np.float32)}
    si=score_all(fam,bankX,bankY,Xte,cfgs); res={}
    for sname,Xo in sets.items():
        so=score_all(fam,bankX,bankY,Xo,cfgs)
        for key in si:
            res[(key,sname)]=(roc_auc_score(np.r_[np.ones(len(si[key])),np.zeros(len(so[key]))],np.r_[si[key],so[key]]),fpr95(si[key],so[key]))
    return res
GRID={'msp':[{}],'energy':[{'T':T} for T in [1,2,5]],'mahalanobis':[{}],'ensemble':[{}],
      'knn':[{'k':k} for k in [1,10,50]],'knn_pixels':[{'k':k} for k in [1,10,50]],
      'knn_combo':[{'k':k,'r':rr} for k in [1,10,50] for rr in [.5,1,2,4]],
      'hadiya':[{'k':k,'g':g,'r':rr} for k in [1,10,50] for g in [0,.1] for rr in [.5,1,2,4]]}
if __name__=='__main__':
    pool=Pool(4); out=[]; say=lambda *a:(out.append(' '.join(map(str,a))),print(*a,flush=True))
    cfgs=[(n,P) for n,g in GRID.items() for P in g]; proof=['# Benchmark 3: out-of-distribution detection, proof tables','']; rows=[]
    for idn in ['mnist','fashion']:
        ood_name='fashion' if idn=='mnist' else 'mnist'
        res=pool.map(run,[(idn,s,cfgs) for s in range(7)]); best={}
        for n,g in GRID.items():   # tune on rotated in-distribution images only, using the first two seeds
            sc=sorted([(np.mean([rr[((n,tuple(sorted(P.items()))),'rotated (tuning only)')][0] for rr in res[:2]]),P) for P in g],key=lambda x:-x[0])
            best[n]=sc[0][1]
        say('\nIn-distribution: %s. AUROC | FPR at 95%% TPR, mean +- se over seeds 2-6 (seeds 0-1 used only to pick settings on rotated images)'%idn)
        sets=['rotated (tuning only)',ood_name,'uniform noise']
        say('%-12s'%'score'+''.join('%30s'%s for s in sets)+'   settings')
        for n in GRID:
            key=(n,tuple(sorted(best[n].items()))); line='%-12s'%n
            for s in sets:
                a=[rr[(key,s)][0] for rr in res[2:]]; f=[rr[(key,s)][1] for rr in res[2:]]
                line+='   %.4f+-%.4f | %.3f'%(lib.mean_se(a)+(np.mean(f),))
            say(line+'   '+str(best[n]))
        # proof tables: per-seed AUROC on each real OOD set, hers against every other score
        import report
        for s in [ood_name,'uniform noise']:
            per={n:[rr[((n,tuple(sorted(best[n].items()))),s)][0] for rr in res[2:]] for n in GRID}
            proof.append(report.report('In-distribution %s, OOD set %s (AUROC)'%(idn,s),per))
            rows+=report.raw_rows(per,range(2,7),{'in_dist':idn,'ood':s})
    open('results.txt','w').write('\n'.join(out)+'\n'); open('results_proof.md','w').write('\n'.join(proof)); lib.write_csv('results_per_seed.csv',rows)
