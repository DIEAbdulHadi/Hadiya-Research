"""Problem-first, open problem 7 (adversarial examples), stage 1: the two standard defences rebuilt on MNIST at the standard
budget, every pixel moved by at most eps = 0.3 (Madry et al. 2018).
  plain   ordinary training (no defence)
  pgd_at  PGD adversarial training: train on the worst image found by projected gradient descent (Madry et al. 2018)
  trades  TRADES: clean loss plus beta times the KL divergence between the clean and attacked predictions, beta = 6
          (Zhang et al. 2019)
Kept small to fit a 4-core CPU, the same for every method: the CNN of problems 6 and 8, SGD with momentum 0.9, lr 0.05
halved every epoch, batch 64, 3 epochs; training attacks use 5 PGD steps of size 0.1 from a random start (the papers use
40 steps of 0.01, Madry et al., or 40 of 0.01, Zhang et al.).
Test: clean accuracy on all 10,000 test images; robust accuracy on the first 1,000 under FGSM and under PGD with 40 steps
of 0.01 from a random start (the papers' evaluation attack) and PGD-100 with step 0.01 and 2 random restarts.
  python3 adv.py       # 15 runs: 3 methods x seeds 0-4
  python3 report.py"""
import os, sys, json, time, numpy as np, torch, torch.nn as nn, torch.nn.functional as F
from multiprocessing import Pool
torch.set_num_threads(1)
HERE=os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0,os.path.join(HERE,'..','..','06-calibration','stage1-state-of-the-art')); import cal
from sel import CNN
EPS=0.3
class Net(nn.Module):
    """takes images in [0, 1] and normalises inside, so attacks work in pixel space"""
    def __init__(s): super().__init__(); s.f=CNN(10)
    def forward(s,x): return s.f((x-0.1307)/0.3081)
def pgd(net,x,y,eps,alpha,steps,restarts=1,loss='ce',p0=None):
    best=x.clone(); found=torch.zeros(len(x),dtype=torch.bool)
    for _ in range(restarts):
        d=(torch.rand_like(x)*2-1)*eps; d=(x+d).clamp(0,1)-x
        with torch.enable_grad():
            for _ in range(steps):
                d.requires_grad_(True); z=net(x+d)
                l=F.cross_entropy(z,y) if loss=='ce' else F.kl_div(F.log_softmax(z,1),p0,reduction='batchmean')
                g,=torch.autograd.grad(l,d); d=(d.detach()+alpha*g.sign()).clamp(-eps,eps); d=(x+d).clamp(0,1)-x
        with torch.no_grad(): wrong=net(x+d).argmax(1)!=y
        take=wrong&~found; best[take]=(x+d)[take].detach(); found|=wrong
        best[~found]=(x+d)[~found].detach()
    return best
def train(kind,seed,epochs=3):
    torch.manual_seed(seed); xtr,ytr,_,_,_,_=cal.data(); n=len(ytr); net=Net()
    opt=torch.optim.SGD(net.parameters(),lr=.05,momentum=.9,weight_decay=5e-4); sch=torch.optim.lr_scheduler.StepLR(opt,1,.5)
    for ep in range(epochs):
        perm=torch.randperm(n)
        for i in range(0,n,64):
            b=perm[i:i+64]; x,y=xtr[b],ytr[b]
            if kind=='plain': net.train(); loss=F.cross_entropy(net(x),y)
            elif kind=='pgd_at':
                net.eval(); xa=pgd(net,x,y,EPS,.1,5); net.train(); loss=F.cross_entropy(net(xa),y)
            elif kind=='trades':
                net.eval()
                with torch.no_grad(): p0=F.softmax(net(x),1)
                d=0.001*torch.randn_like(x); xa=(x+d).clamp(0,1)
                for _ in range(5):   # TRADES' inner attack maximises the KL divergence, starting near the clean image
                    xa.requires_grad_(True); l=F.kl_div(F.log_softmax(net(xa),1),p0,reduction='batchmean')
                    g,=torch.autograd.grad(l,xa); xa=torch.min(torch.max(xa.detach()+.1*g.sign(),x-EPS),x+EPS).clamp(0,1)
                net.train(); z=net(x); za=net(xa)
                loss=F.cross_entropy(z,y)+6.*F.kl_div(F.log_softmax(za,1),F.softmax(z,1),reduction='batchmean')
            opt.zero_grad(); loss.backward(); opt.step()
        sch.step()
    return net
def evaluate(net):
    _,_,_,_,xt,yt=cal.data(); net.eval(); out={}
    with torch.no_grad(): out['clean']=100*float((torch.cat([net(xt[i:i+2000]) for i in range(0,10000,2000)]).argmax(1)==yt).float().mean())
    x,y=xt[:1000],yt[:1000]; acc=lambda xa:100*float((net(xa).argmax(1)==y).float().mean())
    xr=x.clone().requires_grad_(True); g,=torch.autograd.grad(F.cross_entropy(net(xr),y),xr)
    with torch.no_grad(): out['fgsm']=acc((x+EPS*g.sign()).clamp(0,1))
    torch.manual_seed(12345)
    with torch.no_grad(): out['pgd40']=acc(pgd(net,x,y,EPS,.01,40))
    with torch.no_grad(): out['pgd100x2']=acc(pgd(net,x,y,EPS,.01,100,restarts=2))
    return out
def job(j):
    kind,seed=j; t0=time.time(); net=train(kind,seed); r=evaluate(net); return dict(kind=kind,seed=seed,secs=time.time()-t0,**r)
if __name__=='__main__':
    log=os.path.join(HERE,'results.json'); done=json.load(open(log)) if os.path.exists(log) else []
    have={(r['kind'],r['seed']) for r in done}
    jobs=[(k,s) for s in range(5) for k in ('pgd_at','trades','plain') if (k,s) not in have]; print(len(jobs),'runs',flush=True)
    with Pool(int(os.environ.get('WORKERS','4'))) as pool:
        for r in pool.imap_unordered(job,jobs):
            done.append(r); json.dump(done,open(log,'w'),indent=0); print(r,flush=True)
