"""Benchmark 1 (open problems 1 and 2): catastrophic forgetting on the standard protocols of
van de Ven and Tolias (2019): Split-MNIST in the task-incremental and class-incremental scenarios,
and Permuted-MNIST (10 tasks). Network 784-400-400-10, Adam (lr 1e-3), batch 128.
Methods, all in one harness: fine-tuning (lower bound), joint training on everything seen (upper bound),
EWC (Kirkpatrick et al. 2017), SI (Zenke et al. 2017), A-GEM (Chaudhry et al. 2019a),
experience replay with a reservoir memory (ER, Chaudhry et al. 2019b), and hers: the same memory budget,
filled with the most varied moments of each class, replayed while learning, plus a short sleep after
each task that replays only memory.
Settings are tuned on two seeds against a validation split cut from the training set; final numbers
are five fresh seeds on the official test set."""
import numpy as np, sys, os, json, time
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
import lib
from multiprocessing import Pool
BS=128

class PermView:
    """pixels of a dataset in a fixed shuffled order, computed only for the rows asked for (saves memory)"""
    def __init__(s,X,perm): s.X=X; s.perm=perm; s.shape=(len(X),X.shape[1])
    def __len__(s): return len(s.X)
    def __getitem__(s,i): return s.X[i][...,s.perm]

def make_tasks(scenario,seed,valid):
    Xtr,ytr,Xte,yte=lib.load('mnist')
    if valid: Xte,yte=Xtr[55000:],ytr[55000:]; Xtr,ytr=Xtr[:55000],ytr[:55000]
    if scenario.startswith('split'):
        T=[]
        for t in range(5):
            cl=[2*t,2*t+1]; a=np.isin(ytr,cl); b=np.isin(yte,cl)
            T.append(dict(Xtr=Xtr[a],ytr=ytr[a],Xte=Xte[b],yte=yte[b],classes=cl))
        return T,500
    r=np.random.default_rng(1000+seed); T=[]
    for t in range(10):
        perm=np.arange(784) if t==0 else r.permutation(784)
        T.append(dict(Xtr=PermView(Xtr,perm),ytr=ytr,Xte=PermView(Xte,perm)[np.arange(len(yte))],yte=yte,classes=list(range(10))))
    return T,1000

def flat(g): return np.concatenate([x.ravel() for x in g])
def unflat(v,like):
    out=[];i=0
    for x in like: out.append(v[i:i+x.size].reshape(x.shape)); i+=x.size
    return out

def run(args):
    scenario,method,P,seed,valid=args
    if method=='hadiya2': method='hadiya'; P=dict(P,select='random')     # her fix: random memory within each class (+ anchor)
    if method=='er_ewc': method='er'                                      # known combination: replay plus EWC (anchor = EWC strength)
    r=np.random.default_rng(seed); T,iters=make_tasks(scenario,seed,valid)
    m=lib.MLP([784,400,400,10],seed); seen=[]; M=P.get('mem',500 if scenario.startswith('split') else 1000)
    memX=np.zeros((0,784),np.float32); memy=np.zeros(0,int); nseen=0
    ewc_terms=[]; si_omega=None; si_w=None; si_prev=None
    for t,task in enumerate(T):
        seen+=[c for c in task['classes'] if c not in seen]
        if scenario=='split_task': mask_tr=np.isin(np.arange(10),task['classes'])
        elif scenario=='split_class': mask_tr=np.isin(np.arange(10),seen)
        else: mask_tr=None
        X,y=task['Xtr'],task['ytr']
        if method=='joint':
            if scenario=='permuted':   # joint: sample a past task for each image instead of stacking copies
                X=None; y=None
            else:
                X=np.concatenate([tt['Xtr'] for tt in T[:t+1]]); y=np.concatenate([tt['ytr'] for tt in T[:t+1]])
            if scenario=='split_task': mask_tr=None
        if method=='si':
            si_w=[np.zeros_like(p) for p in m.params()]; si_prev=[p.copy() for p in m.params()]
        for it in range(iters if method!='joint' else iters*(1 if scenario=='permuted' else 1)):
            if X is None:
                ks=r.integers(0,t+1,BS); b=r.integers(0,len(task['ytr']),BS)
                xb=np.stack([T[k]['Xtr'][j] for k,j in zip(ks,b)]); yb=T[0]['ytr'][b]
            else:
                b=r.integers(0,len(X),BS); xb,yb=X[b],y[b]
            if method=='joint' and scenario=='split_task':
                mk=np.zeros((len(yb),10),bool)
                for c0 in range(0,10,2): sel=(yb//2)==c0//2; mk[sel,c0:c0+2]=True
                g,_=m.grads(xb,yb,mask=mk)
            else:
                g,_=m.grads(xb,yb,mask=None if mask_tr is None else np.broadcast_to(mask_tr,(len(yb),10)))
            if method in ('er','hadiya') and len(memy):
                mb=r.integers(0,len(memy),BS); mx,my=memX[mb],memy[mb]
                if scenario=='split_task':
                    mk=np.zeros((len(my),10),bool); mk[np.arange(len(my)),(my//2)*2]=True; mk[np.arange(len(my)),(my//2)*2+1]=True
                elif scenario=='split_class': mk=np.broadcast_to(mask_tr,(len(my),10))
                else: mk=None
                gm,_=m.grads(mx,my,mask=mk); g=[.5*(a+b) for a,b in zip(g,gm)]
            if method=='agem' and len(memy):
                mb=r.integers(0,len(memy),256); mx,my=memX[mb],memy[mb]
                if scenario=='split_task':
                    mk=np.zeros((len(my),10),bool); mk[np.arange(len(my)),(my//2)*2]=True; mk[np.arange(len(my)),(my//2)*2+1]=True
                elif scenario=='split_class': mk=np.broadcast_to(mask_tr,(len(my),10))
                else: mk=None
                gr,_=m.grads(mx,my,mask=mk); gv=flat(g); rv=flat(gr); d=gv@rv
                if d<0: g=unflat(gv-d/(rv@rv+1e-12)*rv,g)
            if (method=='ewc' or P.get('anchor',0)>0) and ewc_terms:
                lam=P['lam'] if method=='ewc' else P['anchor']; ps=m.params()
                for F,star in ewc_terms: g=[gi+lam*Fi*(p-s) for gi,Fi,p,s in zip(g,F,ps,star)]
            if method=='si' and si_omega is not None:
                ps=m.params(); g=[gi+P['c']*2*om*(p-s) for gi,om,p,s in zip(g,si_omega[0],ps,si_omega[1])]
            if method=='si': before=[p.copy() for p in m.params()]; graw=g
            m.step(g)
            if method=='si': si_w=[w-gi*(p-bf) for w,gi,p,bf in zip(si_w,graw,m.params(),before)]
        # after the task
        if method=='ewc' or P.get('anchor',0)>0:
            idx=r.choice(len(task['ytr']),200,replace=False); F=[np.zeros_like(p) for p in m.params()]
            for i in idx:
                xi=task['Xtr'][i:i+1]
                p=m.probs(xi)[0]
                if mask_tr is not None: p=np.where(mask_tr,p,0); p/=p.sum()
                yi=np.array([r.choice(10,p=p)])                     # true Fisher: sample the model's own label
                gi,_=m.grads(xi,yi,mask=None if mask_tr is None else mask_tr[None,:])
                F=[a+b*b/200 for a,b in zip(F,gi)]
            ewc_terms.append((F,[p.copy() for p in m.params()]))
        if method=='si':
            star=si_prev; delta=[p-s for p,s in zip(m.params(),star)]
            om=[w/(d*d+.1) for w,d in zip(si_w,delta)]
            if si_omega is None: si_omega=[om,[p.copy() for p in m.params()]]
            else: si_omega=[[a+b for a,b in zip(si_omega[0],om)],[p.copy() for p in m.params()]]
        if method in ('er','agem'):     # reservoir sampling over the stream
            for i in r.permutation(len(task['ytr']))[:3000]:
                nseen+=1
                if len(memy)<M: memX=np.vstack([memX,task['Xtr'][i:i+1]]); memy=np.append(memy,task['ytr'][i])
                else:
                    j=r.integers(0,nseen)
                    if j<M: memX[j]=task['Xtr'][i]; memy[j]=task['ytr'][i]
        if method=='hadiya':
            # keep the most varied moments of each class (greedy farthest-point in her own features),
            # with the budget shared equally among every class lived so far
            per=M//len(seen) if scenario!='permuted' else M//(10*(t+1))
            keepX=[];keepy=[]
            for c in sorted(set(memy.tolist())):
                sel=np.where(memy==c)[0]; keepX.append(memX[sel[:per]]); keepy.append(memy[sel[:per]])
            if scenario=='permuted':   # every task brings all ten classes again: keep per (task, class)
                keepX=[];keepy=[]; ntask=t
                for k in range(ntask):
                    seg=slice(k*len(memy)//max(ntask,1),(k+1)*len(memy)//max(ntask,1)); mxk,myk=memX[seg],memy[seg]
                    for c in range(10):
                        s=np.where(myk==c)[0][:per]; keepX.append(mxk[s]); keepy.append(myk[s])
            for c in task['classes']:
                cand=np.where(task['ytr']==c)[0]; cand=r.choice(cand,min(1000,len(cand)),replace=False)
                if P.get('select','varied')=='random': chosen=list(range(min(per,len(cand))))
                else:
                    Fz=m.features(task['Xtr'][cand]); chosen=[int(np.argmin(((Fz-Fz.mean(0))**2).sum(1)))]
                    d=((Fz-Fz[chosen[0]])**2).sum(1)
                    while len(chosen)<per:
                        j=int(np.argmax(d)); chosen.append(j); d=np.minimum(d,((Fz-Fz[j])**2).sum(1))
                keepX.append(task['Xtr'][cand[chosen]]); keepy.append(np.full(len(chosen),c))
            memX=np.vstack(keepX).astype(np.float32); memy=np.concatenate(keepy).astype(int)
            for it in range(P.get('sleep',100)):        # sleep: replay only what she kept
                mb=r.integers(0,len(memy),BS); mx,my=memX[mb],memy[mb]
                if scenario=='split_task':
                    mk=np.zeros((len(my),10),bool); mk[np.arange(len(my)),(my//2)*2]=True; mk[np.arange(len(my)),(my//2)*2+1]=True
                elif scenario=='split_class': mk=np.broadcast_to(np.isin(np.arange(10),seen),(len(my),10))
                else: mk=None
                g,_=m.grads(mx,my,mask=mk); m.step(g)
    accs=[]
    for task in T:
        mk=np.isin(np.arange(10),task['classes']) if scenario=='split_task' else None
        accs.append(float(np.mean(m.predict(task['Xte'],mask=mk)==task['yte'])))
    return float(np.mean(accs)), accs

GRID={'finetune':[{}],'joint':[{}],'ewc':[{'lam':l} for l in [1e1,1e2,1e3,1e4,1e5,1e6]],
      'si':[{'c':c} for c in [.01,.1,1,10,100]],'agem':[{}],'er':[{}],
      'hadiya':[{'sleep':s} for s in [0,50,200,800]]}
SCEN=['split_task','split_class','permuted']
if __name__=='__main__':
    only=sys.argv[1].split(',') if len(sys.argv)>1 else SCEN
    pool=Pool(4); out=[]; say=lambda *a:(out.append(' '.join(map(str,a))),print(*a,flush=True))
    for sc in only:
        best={}
        for meth,g in GRID.items():
            if len(g)==1: best[meth]=g[0]; continue
            res=[(np.mean([x[0] for x in pool.map(run,[(sc,meth,P,s,True) for s in (100,101)])]),P) for P in g]
            res.sort(key=lambda x:-x[0]); best[meth]=res[0][1]; say(sc,'tuned',meth,best[meth],'validation %.4f'%res[0][0])
        say('\n%s: mean accuracy over all tasks after the last task, 5 seeds on the official test set (mean +- standard error)'%sc)
        allr={}
        for meth in GRID:
            rs=pool.map(run,[(sc,meth,best[meth],s,False) for s in range(5)]); a=[x[0] for x in rs]; allr[meth]=a
            mu,se=lib.mean_se(a); say('  %-9s %.4f +- %.4f   %s'%(meth,mu,se,json.dumps(best[meth])))
        d=np.array(allr['hadiya'])-np.array(allr['er']); mu,se=lib.mean_se(d); say('  hadiya minus ER: %+.4f (se %.4f)'%(mu,se))
        open('results_%s.txt'%sc,'w').write('\n'.join(out)+'\n'); out.clear()
