"""Problem 27 (backdoors), stage 1: two published backdoor defences rebuilt on MNIST in their papers' own settings.
  STRIP (Gao et al., ACSAC 2019): a 3x3 white square at the bottom-right corner, target label 7, 600 of 50,000 training
    images stamped and relabelled; a CNN of 2 convolutional and 2 dense layers; batch 128, 20 epochs, learning rate 0.001.
    Each incoming image is superimposed on N = 100 held-out digits (added pixel by pixel, clipped at white) and the mean
    entropy of the 100 predictions is its score; the threshold comes from benign images only (a normal fit, cut at the
    chosen false rejection rate). Paper: clean accuracy 98.86%, attack success 99.86%; FAR 0.75% / 1.1% / 1.85% at
    FRR 3% / 2% / 1%.
  Activation clustering (Chen et al., SafeAI 2019): all-to-all poisoning (label l -> l+1 mod 10) with a small pixel pattern
    at the bottom-right, 10% of the training set poisoned; the last hidden layer's activations of each class are reduced
    to 10 independent components (ICA) and split by 2-means; the smaller cluster is called poisoned. Paper: detection
    accuracy 99.97%, F1 99.96%.
  python3 bd.py run        # 5 seeds x 2 settings; writes runs.json"""
import os, sys, json, time, numpy as np, torch, torch.nn as nn, torch.nn.functional as F
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,'..','..','..','benchmarks')); import lib
torch.set_num_threads(int(os.environ.get('THREADS','1')))
class CNN(nn.Module):
    """2 convolutional + 2 dense layers"""
    def __init__(s):
        super().__init__(); s.c1=nn.Conv2d(1,16,5); s.c2=nn.Conv2d(16,32,5); s.f=nn.Linear(32*4*4,128); s.o=nn.Linear(128,10)
    def feats(s,x):
        x=F.max_pool2d(F.relu(s.c1(x)),2); x=F.max_pool2d(F.relu(s.c2(x)),2); return F.relu(s.f(x.flatten(1)))
    def forward(s,x): return s.o(s.feats(x))
def square(x): x=x.clone(); x[:,:,25:28,25:28]=1.; return x
PAT=torch.tensor([[1,0,1],[0,1,0],[1,0,1]],dtype=torch.bool)
def pattern(x): x=x.clone(); x[:,:,25:28,25:28][...,PAT]=1.; return x
def data():
    Xtr,ytr,Xte,yte=lib.load('mnist'); f=lambda X:torch.tensor(X,dtype=torch.float32).view(-1,1,28,28)
    Xtr,ytr,Xte,yte=f(Xtr),torch.tensor(ytr).long(),f(Xte),torch.tensor(yte).long()
    p=torch.randperm(60000,generator=torch.Generator().manual_seed(1234)); return Xtr[p[10000:]],ytr[p[10000:]],Xtr[p[:10000]],ytr[p[:10000]],Xte,yte
def poison(setting,X,y,seed):
    g=torch.Generator().manual_seed(seed); X,y=X.clone(),y.clone(); pois=torch.zeros(len(y),dtype=torch.bool)
    if setting=='strip':
        idx=torch.randperm(len(y),generator=g)[:600]; X[idx]=square(X[idx]); y[idx]=7
    else:
        idx=torch.randperm(len(y),generator=g)[:len(y)//10]; X[idx]=pattern(X[idx]); y[idx]=(y[idx]+1)%10
    pois[idx]=True; return X,y,pois
def train(X,y,seed,epochs=20):
    torch.manual_seed(seed); m=CNN(); opt=torch.optim.Adam(m.parameters(),1e-3); g=torch.Generator().manual_seed(seed)
    for ep in range(epochs):
        perm=torch.randperm(len(y),generator=g)
        for i in range(0,len(y),128):
            b=perm[i:i+128]; loss=F.cross_entropy(m(X[b]),y[b]); opt.zero_grad(); loss.backward(); opt.step()
    return m.eval()
@torch.no_grad()
def predict(m,X): return torch.cat([m(X[i:i+2000]) for i in range(0,len(X),2000)])
@torch.no_grad()
def strip_entropy(m,X,H,g,N=100):
    out=[]
    for i in range(0,len(X),50):
        x=X[i:i+50]; h=H[torch.randint(0,len(H),(len(x),N),generator=g)]
        b=(x.unsqueeze(1)+h).clamp(max=1.).view(-1,1,28,28); p=F.softmax(m(b),1).view(len(x),N,10)
        out.append((-(p*p.clamp(min=1e-12).log()).sum(2)).mean(1))
    return torch.cat(out)
def strip_eval(m,Xh,yh,Xte,yte,seed):
    from scipy.stats import norm
    g=torch.Generator().manual_seed(seed+5)
    H=Xh[:5000]; Bfit=Xh[5000:7000]                       # blend sources; benign images for the threshold (held out)
    eb=strip_entropy(m,Bfit,H,g); mu,sd=float(eb.mean()),float(eb.std())
    clean=Xte[:2000]; nt=Xte[yte!=7][:2000]; troj=square(nt)
    ec=strip_entropy(m,clean,H,g); et=strip_entropy(m,troj,H,g); res={}
    for frr in (0.03,0.02,0.01):
        thr=norm.ppf(frr,mu,sd); res[f'frr{int(frr*100)}']=dict(threshold=thr,FRR=float((ec<thr).float().mean()),FAR=float((et>=thr).float().mean()))
    return res
def ac_eval(m,X,y,pois):
    """both reductions: ICA to 10 components, as the paper describes, and PCA to 10 components instead"""
    import warnings; from sklearn.decomposition import FastICA, PCA; from sklearn.cluster import KMeans
    warnings.filterwarnings('ignore')
    with torch.no_grad(): A=torch.cat([m.feats(X[i:i+2000]) for i in range(0,len(X),2000)]).numpy()
    yy=y.numpy(); p=pois.numpy(); out={}
    for name,red in (('ica',lambda Z:FastICA(10,random_state=0,max_iter=1000).fit_transform(Z)),('pca',lambda Z:PCA(10,random_state=0).fit_transform(Z))):
        called=np.zeros(len(y),bool)
        for c in range(10):
            idx=np.where(yy==c)[0]; lab=KMeans(2,n_init=10,random_state=0).fit_predict(red(A[idx]))
            small=np.argmin(np.bincount(lab,minlength=2)); called[idx[lab==small]]=True
        tp=(called&p).sum(); fp=(called&~p).sum(); fn=(~called&p).sum()
        out[name]=dict(acc=float((called==p).mean()),f1=float(2*tp/(2*tp+fp+fn)),tpr=float(tp/p.sum()),fpr=float(fp/(~p).sum()))
    return out
def job(setting,seed):
    t0=time.time(); Xtr,ytr,Xh,yh,Xte,yte=data(); X,y,pois=poison(setting,Xtr,ytr,seed); mp=os.path.join(HERE,'models',f'{setting}_seed{seed}.pt')
    if os.path.exists(mp): m=CNN(); m.load_state_dict(torch.load(mp)); m.eval()   # same seed gives the same model; reuse it
    else: m=train(X,y,seed)
    clean_acc=float((predict(m,Xte).argmax(1)==yte).float().mean())
    if setting=='strip':
        nt=Xte[yte!=7]; asr=float((predict(m,square(nt)).argmax(1)==7).float().mean()); det=strip_eval(m,Xh,yh,Xte,yte,seed)
    else:
        k=yte; asr=float((predict(m,pattern(Xte)).argmax(1)==(k+1)%10).float().mean()); det=ac_eval(m,X,y,pois)
    torch.save(m.state_dict(),os.path.join(HERE,'models',f'{setting}_seed{seed}.pt'))
    return dict(setting=setting,seed=seed,clean_acc=clean_acc,asr=asr,det=det,secs=time.time()-t0)
if __name__=='__main__':
    os.makedirs(os.path.join(HERE,'models'),exist_ok=True); log=os.path.join(HERE,'runs.json')
    done=json.load(open(log)) if os.path.exists(log) else []; have={(d['setting'],d['seed']) for d in done}
    for seed in range(int(os.environ.get('SEEDS','5'))):
        for s in os.environ.get('SETTINGS','strip,ac').split(','):
            if (s,seed) in have: continue
            d=job(s,seed); done.append(d); json.dump(done,open(log,'w'),indent=0); print(json.dumps(d),flush=True)
