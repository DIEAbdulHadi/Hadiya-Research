"""Open problem 30: keeping clocks in step across machines.
8 machines; machine 0 is the reference. Each other clock drifts (rate in ppm, slow random walk,
and in some worlds sudden rate jumps, as after a temperature change). Probes cross a network
with queueing that comes and goes in bursts, plus a small fixed path asymmetry nobody can see.
Each method estimates every machine's offset from the reference; error is measured every round.
Units: time in seconds, offsets and delays in microseconds."""
import numpy as np, sys, os, itertools
from collections import deque
from multiprocessing import Pool

N=8; ROUNDS=1800; DT=2.0
KID={'calm':0,'busy':1,'shocks':2,'mix':3}
EDGES=[(0,i) for i in range(1,N)]+[(i,i%(N-1)+1) for i in range(1,N)]   # star to reference + ring

def make_world(seed, kind):
    r=np.random.default_rng(seed*7919+KID[kind]*101)
    shocks={'calm':0,'busy':0,'shocks':1,'mix':1}[kind]
    busyfrac={'calm':.1,'busy':.5,'shocks':.1,'mix':.4}[kind]
    rate=np.r_[0,r.uniform(-50,50,N-1)]          # ppm = us per second
    theta=np.r_[0,r.uniform(-5000,5000,N-1)]     # us
    T=ROUNDS*DT; th=np.zeros((ROUNDS+1,N)); th[0]=theta
    # integrate within a round on a fine grid of 0.5 s so the probe times see the true offsets
    for k in range(ROUNDS):
        rate[1:]+=r.normal(0,.02,N-1)            # slow wander
        if shocks:
            jump=r.random(N-1)<DT/900                 # about one jump per 15 minutes per machine
            rate[1:]+=jump*r.choice([-1,1],N-1)*r.uniform(5,20,N-1)
        theta=theta+rate*DT; th[k+1]=theta
    asym={e:r.uniform(-4,4) for e in EDGES}       # fixed hidden asymmetry (us)
    # load state per round: markov on/off
    busy=np.zeros(ROUNDS,bool); s=False
    for k in range(ROUNDS):
        p_on=busyfrac/30; p_off=(1-busyfrac)/30
        s = (r.random()>p_off) if s else (r.random()<p_on); busy[k]=s
    return dict(th=th,asym=asym,busy=busy,r=np.random.default_rng(seed*31+7+KID[kind]*977))

def delay(r,busy):
    q=r.exponential(150 if busy else 4)
    if r.random()<.01: q+=r.exponential(2000)    # rare long stalls
    return 20+q

def offset_at(th,k,frac,i):
    return th[k,i]+(th[k+1,i]-th[k,i])*frac

def probes(w,k):
    """one probe each way per edge in round k; returns list of (edge, x_local, offset_sample, rtt)"""
    r=w['r']; out=[]; th=w['th']
    for e in EDGES:
        i,j=e; f=r.uniform(.05,.6)
        a=w['asym'][e]; d1=delay(r,w['busy'][k])+a; d2=delay(r,w['busy'][k])-a; proc=r.uniform(5,30)
        t1=k*DT+f; ti=lambda t:t+offset_at(th,k,(t-k*DT)/DT,i)*1e-6; tj=lambda t:t+offset_at(th,k,(t-k*DT)/DT,j)*1e-6
        t2=t1+d1*1e-6; t3=t2+proc*1e-6; t4=t3+d2*1e-6
        T1,T2,T3,T4=ti(t1),tj(t2),tj(t3),ti(t4)
        off=((T2-T1)+(T3-T4))/2*1e6; rtt=((T4-T1)-(T3-T2))*1e6
        out.append((e,T4,off,rtt))
    return out

# ---------------- estimators of one edge's offset (theta_j - theta_i) over local time x ------------
class Last:
    def __init__(s,P): s.v=None
    def add(s,x,y,rtt): s.v=y
    def predict(s,x): return (s.v,1e4) if s.v is not None else (None,None)

class NTP:
    """NTP-style: clock filter picks the lowest-delay sample of the last 8; frequency from the change
    between successive filtered offsets, smoothed (a frequency-locked loop)."""
    def __init__(s,P): s.buf=deque(maxlen=8); s.last=None; s.rate=0.; s.a=P.get('a',.1); s.n=0
    def add(s,x,y,rtt):
        s.buf.append((rtt,x,y)); s.n+=1
        if s.n%4: return
        rr,xx,yy=min(s.buf)
        if s.last is not None and xx>s.last[0]+1:
            s.rate+=s.a*((yy-s.last[1])/(xx-s.last[0])-s.rate)
        s.last=(xx,yy)
    def predict(s,x):
        if s.last is None: return None,None
        return s.last[1]+s.rate*(x-s.last[0]), 50.

class Huygens:
    """After Geng et al. (NSDI 2018), simplified: keep the purest probes (lowest delay) in a window,
    fit offset and rate by least squares, and (in the mesh) make the whole network agree."""
    def __init__(s,P): s.W=P.get('W',64); s.q=P.get('q',.2); s.buf=deque(maxlen=s.W); s.fit=None; s.n=0
    def add(s,x,y,rtt):
        s.buf.append((x,y,rtt)); s.n+=1
        if len(s.buf)<6: return
        a=np.array(s.buf); keep=a[:,2]<=np.quantile(a[:,2],s.q)+1e-9
        X=a[keep,0]; Y=a[keep,1]
        if len(X)<3: return
        x0=X.mean(); A=np.vstack([np.ones_like(X),X-x0]).T; b,res,_,_=np.linalg.lstsq(A,Y,rcond=None)
        v=float(np.mean((Y-A@b)**2))/len(X)+.5
        s.fit=(x0,b[0],b[1],v)
    def predict(s,x):
        if s.fit is None: return None,None
        x0,b0,b1,v=s.fit; return b0+b1*(x-x0), v

class Hadiya:
    """Her rule: every exchange is remembered, weighted by how quiet it was (a calm, fast exchange is
    trusted more) and fading with time lived. When quiet exchanges keep disagreeing with what she
    expects, she is surprised and lets go of most of that edge's past."""
    def __init__(s,P):
        s.lam=2**(-1/P.get('H',60)); s.sc=P.get('s',10.); s.z=P.get('z',6.); s.k=P.get('k',3)
        s.S=np.zeros(6); s.c=None; s.rmin=None; s.err=5.; s.streak=0
    def _shift(s,c):
        S0,Sx,Sy,Sxx,Sxy,Syy=s.S; d=c-s.c
        s.S=np.array([S0,Sx-d*S0,Sy,Sxx-2*d*Sx+d*d*S0,Sxy-d*Sy,Syy]); s.c=c
    def _coef(s):
        S0,Sx,Sy,Sxx,Sxy,Syy=s.S
        if S0<=0: return None
        den=S0*Sxx-Sx*Sx
        if den<=1e-12*max(1,S0*Sxx): return Sy/S0,0.
        b1=(S0*Sxy-Sx*Sy)/den; b0=(Sy-b1*Sx)/S0; return b0,b1
    def add(s,x,y,rtt):
        if s.c is None: s.c=x
        if x-s.c>200: s._shift(x)
        s.rmin=rtt if s.rmin is None else min(rtt, s.rmin+0.02)   # slowly forget the floor
        quiet=rtt<s.rmin+s.sc
        cf=s._coef()
        if cf is not None and quiet and s.S[0]>3:
            e=abs(y-(cf[0]+cf[1]*(x-s.c)))
            if e>s.z*s.err: s.streak+=1
            else: s.streak=0; s.err+=.05*(e-s.err); s.err=max(s.err,.5)
            if s.streak>=s.k: s.S*=.02; s.streak=0          # surprise: let go of this edge's past
        w=np.exp(-(rtt-s.rmin)/s.sc); X=x-s.c
        s.S=s.S*s.lam+w*np.array([1,X,y,X*X,X*y,y*y])
    def predict(s,x):
        cf=s._coef()
        if cf is None: return None,None
        b0,b1=cf; S0,Sx,Sy,Sxx,Sxy,Syy=s.S
        rss=max(Syy-b0*Sy-b1*Sxy,0); neff=max(S0,1e-3); v=rss/neff/neff+.5/neff+.2
        return b0+b1*(x-s.c), v

METHODS={'ntp_last':(Last,False),'ntp':(NTP,False),'huygens_direct':(Huygens,False),'huygens':(Huygens,True),
         'hadiya_direct':(Hadiya,False),'hadiya':(Hadiya,True)}

def solve(ests,x,mesh):
    """offsets of machines 1..N-1 from the reference at local time x"""
    if not mesh:
        out=np.full(N-1,np.nan)
        for i in range(1,N):
            v,_=ests[(0,i)].predict(x); out[i-1]=v if v is not None else 0
        return out
    rows=[];ys=[];ws=[]
    for e in EDGES:
        v,var=ests[e].predict(x)
        if v is None: continue
        i,j=e; a=np.zeros(N-1)
        if j>0: a[j-1]+=1
        if i>0: a[i-1]-=1
        rows.append(a); ys.append(v); ws.append(1/max(var,1e-3))
    if not rows: return np.zeros(N-1)
    A=np.array(rows); y=np.array(ys); w=np.sqrt(np.array(ws))
    return np.linalg.lstsq(A*w[:,None],y*w,rcond=None)[0]

def run(args):
    seed,kind,name,P=args
    cls,mesh=METHODS[name]; w=make_world(seed,kind); ests={e:cls(P) for e in EDGES}; errs=[]
    for k in range(ROUNDS):
        for e,x,y,rtt in probes(w,k): ests[e].add(x,y,rtt)
        if k<60: continue                                         # two minutes to settle
        x=(k+1)*DT; est=solve(ests,x,mesh); true=w['th'][k+1,1:]-w['th'][k+1,0]
        errs.append(np.abs(est-true))
    E=np.concatenate(errs); return float(np.median(E)), float(np.quantile(E,.99))

KINDS=['calm','busy','shocks','mix']
GRIDS={'ntp_last':[{}],'ntp':[{'a':a} for a in [.02,.05,.1,.2,.4,.8]],
 'huygens_direct':[{'W':W,'q':q} for W in [16,32,64,128,256] for q in [.05,.1,.2,.4]],
 'huygens':[{'W':W,'q':q} for W in [16,32,64,128,256] for q in [.05,.1,.2,.4]],
 'hadiya_direct':[{'H':H,'s':s,'z':z} for H in [5,10,20,40,80] for s in [3,10,30] for z in [4,8]],
 'hadiya':[{'H':H,'s':s,'z':z} for H in [5,10,20,40,80] for s in [3,10,30] for z in [4,8]]}

def score(res):  # tuning target: mean over worlds of log p99 (rare large errors are what break systems)
    return float(np.mean([np.log(r[1]) for r in res]))

if __name__=='__main__':
    tune=range(0,5); test=range(10,40); pool=Pool(4); out=[]
    say=lambda *a:(out.append(' '.join(map(str,a))),print(*a,flush=True))
    best={}
    for name,grid in GRIDS.items():
        cand=[]
        for P in grid:
            res=pool.map(run,[(s,k,name,P) for s in tune for k in KINDS]); cand.append((score(res),P))
        cand.sort(key=lambda c:c[0]); best[name]=cand[0][1]; say('tuned',name,best[name],'score %.3f'%cand[0][0])
    say('\nHeld-out seeds 10-39: median | 99th percentile error (microseconds)')
    say('%-16s'%'method'+''.join('%22s'%k for k in KINDS)+'%14s'%'mean p99')
    allres={}
    for name in GRIDS:
        res=pool.map(run,[(s,k,name,best[name]) for s in test for k in KINDS])
        R=np.array(res).reshape(len(test),len(KINDS),2); allres[name]=R
        say('%-16s'%name+''.join('%12.2f |%8.1f'%(np.mean(R[:,i,0]),np.mean(R[:,i,1])) for i in range(len(KINDS)))+'%14.1f'%np.mean(R[:,:,1]))
    for a,b in [('hadiya','huygens'),('hadiya_direct','huygens_direct'),('hadiya_direct','ntp')]:
        d=allres[a][:,:,1]-allres[b][:,:,1]
        say('p99 %s minus %s: '%(a,b)+', '.join('%s %+.1f (se %.1f)'%(k,d[:,i].mean(),d[:,i].std(ddof=1)/np.sqrt(len(test))) for i,k in enumerate(KINDS)))
        d=allres[a][:,:,0]-allres[b][:,:,0]
        say('median %s minus %s: '%(a,b)+', '.join('%s %+.2f (se %.2f)'%(k,d[:,i].mean(),d[:,i].std(ddof=1)/np.sqrt(len(test))) for i,k in enumerate(KINDS)))
    open(sys.argv[1] if len(sys.argv)>1 else 'results.txt','w').write('\n'.join(out)+'\n')
