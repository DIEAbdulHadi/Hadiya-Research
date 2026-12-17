"""Settings that ended at the edge of their grid in federated.py are widened: centered clipping's radius
(down to 0.01) and her half-life (down to 1 round). Re-chosen on the same tuning seeds, scored on the same
ten test seeds."""
import numpy as np
from multiprocessing import Pool
import federated as f, lib
G={'cclip':[{'tau':t} for t in [.01,.03,.1]],'hadiya':[{'h':h,'forgive':fo} for h in [1,2,3,5] for fo in [.5,.9,.99]]}
if __name__=='__main__':
    pool=Pool(4); out=[]; say=lambda *a:(out.append(' '.join(map(str,a))),print(*a,flush=True))
    for meth,g in G.items():
        sc=sorted([(np.mean(pool.map(f.run,[(meth,a,P,s) for a in f.ATT for s in (100,101,102)])),P) for P in g],key=lambda x:-x[0])
        best=sc[0][1]; res=np.array(pool.map(f.run,[(meth,a,best,s) for a in f.ATT for s in range(10)])).reshape(len(f.ATT),10)
        say('widened %-7s chose %s (tuning %.4f): '%(meth,best,sc[0][0])+', '.join('%s %.4f+-%.4f'%((a,)+lib.mean_se(res[i])) for i,a in enumerate(f.ATT))+'  worst %.4f'%res.mean(1).min())
    open('results_widen_check.txt','w').write('\n'.join(out)+'\n')
