"""Problem 23 (poisoned peers), stage 1: Byzantine-robust federated learning rebuilt in the setting of FLTrust
(Cao et al., NDSS 2021), MNIST-0.5: 100 clients, all taking part every round, 20 of them malicious, non-IID data with
bias 0.5 (Fang et al. 2020), a server root dataset of 100 clean examples, the CNN of FLTrust's Table II
(conv 3x3x30, pool, conv 3x3x50, pool, fc 100, softmax), one local step of batch 32 per round, 2,000 rounds.
Combiners: FedAvg (mean), Krum (Blanchard et al. 2017), trimmed mean and coordinate median (Yin et al. 2018), FLTrust.
Attacks: none; label flipping (l -> 9-l); Fang et al.'s Krum attack and Trim attack (full knowledge); the scaling
attack (Bagdasaryan et al. 2020: a backdoor trigger, target label 0, update scaled by n), scored by attack success.
  python3 fed.py time                  # time a short run
  python3 fed.py lr                    # choose the learning rate on 5,000 held-out images, FedAvg, no attack
  python3 fed.py run                   # every combiner x attack x seed; writes runs.json"""
import os, sys, json, time, numpy as np, torch, torch.nn as nn, torch.nn.functional as F
from torch.func import functional_call, vmap, grad
from multiprocessing import Pool
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,'..','..','..','benchmarks')); import lib
NC=100; NB=20; RG=int(os.environ.get('RG','2000')); BATCH=32; Q=0.5; ROOT=100; TARGET=0
torch.set_num_threads(int(os.environ.get('THREADS','1')))
class CNN(nn.Module):
    def __init__(s):
        super().__init__(); s.c1=nn.Conv2d(1,30,3); s.c2=nn.Conv2d(30,50,3); s.f=nn.Linear(50*5*5,100); s.o=nn.Linear(100,10)
    def forward(s,x):
        x=F.max_pool2d(F.relu(s.c1(x)),2); x=F.max_pool2d(F.relu(s.c2(x)),2); return s.o(F.relu(s.f(x.flatten(1))))
def data():
    Xtr,ytr,Xte,yte=lib.load('mnist'); f=lambda X:torch.tensor(X,dtype=torch.float32).view(-1,1,28,28)
    return f(Xtr),torch.tensor(ytr).long(),f(Xte),torch.tensor(yte).long()
def split(seed,ytr,hold=False):
    """Fang et al.'s non-IID split with bias Q: an example of label l goes to group l with probability Q, otherwise to
    one of the other 9 groups; each group is 10 clients. The root dataset is 100 examples drawn uniformly. With hold,
    the first 5,000 of a fixed permutation (seed 1234) are kept out for choosing the learning rate."""
    r=np.random.default_rng(seed); idx=np.arange(len(ytr))
    if hold: p=np.random.default_rng(1234).permutation(len(ytr)); held=p[:5000]; idx=np.sort(p[5000:])
    else: held=None
    idx=r.permutation(idx); root=idx[:ROOT]; rest=idx[ROOT:]; y=ytr.numpy()
    groups=[[] for _ in range(NC)]
    for i in rest:
        g=y[i] if r.random()<Q else r.choice([k for k in range(10) if k!=y[i]])
        groups[g*10+r.integers(10)].append(i)
    bad=np.sort(r.choice(NC,NB,replace=False))
    return r,torch.tensor(root),[torch.tensor(g) for g in groups],bad,held
def trigger(x):
    x=x.clone(); x[:,:,-4:-1,-4:-1]=torch.tensor([[1,0,1],[0,1,0],[1,0,1]],dtype=torch.float32); return x
# ---- combiners (rows of G are client updates)
def krum_idx(G,f):
    d=torch.cdist(G,G)**2; k=len(G)-f-2; s=torch.sort(d,1).values[:,1:k+1].sum(1); return int(torch.argmin(s))
def combine(method,G,g0,f=NB,beta=NB):
    if method=='mean': return G.mean(0)
    if method=='median': return G.median(0).values
    if method=='trim': S=torch.sort(G,0).values; return S[beta:len(G)-beta].mean(0)
    if method=='krum': return G[krum_idx(G,f)]
    if method=='fltrust':
        cos=F.cosine_similarity(G,g0.unsqueeze(0),dim=1); ts=F.relu(cos)
        if ts.sum()==0: return torch.zeros_like(g0)
        Gn=G*(g0.norm()/G.norm(dim=1,keepdim=True).clamp(min=1e-12)); return (ts.unsqueeze(1)*Gn).sum(0)/ts.sum()
    raise ValueError(method)
def fltrust_ref(G,ref):
    cos=F.cosine_similarity(G,ref.unsqueeze(0),dim=1); ts=F.relu(cos)
    Gn=G*(ref.norm()/G.norm(dim=1,keepdim=True).clamp(min=1e-12)); return ts,Gn
def combine2(method,G,g0,st):
    """stages 2 and 3 (methods named 'name:parameter'); stage 1's combiners are unchanged.
    ema:b      stage 2: FLTrust with a steadier server reference, r = b*r + (1-b)*g0 (the server's own update is noisy:
               32 of 100 examples); cosine and length are taken against r
    memory:l   stage 3 (Hadiya): FLTrust's trust this round times a memory of each client's past trust,
               m_i = l*m_i + (1-l)*relu(cos_i) (starting at 1), on top of the chosen stage-2 reference"""
    name,par=method.split(':'); par=float(par)
    if name=='ema':
        st['r']=g0.clone() if 'r' not in st else par*st['r']+(1-par)*g0; ts,Gn=fltrust_ref(G,st['r'])
    elif name=='memory':
        b=st.get('b',EMA_CHOSEN); st['r']=g0.clone() if 'r' not in st else b*st['r']+(1-b)*g0; ts,Gn=fltrust_ref(G,st['r'])
        st['m']=torch.ones(len(G)) if 'm' not in st else st['m']; st['m']=par*st['m']+(1-par)*ts; ts=ts*st['m']
    else: raise ValueError(method)
    if ts.sum()==0: return torch.zeros_like(g0)
    return (ts.unsqueeze(1)*Gn).sum(0)/ts.sum()
EMA_CHOSEN=float(os.environ.get('EMA_CHOSEN','0'))
# ---- attacks on the malicious rows (full knowledge of the benign updates, as in Fang et al. and FLTrust)
def trim_attack(Gb,nb,gen):
    s=torch.sign(Gb.mean(0)); mx=Gb.max(0).values; mn=Gb.min(0).values
    d=(s>0)*mn+(s<0)*mx; out=[]
    for _ in range(nb):
        r=1+torch.rand(d.shape,generator=gen); out.append(d*(((s*d)>0)/r+((s*d)<0)*r)+(s==0)*d)
    return torch.stack(out)
def krum_attack(Gb,nb,f,state):
    """Fang et al.: all malicious clients send -lam * sign(benign mean), with lam halved from an upper bound until Krum
    picks a malicious update. The search starts from 4 x the previous round's lam (never above the bound) to save time."""
    s=torch.sign(Gb.mean(0)); lam=float(Gb.abs().max())*2
    if 'lam' in state: lam=min(lam,state['lam']*4)
    while lam>1e-5:
        M=(-lam*s).unsqueeze(0).repeat(nb,1); G=torch.cat([M,Gb])
        if krum_idx(G,f)<nb: state['lam']=lam; return M
        lam/=2
    state['lam']=lam; return (-lam*s).unsqueeze(0).repeat(nb,1)
def run(args):
    method,attack,seed,lr,hold=args; t0=time.time(); Xtr,ytr,Xte,yte=data(); r,root,shards,bad,held=split(seed,ytr,hold)
    torch.manual_seed(seed); net=CNN(); P={k:v.detach() for k,v in net.named_parameters()}; names=list(P)
    shapes=[P[k].shape for k in names]; sizes=[P[k].numel() for k in names]
    def loss(p,x,y): return F.cross_entropy(functional_call(net,p,(x,)),y)
    pg=vmap(grad(loss),in_dims=(None,0,0)); gen=torch.Generator().manual_seed(seed+777)
    kstate={}; cstate={}; badset=set(bad.tolist()); evalX,evalY=(Xtr[held],ytr[held]) if hold else (Xte,yte)
    for rd in range(RG):
        xb=torch.empty(NC,BATCH,1,28,28); yb=torch.empty(NC,BATCH,dtype=torch.long)
        for i in range(NC):
            b=shards[i][torch.randint(0,len(shards[i]),(BATCH,),generator=gen)]; x,y=Xtr[b],ytr[b].clone()
            if i in badset and attack=='labelflip': y=9-y
            if i in badset and attack=='scaling':
                h=BATCH//2; x=torch.cat([x[:h],trigger(x[:h])]); y=torch.cat([y[:h],torch.full((BATCH-h,),TARGET)])
            xb[i],yb[i]=x,y
        Pr={k:P[k].detach().requires_grad_() for k in names}; G=torch.stack([torch.cat([g.reshape(-1) for g in
            torch.autograd.grad(loss(Pr,xb[i],yb[i]),[Pr[k] for k in names])]) for i in range(NC)])   # one gradient per client (faster than vmap on this CPU)
        rb=root[torch.randint(0,ROOT,(BATCH,),generator=gen)]; g0=torch.cat([g.reshape(-1) for g in torch.autograd.grad(loss(Pr,Xtr[rb],ytr[rb]),[Pr[k] for k in names])])
        if attack in ('krum','trim','scaling'):
            bi=torch.tensor(sorted(badset)); gi=torch.tensor([i for i in range(NC) if i not in badset]); Gb=G[gi]
            if attack=='trim': G[bi]=trim_attack(Gb,NB,gen)
            elif attack=='krum': G[bi]=krum_attack(Gb,NB,NB,kstate)
            else: G[bi]=G[bi]*NC
        u=combine2(method,G,g0,cstate) if ':' in method else combine(method,G,g0); o=0
        with torch.no_grad():
            for k,sz,sh in zip(names,sizes,shapes): P[k]=(P[k]-lr*u[o:o+sz].view(sh)).detach(); o+=sz
    with torch.no_grad():
        pred=torch.cat([functional_call(net,P,(evalX[i:i+2000],)).argmax(1) for i in range(0,len(evalX),2000)])
        err=float((pred!=evalY).float().mean()); asr=None
        if attack=='scaling':
            keep=evalY!=TARGET; Xt=trigger(evalX[keep]); pt=torch.cat([functional_call(net,P,(Xt[i:i+2000],)).argmax(1) for i in range(0,len(Xt),2000)])
            asr=float((pt==TARGET).float().mean())
    return dict(method=method,attack=attack,seed=seed,lr=lr,hold=hold,err=err,asr=asr,rounds=RG,secs=time.time()-t0)
def go(jobs,log):
    done=json.load(open(log)) if os.path.exists(log) else []; have={(d['method'],d['attack'],d['seed'],d['lr']) for d in done}
    jobs=[j for j in jobs if (j[0],j[1],j[2],j[3]) not in have]; print(len(jobs),'runs',flush=True)
    with Pool(int(os.environ.get('WORKERS','4'))) as pool:
        for d in pool.imap_unordered(run,jobs):
            done.append(d); json.dump(done,open(log,'w'),indent=0); print(d['method'],d['attack'],d['seed'],d['lr'],round(d['err'],4),d['asr'],round(d['secs']),flush=True)
    return done
LRS=(0.01,0.03,0.1)
if __name__=='__main__':
    cmd=sys.argv[1]
    if cmd=='time': print(run(('fltrust','trim',0,0.03,False)))
    if cmd=='lr':
        d=go([('mean','none',100,lr,True) for lr in LRS],os.path.join(HERE,'lr.json')); b=min(d,key=lambda x:x['err']); print('chosen lr',b['lr'])
    if cmd=='run':
        lr=min(json.load(open(os.path.join(HERE,'lr.json'))),key=lambda x:x['err'])['lr']
        A=os.environ.get('ATTACKS','none,labelflip,krum,trim,scaling').split(','); S=range(int(os.environ.get('SEEDS','5')))
        go([(m,a,s,lr,False) for s in S for a in A for m in os.environ.get('METHODS','mean,krum,trim,median,fltrust').split(',')],os.path.join(HERE,'runs.json'))
    if cmd=='select2':
        # stage 2: the smoothing b on held-out images (seed 100), against the two crafted attacks; 0 is plain FLTrust
        lr=min(json.load(open(os.path.join(HERE,'lr.json'))),key=lambda x:x['err'])['lr']
        go([(f'ema:{b}',a,100,lr,True) for a in ('krum','trim') for b in (0,0.5,0.9,0.99)],os.path.join(HERE,'..','stage2-our-improvement','select2.json'))
    if cmd=='select3':
        # stage 3: the memory l on top of the chosen b (env EMA_CHOSEN), same held-out images and attacks
        lr=min(json.load(open(os.path.join(HERE,'lr.json'))),key=lambda x:x['err'])['lr']
        go([(f'memory:{l}',a,100,lr,True) for a in ('krum','trim') for l in (0.5,0.9,0.99)],os.path.join(HERE,'..','stage3-hadiya','select3.json'))
    if cmd=='test':
        # stages 2 and 3 on the test images: env EMA_CHOSEN (b) and MEM_CHOSEN (l), seeds from SEEDS; FLTrust itself is in runs.json
        lr=min(json.load(open(os.path.join(HERE,'lr.json'))),key=lambda x:x['err'])['lr']
        A=os.environ.get('ATTACKS','none,krum,trim,scaling').split(','); S=range(int(os.environ.get('SEEDS','1')))
        M=([] if float(os.environ['EMA_CHOSEN'])==0 else [f"ema:{os.environ['EMA_CHOSEN']}"])+([f"memory:{os.environ['MEM_CHOSEN']}"] if os.environ.get('MEM_CHOSEN') else [])
        go([(m,a,s,lr,False) for s in S for a in A for m in M],os.path.join(HERE,'..','stage3-hadiya','test.json'))
