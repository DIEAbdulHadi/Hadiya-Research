"""Problem-first, open problem 6 (calibration: does a network's confidence match how often it is right?), stage 1.
The benchmark is Ovadia et al. (2019)'s rotated MNIST: train on MNIST, then test on the test images rotated by 0, 15, ...,
180 degrees, and watch how calibration holds up as the data moves away from what the network saw.
Methods (settings taken from their papers, not tuned here):
  plain   cross-entropy (the "vanilla" baseline)
  ts      temperature scaling: one number T fitted on the held-out 5,000 images by log-likelihood (Guo et al. 2017)
  ens     deep ensemble of 3 plain networks (Lakshminarayanan et al. 2017)
  ls      label smoothing, epsilon 0.1 (Szegedy et al. 2016; Mueller, Kornblith and Hinton 2019)
  focal   focal loss, gamma 3 (Mukhoti et al. 2020), and focal_ts, the same networks temperature-scaled as they recommend
  mixup   mixup, alpha 0.2 (Zhang et al. 2018; Thulasidasan et al. 2019)
Network: the CNN of problem 8 (two convolutions, max-pool, dropout, 128 units), SGD momentum 0.9, lr 0.05 halved every 2
epochs, 6 epochs, batch 64. Each run saves its logits on the held-out 5,000 images and on the 10,000 test images at every
angle, so every score below is computed from saved outputs.
  python3 cal.py        # 30 networks: plain seeds 0-14, ls/focal/mixup seeds 0-4
  python3 report.py     # the table"""
import os, sys, gzip, json, time, math, numpy as np, torch, torch.nn.functional as F
from multiprocessing import Pool
torch.set_num_threads(1)
HERE=os.path.dirname(os.path.abspath(__file__)); DATA=os.path.join(HERE,'..','..','..','benchmarks','data')
sys.path.insert(0,os.path.join(HERE,'..','..','08-i-dont-know','stage1-state-of-the-art')); from sel import CNN
ANGLES=list(range(0,181,15))
def raw(split):
    p='train' if split=='train' else 't10k'
    with gzip.open(os.path.join(DATA,f'mnist-{p}-images-idx3-ubyte.gz')) as f: x=np.frombuffer(f.read(),np.uint8,offset=16).reshape(-1,1,28,28)
    with gzip.open(os.path.join(DATA,f'mnist-{p}-labels-idx1-ubyte.gz')) as f: y=np.frombuffer(f.read(),np.uint8,offset=8)
    return torch.tensor(x,dtype=torch.float32)/255.,torch.tensor(y,dtype=torch.long)
def rotate(x,deg):
    if deg==0: return x
    a=math.radians(deg); th=torch.tensor([[math.cos(a),-math.sin(a),0.],[math.sin(a),math.cos(a),0.]]).expand(len(x),2,3)
    return F.grid_sample(x,F.affine_grid(th,x.shape,align_corners=False),align_corners=False,padding_mode='zeros')
norm=lambda x:(x-0.1307)/0.3081
def data():
    x,y=raw('train'); g=torch.Generator().manual_seed(1234); p=torch.randperm(len(y),generator=g)
    xt,yt=raw('test'); return x[p[5000:]],y[p[5000:]],x[p[:5000]],y[p[:5000]],xt,yt
def logits(net,x):
    net.eval()
    with torch.no_grad(): return torch.cat([net(norm(x[i:i+2000])) for i in range(0,len(x),2000)]).numpy().astype(np.float16)
def train(kind,seed,epochs=6):
    torch.manual_seed(seed); xtr,ytr,xva,yva,xte,yte=data(); n=len(ytr)
    net=CNN(10); opt=torch.optim.SGD(net.parameters(),lr=.05,momentum=.9,weight_decay=5e-4); sch=torch.optim.lr_scheduler.StepLR(opt,2,.5)
    for ep in range(epochs):
        perm=torch.randperm(n); net.train()
        for i in range(0,n,64):
            b=perm[i:i+64]; x,y=norm(xtr[b]),ytr[b]
            if kind=='mixup':
                lam=float(np.random.default_rng(seed*100003+ep*1000+i).beta(.2,.2)); j=torch.randperm(len(y))
                z=net(lam*x+(1-lam)*x[j]); loss=lam*F.cross_entropy(z,y)+(1-lam)*F.cross_entropy(z,y[j])
            else:
                z=net(x)
                if kind=='plain': loss=F.cross_entropy(z,y)
                elif kind=='ls': loss=F.cross_entropy(z,y,label_smoothing=.1)
                elif kind=='focal':
                    lp=F.log_softmax(z,1).gather(1,y[:,None]).squeeze(1); loss=(-(1-lp.exp())**3*lp).mean()
            opt.zero_grad(); loss.backward(); opt.step()
        sch.step()
    return net,xva,xte
def job(j):
    kind,seed=j; t0=time.time(); net,xva,xte=train(kind,seed)
    out={'val':np.stack([logits(net,rotate(xva,a)) for a in ANGLES]),'test':np.stack([logits(net,rotate(xte,a)) for a in ANGLES])}
    np.savez_compressed(os.path.join(HERE,'logits','%s_seed%d.npz'%(kind,seed)),**out)
    return dict(kind=kind,seed=seed,secs=time.time()-t0)
if __name__=='__main__':
    log=os.path.join(HERE,'runs.json'); done=json.load(open(log)) if os.path.exists(log) else []
    have={(r['kind'],r['seed']) for r in done}
    jobs=[('plain',s) for s in range(15)]+[(k,s) for k in ('ls','focal','mixup') for s in range(5)]
    jobs=[j for j in jobs if j not in have]; print(len(jobs),'networks',flush=True)
    with Pool(int(os.environ.get('WORKERS','4'))) as pool:
        for r in pool.imap_unordered(job,jobs):
            done.append(r); json.dump(done,open(log,'w'),indent=0); print(r,flush=True)
