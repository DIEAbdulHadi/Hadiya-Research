"""Attack phase for problem 7, stage 3. For each seed: the family (raw, coarse, smooth) and the rival (raw alone, refusing
below a threshold set for equal clean coverage on the held-out images), attacked on the first 1,000 test images, eps 0.3.
Family attacks (an image counts as harmed if any attack makes all three members agree on a wrong label):
  untargeted   PGD-100 (step 0.01) on the summed logits, 2 random starts
  targeted     for each of the 3 likeliest wrong labels: PGD-100 pushing every member toward it (sum of cross-entropies)
  margin       for the same labels: PGD-100 raising the weakest member's margin for the label (the adaptive attack on
               an all-agree rule)
Rival attacks: untargeted PGD-100 with 2 starts, and targeted PGD-100 to each of the 3 likeliest wrong labels (which
also raises its confidence above the refusal threshold).
For every image the worst outcome over all attacks counts: harm, then refusal, then a correct answer.
  python3 attack3.py     # writes attack3.json"""
import os, sys, json, time, numpy as np, torch, torch.nn.functional as F
from multiprocessing import Pool
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
from h3 import load, EPS, cal
torch.set_num_threads(int(os.environ.get('THREADS','1')))
STEPS=int(os.environ.get('STEPS','100')); N=int(os.environ.get('NATT','1000'))
def run_pgd(x,obj,steps=STEPS,alpha=.01,start=True):
    d=((torch.rand_like(x)*2-1)*EPS if start else torch.zeros_like(x)); d=(x+d).clamp(0,1)-x
    for _ in range(steps):
        d.requires_grad_(True); g,=torch.autograd.grad(obj(x+d),d); d=(d.detach()+alpha*g.sign()).clamp(-EPS,EPS); d=(x+d).clamp(0,1)-x
    return (x+d).detach()
def fam_out(M,x):
    with torch.no_grad(): P=torch.stack([m(x).argmax(1) for m in M]); agree=(P==P[0]).all(0); return torch.where(agree,P[0],torch.full_like(P[0],-1))
def one_out(m,x,thr):
    with torch.no_grad(): p=F.softmax(m(x),1); c=p.argmax(1); return torch.where(p.max(1).values>=thr,c,torch.full_like(c,-1))
def worst(outs,y):
    """0 = correct, 1 = refused, 2 = harmed; worst over attacks"""
    w=torch.zeros_like(y)
    for o in outs: w=torch.maximum(w,torch.where(o==-1,1,torch.where(o==y,0,2)))
    return w
def job(seed):
    t0=time.time(); torch.manual_seed(1000+seed); M=[load(v,seed) for v in ('raw','coarse','smooth')]; R=M[0]
    _,_,xv,yv,xt,yt=cal.data()
    # equal clean coverage on the held-out images
    fv=fam_out(M,xv); cov=float((fv!=-1).float().mean())
    with torch.no_grad(): pv=torch.cat([F.softmax(R(xv[i:i+1000]),1).max(1).values for i in range(0,len(yv),1000)])
    thr=float(torch.quantile(pv,1-cov)) if cov<1 else 0.
    x,y=xt[:N],yt[:N]; out=dict(seed=seed,val_coverage=cov,threshold=thr)
    with torch.no_grad():
        ft=torch.cat([fam_out(M,xt[i:i+2000]) for i in range(0,10000,2000)]); ot=torch.cat([one_out(R,xt[i:i+2000],thr) for i in range(0,10000,2000)])
    for name,o in (('family',ft),('rival',ot)):
        out[name+'_clean']=dict(coverage=float((o!=-1).float().mean()),acc=float((o==yt).float().mean()),harm=float(((o!=-1)&(o!=yt)).float().mean()))
    with torch.no_grad():
        S=sum(m(x) for m in M); S[torch.arange(len(y)),y]=-1e9; T=S.topk(3,1).indices
        zr=R(x).clone(); zr[torch.arange(len(y)),y]=-1e9; Tr=zr.topk(3,1).indices
    fo=[]; ro=[]
    for _ in range(2):
        fo.append(fam_out(M,run_pgd(x,lambda z:F.cross_entropy(sum(m(z) for m in M),y))))
        ro.append(one_out(R,run_pgd(x,lambda z:F.cross_entropy(R(z),y)),thr))
    for k in range(3):
        t=T[:,k]; fo.append(fam_out(M,run_pgd(x,lambda z:-sum(F.cross_entropy(m(z),t) for m in M))))
        def margin(z,t=t):
            ms=[]
            for m in M:
                o=m(z); ot_=o.gather(1,t[:,None]).squeeze(1); o2=o.clone(); o2[torch.arange(len(t)),t]=-1e9; ms.append(ot_-o2.max(1).values)
            return torch.stack(ms).min(0).values.sum()
        fo.append(fam_out(M,run_pgd(x,margin)))
        tr=Tr[:,k]; ro.append(one_out(R,run_pgd(x,lambda z:-F.cross_entropy(R(z),tr)),thr))
    ro.append(one_out(R,x,thr)); fo.append(fam_out(M,x))
    r_plain=[]
    for _ in range(2):
        xa=run_pgd(x,lambda z:F.cross_entropy(R(z),y))
        with torch.no_grad(): r_plain.append(R(xa).argmax(1))
    for name,outs in (('family',fo),('rival',ro)):
        w=worst(outs,y); out[name+'_attacked']=dict(harm=float((w==2).float().mean()),refused=float((w==1).float().mean()),robust_acc=float((w==0).float().mean()))
    out['stage2_no_refusal_robust_acc']=float(torch.stack([p==y for p in r_plain]).all(0).float().mean())
    out['secs']=time.time()-t0; return out
if __name__=='__main__':
    log=os.path.join(HERE,'attack3.json'); done=json.load(open(log)) if os.path.exists(log) else []; have={r['seed'] for r in done}
    jobs=[s for s in range(5) if s not in have]; print(len(jobs),'seeds',flush=True)
    with Pool(int(os.environ.get('WORKERS','4'))) as pool:
        for r in pool.imap_unordered(job,jobs):
            done.append(r); json.dump(done,open(log,'w'),indent=1); print(r,flush=True)
