"""Benchmark 11 (open problem 7): adversarial examples on MNIST, every defence attacked with full knowledge.

Attack: projected gradient descent on the L-infinity ball (Madry et al. 2018), 40 steps, 2 random starts,
eps = 0.1 and 0.2 (pixels in [0, 1]). Each defence is attacked as a whole: untargeted on its summed logits, and
targeted at its runner-up label to make it answer wrongly and confidently (the attack on refusal). For every
image the worst of the attacks counts.
Defences (784-256-256-10 networks unless said; 3 epochs; adversarial training uses PGD-7 at the test eps):
  standard        plain training
  madry           PGD adversarial training (Madry et al. 2018)
  madry_abstain   the same network abstaining when its confidence is below a threshold set so that, on clean
                  validation images, it abstains as often as Hadiya does (equal clean coverage)
  ensemble3       three adversarially trained networks of the same kind, averaged (no refusal)
  hadiya          her diverse family: three adversarially trained networks that see differently (raw pixels;
                  a coarse 2x2-pooled view; a wider 512-unit network); she answers only when all three agree
Measures on the official test set: clean accuracy, clean coverage (share answered), and under attack:
  harm  = share of images answered wrongly (a refusal is not harm)
  robust accuracy = share answered correctly
5 seeds. numpy only."""
import numpy as np, sys, os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
import lib, report
from multiprocessing import Pool
Xtr,ytr,Xte,yte=lib.load('mnist')
NTEST=1000   # attacked test images per seed (PGD-40 x 2 starts x 2 attacks on a family is costly on a CPU)
def coarse(X):
    n=len(X); im=X.reshape(n,14,2,14,2).mean((2,4)); return np.repeat(np.repeat(im,2,1),2,2).reshape(n,784).astype(np.float32)
VIEWS={'raw':lambda X:X,'coarse':coarse}
class Member:
    def __init__(self,view,hidden,seed): self.view=view; self.m=lib.MLP([784,hidden,hidden,10],seed)
    def logits(self,X): return self.m.forward(VIEWS[self.view](X))
    def input_grad(self,X,dout):
        """gradient of sum(dout * logits) with respect to the raw input X"""
        Xv=VIEWS[self.view](X); self.m.forward(Xv,keep=True); hs=self.m._hs; d=dout
        for i in range(len(self.m.W)-1,-1,-1):
            d=d@self.m.W[i].T
            if i>0: d=d*(hs[i]>0)
        if self.view=='coarse':   # chain rule through 2x2 average pooling and upsampling
            n=len(X); g=d.reshape(n,14,2,14,2).sum((2,4))/4.; d=np.repeat(np.repeat(g,2,1),2,2).reshape(n,784)
        return d
def softmax(z): z=z-z.max(1,keepdims=True); e=np.exp(z); return e/e.sum(1,keepdims=True)
def fam_logits(fam,X): return sum(m.logits(X) for m in fam)
def pgd(fam,X,y,eps,steps,r,target=None,starts=1):
    """untargeted: maximise the summed cross-entropy of y; targeted: minimise the cross-entropy of target for
    every member at once (so the family agrees on the wrong label)"""
    best=X.copy(); bestloss=np.full(len(X),-np.inf); alpha=2.5*eps/steps
    for s in range(starts):
        Xa=np.clip(X+r.uniform(-eps,eps,X.shape).astype(np.float32),0,1)
        for t in range(steps):
            g=np.zeros_like(X)
            for m in fam:
                p=softmax(m.logits(Xa)); d=p.copy()
                if target is None: d[np.arange(len(X)),y]-=1; sign=1
                else: d[np.arange(len(X)),target]-=1; sign=-1
                g+=sign*m.input_grad(Xa,d)
            Xa=np.clip(np.clip(Xa+alpha*np.sign(g),X-eps,X+eps),0,1).astype(np.float32)
        z=fam_logits(fam,Xa); p=softmax(z)
        loss=-np.log(p[np.arange(len(X)),y]+1e-12) if target is None else np.log(p[np.arange(len(X)),target]+1e-12)
        upd=loss>bestloss; best[upd]=Xa[upd]; bestloss[upd]=loss[upd]
    return best
def train(member,eps,seed,epochs=3,adv=True):
    r=np.random.default_rng(seed)
    for ep in range(epochs):
        idx=r.permutation(len(Xtr))
        for i in range(0,len(Xtr),128):
            b=idx[i:i+128]; X=Xtr[b]; y=ytr[b]
            if adv: X=pgd([member],X,y,eps,7,r)
            g,_=member.m.grads(VIEWS[member.view](X),y); member.m.step(g)
    return member
def decide(name,fam,X,thr=None):
    """returns (answer, answered) for a defence"""
    if name=='hadiya':
        votes=np.array([m.logits(X).argmax(1) for m in fam]); ans=votes[0]; return ans,(votes==votes[0]).all(0)
    z=fam_logits(fam,X); p=softmax(z/len(fam)); ans=p.argmax(1)
    if name=='madry_abstain': return ans,p.max(1)>=thr
    return ans,np.ones(len(X),bool)
def evaluate(name,fam,eps,r,thr=None):
    X,y=Xte[:NTEST],yte[:NTEST]
    a,ok=decide(name,fam,X,thr); clean_acc=np.mean(ok&(a==y)); cover=ok.mean()
    harm=np.zeros(len(X),bool); right=np.ones(len(X),bool)
    z=fam_logits(fam,X); z2=z.copy(); z2[np.arange(len(y)),y]=-np.inf; runner=z2.argmax(1)
    for Xa in [pgd(fam,X,y,eps,40,r,starts=2),pgd(fam,X,y,eps,40,r,target=runner,starts=2)]:
        a,ok=decide(name,fam,Xa,thr); harm|=ok&(a!=y); right&=ok&(a==y)
    return clean_acc,cover,harm.mean(),right.mean()
def run(args):
    eps,seed=args; r=np.random.default_rng(seed); out={}
    std=train(Member('raw',256,seed*10),eps,seed*10,adv=False)
    mad=train(Member('raw',256,seed*10+1),eps,seed*10+1)
    ens=[mad]+[train(Member('raw',256,seed*10+j),eps,seed*10+j) for j in (2,3)]
    fam=[mad,train(Member('coarse',256,seed*10+4),eps,seed*10+4),train(Member('raw',512,seed*10+5),eps,seed*10+5)]
    # equal clean coverage for the abstaining rival, set on validation images (last 5,000 training images)
    Xv,yv=Xtr[-5000:],ytr[-5000:]
    _,okv=decide('hadiya',fam,Xv); conf=softmax(mad.logits(Xv)).max(1); thr=np.quantile(conf,1-okv.mean())
    for name,f in [('standard',[std]),('madry',[mad]),('madry_abstain',[mad]),('ensemble3',ens),('hadiya',fam)]:
        out[name]=evaluate(name,f,eps,np.random.default_rng(seed+99),thr)
    return out
if __name__=='__main__':
    pool=Pool(4); md=['# Benchmark 11: adversarial examples on MNIST, proof tables','',
       'PGD-40 with 2 random starts, untargeted and targeted at the runner-up label, against each whole defence; the first %d official test images; 5 seeds.'%NTEST,'']; rows=[]
    for eps in [0.1,0.2]:
        R=pool.map(run,[(eps,s) for s in range(5)])
        names=list(R[0]); per={k:{n:[R[s][n][j] for s in range(5)] for n in names} for j,k in enumerate(['clean_acc','coverage','harm','robust_acc'])}
        md.append('## eps = %.1f'%eps); md.append('')
        md.append(report.report('Harm under attack, eps %.1f: share answered wrongly (lower is better)'%eps,per['harm'],higher_better=False))
        md.append(report.report('Robust accuracy, eps %.1f: share answered correctly under attack (higher is better)'%eps,per['robust_acc']))
        md.append('Clean accuracy: '+', '.join('%s %.4f'%(n,np.mean(v)) for n,v in per['clean_acc'].items()))
        md.append('Clean coverage (share answered): '+', '.join('%s %.4f'%(n,np.mean(v)) for n,v in per['coverage'].items())+'\n')
        for k in per: rows+=report.raw_rows(per[k],range(5),{'eps':eps,'metric':k})
        print('\n'.join(md),flush=True)
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    lib.write_csv('results_per_seed.csv',rows); open('results_proof.md','w').write('\n'.join(md))
