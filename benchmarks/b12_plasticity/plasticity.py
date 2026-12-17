"""Benchmark 12 (open problem 2): loss of plasticity on Online Permuted MNIST (Dohare et al., Nature 2024).
A network meets one pixel-permuted MNIST task after another, sees each task's images once, and must learn
each new task as well as it learned the first ones. Plain training slowly loses that ability.
Measure (as in the paper): online accuracy on each task (share of that task's images classified right
while it is being learned), averaged over blocks of tasks. Plasticity = mean online accuracy over the last
20% of tasks. Second number: stability = accuracy on the first 10 tasks after the whole life.
Network 784-256-256-10, ReLU, plain SGD with step size 0.1 for every method, minibatch 16, 6,000 images per
task (a scaled-down version of the paper's 60,000 so it runs on a CPU), 300 tasks, 5 test seeds.
Methods
  bp          plain backpropagation (SGD)
  l2          SGD with weight decay
  snp         Shrink and Perturb (Ash and Adams 2020): every step w <- (1-shrink) w + noise
  cbp         continual backpropagation (Dohare et al. 2024): replace a few mature, least-useful hidden units
  sleep_only  her way in open problem 2: no protection by day; each night she rehearses kept moments
  hadiya      her way with the sleep of research 003/010 (repair at night): each night she rehearses kept
              moments, renews hidden units that went silent or barely mattered that day, and scales her
              weights down a little (synaptic homeostasis, Tononi and Cirelli). All known mechanisms, combined.
Settings for every method are chosen on a separate validation life (seed 100), never on the test seeds."""
import numpy as np, sys, os, json
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
import lib
Xtr,ytr,Xte,yte=lib.load('mnist')
H=256; PER=6000; BS=16
class Net:
    def __init__(self,r):
        self.r=r; self.W=[self.init(784,H),self.init(H,H),self.init(H,10)]; self.b=[np.zeros(H,np.float32),np.zeros(H,np.float32),np.zeros(10,np.float32)]
        self.util=[np.zeros(H),np.zeros(H)]; self.age=[np.zeros(H),np.zeros(H)]; self.fire=[np.zeros(H),np.zeros(H)]; self.acc_rep=[0.,0.]
    def init(self,a,b): return (self.r.standard_normal((a,b))*np.sqrt(2./a)).astype(np.float32)
    def fwd(self,X):
        h1=np.maximum(X@self.W[0]+self.b[0],0); h2=np.maximum(h1@self.W[1]+self.b[1],0); return h1,h2,h2@self.W[2]+self.b[2]
    def step(self,X,y,lr,wd=0.):
        h1,h2,z=self.fwd(X); p=np.exp(z-z.max(1,keepdims=True)); p/=p.sum(1,keepdims=True); n=len(y)
        correct=(p.argmax(1)==y).sum(); d=p; d[np.arange(n),y]-=1; d/=n
        g2=h2.T@d; d2=(d@self.W[2].T)*(h2>0); g1=h1.T@d2; d1=(d2@self.W[1].T)*(h1>0); g0=X.T@d1
        for W,g in zip(self.W,[g0,g1,g2]): W-=lr*(g+wd*W)
        for b,g in zip(self.b,[d1.sum(0),d2.sum(0),d.sum(0)]): b-=lr*g
        for k,h in enumerate([h1,h2]):
            self.fire[k]+= (h>0).mean(0)
            contrib=np.abs(h).mean(0)*np.abs(self.W[k+1]).sum(1); self.util[k]=.99*self.util[k]+.01*contrib; self.age[k]+=1
        return correct
    def replace(self,k,units):
        if len(units)==0: return
        self.W[k][:,units]=self.init(self.W[k].shape[0],len(units)); self.b[k][units]=0; self.W[k+1][units,:]=0
        self.util[k][units]=0; self.age[k][units]=0
    def acc(self,X,y): return float((self.fwd(X)[2].argmax(1)==y).mean())
def perm_task(r): return r.permutation(784)
def life(method,P,seed,T=300,store_per_task=20,budget=2000):
    r=np.random.default_rng(seed); net=Net(np.random.default_rng(seed+1)); perms=[perm_task(r) for _ in range(T)]
    online=[]; store_X=[]; store_y=[]; lr=P.get('lr',0.01)
    for t,pm in enumerate(perms):
        idx=r.choice(60000,PER,replace=False); X=Xtr[idx][:,pm]; y=ytr[idx]; right=0
        net.fire=[np.zeros(H),np.zeros(H)]; steps=0
        for i in range(0,PER,BS):
            right+=net.step(X[i:i+BS],y[i:i+BS],lr,P.get('wd',0.)); steps+=1
            if method=='snp':
                for W in net.W: W*= (1-P['shrink']); W+= (P['noise']*net.r.standard_normal(W.shape)).astype(np.float32)
            if method=='cbp':
                for k in (0,1):
                    net.acc_rep[k]+=P['rate']*H; nrep=int(net.acc_rep[k])
                    if nrep>0:
                        net.acc_rep[k]-=nrep; mature=np.where(net.age[k]>P['maturity'])[0]
                        if len(mature): net.replace(k,mature[np.argsort(net.util[k][mature])[:nrep]])
        online.append(right/PER)
        if method in ('sleep_only','hadiya'):
            keep=r.choice(PER,store_per_task,replace=False); store_X.append(X[keep]); store_y.append(y[keep])
            SX=np.concatenate(store_X)[-budget:]; Sy=np.concatenate(store_y)[-budget:]
            if method=='hadiya':
                for k in (0,1):
                    fr=net.fire[k]/steps; silent=np.where(fr<P['silent'])[0]
                    low=np.argsort(net.util[k])[:int(P['renew']*H)]
                    net.replace(k,np.unique(np.r_[silent,low]))
                for W in net.W[:2]: W*= (1-P['down'])
            o=r.permutation(len(Sy))[:P['night']*BS]
            for i in range(0,len(o),BS): net.step(SX[o[i:i+BS]],Sy[o[i:i+BS]],lr)
    first=[net.acc(Xte[:2000][:,pm],yte[:2000]) for pm in perms[:10]]
    online=np.array(online); return dict(plasticity=float(online[-T//5:].mean()),early=float(online[:T//5].mean()),stability=float(np.mean(first)),curve=online.tolist())
GRID={'bp':[{'lr':0.1}],
      'l2':[{'lr':0.1,'wd':w} for w in [1e-4,1e-3,1e-2]],
      'snp':[{'lr':0.1,'shrink':sh,'noise':n} for sh in [1e-5,1e-4] for n in [1e-4,1e-3]],
      'cbp':[{'lr':0.1,'rate':ra,'maturity':100} for ra in [1e-5,1e-4,1e-3]],
      'sleep_only':[{'lr':0.1,'night':n} for n in [25,100]],
      'hadiya':[{'lr':0.1,'night':n,'silent':0.01,'renew':rn,'down':dn} for n in [25,100] for rn in [0.0,0.02] for dn in [0.0,0.02]]}
def job(a):
    m,P,seed=a; return m,str(P),seed,life(m,P,seed)
if __name__=='__main__':
    import report
    from multiprocessing import Pool
    os.chdir(os.path.dirname(os.path.abspath(__file__))); pool=Pool(4)
    val=pool.map(job,[(m,P,100) for m,g in GRID.items() for P in g]); chosen={}; vlines=['## Settings chosen on the validation life (seed 100)','','| Method | Setting | Plasticity (last 20%) | Stability (first 10 tasks) |','|---|---|---|---|']
    for m,ps,seed,res in val:
        vlines.append('| %s | `%s` | %.4f | %.4f |'%(m,ps,res['plasticity'],res['stability']))
        if m not in chosen or res['plasticity']>chosen[m][1]: chosen[m]=(ps,res['plasticity'])
    print('\n'.join(vlines),flush=True)
    test=pool.map(job,[(m,eval(chosen[m][0]),s) for m in GRID for s in range(5)])
    per={k:{m:[r[3][k] for r in sorted([x for x in test if x[0]==m],key=lambda x:x[2])] for m in GRID} for k in ('plasticity','stability','early')}
    curves={m:np.mean([r[3]['curve'] for r in test if r[0]==m],0).round(4).tolist() for m in GRID}
    md=['# Benchmark 12: loss of plasticity on Online Permuted MNIST, proof tables','',
        '300 tasks, 6,000 images each seen once, SGD step size 0.1, 5 test seeds (0-4). Plasticity = mean online accuracy over the last 60 tasks. Settings chosen on seed 100 (table at the end).','',
        report.report('Plasticity: online accuracy over the last 20% of tasks (higher is better)',per['plasticity']),
        report.report('Stability: accuracy on the first 10 tasks after the whole life (higher is better)',per['stability']),
        'Online accuracy over the first 20% of tasks: '+', '.join('%s %.4f'%(m,np.mean(v)) for m,v in per['early'].items()),'',
        'Chosen settings: '+'; '.join('%s `%s`'%(m,c[0]) for m,c in chosen.items()),'','\n'.join(vlines)]
    open('results_proof.md','w').write('\n'.join(md)+'\n'); json.dump(curves,open('curves.json','w'))
    rows=[]
    for k in per: rows+=report.raw_rows(per[k],range(5),{'metric':k})
    lib.write_csv('results_per_seed.csv',rows); print('\n'.join(md))
