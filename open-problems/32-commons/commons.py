"""Open problem 32: agents sharing a resource without ruining it (the tragedy of the commons).
10 agents harvest a stock that regrows (logistic). 6 agents follow the rule under test; 4 are of one
kind: more of the same rule (no defectors), always greedy, sneaky (greedy now and then), or adaptive
(greedy until fines make it unprofitable, then fair for a while, then tries again), or a learner
(tries one, two or three fair shares and keeps whatever pays best after fines).
Each agent sees every other agent's harvest only through its own noisy eyes. An agent may pay 0.05 to
fine another agent 0.25 (peer punishment, as in Fehr and Gaechter 2002); a fair share is about 0.6 a round.
Rules that pool what the family saw also sanction once as a family (pool punishment, Sigmund et al. 2010),
sharing the cost. Fined agents do not retaliate.
Measured: the rule-followers' mean payoff per round (harvest minus fines paid and received), and how
often the stock collapses."""
import numpy as np, sys
from multiprocessing import Pool
N=10; NC=6; T=300; K=100.; R=.25; COST=.05; FINE=.25   # a fair share is about 0.6 a round

def regrow(S): return R*S*(1-S/K)
def fair_total(S): return max(0., regrow(S)+(S-K/2)*.2)   # total harvest that steers the stock to K/2
def run(args):
    seed,rule,P,kind,noise=args; r=np.random.default_rng(seed*1009+hash_kind(kind)*7)
    S=K/2; pay=np.zeros(N); collapsed=False
    offenses=np.zeros((N,N)); evid=np.zeros(N); count=np.zeros(N)       # rule state (observer view)
    lasth=np.full(N,fair_total(S)/N); Q=np.zeros((N,3)); choice=np.zeros(N,int); adapt_state=np.zeros(N); recent_fines=np.zeros(N); fined_hist=[]
    lam=2**(-1/P.get('H',10))
    for t in range(T):
        share=fair_total(S)/N; h=np.zeros(N)
        for i in range(N):
            if i<NC or kind=='none':
                if rule=='match': h[i]=float(np.mean(np.delete(obs_last[i],i))) if t else share
                else: h[i]=share
            elif kind=='greedy': h[i]=3*share
            elif kind=='sneaky': h[i]=3*share if r.random()<.2 else share
            elif kind=='learner':        # a self-interested learner: tries 1x, 2x or 3x a fair share, keeps what pays
                if r.random()<.1: lv=r.integers(3)
                else: lv=int(np.argmax(Q[i]))
                choice[i]=lv; h[i]=(lv+1)*share
            elif kind=='adaptive':
                if adapt_state[i]>0: h[i]=share; adapt_state[i]-=1
                else:
                    h[i]=3*share
                    if recent_fines[i]>2*share*5: adapt_state[i]=10      # fines over 5 rounds beat the extra gain
        tot=h.sum()
        if tot>S: h*=S/tot; tot=S
        S=S-tot; S=S+regrow(S); pay+=h
        if S<1: collapsed=True
        # every agent observes every harvest with its own noise
        obs=h[None,:]*(1+noise*r.standard_normal((N,N))); obs_last=obs
        excess=obs/np.maximum(share,1e-6)-1                       # 0 = fair; 2 = three times fair
        fines=np.zeros(N); paid=np.zeros(N)
        followers=range(N) if kind=='none' else range(NC)
        F=list(followers)
        if rule in ('pool_punish','ostrom_pooled','hadiya'):
            pooled=excess[F].mean(0)                               # the family shares what each saw
            for j in range(N):
                e=pooled[j]
                if rule=='pool_punish': k=1 if e>P.get('tol',.5) else 0
                elif rule=='ostrom_pooled':
                    if e>P.get('tol',.5): count[j]+=1
                    k=int(min(P.get('kmax',3),count[j])) if e>P.get('tol',.5) else 0   # graduated, never forgiven
                else:   # hadiya: fading shared evidence of who led the family wrong; fines grow with it
                    evid[j]=evid[j]*lam+max(e,-.5)
                    k=int(min(P.get('kmax',3),max(0,np.floor(evid[j]/P.get('th',2.))))) if e>P.get('tol',.3) else 0
                if k: fines[j]+=FINE*k; paid[F]+=COST*k/len(F)
        if rule in ('punish','ostrom'):
            for i in followers:
                for j in range(N):
                    if j==i: continue
                    e=excess[i,j]
                    if rule=='punish':
                        k=1 if e>P.get('tol',.5) else 0
                    else:
                        if e>P.get('tol',.5): offenses[i,j]+=1
                        k=int(min(P.get('kmax',3),offenses[i,j])) if e>P.get('tol',.5) else 0      # graduated, never forgiven
                    if k: fines[j]+=FINE*k; paid[i]+=COST*k
        pay-=fines+paid; recent_fines=recent_fines*.8+fines
        if kind=='learner':
            for i in range(NC,N): Q[i,choice[i]]+=.1*((h[i]-fines[i])-Q[i,choice[i]])
    return float(pay[:NC].mean()/T), collapsed

def hash_kind(k): return {'none':0,'greedy':1,'sneaky':2,'adaptive':3,'learner':4}[k]
KINDS=['none','greedy','sneaky','adaptive','learner']; NOISES=[.2,.6]
GRIDS={'restrain':[{}],'match':[{}],'punish':[{'tol':t} for t in [.3,.5,1,1.5,2]],
       'ostrom':[{'tol':t,'kmax':km} for t in [.3,.5,1,1.5,2] for km in [1,3,6]],
       'pool_punish':[{'tol':t} for t in [.1,.3,.5,1,1.5,2]],
       'ostrom_pooled':[{'tol':t,'kmax':km} for t in [.1,.3,.5,1,1.5,2] for km in [1,3,6]],
       'hadiya':[{'H':H,'th':th,'tol':tol,'kmax':km} for H in [3,10,30] for th in [.5,1,2,4] for tol in [0,.3,.6] for km in [3,6]]}
def score(res): return float(np.mean([x[0] for x in res]))
if __name__=='__main__':
    pool=Pool(4); out=[]; say=lambda *a:(out.append(' '.join(map(str,a))),print(*a,flush=True)); best={}
    for name,g in GRIDS.items():
        sc=sorted([(score(pool.map(run,[(s,name,P,k,nz) for s in range(10) for k in KINDS for nz in NOISES])),P) for P in g],key=lambda x:-x[0])
        best[name]=sc[0][1]; say('tuned',name,best[name],'payoff %.3f'%sc[0][0])
    say('\nHeld-out seeds 10-39: rule-followers\' mean payoff per round (collapse rate in brackets)')
    cols=[(k,nz) for k in KINDS for nz in NOISES]
    say('%-14s'%'rule'+''.join('%16s'%('%s n%.1f'%c) for c in cols)+'%8s'%'mean')
    A={}
    for name in GRIDS:
        res=pool.map(run,[(s,name,best[name],k,nz) for s in range(10,40) for (k,nz) in cols]); M=np.array(res,dtype=float).reshape(30,len(cols),2); A[name]=M
        say('%-14s'%name+''.join('%10.3f [%.2f]'%(M[:,i,0].mean(),M[:,i,1].mean()) for i in range(len(cols)))+'%8.3f'%M[:,:,0].mean())
    for b in ['ostrom_pooled','pool_punish','ostrom','punish','restrain']:
        d=A['hadiya'][:,:,0]-A[b][:,:,0]
        say('hadiya minus %s: '%b+', '.join('%s n%.1f %+.3f (se %.3f)'%(c[0],c[1],d[:,i].mean(),d[:,i].std(ddof=1)/np.sqrt(30)) for i,c in enumerate(cols)))
    open(sys.argv[1] if len(sys.argv)>1 else 'results.txt','w').write('\n'.join(out)+'\n')
