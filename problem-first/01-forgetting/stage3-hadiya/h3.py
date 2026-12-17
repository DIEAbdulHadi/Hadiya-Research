"""Problem 1 (forgetting), stage 3: Hadiya's own way, built on top of the stage-2 method (CLS-ER with augmented
memories and, where validation chose it, a class-balanced buffer).

Two parts of Hadiya's design for memory (see benchmarks/b01_continual/, where they were first tested on their own):
  varied  she keeps the most varied moments, not random ones: at the end of each task, every buffer slot filled
          during that task is re-filled with the most varied examples of the same class from that task (greedy
          farthest-point in the stable model's own features, starting from the example nearest the class mean),
          so the buffer's share per class stays exactly as the stage-2 buffer set it
  sleep   after each task she sleeps: a number of steps that replay only her memory, with the same CLS-ER loss
          (cross-entropy plus consistency with the better of the two slow copies) and the same slow-copy updates
Both use the task boundary, which the stage-2 method does not need; this is stated with every result.
With varied = 0 and sleep = 0 the run is exactly the stage-2 method (checked: same accuracy on the same seed).
  python3 h3.py select    # validation, seeds 100-104 (the last 10% of each task's training data)
  python3 h3.py test      # the chosen setting, test seeds 0-9
  python3 report3.py"""
import os, sys, json, copy, time, numpy as np, torch, torch.nn.functional as F
HERE=os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0,os.path.join(HERE,'..','stage1-state-of-the-art')); sys.path.insert(0,os.path.join(HERE,'..','stage2-our-improvement'))
import cl
from cl2 import tasks_with_split
from multiprocessing import Pool
torch.set_num_threads(1)
def stage2_choice(bench):
    if bench=='perm-mnist': return {b:dict(aug=0,bal=0) for b in (200,500,5120)}   # stage 2 kept CLS-ER unchanged here
    from test2 import chosen; return chosen(bench)
def farthest(F_,k):
    c=[int(((F_-F_.mean(0))**2).sum(1).argmin())]; d=((F_-F_[c[0]])**2).sum(1)
    while len(c)<k: j=int(d.argmax()); c.append(j); d=torch.minimum(d,((F_-F_[j])**2).sum(1))
    return c
def run(job):
    bench,buf,seed,validation,over=job; aug,bal,sleep,varied=over['aug'],over['bal'],over['sleep'],over['varied']
    torch.manual_seed(seed); rng=np.random.default_rng(seed)
    T=tasks_with_split(bench,seed,validation); H=cl.HP[bench]; p=cl.hp(bench,'clser',buf)
    bs=H['bs']; mbs=p.get('mbs',H['mbs']); net=cl.mlp(); opt=torch.optim.SGD(net.parameters(),lr=p['lr'])
    B=cl.BalancedBuffer(buf) if bal else cl.Buffer(buf); B.aug=aug
    P=copy.deepcopy(net); S=copy.deepcopy(net); step=0; t0=time.time()
    for m in (P,S):
        for q in m.parameters(): q.requires_grad_(False)
    def update_slow():
        nonlocal step
        step+=1
        with torch.no_grad():
            for m,a,r in ((P,p['aP'],p['rP']),(S,p['aS'],p['rS'])):
                if rng.random()<r:
                    aa=min(1-1/(step+1),a)
                    for qm,qw in zip(m.parameters(),net.parameters()): qm.mul_(aa).add_(qw.detach(),alpha=1-aa)
    def replay_loss(x,y,bx,by):
        allo=net(torch.cat([x,bx])) if x is not None else net(bx); yy=torch.cat([y,by]) if x is not None else by
        loss=F.cross_entropy(allo,yy)
        with torch.no_grad():
            zp,zs=P(bx),S(bx); pp=F.softmax(zp,1).gather(1,by[:,None]); ps=F.softmax(zs,1).gather(1,by[:,None]); tgt=torch.where(pp>ps,zp,zs)
        return loss+p['lam']*F.mse_loss(allo[len(yy)-len(by):],tgt)
    for t,task in enumerate(T):
        xtr,ytr=task.train(); snap=B.x.clone() if varied else None
        perm=torch.randperm(len(ytr))
        for i in range(0,len(ytr),bs):
            b=perm[i:i+bs]; x,y=xtr[b],ytr[b]; opt.zero_grad(); out=net(x)
            if B.size()>0:
                bx,by,_=B.sample(mbs,rng); loss=replay_loss(x,y,bx,by)
            else: loss=F.cross_entropy(out,y)
            loss.backward(); opt.step(); update_slow(); B.add(x,y,out.detach(),rng)
        if varied:                       # her memory: the most varied moments of this task, same share per class
            n=B.size(); new=(B.x[:n]!=snap[:n]).any(1).nonzero().flatten()
            g=torch.Generator().manual_seed(seed*1000+t)
            with torch.no_grad():
                for c in B.y[new].unique().tolist():
                    slots=new[B.y[new]==c]; cand=(ytr==c).nonzero().flatten(); cand=cand[torch.randperm(len(cand),generator=g)[:1000]]
                    k=min(len(slots),len(cand)); pick=cand[farthest(S[:4](xtr[cand]),k)]
                    B.x[slots[:k]]=xtr[pick]; B.z[slots[:k]]=S(xtr[pick])
        for _ in range(sleep if B.size()>0 else 0):   # her sleep: replay only what she kept
            bx,by,_=B.sample(mbs,rng); opt.zero_grad(); replay_loss(None,None,bx,by).backward(); opt.step(); update_slow()
    a,per=cl.evaluate(S,T); return dict(job=[bench,buf,seed,validation],over=over,acc=a,per_task=per,secs=time.time()-t0)
GRID=[dict(sleep=s,varied=v) for v in (0,1) for s in (0,100,400)]
def chosen3(R,bench,buf):
    by={}
    for r in R:
        if r['job'][0]==bench and r['job'][1]==buf: by.setdefault((r['over']['sleep'],r['over']['varied']),[]).append(r['acc'])
    best=max(by,key=lambda k:(round(float(np.mean(by[k])),4),-k[1],-k[0]))   # ties go to the simpler setting
    return dict(sleep=best[0],varied=best[1]),{('sleep %d, varied %d'%k):float(np.mean(v)) for k,v in by.items()}
if __name__=='__main__':
    mode=sys.argv[1]; benches=os.environ.get('BENCH','seq-mnist,rot-mnist,perm-mnist').split(',')
    out=os.path.join(HERE,'select3.json' if mode=='select' else 'test3.json'); done=json.load(open(out)) if os.path.exists(out) else []
    key=lambda j:(j[0],j[1],j[2],json.dumps(j[4],sort_keys=True)); have={key(r['job']+[r['over']]) for r in done}; jobs=[]
    for b in benches:
        ch=stage2_choice(b)
        for buf in (200,500,5120):
            if mode=='select':
                for g in GRID:
                    for s in range(100,105): jobs.append((b,buf,s,True,dict(ch[buf],**g)))
            else:
                sel=json.load(open(os.path.join(HERE,'select3.json'))); g,_=chosen3(sel,b,buf)
                for s in range(10): jobs.append((b,buf,s,False,dict(ch[buf],**g)))
    jobs=[j for j in jobs if key(list(j)) not in have]; print(len(jobs),mode,'runs',flush=True)
    with Pool(int(os.environ.get('WORKERS','4'))) as pool:
        for r in pool.imap_unordered(run,jobs):
            done.append(r); json.dump(done,open(out,'w')); print(r['job'],r['over'],round(100*r['acc'],2),round(r['secs']),flush=True)
