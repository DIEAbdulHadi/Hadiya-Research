"""Problem 9 (model collapse), stage 1: generative models trained, generation after generation, on data made by the
previous generation, as in Shumailov et al. (2024) and Gerstgrasser et al. (2024), rebuilt on MNIST with a variational
autoencoder (VAE), one of the model families of Gerstgrasser et al.

Generation 0 is trained on the 60,000 real MNIST training images. Each later generation is a fresh VAE trained on:
  replace     only the 60,000 images sampled from the previous generation (the setting in which collapse is reported)
  accumulate  the real images and every synthetic set made so far (the setting reported to avoid collapse)
  keep_real   the real images and the previous generation's 60,000 images only
Every generation gets the same number of training steps (about 10 epochs of 60,000 images), so accumulate is the
fixed-compute version of accumulation (Kazdan et al. 2024). Synthetic images are the decoder's mean images for
latent codes drawn from the prior.
Measures, every generation, on the 10,000 real MNIST test images and on 10,000 new samples:
  test_nll   the negative evidence lower bound on real test images, in nats per image (the test loss of Gerstgrasser et al.)
  entropy    the entropy of the class mix of the samples, as judged by a fixed classifier trained on real images
             (ln 10 = 2.303 when every digit is equally common)
  conf       the classifier's mean top probability on the samples (how digit-like they are)
  python3 collapse.py      # 5 seeds x 3 settings x 10 generations; writes runs.json
  python3 report.py"""
import os, sys, json, time, numpy as np, torch, torch.nn as nn, torch.nn.functional as F
from multiprocessing import Pool
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,'..','..','..','benchmarks')); import lib
torch.set_num_threads(1)
GENS=int(os.environ.get('GENS','10')); STEPS=int(os.environ.get('STEPS','4690')); BS=128; Z=20; N=60000
class VAE(nn.Module):
    def __init__(s):
        super().__init__(); s.e=nn.Linear(784,400); s.mu=nn.Linear(400,Z); s.lv=nn.Linear(400,Z); s.d1=nn.Linear(Z,400); s.d2=nn.Linear(400,784)
    def dec(s,z): return s.d2(F.relu(s.d1(z)))
    def forward(s,x):
        h=F.relu(s.e(x)); mu,lv=s.mu(h),s.lv(h); z=mu+torch.randn_like(mu)*(.5*lv).exp(); return s.dec(z),mu,lv
def nelbo(m,x):
    lg,mu,lv=m(x); rec=F.binary_cross_entropy_with_logits(lg,x,reduction='none').sum(1); kl=-.5*(1+lv-mu**2-lv.exp()).sum(1); return rec+kl
def train_vae(X,seed):
    torch.manual_seed(seed); m=VAE(); opt=torch.optim.Adam(m.parameters(),1e-3); g=torch.Generator().manual_seed(seed)
    for st in range(STEPS):
        b=torch.randint(0,len(X),(BS,),generator=g); loss=nelbo(m,X[b]).mean(); opt.zero_grad(); loss.backward(); opt.step()
    return m.eval()
@torch.no_grad()
def sample(m,n,seed):
    g=torch.Generator().manual_seed(seed); return torch.sigmoid(m.dec(torch.randn(n,Z,generator=g)))
@torch.no_grad()
def test_nll(m,X):
    torch.manual_seed(0); return float(torch.cat([nelbo(m,X[i:i+2000]) for i in range(0,len(X),2000)]).mean())
class Judge(nn.Module):
    def __init__(s): super().__init__(); s.c1=nn.Conv2d(1,32,3); s.c2=nn.Conv2d(32,64,3); s.f=nn.Linear(64*12*12,128); s.o=nn.Linear(128,10)
    def forward(s,x):
        x=x.view(-1,1,28,28); x=F.max_pool2d(F.relu(s.c2(F.relu(s.c1(x)))),2); return s.o(F.relu(s.f(x.flatten(1))))
def judge():
    """a fixed classifier trained once on real MNIST (seed 0), cached; used only to describe samples"""
    p=os.path.join(HERE,'judge.pt'); m=Judge()
    if os.path.exists(p): m.load_state_dict(torch.load(p)); return m.eval()
    Xtr,ytr,Xte,yte=[torch.tensor(a) for a in lib.load('mnist')]; torch.manual_seed(0); opt=torch.optim.Adam(m.parameters(),1e-3)
    for ep in range(2):
        perm=torch.randperm(len(ytr))
        for i in range(0,len(ytr),128):
            b=perm[i:i+128]; loss=F.cross_entropy(m(Xtr[b]),ytr[b]); opt.zero_grad(); loss.backward(); opt.step()
    m.eval()
    with torch.no_grad(): acc=float((m(Xte).argmax(1)==yte).float().mean())
    torch.save(m.state_dict(),p); json.dump(dict(test_acc=acc),open(os.path.join(HERE,'judge.json'),'w')); return m
@torch.no_grad()
def describe(J,S):
    p=F.softmax(torch.cat([J(S[i:i+2000]) for i in range(0,len(S),2000)]),1); h=torch.bincount(p.argmax(1),minlength=10).float()/len(S)
    return dict(entropy=float(-(h[h>0]*h[h>0].log()).sum()),conf=float(p.max(1).values.mean()),mix=[round(float(v),4) for v in h])
def job(a):
    seed,setting=a; t0=time.time(); J=judge(); Xtr,_,Xte,_=[torch.tensor(v) for v in lib.load('mnist')]
    m=train_vae(Xtr,seed*1000); out=[dict(gen=0,test_nll=test_nll(m,Xte),**describe(J,sample(m,10000,seed*1000+999)))]
    pool=[Xtr]; prev=m
    for g in range(1,GENS+1):
        S=sample(prev,N,seed*1000+g)
        if setting=='replace': X=S
        elif setting=='accumulate': pool.append(S); X=torch.cat(pool)
        else: X=torch.cat([Xtr,S])
        m=train_vae(X,seed*1000+g); out.append(dict(gen=g,test_nll=test_nll(m,Xte),**describe(J,sample(m,10000,seed*1000+g+500)))); prev=m
    return dict(seed=seed,setting=setting,gens=out,secs=time.time()-t0)
if __name__=='__main__':
    judge(); log=os.path.join(HERE,'runs.json'); done=json.load(open(log)) if os.path.exists(log) else []; have={(r['seed'],r['setting']) for r in done}
    jobs=[(s,k) for s in range(5) for k in ('replace','accumulate','keep_real') if (s,k) not in have]; print(len(jobs),'runs',flush=True)
    with Pool(int(os.environ.get('WORKERS','4'))) as pool:
        for r in pool.imap_unordered(job,jobs):
            done.append(r); json.dump(done,open(log,'w')); print(r['seed'],r['setting'],[round(g['test_nll'],1) for g in r['gens']],round(r['secs']),flush=True)
