"""Problem-first, open problem 2 (stability and plasticity: the loss of the ability to learn), stage 1.
The field's leading fixes for loss of plasticity, rebuilt in PyTorch on the Permuted MNIST benchmark of
Kumar, Marklund and Van Roy (2023, "Maintaining Plasticity in Continual Learning via Regenerative Regularization"):
  10,000 MNIST images, 500 tasks, each a new random pixel permutation, one pass per task, batch 16 (625 steps a task),
  a 784-100-100-10 ReLU network, Adam. Metric: online accuracy (each batch is scored before the network learns from it),
  averaged per task; the main score is the average over all 500 tasks (used for selection, as in the paper) and the
  ability to learn at the end is the average over the last 50 tasks.
Methods:
  adam       plain Adam (the baseline that loses plasticity)
  l2         L2 penalty toward zero
  l2init     L2 penalty toward the initial weights (Kumar et al. 2023)
  snp        shrink and perturb every step: w <- p*w + sigma*noise (Ash and Adams 2020, as run by Kumar et al.)
  cbp        continual backprop: replace the least useful mature units at a small rate (Dohare et al. 2024, Nature)
  redo       recycle dormant units every T steps (Sokar et al. 2023, ICML)
  layernorm  layer normalisation after each hidden layer (Lyle et al. 2023, 2024)
  crelu      concatenated ReLU (Shang et al. 2016; used against plasticity loss by Abbas et al. 2023)
  ln_l2      layer normalisation plus L2: the combination Lyle et al. (2024, ICML) found most robust
Selection as in Kumar et al.: each setting on 3 seeds (100-102), best total average online accuracy, then new seeds (0-4 here, to fit a CPU; Kumar et al. used 10).
To fit a 4-core CPU, selection runs use the first 200 tasks; the test runs use all 500."""
import numpy as np, torch, torch.nn as nn, torch.nn.functional as F, gzip, os, json, math, time, itertools, sys
from multiprocessing import Pool
torch.set_num_threads(1)
HERE=os.path.dirname(os.path.abspath(__file__)); DATA=os.path.join(HERE,'..','..','..','benchmarks','data')
def load():
    with gzip.open(os.path.join(DATA,'mnist-train-images-idx3-ubyte.gz')) as f: x=np.frombuffer(f.read(),np.uint8,offset=16).reshape(-1,784)
    with gzip.open(os.path.join(DATA,'mnist-train-labels-idx1-ubyte.gz')) as f: y=np.frombuffer(f.read(),np.uint8,offset=8)
    return torch.tensor(x,dtype=torch.float32)/255.,torch.tensor(y,dtype=torch.long)
class Net(nn.Module):
    def __init__(s,ln=False,crelu=False,width=100):
        super().__init__(); s.crelu=crelu; m=2 if crelu else 1
        s.l1=nn.Linear(784,width); s.l2=nn.Linear(width*m,width); s.out=nn.Linear(width*m,10)
        s.n1=nn.LayerNorm(width) if ln else nn.Identity(); s.n2=nn.LayerNorm(width) if ln else nn.Identity()
    def act(s,h): return torch.cat([F.relu(h),F.relu(-h)],1) if s.crelu else F.relu(h)
    def forward(s,x,keep=False):
        h1=s.act(s.n1(s.l1(x))); h2=s.act(s.n2(s.l2(h1)))
        if keep: s.h=[h1,h2]
        return s.out(h2)
def reinit_units(net,opt,layer,nxt,idx,zero_out=True):
    """re-draw the incoming weights of units idx with PyTorch's default init, zero their outgoing weights,
    and clear Adam's moments for those weights"""
    if len(idx)==0: return
    with torch.no_grad():
        fan_in=layer.weight.shape[1]; b=1/math.sqrt(fan_in)
        layer.weight[idx]=torch.empty(len(idx),fan_in).uniform_(-b,b)*math.sqrt(3)/math.sqrt(3)  # kaiming_uniform(a=sqrt5) bound = 1/sqrt(fan_in)
        layer.bias[idx]=torch.empty(len(idx)).uniform_(-b,b)
        if zero_out: nxt.weight[:,idx]=0.
        for p,sl in ((layer.weight,(idx,)),(layer.bias,(idx,)),(nxt.weight,(slice(None),idx))):
            st=opt.state.get(p,{})
            for k in ('exp_avg','exp_avg_sq'):
                if k in st: st[k][sl]=0.
def run(job):
    method,hp,seed,ntasks=job; torch.manual_seed(seed); rng=np.random.default_rng(seed)
    # a method may be a combination, written with '+', e.g. 'ln+l2init+redo' (used in stage 2)
    parts=set({'layernorm':'ln','ln_l2':'ln+l2'}.get(method,method).split('+'))
    X,Y=load(); sel=torch.tensor(rng.choice(len(Y),10000,replace=False)); X,Y=X[sel],Y[sel]
    net=Net(ln='ln' in parts,crelu='crelu' in parts); opt=torch.optim.Adam(net.parameters(),lr=hp.get('lr',1e-3))
    init=[p.detach().clone() for p in net.parameters()]
    if parts&{'cbp','ul2init'}: util=[torch.zeros(100),torch.zeros(100)]; age=[torch.zeros(100),torch.zeros(100)]; acc_r=[0.,0.]
    step=0; per_task=[]; t0=time.time()
    for t in range(ntasks):
        perm=torch.tensor(rng.permutation(784)); order=torch.tensor(rng.permutation(10000)); correct=0
        for i in range(0,10000,16):
            b=order[i:i+16]; x=X[b][:,perm]; y=Y[b]
            out=net(x,keep=bool(parts&{'cbp','redo','ul2init'})); correct+=int((out.argmax(1)==y).sum())
            loss=F.cross_entropy(out,y)
            if 'l2' in parts: loss=loss+hp['lam']*sum((p**2).sum() for p in net.parameters())
            if 'ul2init' in parts:
                # each hidden unit's incoming weights are pulled toward their initial values with a strength that falls
                # with the unit's usefulness: least useful units (rank 0) get 2*lam, most useful (rank 1) get ~0
                pen=0.
                for k,layer in enumerate((net.l1,net.l2)):
                    r=util[k].argsort().argsort().float()/(len(util[k])-1)
                    w=2*hp['lam']*(1-r)
                    pen=pen+(w[:,None]*(layer.weight-init[2*k])**2).sum()+(w*(layer.bias-init[2*k+1])**2).sum()
                pen=pen+hp['lam']*sum(((p-p0)**2).sum() for p,p0 in zip(net.out.parameters(),init[-2:]))
                loss=loss+pen
            if 'l2init' in parts: loss=loss+hp['lam']*sum(((p-p0)**2).sum() for p,p0 in zip(net.parameters(),init))
            opt.zero_grad(); loss.backward(); opt.step(); step+=1
            with torch.no_grad():
                if 'snp' in parts:
                    for p in net.parameters(): p.mul_(hp['p']).add_(torch.randn_like(p)*hp['sigma'])
                if parts&{'cbp','ul2init'}:
                    for k,(layer,nxt) in enumerate(((net.l1,net.l2),(net.l2,net.out))):
                        h=net.h[k].abs().mean(0); contrib=h*nxt.weight.abs().sum(0)
                        util[k]=.99*util[k]+.01*contrib; age[k]+=1
                        if 'cbp' not in parts: continue
                        mature=(age[k]>100).nonzero().flatten()
                        acc_r[k]+=hp['rho']*len(mature)
                        if acc_r[k]>=1 and len(mature)>0:
                            n=int(acc_r[k]); acc_r[k]-=n
                            idx=mature[util[k][mature].argsort()[:n]]
                            reinit_units(net,opt,layer,nxt,idx); util[k][idx]=0.; age[k][idx]=0.
                if 'redo' in parts and step%hp['T']==0:
                    for k,(layer,nxt) in enumerate(((net.l1,net.l2),(net.l2,net.out))):
                        h=net.h[k].abs().mean(0); s=h/(h.mean()+1e-9); idx=(s<=hp['tau']).nonzero().flatten()
                        reinit_units(net,opt,layer,nxt,idx)
        per_task.append(correct/10000)
    return dict(job=[method,hp,seed,ntasks],per_task=per_task,total=float(np.mean(per_task)),last50=float(np.mean(per_task[-50:])),secs=time.time()-t0)
LR=[1e-3,1e-4]
# Kumar et al. swept Adam's step size in {1e-3, 1e-4} for every method; to fit a 4-core CPU we sweep it for the methods
# without other settings and fix 1e-3 for the rest (it was the better step size for plain Adam in our selection).
GRID={'adam':[dict(lr=l) for l in LR],
      'l2':[dict(lr=1e-3,lam=a) for a in (1e-2,1e-3,1e-4,1e-5)],
      'l2init':[dict(lr=1e-3,lam=a) for a in (1e-2,1e-3,1e-4,1e-5)],
      'snp':[dict(lr=1e-3,p=p,sigma=s) for p in (1-1e-3,1-1e-4,1-1e-5) for s in (1e-3,1e-4)],
      'cbp':[dict(lr=1e-3,rho=r) for r in (1e-2,3e-3,1e-3,1e-4,1e-5)],   # 1e-2 and 3e-3 added: the first choice sat at the grid's edge
      'redo':[dict(lr=1e-3,T=T,tau=tau) for T in (125,625,3125) for tau in (0.,.1)],   # T=125 added: the first choice sat at the grid's edge
      'layernorm':[dict(lr=l) for l in LR],
      'crelu':[dict(lr=l) for l in LR],
      'ln_l2':[dict(lr=1e-3,lam=a) for a in (1e-3,1e-4,1e-5)]}
SELECT_TASKS=200   # selection runs on the first 200 tasks (3 seeds); the test runs use all 500 (10 seeds)
if __name__=='__main__':
    mode=sys.argv[1] if len(sys.argv)>1 else 'select'; W=int(os.environ.get('WORKERS','4'))
    out=os.path.join(HERE,'%s.json'%mode); done=json.load(open(out)) if os.path.exists(out) else []
    key=lambda j:json.dumps(j[:3],sort_keys=True); have={key(r['job']) for r in done}
    if mode=='select': jobs=[(m,h,s,SELECT_TASKS) for m,g in GRID.items() for h in g for s in (100,101,102)]
    else:
        S=json.load(open(os.path.join(HERE,'select.json'))); best={}
        for r in S:
            m,h,_,_=r['job']; best.setdefault(m,{}).setdefault(json.dumps(h,sort_keys=True),[]).append(r['total'])
        jobs=[]
        for m,d in best.items():
            h=json.loads(max(d,key=lambda k:np.mean(d[k]))); jobs+= [(m,h,s,500) for s in range(int(os.environ.get('TEST_SEEDS','5')))]
    jobs=[j for j in jobs if key(j) not in have]; print(len(jobs),'runs',flush=True)
    with Pool(W) as pool:
        for r in pool.imap_unordered(run,jobs):
            done.append(r); json.dump(done,open(out,'w')); print(r['job'][:3],round(100*r['total'],2),round(100*r['last50'],2),round(r['secs']),flush=True)
