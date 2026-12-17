"""Settings that ended at an edge of their grid are widened and re-tuned on seeds 0-4,
then scored on held-out seeds 10-39. Also: her rule without the surprise reset, and without
quiet-weighting (every exchange trusted the same), to see which part matters."""
import numpy as np, sys
from multiprocessing import Pool
import clocks as c
G={'huygens':[{'W':W,'q':q} for W in [6,8,12,16,24] for q in [.3,.4,.6,.8,1.0]],
   'huygens_direct':[{'W':W,'q':q} for W in [16,24,32,48] for q in [.3,.4,.6,.8,1.0]],
   'hadiya':[{'H':H,'s':s,'z':z} for H in [2,3,5,8] for s in [20,30,60,100,1e6] for z in [2,4,1e9]],
   'hadiya_direct':[{'H':H,'s':s,'z':z} for H in [2,3,5,8] for s in [20,30,60,100,1e6] for z in [2,4,1e9]]}
if __name__=='__main__':
    pool=Pool(4); out=[]; say=lambda *a:(out.append(' '.join(map(str,a))),print(*a,flush=True))
    best={}; tables={}
    for name,grid in G.items():
        cand=[]
        for P in grid:
            res=pool.map(c.run,[(s,k,name,P) for s in range(5) for k in c.KINDS]); cand.append((c.score(res),P))
        cand.sort(key=lambda x:x[0]); best[name]=cand[0][1]; tables[name]=cand
        say('tuned',name,best[name],'score %.3f'%cand[0][0])
    # ablations: best her settings with one part removed, chosen by tuning among the rest
    for name in ['hadiya']:
        nos=[x for x in tables[name] if x[1]['z']==1e9][0]; noq=[x for x in tables[name] if x[1]['s']==1e6][0]
        best[name+'_no_surprise']=nos[1]; best[name+'_no_quiet']=noq[1]
        say('tuned without surprise',nos[1],'score %.3f'%nos[0],'| without quiet-weighting',noq[1],'score %.3f'%noq[0])
    say('\nHeld-out seeds 10-39: median | 99th percentile error (microseconds)')
    say('%-22s'%'method'+''.join('%22s'%k for k in c.KINDS)+'%14s'%'mean p99')
    R={}
    for name,P in best.items():
        m=name.replace('_no_surprise','').replace('_no_quiet','')
        res=pool.map(c.run,[(s,k,m,P) for s in range(10,40) for k in c.KINDS]); A=np.array(res).reshape(30,4,2); R[name]=A
        say('%-22s'%name+''.join('%12.2f |%8.1f'%(A[:,i,0].mean(),A[:,i,1].mean()) for i in range(4))+'%14.1f'%A[:,:,1].mean())
    for a,b in [('hadiya','huygens'),('hadiya_direct','huygens_direct'),('hadiya','hadiya_no_surprise'),('hadiya','hadiya_no_quiet')]:
        d=R[a][:,:,1]-R[b][:,:,1]; say('p99 %s minus %s: '%(a,b)+', '.join('%s %+.1f (se %.1f)'%(k,d[:,i].mean(),d[:,i].std(ddof=1)/np.sqrt(30)) for i,k in enumerate(c.KINDS)))
        d=R[a][:,:,0]-R[b][:,:,0]; say('median %s minus %s: '%(a,b)+', '.join('%s %+.2f (se %.2f)'%(k,d[:,i].mean(),d[:,i].std(ddof=1)/np.sqrt(30)) for i,k in enumerate(c.KINDS)))
    open('results_widen_check.txt','w').write('\n'.join(out)+'\n')
