"""Benchmark 9 (open problem 13): grounding words with almost no teaching, as semi-supervised MNIST.

Standard setting: all 60,000 MNIST training images, of which only 1 or 10 per class carry a label (10 or 100
labels in all, the classic 100-label MNIST test). Scored on the official 10,000 test images.
Methods:
  supervised      a 784-256-256-10 network on the labelled images only
  nearest         1-nearest labelled image in PCA-50 pixel space
  self_training   pseudo-labelling (Lee 2013): train, add the most confident unlabelled images per class, repeat
  label_spread    label spreading on a 10-nearest-neighbour graph in PCA-50 pixel space (Zhou et al. 2004);
                  test images take the vote of their 10 nearest training images
  lp_deep         label propagation for deep semi-supervised learning (Iscen et al., CVPR 2019, simplified):
                  spread labels, train a network on them weighted by certainty, rebuild the graph in the
                  network's features, spread again
  hadiya          the fix for her named gap (13b): her memory keeps how lived moments resemble each other, and
                  her family learns from the web: names spread on the web; three family members, each seeing a
                  different 70% of the input, learn from them; each night the web is rebuilt in the family's
                  shared sense of resemblance, and a spread name is kept only where the family agrees with it
Seeds 0-1 tune each method's setting on 5,000 held-out training images (their labels are used for nothing
else); seeds 2-6 are scored on the official test set (a new labelled set each seed). numpy, scipy."""
import numpy as np, sys, os, json
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
import lib, report
import scipy.sparse as sp
from multiprocessing import Pool
Xtr,ytr,Xte,yte=lib.load('mnist')
mu=Xtr.mean(0); U,S,Vt=np.linalg.svd(Xtr[::6]-mu,full_matrices=False); PCA=Vt[:50].T
Ptr=(Xtr-mu)@PCA; Pte=(Xte-mu)@PCA
def knn_graph(F,k=10,bs=1000):
    F=F/(np.linalg.norm(F,axis=1,keepdims=True)+1e-9); n=len(F); rows,cols,vals=[],[],[]
    for i in range(0,n,bs):
        S=F[i:i+bs]@F.T; S[np.arange(len(S)),np.arange(i,i+len(S))]=-1; nn=np.argpartition(-S,k,1)[:,:k]
        rows.append(np.repeat(np.arange(i,i+len(S)),k)); cols.append(nn.ravel()); vals.append(np.maximum(S[np.arange(len(S))[:,None],nn],0).ravel()**3)
    W=sp.csr_matrix((np.concatenate(vals),(np.concatenate(rows),np.concatenate(cols))),shape=(n,n)); W=W+W.T
    d=np.asarray(W.sum(1)).ravel()+1e-9; Dm=sp.diags(1/np.sqrt(d)); return Dm@W@Dm, F
def spread(Wn,lab_idx,lab_y,alpha,iters=30):
    Y=np.zeros((Wn.shape[0],10)); Y[lab_idx,lab_y]=1; F=Y.copy()
    for _ in range(iters): F=alpha*(Wn@F)+(1-alpha)*Y
    F=F/(F.sum(1,keepdims=True)+1e-12); return F
def knn_vote(Fq,Fb,labels_prob,k=10,bs=2000):
    Fq=Fq/(np.linalg.norm(Fq,axis=1,keepdims=True)+1e-9); out=[]
    for i in range(0,len(Fq),bs):
        S=Fq[i:i+bs]@Fb.T; nn=np.argpartition(-S,k,1)[:,:k]; out.append(labels_prob[nn].sum(1).argmax(1))
    return np.concatenate(out)
def train(X,y,seed,steps,w=None,mask=None,init=None):
    m=lib.MLP([784,256,256,10],seed) if init is None else init; r=np.random.default_rng(seed)
    for t in range(steps):
        b=r.integers(0,len(X),128); g,_=m.grads(X[b],y[b],mask=mask,sample_w=None if w is None else w[b]); m.step(g)
    return m
VAL=np.random.default_rng(12345).permutation(len(ytr))[:5000]   # labels used only to choose settings
POOL=np.setdiff1d(np.arange(len(ytr)),VAL)
def labelled(seed,per):
    r=np.random.default_rng(seed); return np.concatenate([r.choice(POOL[ytr[POOL]==c],per,replace=False) for c in range(10)])
def acc(pred_te,pred_val): return (pred_te==yte).mean(),(pred_val==ytr[VAL]).mean()
_G={}
def pix_graph():
    if 'g' not in _G: _G['g']=knn_graph(Ptr)
    return _G['g']
def run(a):
    meth,P,seed,per=a; L=labelled(seed,per); yl=ytr[L]
    if meth=='supervised': m=train(Xtr[L],yl,seed,1500); return acc(m.predict(Xte),m.predict(Xtr[VAL]))
    if meth=='nearest':
        nr=lambda F:F/np.linalg.norm(F,axis=1,keepdims=True); B=nr(Ptr[L]); return acc(yl[(nr(Pte)@B.T).argmax(1)],yl[(nr(Ptr[VAL])@B.T).argmax(1)])
    if meth=='self_training':
        idx,yy=L.copy(),yl.copy(); m=train(Xtr[idx],yy,seed,1500)
        for rnd in range(P['rounds']):
            p=m.probs(Xtr); conf=p.max(1); pr=p.argmax(1); add=[]
            for c in range(10):
                cand=np.where(pr==c)[0]; add.append(cand[np.argsort(-conf[cand])[:int(6000*(rnd+1)/P['rounds'])]])
            add=np.setdiff1d(np.concatenate(add),L); idx=np.r_[L,add]; yy=np.r_[yl,pr[add]]
            m=train(Xtr[idx],yy,seed+rnd+1,3000)
        return acc(m.predict(Xte),m.predict(Xtr[VAL]))
    Wn,F=pix_graph(); Fs=spread(Wn,L,yl,P['alpha'])
    if meth=='label_spread': return acc(knn_vote(Pte,F,Fs),Fs[VAL].argmax(1))
    if meth in ('lp_deep','hadiya'):
        ent=1-(-(Fs*np.log(Fs+1e-12)).sum(1)/np.log(10)); pl=Fs.argmax(1)
        nfam=1 if meth=='lp_deep' else 3; r=np.random.default_rng(seed)
        masks=[None] if nfam==1 else [(r.random(784)<0.7).astype(np.float32) for _ in range(nfam)]
        Xm=[Xtr if mk is None else Xtr*mk for mk in masks]; fam=[None]*nfam
        for night in range(P['nights']):
            w=ent.copy(); w[L]=1.0
            fam=[train(Xm[j],pl,seed*7+j+night*31,4000,w=w,init=fam[j]) for j in range(nfam)]
            Fe=np.concatenate([fam[j].features(Xm[j]) for j in range(nfam)],1)
            Wn2,_=knn_graph(Fe); Fs=spread(Wn2,L,yl,P['alpha']); pl=Fs.argmax(1); ent=1-(-(Fs*np.log(Fs+1e-12)).sum(1)/np.log(10))
            if meth=='hadiya':
                votes=np.array([fam[j].predict(Xm[j]) for j in range(nfam)]); agree=(votes==pl).all(0)
                ent=ent*np.where(agree,1.0,P['doubt'])
        mk=lambda X,j:X if masks[j] is None else X*masks[j]
        pt=np.mean([fam[j].probs(mk(Xte,j)) for j in range(nfam)],0); pv=np.mean([fam[j].probs(mk(Xtr[VAL],j)) for j in range(nfam)],0)
        return acc(pt.argmax(1),pv.argmax(1))
GRID={'supervised':[{}],'nearest':[{}],'self_training':[{'rounds':r} for r in [2,4]],
      'label_spread':[{'alpha':a} for a in [0.9,0.99,0.999,0.9999]],
      'lp_deep':[{'alpha':a,'nights':n} for a in [0.99] for n in [1,2,3]],
      'hadiya':[{'alpha':0.99,'nights':n,'doubt':d} for n in [1,2,3] for d in [0.0,0.3]]}
if __name__=='__main__':
    pool=Pool(3)
    out=['# Benchmark 9: few labels (semi-supervised MNIST), proof tables','']; rows=[]
    for per in [1,10]:
        chosen={}
        for meth,g in GRID.items():
            t=[np.mean([x[1] for x in pool.map(run,[(meth,P,s,per) for s in (0,1)])]) for P in g]; chosen[meth]=g[int(np.argmax(t))]
            print(per,meth,['%.4f'%x for x in t],flush=True)
        res={m:[x[0] for x in pool.map(run,[(m,P,s,per) for s in range(2,7)])] for m,P in chosen.items()}
        out+=['Settings chosen on seeds 0-1 (scored on 5,000 held-out training images whose labels are used for nothing else): '+json.dumps(chosen),'']
        out.append(report.report('%d label%s per class (%d labels), test accuracy'%(per,'' if per==1 else 's',10*per),res))
        rows+=report.raw_rows(res,range(2,7),{'labels_per_class':per}); print('\n'.join(out),flush=True)
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    lib.write_csv('results_per_seed.csv',rows); open('results_proof.md','w').write('\n'.join(out))
