"""Problem 27 (backdoors), stages 2 and 3: catching triggered images at test time, in STRIP's setting (stage 1).
The defender never sees a triggered image. Thresholds come from 2,000 held-out benign images only (cut at the false
rejection rate, FRR). Scores, higher = more suspicious:
  entropy      STRIP's score (minus the mean entropy of 100 superimposed copies); stage 1's baseline, here with the
               same empirical threshold as the others, and also with STRIP's normal fit
  stability    my score: the share of the 100 superimposed copies whose answer stays the same as the image's own answer
  both         my score: the mean of the two, each standardized on the benign images
  memory (stage 3, Hadiya): the share of the image's 10 nearest held-out clean images (in pixels) whose label differs
               from the network's answer. A triggered 3 still looks like a 3, but the network says 7.
               Stage 3 score = stage 2 score (standardized) + w x memory.
Choices (stage 2 score; stage 3 weight w) are made on a validation backdoor with a different trigger (a 4x4 checkerboard
at the top left, target 2, model seed 100), by false acceptance at FRR 2%. Test: the five STRIP models of stage 1.
  python3 s2.py      # writes runs.json; then python3 report.py"""
import os, sys, json, time, numpy as np, torch, torch.nn.functional as F
HERE=os.path.dirname(os.path.abspath(__file__)); S1=os.path.join(HERE,'..','stage1-state-of-the-art'); sys.path.insert(0,S1)
import bd
torch.set_num_threads(int(os.environ.get('THREADS','1')))
CB=torch.tensor([[1,0,1,0],[0,1,0,1],[1,0,1,0],[0,1,0,1]],dtype=torch.bool)
def checker(x): x=x.clone(); x[:,:,1:5,1:5][...,CB]=1.; x[:,:,1:5,1:5][...,~CB]=0.; return x
@torch.no_grad()
def blend_scores(m,X,H,g,N=100):
    ent,stab=[],[]
    for i in range(0,len(X),50):
        x=X[i:i+50]; own=m(x).argmax(1); h=H[torch.randint(0,len(H),(len(x),N),generator=g)]
        b=(x.unsqueeze(1)+h).clamp(max=1.).view(-1,1,28,28); lo=m(b).view(len(x),N,10); p=F.softmax(lo,2)
        ent.append((-(p*p.clamp(min=1e-12).log()).sum(2)).mean(1)); stab.append((lo.argmax(2)==own.unsqueeze(1)).float().mean(1))
    return -torch.cat(ent),torch.cat(stab)
@torch.no_grad()
def memory(m,X,M,My,k=10):
    pred=bd.predict(m,X).argmax(1); Xf=X.view(len(X),-1); Mf=M.view(len(M),-1); mm=(Mf*Mf).sum(1); out=[]
    for i in range(0,len(X),500):
        d=(Xf[i:i+500]*Xf[i:i+500]).sum(1,keepdim=True)-2*Xf[i:i+500]@Mf.T+mm; nn_=d.topk(k,largest=False).indices
        out.append((My[nn_]!=pred[i:i+500].unsqueeze(1)).float().mean(1))
    return torch.cat(out)
def evaluate(m,trig,target,seed):
    Xtr,ytr,Xh,yh,Xte,yte=bd.data(); g=torch.Generator().manual_seed(seed+5)
    H=Xh[:5000]; Hy=yh[:5000]; B=Xh[5000:7000]; clean=Xte[:2000]; troj=trig(Xte[yte!=target][:2000])
    S={}
    for name,X in (('benign',B),('clean',clean),('troj',troj)):
        e,s=blend_scores(m,X,H,g); S[name]=dict(entropy=e,stability=s,memory=memory(m,X,H,Hy))
    return S
def rates(S,score,frr):
    thr=torch.quantile(S['benign'][score],1-frr); return float((S['clean'][score]>thr).float().mean()),float((S['troj'][score]<=thr).float().mean())
def add_scores(S,w):
    mu={k:float(S['benign'][k].mean()) for k in ('entropy','stability')}; sd={k:float(S['benign'][k].std()) for k in ('entropy','stability')}
    for part in S.values():
        z={k:(part[k]-mu[k])/sd[k] for k in mu}; part['both']=(z['entropy']+z['stability'])/2
        for base in ('entropy','stability','both'):
            zb=part[base] if base=='both' else z[base]
            for ww in w: part[f'{base}+mem{ww}']=zb+ww*part['memory']
def strip_normal(S,frr):
    from scipy.stats import norm
    e=-S['benign']['entropy']; thr=norm.ppf(frr,float(e.mean()),float(e.std()))
    return float((-S['clean']['entropy']<thr).float().mean()),float((-S['troj']['entropy']>=thr).float().mean())
W=(0.5,1,2,4)
def summarize(S):
    add_scores(S,W); keys=[k for k in S['benign'] if k!='memory']; out={}
    for frr in (0.01,0.02,0.03):
        out[f'frr{int(frr*100)}']={k:dict(zip(('FRR','FAR'),rates(S,k,frr))) for k in keys}
        out[f'frr{int(frr*100)}']['strip_normal']=dict(zip(('FRR','FAR'),strip_normal(S,frr)))
    return out
if __name__=='__main__':
    log=os.path.join(HERE,'runs.json'); res=json.load(open(log)) if os.path.exists(log) else {}
    if 'val' not in res:
        t=time.time(); Xtr,ytr,Xh,yh,Xte,yte=bd.data(); g=torch.Generator().manual_seed(100)
        X,y=Xtr.clone(),ytr.clone(); idx=torch.randperm(len(y),generator=g)[:600]; X[idx]=checker(X[idx]); y[idx]=2
        m=bd.train(X,y,100); asr=float((bd.predict(m,checker(Xte[yte!=2])).argmax(1)==2).float().mean())
        res['val']=dict(asr=asr,clean_acc=float((bd.predict(m,Xte).argmax(1)==yte).float().mean()),**summarize(evaluate(m,checker,2,100)),secs=time.time()-t)
        json.dump(res,open(log,'w'),indent=0); print('val done',round(time.time()-t),flush=True)
    for seed in range(int(os.environ.get('SEEDS','5'))):
        if f'test{seed}' in res: continue
        m=bd.CNN(); m.load_state_dict(torch.load(os.path.join(S1,'models',f'strip_seed{seed}.pt'))); m.eval()
        res[f'test{seed}']=summarize(evaluate(m,bd.square,7,seed)); json.dump(res,open(log,'w'),indent=0); print('test',seed,flush=True)
