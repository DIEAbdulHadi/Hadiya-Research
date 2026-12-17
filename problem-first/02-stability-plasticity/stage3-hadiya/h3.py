"""Problem 2 (keeping the ability to learn), stage 3: Hadiya's night, on top of the stage-2 method (L2 Init with ReDo's
recycling of dormant units, Kumar et al. 2023 + Sokar et al. 2023), on the same benchmark and protocol as stages 1 and 2.

Hadiya was designed to sleep, and her night does three things (first tested on their own in benchmarks/b12_plasticity/):
  rehearse  she replays a few kept moments from the recent past (16 images and the pixel order of each of the last
            50 tasks), for a number of steps after each task; these steps are not scored
  renew     she renews the hidden units that mattered least that day (the lowest share by usefulness, measured as
            continual backprop measures it: mean |activation| times total |outgoing weight|, on 256 images of the day)
  down      she scales her hidden weights down a little (synaptic homeostasis, Tononi and Cirelli 2014)
With all three off the run is exactly the stage-2 method (same tasks, same steps, same result; checked).
Her night uses its own random numbers, so the sequence of tasks is the same for every setting, paired by seed.
  python3 h3.py select    # seeds 100-102, first 200 tasks (as stages 1 and 2)
  python3 h3.py test      # the chosen night, seeds 0-4, all 500 tasks
  python3 report3.py"""
import os, sys, json, time, itertools, numpy as np, torch, torch.nn.functional as F
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,'..','stage1-state-of-the-art'))
import plast
from plast import Net, load, reinit_units
from multiprocessing import Pool
torch.set_num_threads(1)
BASE=dict(lr=1e-3,lam=1e-3,T=625,tau=.1)   # the stage-2 method's settings (stage2-our-improvement/select2.py)
def run(job):
    night,seed,ntasks=job; hp=BASE; torch.manual_seed(seed); rng=np.random.default_rng(seed); nr=np.random.default_rng(seed+777)
    X,Y=load(); sel=torch.tensor(rng.choice(len(Y),10000,replace=False)); X,Y=X[sel],Y[sel]
    net=Net(); opt=torch.optim.Adam(net.parameters(),lr=hp['lr']); init=[p.detach().clone() for p in net.parameters()]
    step=0; per_task=[]; t0=time.time(); kept=[]
    def learn(x,y):
        nonlocal step
        out=net(x,keep=True); loss=F.cross_entropy(out,y)+hp['lam']*sum(((p-p0)**2).sum() for p,p0 in zip(net.parameters(),init))
        opt.zero_grad(); loss.backward(); opt.step(); step+=1
        with torch.no_grad():
            if step%hp['T']==0:
                for k,(layer,nxt) in enumerate(((net.l1,net.l2),(net.l2,net.out))):
                    h=net.h[k].abs().mean(0); s=h/(h.mean()+1e-9); idx=(s<=hp['tau']).nonzero().flatten()
                    reinit_units(net,opt,layer,nxt,idx)
        return out
    for t in range(ntasks):
        perm=torch.tensor(rng.permutation(784)); order=torch.tensor(rng.permutation(10000)); correct=0
        for i in range(0,10000,16):
            b=order[i:i+16]; x=X[b][:,perm]; y=Y[b]; out=learn(x,y); correct+=int((out.argmax(1)==y).sum())
        per_task.append(correct/10000)
        if not any(night.values()): continue
        # ---- her night
        kept.append((perm,torch.tensor(nr.choice(10000,16,replace=False)))); kept=kept[-50:]
        with torch.no_grad():
            if night['renew']:
                probe=torch.tensor(nr.choice(10000,256,replace=False)); net(X[probe][:,perm],keep=True)
                for k,(layer,nxt) in enumerate(((net.l1,net.l2),(net.l2,net.out))):
                    u=net.h[k].abs().mean(0)*nxt.weight.abs().sum(0); n=int(round(night['renew']*len(u)))
                    reinit_units(net,opt,layer,nxt,u.argsort()[:n])
            if night['down']:
                for layer in (net.l1,net.l2): layer.weight.mul_(1-night['down'])
        for _ in range(night['rehearse']):
            ks=nr.integers(0,len(kept),16); xs=torch.stack([X[kept[k][1][j]][kept[k][0]] for j,k in zip(nr.integers(0,16,16),ks)])
            ys=torch.stack([Y[kept[k][1][j]] for j,k in zip(nr.integers(0,16,16),ks)])
            learn(xs,ys)
    return dict(job=[night,seed,ntasks],per_task=per_task,total=float(np.mean(per_task)),last50=float(np.mean(per_task[-50:])),secs=time.time()-t0)
GRID=[dict(rehearse=r,renew=n,down=d) for r in (0,25) for n in (0,.02) for d in (0,.02)]
def chosen3(R):
    by={}
    for r in R: by.setdefault(json.dumps(r['job'][0],sort_keys=True),[]).append(r['total'])
    best=max(by,key=lambda k:(round(float(np.mean(by[k])),4),-sum(1 for v in json.loads(k).values() if v)))   # ties go to the simpler night
    return json.loads(best),{k:float(np.mean(v)) for k,v in by.items()}
if __name__=='__main__':
    mode=sys.argv[1]; out=os.path.join(HERE,'select3.json' if mode=='select' else 'test3.json')
    done=json.load(open(out)) if os.path.exists(out) else []; key=lambda j:json.dumps(list(j[:2]),sort_keys=True); have={key(r['job']) for r in done}
    if mode=='select': jobs=[(g,s,200) for g in GRID for s in (100,101,102)]
    else: g,_=chosen3(json.load(open(os.path.join(HERE,'select3.json')))); print('chosen',g,flush=True); jobs=[(g,s,500) for s in range(5)]
    jobs=[j for j in jobs if key(j) not in have]; print(len(jobs),mode,'runs',flush=True)
    with Pool(4) as pool:
        for r in pool.imap_unordered(run,jobs):
            done.append(r); json.dump(done,open(out,'w')); print(r['job'][:2],round(100*r['total'],2),round(r['secs']),flush=True)
