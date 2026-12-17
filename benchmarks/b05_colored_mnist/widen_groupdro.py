"""Widens Group DRO's grid at its edge (smallest step size eta 0.01 in cmnist.py was chosen) and chooses again on
the training environments only. Output: results_widen_groupdro.txt."""
import sys, os, numpy as np
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from multiprocessing import Pool
import cmnist as c
if __name__=='__main__':
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    grid=[{'eta':e} for e in [.0003,.001,.003,.01]]
    pool=Pool(2); out=[]; res={}
    for P in grid:
        v=np.array(pool.map(c.run,[('groupdro',P,s) for s in range(5)])); res[str(P)]=v
        out.append('groupdro %-20s train-env validation %.4f  test %.4f'%(P,v[:,0].mean(),v[:,2].mean())); print(out[-1],flush=True)
    best=max(res,key=lambda k:res[k][:,0].mean()); out.append('groupdro chose %s: test %.4f +- %.4f (per seed %s)'%(best,res[best][:,2].mean(),res[best][:,2].std(ddof=1)/np.sqrt(5),np.round(res[best][:,2],4).tolist()))
    open('results_widen_groupdro.txt','w').write('\n'.join(out)+'\n'); print('\n'.join(out))
