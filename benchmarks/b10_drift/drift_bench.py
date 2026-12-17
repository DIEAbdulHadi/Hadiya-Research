"""Benchmark 10 (open problem 24): noticing that the world changed, with no answers, on MNIST.

Protocol of Rabanser, Guennemann and Lipton ("Failing Loudly", NeurIPS 2019): draw n target images
(n = 10 ... 1,000) from a shifted test set, compare them with 5,000 source images by a two-sample
test at significance 0.05, and report the share of draws in which the shift is detected. Shifts as in the paper:
Gaussian noise (std 1, 10, 100 on the 0-255 scale), image shifts (rotation up to 10, 40, 90 degrees with
translation up to 5%, 20%, 40%) and knock-out shifts (removing 10%, 50%, 100% of the 0s from the target, a
change of class balance). Also the unshifted target, where every detection is a false alarm. The official test set is split once into a
source half and a target half, so that with no shift both come from the same distribution. (A first run took
the source from held-out training images; MNIST's training and test writers differ, so every test raised false
alarms at large n. It is kept as results_first_protocol.txt.)
Detectors (each gives one p-value):
  bbsd_soft   KS test on each softmax output of the classifier, Bonferroni over 10 (the paper's best)
  bbsd_hard   chi-squared test on the predicted labels (black-box shift detection, Lipton et al. 2018)
  pca_ks      KS test on each of 32 PCA components of the pixels, Bonferroni (the paper's input-space test)
  hadiya      her family of 5 (each trained on its own random half of her lived digits) disagrees more on a
              changed world: KS test on the per-image disagreement
  hadiya2     the fix for her named gap (the known test was faster): her disagreement test joined with the
              softmax tests, Bonferroni over 11
Five network seeds; 100 draws per shift and sample size per seed. numpy, scipy."""
import numpy as np, sys, os, json
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
import lib, report
from scipy import stats
from scipy.ndimage import rotate, shift as nshift
from multiprocessing import Pool
Xtr,ytr,Xte,yte=lib.load('mnist')
NS=[10,20,50,100,200,500,1000]; DRAWS=100
SHIFTS=['none','gn_small','gn_medium','gn_large','img_small','img_medium','img_large','ko_small','ko_medium','ko_large']
def img_shift(x,rot,tr,r):
    im=rotate(x.reshape(28,28),r.uniform(-rot,rot),reshape=False,order=1)
    im=nshift(im,(r.uniform(-tr,tr)*28,r.uniform(-tr,tr)*28),order=1); return np.clip(im,0,1).reshape(784)
HALF=np.random.default_rng(777).permutation(len(Xte)); SRC,TGT=HALF[:5000],HALF[5000:]
def shifted(kind,r):
    """returns images and an index pool to draw from (the target half of the official test set)"""
    X=Xte.copy(); pool=TGT.copy()
    if kind.startswith('gn'): X=np.clip(X+r.normal(0,{'gn_small':1,'gn_medium':10,'gn_large':100}[kind]/255.,X.shape),0,1).astype(np.float32)
    elif kind.startswith('img'):
        rot,tr={'img_small':(10,.05),'img_medium':(40,.2),'img_large':(90,.4)}[kind]; X=np.array([img_shift(x,rot,tr,r) for x in X],np.float32)
    elif kind.startswith('ko'):
        frac={'ko_small':.1,'ko_medium':.5,'ko_large':1.}[kind]; zeros=TGT[yte[TGT]==0]; drop=r.choice(zeros,int(frac*len(zeros)),replace=False)
        pool=np.setdiff1d(pool,drop)
    return X,pool
def train(X,y,seed,epochs=3):
    m=lib.MLP([784,256,256,10],seed); r=np.random.default_rng(seed)
    for ep in range(epochs):
        idx=r.permutation(len(X))
        for i in range(0,len(X),128): b=idx[i:i+128]; g,_=m.grads(X[b],y[b]); m.step(g)
    return m
def feats(fam,X,pca):
    P=np.array([m.probs(X) for m in fam]); votes=P.argmax(2)
    maj=np.array([np.bincount(v,minlength=10).max() for v in votes.T])
    dis=1-maj/len(fam)+0.01*(1-P.mean(0).max(1))     # disagreement, tie-broken by the family's doubt
    return dict(soft=P[0],hard=P[0].argmax(1),pca=X@pca,dis=dis)
def pvals(S,T):
    out={}
    ks=lambda a,b:stats.ks_2samp(a,b).pvalue
    soft=[ks(S['soft'][:,c],T['soft'][:,c]) for c in range(10)]
    out['bbsd_soft']=min(1,10*min(soft))
    cs=np.bincount(S['hard'],minlength=10)+1; ct=np.bincount(T['hard'],minlength=10)+1
    out['bbsd_hard']=stats.chi2_contingency(np.array([cs,ct]))[1]
    out['pca_ks']=min(1,32*min(ks(S['pca'][:,c],T['pca'][:,c]) for c in range(32)))
    hd=ks(S['dis'],T['dis']); out['hadiya']=hd; out['hadiya2']=min(1,11*min(soft+[hd]))
    return out
METHODS=['bbsd_soft','bbsd_hard','pca_ks','hadiya','hadiya2']
def run(seed):
    r=np.random.default_rng(seed); rest=np.arange(len(Xtr))
    fam=[train(Xtr[h],ytr[h],seed*10+j) for j,h in enumerate([r.permutation(rest)[:len(rest)//2] for _ in range(5)])]
    mu=Xtr[rest].mean(0); _,_,Vt=np.linalg.svd(Xtr[rest][:10000]-mu,full_matrices=False); pca=Vt[:32].T
    S=feats(fam,Xte[SRC],pca); res={}
    for kind in SHIFTS:
        X,pool=shifted(kind,r); F=feats(fam,X,pca)
        for n in NS:
            det={m:0 for m in METHODS}
            for d in range(DRAWS):
                pick=r.choice(pool,n,replace=False); T={k:v[pick] for k,v in F.items()}; p=pvals(S,T)
                for m in METHODS: det[m]+=p[m]<0.05
            res[(kind,n)]={m:det[m]/DRAWS for m in METHODS}
    return res
if __name__=='__main__':
    pool=Pool(4); seeds=list(range(5)); R=pool.map(run,seeds)
    out=['# Benchmark 10: detecting a changed world without answers (MNIST, Rabanser et al. 2019 protocol), proof tables','',
         'Share of 100 draws in which a shift is detected at significance 0.05, mean over 5 network seeds.','']
    out.append('| Shift | n | '+' | '.join(METHODS)+' |'); out.append('|---|---|'+'---|'*len(METHODS))
    for kind in SHIFTS:
        for n in NS: out.append('| %s | %d | '%(kind,n)+' | '.join('%.2f'%np.mean([R[s][(kind,n)][m] for s in seeds]) for m in METHODS)+' |')
    out.append('')
    for n in NS:
        per={m:[np.mean([R[s][(k,n)][m] for k in SHIFTS if k!='none']) for s in seeds] for m in METHODS}
        out.append(report.report('Mean detection rate over the 9 shifts, n = %d (higher is better)'%n,per))
        fa={m:[R[s][('none',n)][m] for s in seeds] for m in METHODS}
        out.append('False alarms on the unshifted test set, n = %d: '%n+', '.join('%s %.2f'%(m,np.mean(v)) for m,v in fa.items())+'\n')
    rows=[dict(seed=s,shift=k,n=n,method=m,detection_rate=R[s][(k,n)][m]) for s in seeds for k in SHIFTS for n in NS for m in METHODS]
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    lib.write_csv('results_per_seed.csv',rows); open('results_proof.md','w').write('\n'.join(out)); print('\n'.join(out),flush=True)
