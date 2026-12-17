"""Shared harness for the public-benchmark reruns: data loading with checksum checks and a small
numpy multilayer network (ReLU, softmax, Adam) so every method runs in the same code on a CPU."""
import numpy as np, gzip, os, hashlib
HERE=os.path.dirname(os.path.abspath(__file__)); DATA=os.path.join(HERE,'data')
MD5={'mnist-train-images-idx3-ubyte.gz':'f68b3c2dcbeaaa9fbdd348bbdeb94873','mnist-train-labels-idx1-ubyte.gz':'d53e105ee54ea40749a09fcbcd1e9432',
     'mnist-t10k-images-idx3-ubyte.gz':'9fb629c4189551a2d022fa330f9573f3','mnist-t10k-labels-idx1-ubyte.gz':'ec29112dd5afa0611ce80d1b7f02629c',
     'fashion-train-images-idx3-ubyte.gz':'8d4fb7e6c68d591d4c3dfef9ec88bf0d','fashion-train-labels-idx1-ubyte.gz':'25c81989df183df01b3e8a0aad5dffbe',
     'fashion-t10k-images-idx3-ubyte.gz':'bef4ecab320f06d8554ea6380940ec79','fashion-t10k-labels-idx1-ubyte.gz':'bb300cfdad3c16e7a12a480ee83cd310'}
def _read(name):
    p=os.path.join(DATA,name)
    if not os.path.exists(p): raise SystemExit('missing %s: run  bash benchmarks/get_data.sh'%p)
    b=open(p,'rb').read()
    if hashlib.md5(b).hexdigest()!=MD5[name]: raise SystemExit('checksum mismatch for '+name)
    return gzip.decompress(b)
def load(which='mnist'):
    """returns Xtr (60000x784 in [0,1]), ytr, Xte (10000x784), yte"""
    out=[]
    for part in ['train','t10k']:
        im=_read('%s-%s-images-idx3-ubyte.gz'%(which,part)); lb=_read('%s-%s-labels-idx1-ubyte.gz'%(which,part))
        X=np.frombuffer(im,np.uint8,offset=16).reshape(-1,784).astype(np.float32)/255.
        y=np.frombuffer(lb,np.uint8,offset=8).astype(np.int64); out+=[X,y]
    return tuple(out)

class MLP:
    """784-h-h-out network. forward/backward written by hand; Adam optimiser."""
    def __init__(self,sizes,seed=0,lr=1e-3):
        r=np.random.default_rng(seed); self.W=[];self.b=[]
        for a,b in zip(sizes[:-1],sizes[1:]):
            self.W.append((r.standard_normal((a,b))*np.sqrt(2./a)).astype(np.float32)); self.b.append(np.zeros(b,np.float32))
        self.lr=lr; self.t=0; self.m=[np.zeros_like(p) for p in self.params()]; self.v=[np.zeros_like(p) for p in self.params()]
    def params(self): return self.W+self.b
    def set_params(self,ps): n=len(self.W); self.W=[p.copy() for p in ps[:n]]; self.b=[p.copy() for p in ps[n:]]
    def forward(self,X,keep=False):
        hs=[X]; h=X
        for i,(W,b) in enumerate(zip(self.W,self.b)):
            z=h@W+b; h=np.maximum(z,0) if i<len(self.W)-1 else z; hs.append(h)
        if keep: self._hs=hs
        return h
    def features(self,X):
        h=X
        for W,b in zip(self.W[:-1],self.b[:-1]): h=np.maximum(h@W+b,0)
        return h
    def grads(self,X,y,mask=None,sample_w=None):
        """cross-entropy gradients; mask (n x out) limits which outputs are active (task-incremental heads)"""
        z=self.forward(X,keep=True)
        if mask is not None: z=np.where(mask,z,-1e9)
        z=z-z.max(1,keepdims=True); p=np.exp(z); p/=p.sum(1,keepdims=True)
        n=len(X); d=p.copy(); d[np.arange(n),y]-=1
        if sample_w is not None: d*=sample_w[:,None]
        d/=n
        loss=float(-np.mean(np.log(p[np.arange(n),y]+1e-12)))
        return self.backward(d), loss
    def backward(self,d):
        """gradients of the parameters given d = dLoss/dOutput for the last forward(keep=True)"""
        gW=[];gb=[]; hs=self._hs
        for i in range(len(self.W)-1,-1,-1):
            gW.append(hs[i].T@d); gb.append(d.sum(0))
            if i>0: d=(d@self.W[i].T)*(hs[i]>0)
        return gW[::-1]+gb[::-1]
    def step(self,g):
        self.t+=1; ps=self.params()
        for i,(p,gi) in enumerate(zip(ps,g)):
            self.m[i]=.9*self.m[i]+.1*gi; self.v[i]=.999*self.v[i]+.001*gi*gi
            mh=self.m[i]/(1-.9**self.t); vh=self.v[i]/(1-.999**self.t); p-=self.lr*mh/(np.sqrt(vh)+1e-8)
    def predict(self,X,mask=None,bs=2000):
        out=[]
        for i in range(0,len(X),bs):
            z=self.forward(X[i:i+bs])
            if mask is not None: z=np.where(mask[None,:],z,-1e9)
            out.append(z.argmax(1))
        return np.concatenate(out)
    def probs(self,X,bs=2000):
        out=[]
        for i in range(0,len(X),bs):
            z=self.forward(X[i:i+bs]); z=z-z.max(1,keepdims=True); p=np.exp(z); out.append(p/p.sum(1,keepdims=True))
        return np.concatenate(out)

def mean_se(a):
    a=np.asarray(a,float); return a.mean(), (a.std(ddof=1)/np.sqrt(len(a)) if len(a)>1 else 0.)

def stats(a):
    """mean, standard deviation and a 95% confidence interval (t distribution) over seeds"""
    from scipy import stats as st
    a=np.asarray(a,float); n=len(a); m=a.mean(); sd=a.std(ddof=1) if n>1 else 0.
    h=st.t.ppf(.975,n-1)*sd/np.sqrt(n) if n>1 else 0.
    return dict(n=n,mean=m,sd=sd,ci_low=m-h,ci_high=m+h)
def paired_test(a,b):
    """paired comparison over the same seeds: mean difference, its 95% CI, the paired t-test p-value and the
    Wilcoxon signed-rank p-value (no normality assumption)"""
    from scipy import stats as st
    a=np.asarray(a,float); b=np.asarray(b,float); d=a-b; s=stats(d)
    t=st.ttest_rel(a,b).pvalue if np.any(d!=0) else 1.
    try: w=st.wilcoxon(a,b).pvalue if np.any(d!=0) else 1.
    except ValueError: w=float('nan')
    return dict(diff=s['mean'],ci_low=s['ci_low'],ci_high=s['ci_high'],p_t=float(t),p_wilcoxon=float(w))
def write_csv(path,rows):
    import csv
    if not rows: return
    with open(path,'w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
