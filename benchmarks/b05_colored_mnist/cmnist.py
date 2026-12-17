"""Benchmark 5 (open problem 10): shortcut learning on Colored MNIST (Arjovsky et al., "Invariant Risk
Minimization", 2019), built exactly as in their code: 14x14 digits, label = (digit < 5) flipped with
probability 0.25, colour = label flipped with probability 0.1 (environment 1) or 0.2 (environment 2) in
training and 0.9 at test. Colour predicts the label better than the shape in training, and is reversed at test.
Network 392-390-390-2, Adam, L2; each step uses 5,000 images from each environment (CPU scale; the paper
uses full batches). Reference points from the paper: ERM 17% test, IRM 67%, grayscale model 73%, best
possible 75%.
Methods: ERM; IRM (IRMv1 penalty, told the environments); Group DRO (Sagawa et al. 2020, told the
environments); JTT (Liu et al. 2021, not told); hers (not told): a family of three, each seeing a random
70% of the inputs, trained briefly; the moments the family got wrong or disagreed on are replayed,
upweighted, in a second training; and a grayscale model (shape only) as the ceiling.
Model selection, two ways (Gulrajani and Lopez-Paz, DomainBed, 2021): on held-out data from the training
environments (the honest way), and on held-out data from the test environment (an oracle)."""
import numpy as np, sys, os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
import lib
from multiprocessing import Pool
Xtr0,ytr0,_,_=lib.load('mnist')
STEPS=501; LR=5e-4; L2=1.1e-3; BS=5000

def make_env(X,d,e,r):
    X=X.reshape(-1,28,28)[:,::2,::2].reshape(-1,196)
    y=(d<5).astype(int); y=np.where(r.random(len(y))<.25,1-y,y)
    c=np.where(r.random(len(y))<e,1-y,y)
    img=np.zeros((len(y),2,196),np.float32); img[np.arange(len(y)),c]=X
    return img.reshape(-1,392),y,c

def data(seed):
    r=np.random.default_rng(seed); p=r.permutation(60000)
    envs=[make_env(Xtr0[p[i*25000:(i+1)*25000]],ytr0[p[i*25000:(i+1)*25000]],e,r) for i,e in enumerate([.1,.2])]
    test=make_env(Xtr0[p[50000:60000]],ytr0[p[50000:60000]],.9,r)
    # hold out 10% of each training environment and 20% of the test environment for model selection
    val_in=[(X[-2500:],y[-2500:]) for X,y,_ in envs]; envs=[(X[:-2500],y[:-2500],c[:-2500]) for X,y,c in envs]
    val_out=(test[0][:2000],test[1][:2000]); test=(test[0][2000:],test[1][2000:])
    return r,envs,val_in,val_out,test

def l2(m,g,scale=1.): return [gi+(2*L2*scale*p if k<len(m.W) else 0) for k,(gi,p) in enumerate(zip(g,m.params()))]
def erm_grad(m,X,y,w=None):
    return m.grads(X,y,sample_w=None if w is None else w*len(y)/w.sum())
def irm_grad(m,X,y,lam):
    """IRMv1: risk plus lam * (d risk / d scale at scale 1)^2, gradient computed by hand. The squared term is
    estimated without bias from two halves of the batch, s1*s2 (as suggested in Arjovsky et al.'s appendix),
    because a plain square of a minibatch estimate rewards shrinking the outputs toward zero."""
    z=m.forward(X,keep=True); zs=z-z.max(1,keepdims=True); p=np.exp(zs); p/=p.sum(1,keepdims=True)
    n=len(y); Y=np.zeros_like(p); Y[np.arange(n),y]=1; h=n//2
    per=((p-Y)*z).sum(1); s1=per[:h].mean(); s2=per[h:].mean()
    dz_risk=(p-Y)/n
    dper=(p-Y)+p*z-p*(p*z).sum(1,keepdims=True)
    dz_pen=np.zeros_like(z); dz_pen[:h]=s2*dper[:h]/h; dz_pen[h:]=s1*dper[h:]/(n-h)
    return m.backward(dz_risk+lam*dz_pen), s1*s2

def train(method,P,seed,envs,mask=None,weights=None,steps=STEPS,gray=False):
    r=np.random.default_rng(seed); m=lib.MLP([392,390,390,2],seed,lr=LR); q=np.ones(2)/2
    for t in range(steps):
        gs=[];losses=[]
        for k,(X,y,c) in enumerate(envs):
            b=r.choice(len(y),BS,replace=False); xb=X[b]
            if gray: xb=np.concatenate([xb[:,:196]+xb[:,196:]]*2,1)
            if mask is not None: xb=xb*mask
            if method=='irm':
                lam=P['lam'] if t>=P['anneal'] else 1.
                g,_=irm_grad(m,xb,y[b],lam); 
                if t>=P['anneal']: g=[gi/lam for gi in g]
            else:
                g,lo=erm_grad(m,xb,y[b],None if weights is None else weights[k][b]); losses.append(lo)
            gs.append(g)
        if method=='groupdro':
            q=q*np.exp(P['eta']*np.array(losses)); q/=q.sum(); g=[sum(q[k]*gs[k][i] for k in range(2)) for i in range(len(gs[0]))]
        else: g=[(a+b)/2 for a,b in zip(*gs)]
        # as in the IRM code, once the penalty is switched on the whole loss (L2 included) is divided by lam
        m.step(l2(m,g,1./P['lam'] if method=='irm' and t>=P['anneal'] else 1.))
    return m

def acc(m,X,y,mask=None,gray=False):
    if gray: X=np.concatenate([X[:,:196]+X[:,196:]]*2,1)
    if mask is not None: X=X*mask
    return float(np.mean(m.predict(X)==y))

def run(args):
    method,P,seed=args; r,envs,val_in,val_out,test=data(seed)
    if method in ('erm','irm','groupdro','gray'):
        m=train(method if method!='gray' else 'erm',P,seed,envs,gray=method=='gray'); g=method=='gray'
        ev=lambda X,y: acc(m,X,y,gray=g)
    elif method=='jtt':
        m1=train('erm',P,seed,envs,steps=P['T1'])
        W=[np.where(m1.predict(X)!=y,P['up'],1.) for X,y,_ in envs]
        m=train('erm',P,seed+7,envs,weights=W); ev=lambda X,y: acc(m,X,y)
    else:   # hadiya: family of three, each sees a random 70% of the inputs; replay what the family got wrong or disagreed on
        rr=np.random.default_rng(seed+99); masks=[(rr.random(392)<.7).astype(np.float32) for _ in range(3)]
        fam=[train('erm',P,seed+10*j,envs,mask=mk,steps=P['T1']) for j,mk in enumerate(masks)]
        W=[]
        for X,y,_ in envs:
            preds=np.array([f.predict(X*mk) for f,mk in zip(fam,masks)])
            hard=(preds!=y).any(0)|(preds!=preds[0]).any(0); W.append(np.where(hard,P['up'],1.))
        m=train('erm',P,seed+7,envs,weights=W); ev=lambda X,y: acc(m,X,y)
    vin=np.mean([ev(X,y) for X,y in val_in]); vout=ev(*val_out); te=ev(*test)
    trn=np.mean([ev(X[:5000],y[:5000]) for X,y,_ in envs])
    return vin,vout,te,trn

GRID={'erm':[{}],'gray':[{}],'irm':[{'lam':l,'anneal':a} for l in [1e2,1e3,1e4,9.1257e4] for a in [100,190]],
      'groupdro':[{'eta':e} for e in [.01,.1,1]],
      'jtt':[{'T1':t,'up':u} for t in [50,100,200] for u in [5,20,100]],
      'hadiya':[{'T1':t,'up':u} for t in [50,100,200] for u in [5,20,100]]}
if __name__=='__main__':
    pool=Pool(4); out=[]; say=lambda *a:(out.append(' '.join(map(str,a))),print(*a,flush=True))
    seeds=list(range(5)); res={}
    for meth,g in GRID.items():
        for i,P in enumerate(g):
            res[(meth,i)]=np.array(pool.map(run,[(meth,P,s) for s in seeds]))
    say('Colored MNIST, 5 seeds. Test accuracy (mean +- se) under two ways of choosing settings. Paper: ERM 17%, IRM 67%, grayscale 73%, best possible 75%.')
    say('%-9s %-36s %-36s %s'%('method','chosen on training environments','chosen on the test environment (oracle)','train accuracy'))
    for meth,g in GRID.items():
        a=[res[(meth,i)][:,0].mean() for i in range(len(g))]; b=[res[(meth,i)][:,1].mean() for i in range(len(g))]
        ia,ib=int(np.argmax(a)),int(np.argmax(b)); A=res[(meth,ia)][:,2]; B=res[(meth,ib)][:,2]
        say('%-9s %.4f +- %.4f  %-18s %.4f +- %.4f  %-18s %.3f'%((meth,)+lib.mean_se(A)+(str(g[ia]),)+lib.mean_se(B)+(str(g[ib]),res[(meth,ia)][:,3].mean())))
    open('results.txt','w').write('\n'.join(out)+'\n')
