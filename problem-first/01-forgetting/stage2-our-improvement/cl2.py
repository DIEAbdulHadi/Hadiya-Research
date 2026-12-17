"""Problem-first, open problem 1 (forgetting), stage 2: our own improvement on top of the strongest method found in
stage 1 (CLS-ER, Arani et al. 2022), on the same benchmarks, network and protocol (see ../stage1-state-of-the-art/cl.py).

The idea (ours, built from known parts): CLS-ER keeps two slow copies of the network and pulls replayed memories toward
the better copy. It still learns the new classes with a plain cross-entropy over all classes, which pushes the old
classes' scores down at every step: the main cause of forgetting in Class-IL (Caccia et al. 2022). We add three things,
each switchable, and choose among them on a validation split only:
  ace    the current batch competes only among the classes it contains (asymmetric cross-entropy, Caccia et al. 2022);
         the buffer batch still uses all classes
  der    also pull replayed memories toward the logits stored with them when they entered (DER, Buzzega et al. 2020)
  fwd    pull the working model's answers on NEW data toward the stable copy's answers (in the spirit of SER's
         forward consistency, but against the stable copy instead of a snapshot at the task boundary, so no task
         boundaries are needed)
Selection: seeds 100-104, the last 10% of each task's training data held out as validation, test data never touched.
Then 10 test seeds (0-9), scored on the test set, against CLS-ER with its published settings on the same seeds."""
import os, sys, json, copy, itertools, numpy as np, torch, torch.nn.functional as F
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,'..','stage1-state-of-the-art'))
import cl
from multiprocessing import Pool
torch.set_num_threads(1)
class Split:
    """Validation view of a task: 90% of its training data to learn from, the last 10% to score on."""
    def __init__(s,task,seed): s.task=task; s.seed=seed
    def _xy(s):
        x,y=s.task.train(); g=torch.Generator().manual_seed(s.seed+7); p=torch.randperm(len(y),generator=g); k=int(.9*len(y)); return x,y,p,k
    def train(s): x,y,p,k=s._xy(); return x[p[:k]],y[p[:k]]
    def test(s): x,y,p,k=s._xy(); return x[p[k:]],y[p[k:]]
def tasks_with_split(bench,seed,validation):
    T=cl.make_tasks(bench,seed)
    return [Split(t,seed) for t in T] if validation else T
from cl import shift, BalancedBuffer
def run(job):
    bench,variant,buf,seed,validation=job; torch.manual_seed(seed); rng=np.random.default_rng(seed)
    T=tasks_with_split(bench,seed,validation); H=cl.HP[bench]; p=cl.hp(bench,'clser',buf)
    ace,der,fwd=variant[:3]; aug=variant[3] if len(variant)>3 else 0; bal=variant[4] if len(variant)>4 else 0; bs=H['bs']; mbs=p.get('mbs',H['mbs']); net=cl.mlp(); opt=torch.optim.SGD(net.parameters(),lr=p['lr'])
    P=copy.deepcopy(net); S=copy.deepcopy(net); step=0; B=BalancedBuffer(buf) if bal else cl.Buffer(buf)
    for m in (P,S):
        for q in m.parameters(): q.requires_grad_(False)
    for t,task in enumerate(T):
        xtr,ytr=task.train()
        perm=torch.randperm(len(ytr))
        for i in range(0,len(ytr),bs):
            b=perm[i:i+bs]; x,y=xtr[b],ytr[b]; opt.zero_grad(); out=net(x)
            if ace:
                mask=torch.full_like(out,float('-inf')); mask[:,y.unique()]=0.; loss=F.cross_entropy(out+mask,y)
            else: loss=None
            if B.size()>0:
                bx,by,bz=B.sample(mbs,rng)
                if aug: bx=shift(bx,aug,rng)
                bo=net(bx)
                if ace: loss=loss+F.cross_entropy(bo,by)
                else: loss=F.cross_entropy(torch.cat([out,bo]),torch.cat([y,by]))
                with torch.no_grad():
                    zp,zs=P(bx),S(bx); pp=F.softmax(zp,1).gather(1,by[:,None]); ps=F.softmax(zs,1).gather(1,by[:,None]); tgt=torch.where(pp>ps,zp,zs)
                loss=loss+p['lam']*F.mse_loss(bo,tgt)
                if der: loss=loss+der*F.mse_loss(bo,bz)
            elif loss is None: loss=F.cross_entropy(out,y)
            if fwd and step>0:
                with torch.no_grad(): zs_new=S(x)
                loss=loss+fwd*F.mse_loss(out,zs_new)
            loss.backward(); opt.step(); step+=1
            with torch.no_grad():
                for m,a,r in ((P,p['aP'],p['rP']),(S,p['aS'],p['rS'])):
                    if rng.random()<r:
                        aa=min(1-1/(step+1),a)
                        for qm,qw in zip(m.parameters(),net.parameters()): qm.mul_(aa).add_(qw.detach(),alpha=1-aa)
            B.add(x,y,out.detach(),rng)
    return dict(job=list(job),acc=cl.evaluate(S,T)[0])
VARIANTS=[(0,0.,0.,a,b) for a in (0,1,2) for b in (0,1)]
if __name__=='__main__':
    benches=os.environ.get('BENCH','seq-mnist,perm-mnist,rot-mnist').split(',')
    out=os.path.join(HERE,'selection_round3_aug_bal.json'); done=json.load(open(out)) if os.path.exists(out) else []
    key=lambda j:(j[0],tuple(j[1]),j[2],j[3])
    have={key(r['job']) for r in done}
    jobs=[(b,v,buf,s,True) for b in benches for buf in (200,500,5120) for v in VARIANTS for s in range(100,105)]  # ace changes nothing in Domain-IL (every class is in every batch)
    jobs=[j for j in jobs if key(j) not in have]
    print(len(jobs),'selection runs',flush=True)
    with Pool(int(os.environ.get('WORKERS','3'))) as pool:
        for r in pool.imap_unordered(run,jobs):
            done.append(r); json.dump(done,open(out,'w'))
    print('selection done',flush=True)
