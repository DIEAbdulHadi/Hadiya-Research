"""Benchmark 6 (open problem 29): piecewise-stationary and drifting Bernoulli bandits, against the strongest
published rule we know of, GLR-klUCB (Besson, Kaufmann, Maillard and Seznec, JMLR 2022), as well as
sliding-window UCB (Garivier and Moulines 2011) and discounted Thompson sampling (Raj and Kalyani 2017).
There is no single shared dataset for this problem; papers use synthetic worlds like these.
Worlds (10 arms, 20,000 rounds): abrupt changes (about every 2,000 rounds), 2 rare changes, slow drift,
no change, and a mixed world (drift plus rare jumps).
Her rules:
  hadiya   (open problem 29) Thompson sampling over a fading memory; when an arm's recent rewards surprise
           her, she lets go of that arm's past only.
  hadiya3  (new, aimed at the gap to GLR-klUCB) her fading Thompson memory, but surprise is felt with GLR's
           likelihood test instead of her window test; tested with a reset of the surprising arm only or of all.
  hadiya2  (new, aimed at the gap problem 29 found on slow drift and no change) two memories per arm, one
           fading fast and one slow; for each arm she trusts whichever memory has been predicting that arm's
           rewards better lately, and keeps the surprise reset.
Tuned on seeds 0-9 (mean regret over all worlds), scored on seeds 10-39 with confidence intervals and paired tests."""
import numpy as np, math, sys, os, json
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
import lib, report
from collections import deque
from multiprocessing import Pool
K,T=10,20000
def world(kind,seed):
    r=np.random.default_rng(seed); mu=np.zeros((T,K)); m=r.uniform(.1,.9,K); ch=set()
    if kind=='abrupt': ch=set(np.flatnonzero(r.random(T)<1/2000))
    if kind in ('rare','mixed'): ch=set(r.choice(np.arange(1000,T),2,replace=False))
    for t in range(T):
        if t in ch: m=r.uniform(.1,.9,K)
        if kind in ('drift','mixed'): m=np.clip(m+r.normal(0,.004,K),.05,.95)
        mu[t]=m
    return mu,r.random((T,K))
def kl(p,q):
    p=np.clip(p,1e-9,1-1e-9); q=np.clip(q,1e-9,1-1e-9); return p*np.log(p/q)+(1-p)*np.log((1-p)/(1-q))
def klucb(mean,n,t):
    """upper confidence bound: largest q with n*kl(mean,q) <= log(t), by bisection, for all arms at once"""
    lo=mean.copy(); hi=np.ones_like(mean); target=np.log(max(t,2))/np.maximum(n,1)
    for _ in range(18):
        mid=(lo+hi)/2; ok=kl(mean,mid)<=target; lo=np.where(ok,mid,lo); hi=np.where(ok,hi,mid)
    return lo
def glr_change(x,delta):
    """Bernoulli GLR test (Besson et al. 2022) on the observations x of one arm since its last restart"""
    n=len(x)
    if n<20: return False
    c=np.cumsum(x); s=np.arange(5,n-4,max(1,n//200)); mu=c[-1]/n
    m1=c[s-1]/s; m2=(c[-1]-c[s-1])/(n-s)
    stat=s*kl(m1,mu)+(n-s)*kl(m2,mu); beta=np.log(3*n**1.5/delta)+2*np.log(1+np.log(n))
    return bool(np.max(stat)>beta)
def run(args):
    pol,p,kind,seed=args; mu,U=world(kind,seed); r=np.random.default_rng(seed+999); reg=0.
    n=np.zeros(K); s=np.zeros(K); hist=[[] for _ in range(K)]; win=deque(); wn=np.zeros(K); ws=np.zeros(K)
    a_,b_=np.ones(K),np.ones(K); dec=2**(-1/p['h']) if 'h' in p else 1.
    fa,fb=np.ones(K),np.ones(K); sa,sb=np.ones(K),np.ones(K); df=2**(-1/p.get('hf',100)); ds=2**(-1/p.get('hs',1e9))
    ef=np.zeros(K); es=np.zeros(K); de=2**(-1/p.get('he',50)); t0=np.zeros(K,int)
    for t in range(T):
        if pol=='glr':
            if r.random()<p['alpha']: a=int(r.integers(K))                       # forced exploration
            elif (n==0).any(): a=int(np.argmin(n))
            else: a=int(np.argmax(klucb(s/n,n,t-t0.min()+1)))
        elif pol=='swucb':
            if (wn==0).any(): a=int(np.argmin(wn))
            else: a=int(np.argmax(ws/wn+np.sqrt(p['c']*math.log(min(t+1,p['W']))/wn)))
        elif pol in ('dts','hadiya','hadiya3'): a=int(np.argmax(r.beta(a_,b_)))
        elif pol=='hadiya2':
            use_f=ef<es; A=np.where(use_f,fa,sa); B=np.where(use_f,fb,sb); a=int(np.argmax(r.beta(A,B)))
        rew=1. if U[t,a]<mu[t,a] else 0.; reg+=mu[t].max()-mu[t,a]
        if pol=='glr':
            n[a]+=1; s[a]+=rew; hist[a].append(rew)
            if t%p['every']==0 and glr_change(np.array(hist[a]),p['delta']):
                n[:]=0; s[:]=0; hist=[[] for _ in range(K)]; t0[:]=t                # global restart, as in GLR-klUCB
        elif pol=='swucb':
            win.append((a,rew)); wn[a]+=1; ws[a]+=rew
            if len(win)>p['W']: oa,orr=win.popleft(); wn[oa]-=1; ws[oa]-=orr
        elif pol in ('dts','hadiya'):
            a_=1+(a_-1)*dec; b_=1+(b_-1)*dec; a_[a]+=rew; b_[a]+=1-rew
            if pol=='hadiya':
                hist[a].append(rew); hh=hist[a]; w=p['w']
                if len(hh)>=w:
                    rec=np.mean(hh[-w:]); rem=(a_[a]-1)/max(1e-9,a_[a]+b_[a]-2)
                    if abs(rec-rem)>p['z']: a_[a]=1+rec*w; b_[a]=1+(1-rec)*w; hist[a]=[]
        elif pol=='hadiya3':     # her fading Thompson memory, with surprise felt by GLR's likelihood test
            a_=1+(a_-1)*dec; b_=1+(b_-1)*dec; a_[a]+=rew; b_[a]+=1-rew; hist[a].append(rew)
            if t%p['every']==0 and glr_change(np.array(hist[a]),p['delta']):
                if p['local']: a_[a]=1.; b_[a]=1.; hist[a]=[]
                else: a_[:]=1.; b_[:]=1.; hist=[[] for _ in range(K)]
        elif pol=='hadiya2':
            pf=fa[a]/(fa[a]+fb[a]); ps=sa[a]/(sa[a]+sb[a])
            ef[a]=ef[a]*de+(rew-pf)**2*(1-de); es[a]=es[a]*de+(rew-ps)**2*(1-de)       # how well each memory predicted
            fa=1+(fa-1)*df; fb=1+(fb-1)*df; sa=1+(sa-1)*ds; sb=1+(sb-1)*ds
            fa[a]+=rew; fb[a]+=1-rew; sa[a]+=rew; sb[a]+=1-rew
            hist[a].append(rew); hh=hist[a]; w=p['w']
            if len(hh)>=w:
                rec=np.mean(hh[-w:]); rem=(sa[a]-1)/max(1e-9,sa[a]+sb[a]-2)
                if abs(rec-rem)>p['z']: sa[a]=fa[a]; sb[a]=fb[a]; hist[a]=[]               # surprise: the slow memory takes the fast one's view
    return reg
KINDS=['abrupt','rare','drift','steady','mixed']
GRID={'dts':[{'h':h} for h in [700,1400,3500,7000]],
      'swucb':[{'W':W,'c':c} for W in [250,500,1000,2000,4000,8000] for c in [.03,.1,.25,.5]],
      'glr':[{'alpha':a,'delta':d,'every':10} for a in [0,.005,.02] for d in [.01,.1,.5]],
      'hadiya':[{'h':h,'w':w,'z':z} for h in [3000,10000,1e9] for w in [15,30] for z in [.15,.25]],
      'hadiya3':[{'h':h,'delta':d,'local':l,'every':10} for h in [1000,3000,10000,1e9] for d in [.01,.1,.5] for l in [0,1]],
      'hadiya2':[{'hf':hf,'hs':hs,'he':he,'w':30,'z':z} for hf in [100,300,1000] for hs in [1e4,1e9] for he in [30,100] for z in [.25,.35]]}
if __name__=='__main__':
    pool=Pool(4); out=[]; say=lambda *a:(out.append(' '.join(map(str,a))),print(*a,flush=True)); best={}
    for pol,g in GRID.items():
        sc=sorted([(np.mean(pool.map(run,[(pol,P,k,s) for k in KINDS for s in range(10)])),P) for P in g],key=lambda x:x[0])
        best[pol]=sc[0][1]; say('tuned',pol,json.dumps(best[pol]),'mean regret %.0f'%sc[0][0])
    say('\nRegret over 20,000 rounds (lower is better), held-out seeds 10-39')
    say('%-8s'%'rule'+''.join('%10s'%k for k in KINDS)+'%9s'%'mean')
    per={}; rows=[]
    for pol in GRID:
        R=np.array(pool.map(run,[(pol,best[pol],k,s) for k in KINDS for s in range(10,40)])).reshape(len(KINDS),30); per[pol]=R
        say('%-8s'%pol+''.join('%10.0f'%R[i].mean() for i in range(len(KINDS)))+'%9.0f'%R.mean())
        for i,k in enumerate(KINDS):
            for j,s in enumerate(range(10,40)): rows.append(dict(rule=pol,world=k,seed=s,regret=float(R[i,j])))
    lib.write_csv('results_per_seed.csv',rows)
    md=['# Benchmark 6: changing bandits, proof tables','']
    for i,k in enumerate(KINDS+['mean']):
        d={pol:(per[pol][i] if k!='mean' else per[pol].mean(0)) for pol in GRID}
        for ours in ('hadiya','hadiya2','hadiya3'):
            md.append(report.report('World: %s, regret (lower is better), compared with %s'%(k,ours),d,ours=ours,higher_better=False,fmt='%.1f'))
    open('results_proof.md','w').write('\n'.join(md)); open('results.txt','w').write('\n'.join(out)+'\n')
