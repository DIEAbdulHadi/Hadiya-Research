"""Problem-first, open problem 1 (catastrophic forgetting), stage 1: the field's leading rehearsal methods,
rebuilt in PyTorch on the standard Mammoth benchmarks and checked against the numbers their papers report.

Benchmarks (exactly as in Buzzega et al. 2020, "Dark Experience for General Continual Learning", NeurIPS):
  seq-mnist  5 tasks of 2 digits, Class-IL (one head, no task identity at test), batch 10, 1 epoch per task
  perm-mnist 20 tasks, each a fixed random pixel permutation, Domain-IL, batch 128, 1 epoch per task
  rot-mnist  20 tasks, each a fixed random rotation in [0, 180) degrees, Domain-IL, batch 128, 1 epoch
Network: fully connected, 784-100-100-10, ReLU, plain SGD (no momentum). Buffer: reservoir sampling.
Score: average accuracy over the test sets of all tasks after the last task.

Methods (settings from each paper's own hyperparameter table):
  sgd     fine-tuning, no buffer (lower bound)
  joint   all data at once, 1 epoch (upper bound)
  er      experience replay: the current batch and a buffer batch together, cross-entropy
  der     Dark Experience Replay: cross-entropy on the current batch + alpha * MSE to logits stored in the buffer
  derpp   DER++: DER + beta * cross-entropy on a second buffer batch (Buzzega et al. 2020)
  erace   ER with asymmetric cross-entropy: the current batch only competes among the classes in it
          (Caccia et al. 2022, ICLR); no published number on these benchmarks, so not checked
  clser   CLS-ER: plastic and stable exponential-moving-average models; the buffer is pulled toward whichever
          gives the true class more probability; the stable model answers (Arani et al. 2022, ICLR)
  ser     SER: DER++ plus forward consistency to the model saved at the end of the previous task, on the
          current data (Zhuo et al. 2023)
Run: python3 cl.py   (writes results.json; report.py makes the tables)"""
import numpy as np, torch, torch.nn as nn, torch.nn.functional as F, gzip, os, json, sys, math, time
from multiprocessing import Pool
torch.set_num_threads(1)
HERE=os.path.dirname(os.path.abspath(__file__)); DATA=os.path.join(HERE,'..','..','..','benchmarks','data')
def load(split):
    p='train' if split=='train' else 't10k'
    with gzip.open(os.path.join(DATA,f'mnist-{p}-images-idx3-ubyte.gz')) as f: x=np.frombuffer(f.read(),np.uint8,offset=16).reshape(-1,28,28)
    with gzip.open(os.path.join(DATA,f'mnist-{p}-labels-idx1-ubyte.gz')) as f: y=np.frombuffer(f.read(),np.uint8,offset=8)
    return torch.tensor(x,dtype=torch.float32)/255.,torch.tensor(y,dtype=torch.long)
def rotate(x,deg):
    th=math.radians(deg); c,s=math.cos(th),math.sin(th)
    A=torch.tensor([[c,-s,0.],[s,c,0.]]).unsqueeze(0).repeat(x.shape[0],1,1)
    g=F.affine_grid(A,(x.shape[0],1,28,28),align_corners=False)
    return F.grid_sample(x.unsqueeze(1),g,align_corners=False).squeeze(1)
class Task:
    """One task, built only when it is used (20 rotated or permuted copies of MNIST do not fit in memory at once)."""
    def __init__(s,kind,arg,mask_tr=None,mask_te=None): s.kind,s.arg,s.mtr,s.mte=kind,arg,mask_tr,mask_te
    def _make(s,x,y,m):
        if m is not None: x,y=x[m],y[m]
        if s.kind=='perm': return x.reshape(-1,784)[:,s.arg],y
        if s.kind=='rot': return torch.cat([rotate(x[i:i+5000],s.arg) for i in range(0,len(x),5000)]).reshape(-1,784),y
        return x.reshape(-1,784),y
    def train(s): return s._make(*_DATA['train'],s.mtr)
    def test(s): return s._make(*_DATA['test'],s.mte)
_DATA={}
def make_tasks(bench,seed):
    if not _DATA: _DATA['train']=load('train'); _DATA['test']=load('test')
    ytr=_DATA['train'][1]; yte=_DATA['test'][1]; g=torch.Generator().manual_seed(seed); T=[]
    if bench=='seq-mnist':
        for t in range(5): T.append(Task('plain',None,(ytr==2*t)|(ytr==2*t+1),(yte==2*t)|(yte==2*t+1)))
    elif bench=='perm-mnist':
        for t in range(20): T.append(Task('perm',torch.randperm(784,generator=g)))
    elif bench=='rot-mnist':
        for t in range(20): T.append(Task('rot',float(torch.rand(1,generator=g))*180.))
    return T
def xavier(m):
    """Mammoth's initialisation (backbone/__init__.py of the DER and CLS-ER code): Xavier uniform weights, zero biases."""
    if isinstance(m,nn.Linear):
        a=math.sqrt(3.)*math.sqrt(2./(m.weight.shape[1]+m.weight.shape[0])); m.weight.data.uniform_(-a,a); m.bias.data.fill_(0.)
def mlp():
    net=nn.Sequential(nn.Linear(784,100),nn.ReLU(),nn.Linear(100,100),nn.ReLU(),nn.Linear(100,10)); net.apply(xavier); return net
class Buffer:
    def __init__(s,n): s.n=n; s.seen=0; s.x=torch.zeros(n,784); s.y=torch.zeros(n,dtype=torch.long); s.z=torch.zeros(n,10)
    def add(s,x,y,z,rng):
        for i in range(x.shape[0]):
            if s.seen<s.n: j=s.seen
            else:
                j=int(rng.integers(0,s.seen+1))
                if j>=s.n: j=-1
            if j>=0: s.x[j]=x[i]; s.y[j]=y[i]; s.z[j]=z[i]
            s.seen+=1
    def size(s): return min(s.seen,s.n)
    def sample(s,k,rng):
        idx=torch.tensor(rng.choice(s.size(),size=min(k,s.size()),replace=False)); x=s.x[idx]
        if getattr(s,'aug',0): x=shift(x,s.aug,rng)
        return x,s.y[idx],s.z[idx]
def shift(x,k,rng):
    """Random translation of each replayed image by up to k pixels (zero padding): augmentation of memories."""
    n=x.shape[0]; img=x.view(n,28,28); out=torch.zeros_like(img); dx=rng.integers(-k,k+1,n); dy=rng.integers(-k,k+1,n)
    for i in range(n):
        a,b=int(dx[i]),int(dy[i]); out[i,max(0,a):28+min(0,a),max(0,b):28+min(0,b)]=img[i,max(0,-a):28+min(0,-a),max(0,-b):28+min(0,-b)]
    return out.view(n,784)
class BalancedBuffer(Buffer):
    """Class-balanced reservoir (in the spirit of Chrysakis and Moens 2020, CBRS): when full, a new example replaces a
    random example of the currently largest class, unless its own class is the largest, in which case reservoir
    sampling within its class decides."""
    def __init__(s,n): super().__init__(n); s.count={}
    def add(s,x,y,z,rng):
        for i in range(x.shape[0]):
            c=int(y[i]); s.count[c]=s.count.get(c,0)+1
            if s.seen<s.n: j=s.seen
            else:
                held=torch.bincount(s.y[:s.n],minlength=10); big=int(held.argmax())
                if c!=big:
                    idx=(s.y[:s.n]==big).nonzero().flatten(); j=int(idx[rng.integers(len(idx))])
                else:
                    if rng.random()<held[c].item()/s.count[c]:
                        idx=(s.y[:s.n]==c).nonzero().flatten(); j=int(idx[rng.integers(len(idx))])
                    else: j=-1
            if j>=0: s.x[j]=x[i]; s.y[j]=y[i]; s.z[j]=z[i]
            s.seen+=1
# hyperparameters from the papers' own tables (DER/DER++: Buzzega et al. 2020 Table 9; CLS-ER: Arani et al. 2022 Table S4;
# SER: Zhuo et al. 2023, alpha=beta=0.2 for the MNIST variants, lr as DER++)
HP={'seq-mnist':dict(bs=10,mbs=10,sgd=dict(lr=.03),joint=dict(lr=.03),
        er={200:dict(lr=.01),500:dict(lr=.1),5120:dict(lr=.1)},
        der={200:dict(lr=.03,a=.2),500:dict(lr=.03,a=1.),5120:dict(lr=.1,a=.5)},
        derpp={200:dict(lr=.03,a=.2,b=1.),500:dict(lr=.03,a=1.,b=.5),5120:dict(lr=.1,a=.2,b=.5)},
        clser={200:dict(lr=.03,lam=2.,aS=.99,aP=.99,rS=.9,rP=1.,mbs=128),500:dict(lr=.1,lam=2.,aS=.99,aP=.99,rS=.9,rP=1.,mbs=32),5120:dict(lr=.1,lam=2.,aS=.99,aP=.99,rS=.8,rP=1.,mbs=32)}),
    'perm-mnist':dict(bs=128,mbs=128,sgd=dict(lr=.2),joint=dict(lr=.2),
        er={k:dict(lr=.2) for k in (200,500,5120)},
        der={200:dict(lr=.2,a=1.),500:dict(lr=.2,a=1.),5120:dict(lr=.2,a=.5)},
        derpp={200:dict(lr=.1,a=1.,b=1.),500:dict(lr=.2,a=1.,b=.5),5120:dict(lr=.2,a=.5,b=1.)},
        clser={200:dict(lr=.2,lam=1.,aS=.99,aP=.99,rS=.8,rP=1.,mbs=128),500:dict(lr=.2,lam=1.,aS=.99,aP=.99,rS=.8,rP=1.,mbs=128),5120:dict(lr=.2,lam=1.,aS=.99,aP=.99,rS=.9,rP=1.,mbs=128)}),
    'rot-mnist':dict(bs=128,mbs=128,sgd=dict(lr=.2),joint=dict(lr=.2),
        er={k:dict(lr=.2) for k in (200,500,5120)},
        der={200:dict(lr=.2,a=1.),500:dict(lr=.2,a=.5),5120:dict(lr=.2,a=.5)},
        derpp={200:dict(lr=.1,a=1.,b=.5),500:dict(lr=.2,a=.5,b=1.),5120:dict(lr=.2,a=.5,b=.5)},
        clser={k:dict(lr=.2,lam=.75,aS=.999,aP=.99,rS=1.,rP=1.,mbs=128) for k in (200,500,5120)})}
def hp(bench,method,buf):
    H=HP[bench]
    if method in ('sgd','joint'): return dict(H[method])
    if method=='erace': return dict(H['er'][buf])
    if method=='ser': d=dict(H['derpp'][buf]); d.update(a=.2,b=.2); return d
    return dict(H[method][buf])
def evaluate(net,T):
    net.eval(); acc=[]
    with torch.no_grad():
        for task in T:
            xte,yte=task.test(); acc.append(float((net(xte).argmax(1)==yte).float().mean()))
    net.train(); return float(np.mean(acc)),acc
def run(job):
    bench,method,buf,seed,over=job; torch.manual_seed(seed); rng=np.random.default_rng(seed)
    T=make_tasks(bench,seed); H=HP[bench]; p=hp(bench,method,buf); p.update(over or {})
    bs=H['bs']; mbs=p.get('mbs',H['mbs']); net=mlp(); opt=torch.optim.SGD(net.parameters(),lr=p['lr'])
    t0=time.time()
    if method=='joint':
        # one epoch over the union of all tasks, in random order; batches are built task by task so that
        # 20 transformed copies of MNIST never sit in memory together
        if bench=='seq-mnist':
            D=[t.train() for t in T]; X=torch.cat([d[0] for d in D]); Y=torch.cat([d[1] for d in D]); del D; perm=torch.randperm(len(Y))
            for i in range(0,len(Y),bs):
                b=perm[i:i+bs]; opt.zero_grad(); F.cross_entropy(net(X[b]),Y[b]).backward(); opt.step()
            del X
        else:
            xr,yr=_DATA['train']; n=len(yr); order=torch.randperm(len(T)*n)
            for i in range(0,len(order),bs):
                o=order[i:i+bs]; xs=[]; ys=[]
                for k in o[:].div(n,rounding_mode='floor').unique().tolist():
                    idx=o[o.div(n,rounding_mode='floor')==k]%n; task=T[k]; x=xr[idx]
                    x=x.reshape(-1,784)[:,task.arg] if task.kind=='perm' else rotate(x,task.arg).reshape(-1,784)
                    xs.append(x); ys.append(yr[idx])
                opt.zero_grad(); F.cross_entropy(net(torch.cat(xs)),torch.cat(ys)).backward(); opt.step()
        a,per=evaluate(net,T); return dict(job=job[:4],acc=a,per_task=per,secs=time.time()-t0)
    aug=p.get('aug',0); bal=p.get('bal',0)   # stage 2 additions; 0 = the published method
    buf_=(BalancedBuffer(buf) if bal else Buffer(buf)) if method!='sgd' else None
    if buf_ is not None: buf_.aug=aug
    if method=='clser':
        import copy; P=copy.deepcopy(net); S=copy.deepcopy(net); step=0
        for m in (P,S):
            for q in m.parameters(): q.requires_grad_(False)
    old=None
    for t,task in enumerate(T):
        xtr,ytr=task.train()
        perm=torch.randperm(len(ytr))
        for i in range(0,len(ytr),bs):
            b=perm[i:i+bs]; x,y=xtr[b],ytr[b]; opt.zero_grad()
            out=net(x)
            if method in ('sgd','der','derpp','ser'):
                loss=F.cross_entropy(out,y)
            elif method=='er':
                if buf_.size()>0:
                    bx,by,_=buf_.sample(mbs,rng); loss=F.cross_entropy(net(torch.cat([x,bx])),torch.cat([y,by]))
                else: loss=F.cross_entropy(out,y)
            elif method=='erace':
                present=y.unique(); mask=torch.full_like(out,float('-inf')); mask[:,present]=0.
                loss=F.cross_entropy(out+mask,y)
                if buf_.size()>0:
                    bx,by,_=buf_.sample(mbs,rng); loss=loss+F.cross_entropy(net(bx),by)
            elif method=='clser':
                if buf_.size()>0:
                    bx,by,_=buf_.sample(mbs,rng); allo=net(torch.cat([x,bx])); loss=F.cross_entropy(allo,torch.cat([y,by]))
                    with torch.no_grad():
                        zp,zs=P(bx),S(bx); pp=F.softmax(zp,1).gather(1,by[:,None]); ps=F.softmax(zs,1).gather(1,by[:,None])
                        tgt=torch.where(pp>ps,zp,zs)
                    loss=loss+p['lam']*F.mse_loss(allo[len(y):],tgt)
                else: loss=F.cross_entropy(out,y)
            if method in ('der','derpp','ser') and buf_.size()>0:
                bx,_,bz=buf_.sample(mbs,rng); loss=loss+p['a']*F.mse_loss(net(bx),bz)
                if method in ('derpp','ser'):
                    bx,by,_=buf_.sample(mbs,rng); loss=loss+p['b']*F.cross_entropy(net(bx),by)
            if method=='ser' and old is not None:
                with torch.no_grad(): zo=old(x)
                loss=loss+p['b']*F.mse_loss(out,zo)
            loss.backward(); opt.step()
            if method=='clser':
                step+=1
                with torch.no_grad():
                    for m,a,r in ((P,p['aP'],p['rP']),(S,p['aS'],p['rS'])):
                        if rng.random()<r:
                            aa=min(1-1/(step+1),a)
                            for qm,qw in zip(m.parameters(),net.parameters()): qm.mul_(aa).add_(qw.detach(),alpha=1-aa)
            if buf_ is not None: buf_.add(x,y,out.detach(),rng)
        if method=='ser':
            import copy; old=copy.deepcopy(net)
            for q in old.parameters(): q.requires_grad_(False)
    ev=S if method=='clser' else net
    a,per=evaluate(ev,T); return dict(job=job[:4],acc=a,per_task=per,secs=time.time()-t0)
METHODS=['sgd','joint','er','der','derpp','erace','clser','ser']
if __name__=='__main__':
    seeds=range(int(os.environ.get('SEEDS','10'))); benches=os.environ.get('BENCH','seq-mnist,perm-mnist,rot-mnist').split(',')
    jobs=[]
    for b in benches:
        for m in METHODS:
            for buf in ((0,) if m in ('sgd','joint') else (200,500,5120)):
                for s in seeds: jobs.append((b,m,buf,s,None))
    out=os.path.join(HERE,'results.json'); done=json.load(open(out)) if os.path.exists(out) else []
    have={tuple(r['job']) for r in done}; jobs=[j for j in jobs if tuple(j[:4]) not in have]
    print(len(jobs),'runs to do',flush=True)
    with Pool(int(os.environ.get('WORKERS','3'))) as pool:
        for r in pool.imap_unordered(run,jobs):
            done.append(r); json.dump(done,open(out,'w'))
            print(r['job'],round(100*r['acc'],2),round(r['secs']),flush=True)
