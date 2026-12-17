"""Stage 2, second idea: CLS-ER's stable model still favours the classes it saw last (recency bias, a known cause of
Class-IL forgetting; Wu et al. 2019 BiC, Zhao et al. 2020 WA). Without task boundaries, we correct it after training
using only what the method already keeps: the replay buffer, which holds every class about equally.
Variants (all chosen on validation data only):
  none      CLS-ER as published
  bias      learn one offset per class on the buffer (stable model frozen, 10 numbers, L2 penalty)
  ens       average the plastic and stable models' probabilities
  bias_ens  both
  head      retrain the last layer of the stable model on the buffer, class-balanced, few steps"""
import os, sys, json, copy, numpy as np, torch, torch.nn.functional as F
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); sys.path.insert(0,os.path.join(HERE,'..','stage1-state-of-the-art'))
import cl, cl2
torch.set_num_threads(1)
def train_clser(bench,buf,seed,validation):
    # same as cl2.run with variant (0,0,0) but returns the models and buffer
    torch.manual_seed(seed); rng=np.random.default_rng(seed)
    T=cl2.tasks_with_split(bench,seed,validation); H=cl.HP[bench]; p=cl.hp(bench,'clser',buf)
    bs=H['bs']; mbs=p.get('mbs',H['mbs']); net=cl.mlp(); opt=torch.optim.SGD(net.parameters(),lr=p['lr'])
    P=copy.deepcopy(net); S=copy.deepcopy(net); step=0; B=cl.Buffer(buf)
    for m in (P,S):
        for q in m.parameters(): q.requires_grad_(False)
    for t,task in enumerate(T):
        xtr,ytr=task.train(); perm=torch.randperm(len(ytr))
        for i in range(0,len(ytr),bs):
            b=perm[i:i+bs]; x,y=xtr[b],ytr[b]; opt.zero_grad(); out=net(x)
            if B.size()>0:
                bx,by,_=B.sample(mbs,rng); allo=net(torch.cat([x,bx])); loss=F.cross_entropy(allo,torch.cat([y,by]))
                with torch.no_grad():
                    zp,zs=P(bx),S(bx); pp=F.softmax(zp,1).gather(1,by[:,None]); ps=F.softmax(zs,1).gather(1,by[:,None]); tgt=torch.where(pp>ps,zp,zs)
                loss=loss+p['lam']*F.mse_loss(allo[len(y):],tgt)
            else: loss=F.cross_entropy(out,y)
            loss.backward(); opt.step(); step+=1
            with torch.no_grad():
                for m,a,r in ((P,p['aP'],p['rP']),(S,p['aS'],p['rS'])):
                    if rng.random()<r:
                        aa=min(1-1/(step+1),a)
                        for qm,qw in zip(m.parameters(),net.parameters()): qm.mul_(aa).add_(qw.detach(),alpha=1-aa)
            B.add(x,y,out.detach(),rng)
    return T,P,S,B
def learn_bias(S,B,l2):
    n=B.size(); x,y=B.x[:n],B.y[:n]
    with torch.no_grad(): z=S(x)
    b=torch.zeros(10,requires_grad=True); opt=torch.optim.LBFGS([b],max_iter=100)
    def closure():
        opt.zero_grad(); l=F.cross_entropy(z+b,y)+l2*(b**2).sum(); l.backward(); return l
    opt.step(closure); return b.detach()
def head(S,B,steps,lr):
    S2=copy.deepcopy(S); last=S2[-1]
    for q in last.parameters(): q.requires_grad_(True)
    n=B.size(); x,y=B.x[:n],B.y[:n]; w=torch.bincount(y,minlength=10).float(); w=(w.sum()/(w.clamp(min=1)*10))
    opt=torch.optim.SGD(last.parameters(),lr=lr)
    for _ in range(steps):
        opt.zero_grad(); F.cross_entropy(S2(x),y,weight=w).backward(); opt.step()
    return S2
def score(T,f):
    acc=[]
    with torch.no_grad():
        for task in T:
            x,y=task.test(); acc.append(float((f(x).argmax(1)==y).float().mean()))
    return float(np.mean(acc))
def all_variants(T,P,S,B):
    res={'none':score(T,S)}
    for l2 in (0.,.01,.1):
        b=learn_bias(S,B,l2); res['bias_%g'%l2]=score(T,lambda x,b=b: S(x)+b)
        res['bias_ens_%g'%l2]=score(T,lambda x,b=b: F.softmax(S(x)+b,1)+F.softmax(P(x)+b,1))
    res['ens']=score(T,lambda x: F.softmax(S(x),1)+F.softmax(P(x),1))
    for steps in (20,100):
        S2=head(S,B,steps,.05); res['head_%d'%steps]=score(T,S2)
    return res
def job(j):
    bench,buf,seed,val=j; T,P,S,B=train_clser(bench,buf,seed,val); return dict(job=list(j),res=all_variants(T,P,S,B))
if __name__=='__main__':
    from multiprocessing import Pool
    mode=sys.argv[1] if len(sys.argv)>1 else 'select'; benches=os.environ.get('BENCH','seq-mnist').split(',')
    seeds=range(100,105) if mode=='select' else range(10); out=os.path.join(HERE,'posthoc_%s.json'%mode)
    jobs=[(b,buf,s,mode=='select') for b in benches for buf in (200,500,5120) for s in seeds]
    with Pool(int(os.environ.get('WORKERS','1'))) as pool: R=pool.map(job,jobs)
    json.dump(R,open(out,'w'))
    for b in benches:
        for buf in (200,500,5120):
            rs=[r['res'] for r in R if r['job'][0]==b and r['job'][1]==buf]
            print(b,buf,{k:round(100*np.mean([r[k] for r in rs]),2) for k in rs[0]},flush=True)
