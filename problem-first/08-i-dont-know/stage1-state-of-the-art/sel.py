"""Problem-first, open problem 8 (saying "I don't know"), stage 1: the field's leading selective-classification methods,
rebuilt in PyTorch. The standard benchmarks (CIFAR-10 with VGG16 for 300 epochs, ImageNet) cannot run here: CIFAR's
download site is blocked from this machine and there is no GPU. So this stage runs the same methods on Fashion-MNIST with
a small CNN on CPU, checks the published *findings* (which method ranks where), and a Colab notebook carries the CIFAR-10
version for a GPU.
Methods:
  sr        softmax response: answer only when the top class probability is high (Geifman and El-Yaniv 2017)
  doctor    the DOCTOR score, 1 - sum of squared probabilities, on the same network (Granese et al. 2021)
  mcd       Monte Carlo dropout: mean of 20 dropout passes, then softmax response (Gal and Ghahramani 2016)
  ens       deep ensemble of 3 networks, mean probabilities, softmax response (Lakshminarayanan et al. 2017)
  dg        Deep Gamblers: an extra "abstain" output trained with loss -log(p_y + p_abstain/o) (Liu et al. 2019),
            scored by softmax response as Feng et al. (2023) recommend
  sat       Self-Adaptive Training with an abstain output (Huang et al. 2020), scored by its abstain output
  sat_sr    the same network scored by softmax response
  sat_em_sr SAT plus entropy minimisation, scored by softmax response: the best method of Feng et al. (2023, ICLR)
Training: CNN (conv 32, conv 64, max-pool, dropout 0.25, dense 128, dropout 0.5), SGD momentum 0.9, lr 0.05 halved every
3 epochs, batch 64, 10 epochs (to fit a CPU; SAT and Deep Gamblers first train 2 epochs with plain cross-entropy); 5,000 training images held out as validation for choosing settings (o, beta).
Scores: AURC (area under the risk-coverage curve, lower is better) and selective error at 95, 90, 80 and 70% coverage,
on the 10,000 Fashion-MNIST test images; 5 seeds."""
import numpy as np, torch, torch.nn as nn, torch.nn.functional as F, gzip, os, json, sys, time
from multiprocessing import Pool
torch.set_num_threads(1)
HERE=os.path.dirname(os.path.abspath(__file__)); DATA=os.path.join(HERE,'..','..','..','benchmarks','data')
def load(split):
    p='train' if split=='train' else 't10k'
    with gzip.open(os.path.join(DATA,f'fashion-{p}-images-idx3-ubyte.gz')) as f: x=np.frombuffer(f.read(),np.uint8,offset=16).reshape(-1,1,28,28)
    with gzip.open(os.path.join(DATA,f'fashion-{p}-labels-idx1-ubyte.gz')) as f: y=np.frombuffer(f.read(),np.uint8,offset=8)
    x=(torch.tensor(x,dtype=torch.float32)/255.-0.2860)/0.3530; return x,torch.tensor(y,dtype=torch.long)
class CNN(nn.Module):
    def __init__(s,out=10):
        super().__init__(); s.c1=nn.Conv2d(1,32,3); s.c2=nn.Conv2d(32,64,3); s.d1=nn.Dropout(.25); s.f1=nn.Linear(9216,128); s.d2=nn.Dropout(.5); s.f2=nn.Linear(128,out)
    def forward(s,x):
        x=F.relu(s.c1(x)); x=F.max_pool2d(F.relu(s.c2(x)),2); x=s.d1(x).flatten(1); return s.f2(s.d2(F.relu(s.f1(x))))
def split(seed,validation):
    x,y=load('train'); g=torch.Generator().manual_seed(1234); p=torch.randperm(len(y),generator=g)   # one fixed hold-out
    tr,va=p[5000:],p[:5000]
    if validation: return x[tr],y[tr],x[va],y[va]
    xt,yt=load('test'); return x[tr],y[tr],xt,yt
def train(kind,hp,seed,validation,epochs=10):
    torch.manual_seed(seed); xtr,ytr,xte,yte=split(seed,validation); n=len(ytr)
    out=11 if kind in ('dg','sat') else 10; net=CNN(out); opt=torch.optim.SGD(net.parameters(),lr=.05,momentum=.9,weight_decay=5e-4)
    sch=torch.optim.lr_scheduler.StepLR(opt,3,.5); T=None
    if kind=='sat': T=F.one_hot(ytr,10).float(); pre=hp.get('pre',int(.2*epochs))
    for ep in range(epochs):
        perm=torch.randperm(n); net.train()
        for i in range(0,n,64):
            b=perm[i:i+64]; x,y=xtr[b],ytr[b]; z=net(x)
            if kind=='plain': loss=F.cross_entropy(z,y)
            elif kind=='dg':
                if ep<hp.get('pre',int(.2*epochs)): loss=F.cross_entropy(z[:,:10],y)
                else:
                    p=F.softmax(z,1); loss=-torch.log(p.gather(1,y[:,None]).squeeze(1)+p[:,10]/hp['o']+1e-12).mean()
            elif kind=='sat':
                if ep<pre: loss=F.cross_entropy(z[:,:10],y)
                else:
                    p=F.softmax(z,1)
                    with torch.no_grad(): T[b]=.9*T[b]+.1*F.softmax(z[:,:10],1)
                    ty=T[b].gather(1,y[:,None]).squeeze(1)
                    loss=-(ty*torch.log(p.gather(1,y[:,None]).squeeze(1)+1e-12)+(1-ty)*torch.log(p[:,10]+1e-12)).mean()
                if hp.get('beta',0): q=F.softmax(z[:,:10],1); loss=loss+hp['beta']*(-(q*torch.log(q+1e-12)).sum(1)).mean()
            opt.zero_grad(); loss.backward(); opt.step()
        sch.step()
    return net,xte,yte
def predict(net,x,mc=0):
    with torch.no_grad():
        if mc:
            net.train(); P=torch.stack([F.softmax(torch.cat([net(x[i:i+2000]) for i in range(0,len(x),2000)]),1) for _ in range(mc)]).mean(0); net.eval(); return P
        net.eval(); return F.softmax(torch.cat([net(x[i:i+2000]) for i in range(0,len(x),2000)]),1)
def rc(conf,correct):
    """risk-coverage: sort by confidence, return AURC and selective error at given coverages"""
    o=np.argsort(-conf,kind='stable'); err=1-correct[o]; cum=np.cumsum(err)/np.arange(1,len(err)+1)
    res={'aurc':float(cum.mean())}
    for c in (1.,.95,.9,.8,.7): res['err@%d'%int(100*c)]=float(cum[int(round(c*len(err)))-1])
    return res
def scores(kind,net,xte,yte):
    y=yte.numpy(); out={}
    if kind=='plain':
        P=predict(net,xte); c=(P.argmax(1).numpy()==y).astype(float)
        out['sr']=rc(P.max(1).values.numpy(),c); out['doctor']=rc((P**2).sum(1).numpy(),c)
        Pm=predict(net,xte,mc=20); out['mcd']=rc(Pm.max(1).values.numpy(),(Pm.argmax(1).numpy()==y).astype(float))
        out['_probs']=P.numpy()
    else:
        P=predict(net,xte); Pc=P[:,:10]/P[:,:10].sum(1,keepdim=True); c=(Pc.argmax(1).numpy()==y).astype(float)
        out[kind+'_sr' if kind=='sat' else 'dg']=rc(Pc.max(1).values.numpy(),c)
        if kind=='sat': out['sat']=rc((1-P[:,10]).numpy(),c)
        if kind=='dg': out['dg_abstain']=rc((1-P[:,10]).numpy(),c)
    return out
def job(j):
    kind,hp,seed,val=j; t0=time.time(); net,xte,yte=train(kind,hp,seed,val); s=scores(kind,net,xte,yte)
    probs=s.pop('_probs',None)
    if probs is not None and not val: np.save(os.path.join(HERE,'probs','plain_seed%d.npy'%seed),probs.astype(np.float32))
    return dict(job=list(j),scores=s,secs=time.time()-t0)
GRID={'dg':[dict(o=o) for o in (2.2,4.,6.)],'sat':[dict(beta=b) for b in (0.,1e-3,1e-2,1e-1,3e-1,1.)]}   # 0.3 and 1 added: the first choice (0.1) sat at the edge of Feng et al.'s grid
if __name__=='__main__':
    mode=sys.argv[1]; os.makedirs(os.path.join(HERE,'probs'),exist_ok=True); out=os.path.join(HERE,mode+'.json')
    done=json.load(open(out)) if os.path.exists(out) else []; key=lambda j:json.dumps(j,sort_keys=True); have={key(r['job']) for r in done}
    if mode=='select': jobs=[(k,h,s,True) for k,g in GRID.items() for h in g for s in (100,101)]
    else:
        S=json.load(open(os.path.join(HERE,'select.json'))); best={}
        for k,metric in (('dg','dg'),('sat','sat_sr')):
            by={}
            for r in S:
                if r['job'][0]==k: by.setdefault(json.dumps(r['job'][1],sort_keys=True),[]).append(r['scores'][metric]['aurc'])
            best[k]=json.loads(min(by,key=lambda h:np.mean(by[h])))
        # SAT+EM+SR: the best beta > 0 for SAT scored by softmax response (Feng et al.'s method)
        by={}
        for r in S:
            if r['job'][0]=='sat' and r['job'][1]['beta']>0: by.setdefault(json.dumps(r['job'][1],sort_keys=True),[]).append(r['scores']['sat_sr']['aurc'])
        em=json.loads(min(by,key=lambda h:np.mean(by[h]))); print('chosen',best,em,flush=True)
        jobs=[('plain',{},s,False) for s in range(15)]+[('dg',best['dg'],s,False) for s in range(5)]+[('sat',dict(beta=0.),s,False) for s in range(5)]+[('sat',em,s,False) for s in range(5)]
    jobs=[j for j in jobs if key(list(j)) not in have]; print(len(jobs),'runs',flush=True)
    with Pool(int(os.environ.get('WORKERS','4'))) as pool:
        for r in pool.imap_unordered(job,jobs):
            done.append(r); json.dump(done,open(out,'w')); print(r['job'],round(r['secs']),flush=True)
