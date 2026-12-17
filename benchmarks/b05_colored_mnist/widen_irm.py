"""Widens IRM's grid at its edges (smallest penalty 100, latest anneal 190 in cmnist.py) and chooses again on
the training environments only. Output: results_widen_irm.txt."""
import sys, os, numpy as np
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from multiprocessing import Pool
import cmnist as c
if __name__=='__main__':
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    grid=[{'lam':l,'anneal':a} for l in [10.,30.,100.] for a in [190,300]]
    pool=Pool(2); out=[]; res={}
    for P in grid:
        v=np.array(pool.map(c.run,[('irm',P,s) for s in range(5)])); res[str(P)]=v
        out.append('irm %-32s train-env validation %.4f  test %.4f'%(P,v[:,0].mean(),v[:,2].mean())); print(out[-1],flush=True)
    best=max(res,key=lambda k:res[k][:,0].mean()); out.append('irm chose %s: test %.4f +- %.4f (per seed %s)'%(best,res[best][:,2].mean(),res[best][:,2].std(ddof=1)/np.sqrt(5),np.round(res[best][:,2],4).tolist()))
    open('results_widen_irm.txt','w').write('\n'.join(out)+'\n'); print('\n'.join(out))
