"""Her pixel weight r ended at the grid's edge (2) and family agreement was not used (g=0).
Here r is widened, and two known rivals are added for fairness: a plain kNN in raw pixels, and
feature kNN plus pixel kNN from a single model. Tuned on rotated digits only; scored on seeds 10-39."""
import numpy as np
from multiprocessing import Pool
import ood
G={'knn':[{'k':k} for k in [1,3,5,10]],
   'knn_pixels':[{'k':k} for k in [1,3,5,10,20]],
   'knn_combo':[{'k':k,'r':r} for k in [1,5] for r in [.5,1,2,4,8,16]],
   'mahalanobis':[{}],
   'hadiya':[{'k':k,'g':g,'r':r} for k in [1,5] for g in [0,.1] for r in [1,2,4,8,16]]}
if __name__=='__main__':
    pool=Pool(4); out=[]; say=lambda *a:(out.append(' '.join(map(str,a))),print(*a,flush=True))
    cfg=[(n,P) for n,g in G.items() for P in g]; tune=pool.map(ood.run,[(s,cfg) for s in range(5)]); best={}
    for n,g in G.items():
        sc=sorted([(np.mean([t[(n,tuple(sorted(P.items())))]['rotated (tuning only)'][0] for t in tune]),P) for P in g],key=lambda x:-x[0])
        best[n]=sc[0][1]; say('tuned on rotated digits only:',n,best[n],'AUROC %.4f'%sc[0][0], '| ties at the top:',sum(1 for x in sc if x[0]>=sc[0][0]-1e-9))
    test=pool.map(ood.run,[(s,[(n,best[n]) for n in G]) for s in range(10,40)])
    say('\nHeld-out seeds 10-39. AUROC | FPR at 95% TPR')
    say('%-12s'%'method'+''.join('%22s'%s for s in ood.SETS)+'%12s%10s'%('mean AUROC','mean FPR'))
    A={}
    for n in G:
        key=(n,tuple(sorted(best[n].items()))); M=np.array([[t[key][s] for s in ood.SETS] for t in test]); A[n]=M
        say('%-12s'%n+''.join('%12.3f |%7.3f'%(M[:,i,0].mean(),M[:,i,1].mean()) for i in range(len(ood.SETS)))+'%12.3f%10.3f'%(M[:,1:,0].mean(),M[:,1:,1].mean()))
    for b in ['knn_combo','knn_pixels','knn']:
        d=A['hadiya'][:,:,0]-A[b][:,:,0]
        say('AUROC hadiya minus %s: '%b+', '.join('%s %+.3f (se %.3f)'%(s,d[:,i].mean(),d[:,i].std(ddof=1)/np.sqrt(30)) for i,s in enumerate(ood.SETS)))
    open('results_widen_check.txt','w').write('\n'.join(out)+'\n')
