"""Settings that ended at the edge of their grid in continual.py are widened here and re-chosen on the same
validation seeds, then scored on the same five test seeds: EWC's strength (up to 1e8), SI's strength (up to
1e4), and her sleep length (up to 6,400 steps)."""
import numpy as np, sys, json
from multiprocessing import Pool
import continual as c, lib
G={'ewc':[{'lam':l} for l in [1e5,1e6,1e7,1e8]],'si':[{'c':x} for x in [10,100,1e3,1e4]],
   'hadiya':[{'sleep':s} for s in [200,800,1600,3200,6400]]}
if __name__=='__main__':
    scen=sys.argv[1].split(','); pool=Pool(4); out=[]; say=lambda *a:(out.append(' '.join(map(str,a))),print(*a,flush=True))
    for sc in scen:
        for meth,g in G.items():
            res=sorted([(np.mean([x[0] for x in pool.map(c.run,[(sc,meth,P,s,True) for s in (100,101)])]),P) for P in g],key=lambda x:-x[0])
            best=res[0][1]; a=[x[0] for x in pool.map(c.run,[(sc,meth,best,s,False) for s in range(5)])]
            say('%s widened %-7s chose %-18s validation %.4f  test %.4f +- %.4f'%((sc,meth,json.dumps(best),res[0][0])+lib.mean_se(a)))
    open('results_widen_%s.txt'%'_'.join(scen),'w').write('\n'.join(out)+'\n')
