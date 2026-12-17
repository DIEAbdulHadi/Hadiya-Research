"""Benchmark 8 (open problem 8): knowing when to say "I don't know", as selective classification.

The standard test (Geifman and El-Yaniv, NeurIPS 2017): a classifier may abstain; sort test images by a
confidence score and report the risk-coverage curve. Scores: AURC (area under the risk-coverage curve, lower is
better), error at 80% coverage, and the penalised score of Kalai et al. (2025): +1 right, -1 wrong, 0 for
"I don't know", with the abstain threshold chosen on validation images.

Data: official Fashion-MNIST and MNIST test sets. Networks: five 784-256-256-10 members, 5 epochs each
(the same family as benchmark 3). Validation: 5,000 training images held out.
Scores compared:
  sr          softmax response, the network's top probability (Geifman and El-Yaniv 2017)
  doctor      DOCTOR, one minus the Gini impurity of the softmax (Granese et al., NeurIPS 2021)
  ensemble    top probability of the 5-member mean (Lakshminarayanan et al. 2017)
  trust       trust score: distance to the nearest other class over distance to the predicted class, in
              the network's features (Jiang et al., NeurIPS 2018)
  dknn        deep kNN credibility: share of the k nearest training images, in features, that carry the
              predicted label (after Papernot and McDaniel 2018)
  hadiya      answer only from what she lived: each family member asks its k nearest lived moments whether
              they agree with the family's answer; she averages that over the family and adds the family's
              mean confidence with weight w (k and w tuned on validation)
Seeds 0-1 tune settings; seeds 2-6 are scored. Python 3, numpy, scipy."""
import numpy as np, sys, os, json
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
import lib, report
from multiprocessing import Pool
D={k:lib.load(k) for k in ['fashion','mnist']}
def train(X,y,seed,epochs=5):
    m=lib.MLP([784,256,256,10],seed); r=np.random.default_rng(seed)
    for ep in range(epochs):
        idx=r.permutation(len(X))
        for i in range(0,len(X),128): b=idx[i:i+128]; g,_=m.grads(X[b],y[b]); m.step(g)
    return m
def nrm(F): return F/(np.linalg.norm(F,axis=1,keepdims=True)+1e-9)
def topk_idx(Q,B,k,bs=2000):
    out=[]
    for i in range(0,len(Q),bs): S=Q[i:i+bs]@B.T; out.append(np.argpartition(-S,k,1)[:,:k])
    return np.concatenate(out)
def class_nearest(Q,B,yB,bs=2000):
    """distance (1 - cosine) from each query to the nearest bank item of each class"""
    out=[]
    for i in range(0,len(Q),bs):
        S=Q[i:i+bs]@B.T; out.append(np.stack([1-S[:,yB==c].max(1) for c in range(10)],1))
    return np.concatenate(out)
CACHE='/home/user/b08_cache'
KS=[2,5,20,50,150]
def setup(a):
    ds,seed=a; f='%s/%s_seed%d.npz'%(CACHE,ds,seed)
    if os.path.exists(f): d=np.load(f); return {k:d[k] for k in d.files}
    Xtr,ytr,Xte,yte=D[ds]; r=np.random.default_rng(500+seed); idx=r.permutation(len(Xtr)); tr,va=idx[:55000],idx[55000:]
    fam=[train(Xtr[tr],ytr[tr],seed*10+j) for j in range(5)]
    bankX,bankY=Xtr[tr][:20000],ytr[tr][:20000]; d={}
    for part,X,y in [('va',Xtr[va],ytr[va]),('te',Xte,yte)]:
        P=[m.probs(X) for m in fam]; Pm=np.mean(P,0); pred=Pm.argmax(1)
        d[part+'_y']=y; d[part+'_P0']=P[0]; d[part+'_Pm']=Pm; d[part+'_Pall']=np.array(P)
        Fb0=nrm(fam[0].features(bankX)); F0=nrm(fam[0].features(X))
        d[part+'_cn']=class_nearest(F0,Fb0,bankY)
        for k in KS:
            agree=[]
            for m in fam:
                nn=topk_idx(nrm(m.features(X)),nrm(m.features(bankX)),k); agree.append((bankY[nn]==pred[:,None]).mean(1))
            d['%s_agree%d'%(part,k)]=np.array(agree)          # per member, agreement with the family's answer
            nn0=topk_idx(F0,Fb0,k); d['%s_dknn%d'%(part,k)]=(bankY[nn0]==P[0].argmax(1)[:,None]).mean(1)
    os.makedirs(CACHE,exist_ok=True); np.savez(f,**d); return d
def score(name,d,part,P):
    P0,Pm=d[part+'_P0'],d[part+'_Pm']
    if name=='sr': return P0.max(1),P0.argmax(1)
    if name=='doctor': return (P0**2).sum(1),P0.argmax(1)
    if name=='ensemble': return Pm.max(1),Pm.argmax(1)
    if name=='trust':
        cn=d[part+'_cn']; pr=P0.argmax(1); dp=cn[np.arange(len(pr)),pr]; cn2=cn.copy(); cn2[np.arange(len(pr)),pr]=np.inf
        return cn2.min(1)/(dp+1e-9),pr
    if name=='dknn': return d['%s_dknn%d'%(part,P['k'])],P0.argmax(1)
    if name=='hadiya': return d['%s_agree%d'%(part,P['k'])].mean(0)+P['w']*Pm.max(1),Pm.argmax(1)
def aurc(s,right):
    o=np.argsort(-s); err=1-right[o]; return np.mean(np.cumsum(err)/np.arange(1,len(err)+1))
def err_at(s,right,cov=.8):
    o=np.argsort(-s); n=int(cov*len(s)); return 1-right[o][:n].mean()
def kalai(sv,rv,st,rt):
    """choose the threshold that maximises +1/-1/0 on validation; apply it to test"""
    o=np.argsort(-sv); gain=np.cumsum(np.where(rv[o],1,-1)); j=int(np.argmax(np.r_[0,gain]))
    thr=np.inf if j==0 else sv[o][j-1]
    ans=st>=thr; return (np.where(rt,1,-1)*ans).mean()
GRID={'sr':[{}],'doctor':[{}],'ensemble':[{}],'trust':[{}],'dknn':[{'k':k} for k in KS],
      'hadiya':[{'k':k,'w':w} for k in KS for w in [0,0.5,1,2,4,8]]}
def job(a):
    ds,name,P,seed,part=a; d=setup((ds,seed))
    s,pr=score(name,d,part,P); right=(pr==d[part+'_y']).astype(float)
    if part=='va': return aurc(s,right)
    sv,pv=score(name,d,'va',P); rv=(pv==d['va_y'])
    return aurc(s,right),err_at(s,right),kalai(sv,rv,s,right.astype(bool)),right.mean()
if __name__=='__main__':
    pool=Pool(4); pool.map(setup,[(ds,s) for ds in D for s in range(7)])
    out=['# Benchmark 8: selective classification ("I don\'t know"), proof tables','']; rows=[]
    for ds in D:
        chosen={}
        for name,g in GRID.items():
            t=[np.mean(pool.map(job,[(ds,name,P,s,'va') for s in (0,1)])) for P in g]; chosen[name]=g[int(np.argmin(t))]
        per={k:{} for k in ['aurc','err80','kalai','acc']}
        for name,P in chosen.items():
            res=pool.map(job,[(ds,name,P,s,'te') for s in range(2,7)])
            for j,k in enumerate(per): per[k][name]=[x[j] for x in res]
        out+=['## Trained and tested on %s'%ds,'','Settings chosen on validation images of seeds 0-1: '+json.dumps(chosen),'']
        out.append(report.report('AURC, %s (lower is better)'%ds,per['aurc'],higher_better=False))
        out.append(report.report('Error at 80%% coverage, %s (lower is better)'%ds,per['err80'],higher_better=False))
        out.append(report.report('Kalai et al. score, +1 right, -1 wrong, 0 abstain, %s (higher is better)'%ds,per['kalai']))
        out.append('Accuracy when always answering: '+', '.join('%s %.4f'%(n,np.mean(v)) for n,v in per['acc'].items())+'\n')
        for k in per: rows+=report.raw_rows(per[k],range(2,7),{'dataset':ds,'metric':k})
        print('\n'.join(out),flush=True)
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    lib.write_csv('results_per_seed.csv',rows); open('results_proof.md','w').write('\n'.join(out))
