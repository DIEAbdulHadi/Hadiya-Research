"""Stage 1 table for problem 6. Everything is computed from the saved logits in logits/.
Scores (all lower is better except accuracy): ECE with 15 equal-width bins on the top-class confidence (Guo et al. 2017),
negative log-likelihood, Brier score (sum over classes), and accuracy. "Clean" is the unrotated test set; "shifted" is the
mean over the 12 rotations from 15 to 180 degrees. 5 seeds; the ensemble for seed k averages plain networks k, k+5, k+10."""
import os, sys, json, numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); sys.path.insert(0,os.path.join(HERE,'..','..','..','benchmarks'))
import lib
from cal import ANGLES, data
def softmax(z): z=z-z.max(-1,keepdims=True); e=np.exp(z); return e/e.sum(-1,keepdims=True)
def metrics(P,y,bins=15):
    c=P.max(1); pred=P.argmax(1); ok=(pred==y).astype(float); ece=0.
    edges=np.linspace(0,1,bins+1)
    for lo,hi in zip(edges[:-1],edges[1:]):
        m=(c>lo)&(c<=hi)
        if m.any(): ece+=m.mean()*abs(ok[m].mean()-c[m].mean())
    oh=np.eye(P.shape[1])[y]
    return dict(ece=100*ece,nll=float(-np.log(P[np.arange(len(y)),y]+1e-12).mean()),brier=float(((P-oh)**2).sum(1).mean()),acc=100*ok.mean())
def fit_T(z,y):
    """one temperature by log-likelihood on the held-out images: a grid, then golden-section refinement"""
    nll=lambda t:-np.log(softmax(z/t)[np.arange(len(y)),y]+1e-12).mean()
    g=np.exp(np.linspace(np.log(.05),np.log(20),60)); i=int(np.argmin([nll(t) for t in g])); a,b=g[max(i-1,0)],g[min(i+1,len(g)-1)]
    for _ in range(40):
        c,d=b-(b-a)/1.618,a+(b-a)/1.618
        if nll(c)<nll(d): b=d
        else: a=c
    return (a+b)/2
def load(kind,seed):
    f=np.load(os.path.join(HERE,'logits','%s_seed%d.npz'%(kind,seed))); return f['val'].astype(np.float64),f['test'].astype(np.float64)
def predictions():
    """method -> seed -> (probabilities at each angle: angles x N x 10, fitted T or None)"""
    _,_,_,yva,_,_=data(); yva=yva.numpy(); out={}
    for k in range(5):
        V,T=load('plain',k); out.setdefault('plain',{})[k]=softmax(T)
        t=fit_T(V[0],yva); out.setdefault('ts',{})[k]=softmax(T/t)
        out.setdefault('ens',{})[k]=np.mean([softmax(load('plain',s)[1]) for s in (k,k+5,k+10)],0)
        for m in ('ls','focal','mixup'):
            V,T=load(m,k); out.setdefault(m,{})[k]=softmax(T)
            if m=='focal': out.setdefault('focal_ts',{})[k]=softmax(T/fit_T(V[0],yva))
    return out
NAMES={'plain':'Plain cross-entropy','ts':'Temperature scaling (Guo et al. 2017)','ens':'Deep ensemble of 3 (Lakshminarayanan et al. 2017)',
 'ls':'Label smoothing 0.1 (Mueller et al. 2019)','focal':'Focal loss, gamma 3 (Mukhoti et al. 2020)','focal_ts':'Focal loss + temperature scaling (Mukhoti et al. 2020)',
 'mixup':'Mixup, alpha 0.2 (Thulasidasan et al. 2019)'}
def table(pred,names=NAMES,title='# Stage 1: calibration on rotated MNIST'):
    _,_,_,_,_,yt=data(); y=yt.numpy(); M={}
    for m in pred:
        for k,P in pred[m].items(): M.setdefault(m,{})[k]=[metrics(P[a],y) for a in range(len(ANGLES))]
    agg=lambda m,key,sh:[np.mean([M[m][k][a][key] for a in (range(1,len(ANGLES)) if sh else [0])]) for k in sorted(M[m])]
    best={sh:min(M,key=lambda m:np.mean(agg(m,'ece',sh))) for sh in (0,1)}
    md=[title,'','Produced by `python3 report.py`. Mean (SD) over 5 seeds. ECE in %, accuracy in %. Clean: unrotated test images. Shifted: mean over rotations of 15 to 180 degrees. The last two columns compare ECE with the best method in that column (paired t-test).','',
        '| Method | Clean ECE | Clean NLL | Clean Brier | Clean accuracy | Shifted ECE | Shifted NLL | Shifted Brier | Shifted accuracy | Clean ECE against the best | Shifted ECE against the best |','|---|---|---|---|---|---|---|---|---|---|---|']
    for m in sorted(M,key=lambda m:np.mean(agg(m,'ece',1))):
        f=lambda key,sh,d=2:'%.*f (%.*f)'%(d,np.mean(agg(m,key,sh)),d,np.std(agg(m,key,sh),ddof=1))
        cmp=lambda sh:'best' if m==best[sh] else (lambda t:'%+.2f, p %.2g'%(t['diff'],t['p_t']))(lib.paired_test(agg(m,'ece',sh),agg(best[sh],'ece',sh)))
        md.append('| %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |'%(names.get(m,m),f('ece',0),f('nll',0,3),f('brier',0,3),f('acc',0),f('ece',1),f('nll',1,3),f('brier',1,3),f('acc',1),cmp(0),cmp(1)))
    md+=['','## ECE (%) at each angle','','| Method | '+' | '.join('%d°'%a for a in ANGLES)+' |','|---|'+'---|'*len(ANGLES)]
    for m in sorted(M,key=lambda m:np.mean(agg(m,'ece',1))):
        md.append('| %s | '%names.get(m,m)+' | '.join('%.1f'%np.mean([M[m][k][a]['ece'] for k in M[m]]) for a in range(len(ANGLES)))+' |')
    md+=['','## Accuracy (%) at each angle','','| Method | '+' | '.join('%d°'%a for a in ANGLES)+' |','|---|'+'---|'*len(ANGLES)]
    for m in sorted(M,key=lambda m:np.mean(agg(m,'ece',1))):
        md.append('| %s | '%names.get(m,m)+' | '.join('%.1f'%np.mean([M[m][k][a]['acc'] for k in M[m]]) for a in range(len(ANGLES)))+' |')
    return '\n'.join(md),M
if __name__=='__main__':
    md,M=table(predictions()); open(os.path.join(HERE,'results.md'),'w').write(md); print(md)
    json.dump({m:{str(k):v for k,v in d.items()} for m,d in M.items()},open(os.path.join(HERE,'metrics.json'),'w'))
