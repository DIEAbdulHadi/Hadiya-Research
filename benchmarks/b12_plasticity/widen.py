"""Widens the settings that sat at an edge of plasticity.py's grid on the validation life (seed 100):
weight decay (0.01 chosen, the largest tried), Shrink and Perturb (noise 0.001 chosen, the largest tried) and
her nights (renewal 0.02 and downscaling 0.02 chosen, the largest tried). If a widened setting does better on
validation it is run on the 5 test seeds. Output: results_widen.md."""
import numpy as np, os, sys, json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import plasticity as P
from multiprocessing import Pool
W={'l2':[{'lr':0.1,'wd':w} for w in [0.03,0.1]],
   'snp':[{'lr':0.1,'shrink':s,'noise':n} for s,n in [(1e-4,3e-3),(1e-3,1e-3),(1e-3,3e-3)]],
   'hadiya':[{'lr':0.1,'night':25,'silent':0.01,'renew':r,'down':d} for r,d in [(0.05,0.02),(0.02,0.05),(0.05,0.05)]]}
BEST={'l2':0.8332,'snp':0.8472,'hadiya':0.8484}   # best validation plasticity in plasticity.py's grid
if __name__=='__main__':
    os.chdir(os.path.dirname(os.path.abspath(__file__))); pool=Pool(4)
    val=pool.map(P.job,[(m,p,100) for m,g in W.items() for p in g]); out=['# Benchmark 12: widened settings','','| Method | Setting | Validation plasticity | Better than the first grid? |','|---|---|---|---|']; new={}
    for m,ps,s,res in val:
        better=res['plasticity']>BEST[m]; out.append('| %s | `%s` | %.4f | %s |'%(m,ps,res['plasticity'],'yes' if better else 'no'))
        if better and (m not in new or res['plasticity']>new[m][1]): new[m]=(ps,res['plasticity'])
    print('\n'.join(out),flush=True)
    for m,(ps,v) in new.items():
        R=pool.map(P.job,[(m,eval(ps),s) for s in range(5)]); pl=[r[3]['plasticity'] for r in sorted(R,key=lambda x:x[2])]
        out.append('\n%s with `%s` on the 5 test seeds: plasticity %.4f (per seed %s)'%(m,ps,np.mean(pl),np.round(pl,4).tolist()))
    if not new: out.append('\nNo widened setting beat the first grid on validation; the test results stand.')
    open('results_widen.md','w').write('\n'.join(out)+'\n'); print('\n'.join(out))
