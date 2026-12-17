"""Problem 7, stage 2: two cheap additions to PGD adversarial training, chosen on held-out data.
  pgd_at       stage 1's PGD adversarial training, rerun (the same seeds give the same networks)
  pgd_at_ramp  the attack budget grows from 0 to 0.3 over the first epoch instead of starting at 0.3 (a curriculum, as in
               Gowal et al. 2018 and Cai et al. 2018)
Each run also keeps an exponential moving average of the weights (decay 0.999; weight averaging against robust
overfitting, e.g. Chen et al. 2021, Rebuffi et al. 2021), so four candidates come from two trainings:
pgd_at, pgd_at+ema, pgd_at_ramp, pgd_at_ramp+ema.
Choice: the highest PGD-40 accuracy on the first 1,000 of the 5,000 held-out training images, mean over seeds 0-4.
The chosen candidate's test numbers are then compared with pgd_at, paired by seed.
  python3 adv2.py     # 10 runs
  python3 report2.py"""
import os, sys, json, time, copy, numpy as np, torch, torch.nn.functional as F
from multiprocessing import Pool
torch.set_num_threads(1)
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,'..','stage1-state-of-the-art'))
import adv
from adv import EPS, Net, pgd, cal
def train(kind,seed,epochs=3):
    torch.manual_seed(seed); xtr,ytr,_,_,_,_=cal.data(); n=len(ytr); net=Net()
    opt=torch.optim.SGD(net.parameters(),lr=.05,momentum=.9,weight_decay=5e-4); sch=torch.optim.lr_scheduler.StepLR(opt,1,.5)
    ema=copy.deepcopy(net); step=0; per=(n+63)//64
    for ep in range(epochs):
        perm=torch.randperm(n)
        for i in range(0,n,64):
            b=perm[i:i+64]; x,y=xtr[b],ytr[b]
            e=EPS*min(1.,(step+1)/per) if kind=='pgd_at_ramp' else EPS
            net.eval(); xa=pgd(net,x,y,e,.1*e/EPS,5); net.train(); loss=F.cross_entropy(net(xa),y)
            opt.zero_grad(); loss.backward(); opt.step(); step+=1
            with torch.no_grad():
                for pe,p in zip(ema.parameters(),net.parameters()): pe.mul_(.999).add_(p,alpha=.001)
        sch.step()
    return net,ema
def val_pgd40(net):
    _,_,xv,yv,_,_=cal.data(); x,y=xv[:1000],yv[:1000]; net.eval(); torch.manual_seed(54321)
    with torch.no_grad(): return 100*float((net(pgd(net,x,y,EPS,.01,40)).argmax(1)==y).float().mean())
def job(j):
    kind,seed=j; t0=time.time(); net,ema=train(kind,seed); out=dict(kind=kind,seed=seed)
    for tag,m in (('',net),('+ema',ema)):
        out[kind+tag]=dict(val_pgd40=val_pgd40(m),**adv.evaluate(m))
    out['secs']=time.time()-t0; return out
if __name__=='__main__':
    log=os.path.join(HERE,'runs2.json'); done=json.load(open(log)) if os.path.exists(log) else []
    have={(r['kind'],r['seed']) for r in done}
    jobs=[(k,s) for s in range(5) for k in ('pgd_at','pgd_at_ramp') if (k,s) not in have]; print(len(jobs),'runs',flush=True)
    with Pool(int(os.environ.get('WORKERS','4'))) as pool:
        for r in pool.imap_unordered(job,jobs):
            done.append(r); json.dump(done,open(log,'w'),indent=0); print(r,flush=True)
