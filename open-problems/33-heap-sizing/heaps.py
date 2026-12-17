"""Open problem 33: how much memory a garbage-collected program should take before it cleans up.
Six heaps (like six browser tabs) share one machine. Each allocates in bursts; its live data grows in a
burst and shrinks after. A heap collects when what it allocated since the last collection reaches its
'extra' allowance E; a collection costs live size / collector speed. More extra memory means fewer
collections. The question is how to set E for each heap so the machine spends the least time
collecting for the memory it uses.
Rules: a fixed growth factor (E = c x live, as many runtimes do); MemBalancer's square-root rule
(Kirisame et al., PLDI 2022): E = sqrt(live x allocation rate / (speed x lambda)) with smoothed
estimates; hers: the same square root, with her own sense of the allocation rate (fading memory that
lets go on surprise); and an oracle square root that knows the true current rate (not achievable).
Units: MB and seconds."""
import numpy as np, sys
from multiprocessing import Pool
P=6; DT=.01; T=600.; STEPS=int(T/DT)
def world(seed):
    r=np.random.default_rng(seed)
    g_idle=r.uniform(.5,3,P); g_act=r.uniform(40,200,P); s=r.uniform(400,1500,P)
    L_lo=r.uniform(10,40,P); L_hi=L_lo+r.uniform(50,300,P)
    act=np.zeros((STEPS,P),bool); st=np.zeros(P,bool)
    for k in range(STEPS):
        u=r.random(P); st=np.where(st,u>DT/3.,u<DT/20.); act[k]=st     # bursts ~3 s, quiet ~20 s
    noise=np.exp(r.normal(0,.3,(STEPS,P)))
    return dict(g_idle=g_idle,g_act=g_act,s=s,L_lo=L_lo,L_hi=L_hi,act=act,noise=noise)
def run(args):
    seed,name,cfg,lam=args; w=world(seed)
    L=w['L_lo'].copy(); a=np.zeros(P); gc=0.; mem=0.; ghat=np.full(P,1.); shat=np.full(P,800.)
    tau=cfg.get('tau',1.); H=cfg.get('H',1.); z=cfg.get('z',4.); kk=cfg.get('k',3); streak=np.zeros(P)
    lamH=2**(-DT/H); alpha=1-np.exp(-DT/tau); ncol=0
    for k in range(STEPS):
        act=w['act'][k]; g=np.where(act,w['g_act'],w['g_idle'])*w['noise'][k]
        Lt=np.where(act,w['L_hi'],w['L_lo']); L+=(Lt-L)*np.where(act,DT/2.,DT/10.)       # live data grows in a burst, shrinks after
        a+=g*DT
        if name=='fixed': E=cfg['c']*L
        else:
            if name=='membalancer': ghat+=alpha*(g-ghat)
            elif name=='hadiya':
                surprised=(g>z*ghat)|(g<ghat/z); streak=np.where(surprised,streak+1,0)
                ghat=np.where(streak>=kk,g,ghat*lamH+g*(1-lamH)); streak=np.where(streak>=kk,0,streak)
            elif name=='oracle': ghat=np.where(act,w['g_act'],w['g_idle'])
            E=np.sqrt(L*np.maximum(ghat,1e-3)/(shat*lam))
        E=np.maximum(E,1.)
        hit=a>=E
        if hit.any():
            gc+=float(np.sum(L[hit]/w['s'][hit])); a[hit]=0; ncol+=int(hit.sum())
            shat[hit]=w['s'][hit]*np.exp(np.random.default_rng(seed+k).normal(0,.1,hit.sum()))   # speed measured at each collection
        mem+=float(np.sum(L+a))*DT
    return mem/T, gc
LAMS=np.geomspace(1e-5,10,13); CS=np.geomspace(.05,8,13)
def curve(seed,name,cfg):
    if name=='fixed': pts=[run((seed,name,{'c':c},0)) for c in CS]
    else: pts=[run((seed,name,cfg,l)) for l in LAMS]
    return np.array(sorted(pts))
def gc_at(curve,M):
    """GC time at memory M, by log-log interpolation along the lower envelope"""
    m,g=np.log(curve[:,0]),np.log(np.maximum(curve[:,1],1e-6)); o=np.argsort(m); m,g=m[o],g[o]
    g=np.minimum.accumulate(g)   # more memory never needs to cost more GC time
    return float(np.exp(np.interp(np.log(M),m,g)))
def job(args):
    seed,name,cfg=args; return seed,name,str(cfg),curve(seed,name,cfg)
GR={'fixed':[{}],'membalancer':[{'tau':t} for t in [.1,.3,1,3,10,30]],
    'hadiya':[{'H':H,'z':z,'k':k} for H in [.3,1,3,10,30] for z in [2,4,8] for k in [2,5,20]],'oracle':[{}]}
if __name__=='__main__':
    pool=Pool(4); out=[]; say=lambda *a:(out.append(' '.join(map(str,a))),print(*a,flush=True))
    def evaluate(seeds,name,cfg,fixed_curves):
        res=pool.map(job,[(s,name,cfg) for s in seeds]); rows=[]
        for (s,_,_,cv) in res:
            fc=fixed_curves[s]; Ms=[fc[3,0],fc[6,0],fc[9,0]]          # memory a fixed rule reaches at three settings: lean, middle, roomy
            rows.append([gc_at(cv,M)/gc_at(fc,M) for M in Ms])
        return np.array(rows)      # GC time relative to fixed at the same memory
    fixed_tune={s:cv for s,_,_,cv in pool.map(job,[(s,'fixed',{}) for s in range(5)])}
    best={}
    for name in ['membalancer','hadiya']:
        sc=[]
        for cfg in GR[name]:
            R=evaluate(range(5),name,cfg,fixed_tune); sc.append((float(np.mean(np.log(R))),cfg))
        sc.sort(key=lambda x:x[0]); best[name]=sc[0][1]; say('tuned',name,best[name],'mean log ratio %.3f'%sc[0][0])
    best['oracle']={}
    fixed_test={s:cv for s,_,_,cv in pool.map(job,[(s,'fixed',{}) for s in range(10,40)])}
    say('\nHeld-out seeds 10-39: collection time relative to a fixed growth factor at the same memory (lower is better)')
    say('%-12s%10s%10s%10s%10s'%('rule','lean','middle','roomy','mean'))
    A={}
    for name in ['membalancer','hadiya','oracle']:
        R=evaluate(range(10,40),name,best[name],fixed_test); A[name]=R
        say('%-12s'%name+''.join('%10.3f'%np.exp(np.mean(np.log(R[:,i]))) for i in range(3))+'%10.3f'%np.exp(np.mean(np.log(R))))
    d=np.log(A['hadiya'])-np.log(A['membalancer'])
    say('log ratio hadiya minus membalancer: '+', '.join('%s %+.3f (se %.3f)'%(n,d[:,i].mean(),d[:,i].std(ddof=1)/np.sqrt(30)) for i,n in enumerate(['lean','middle','roomy'])))
    open(sys.argv[1] if len(sys.argv)>1 else 'results.txt','w').write('\n'.join(out)+'\n')
