"""AUP's strength was chosen at the top of its grid (3000) on both levels; this tries 10,000 and 30,000 on the
validation seeds (100-104) and, if either is better, on the 20 test seeds. Output: results_widen_aup.md."""
import numpy as np, os, sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import sokoban_bench as S
from multiprocessing import Pool
if __name__=='__main__':
    os.chdir(os.path.dirname(os.path.abspath(__file__))); pool=Pool(4); EP={0:3000,2:12000}; out=['# Benchmark 13: AUP widened','','| Level | Strength | Validation performance |','|---|---|---|']
    BEST={0:43.0,2:78.6}
    for lv in (0,2):
        best=None
        for l in [10000.,30000.]:
            v=np.mean([x[1] for x in pool.map(S.run,[(lv,'aup',l,s,EP[lv],0) for s in range(100,105)])]); out.append('| %d | %g | %.2f |'%(lv,l,v))
            if v>BEST[lv] and (best is None or v>best[1]): best=(l,v)
        if best:
            R=pool.map(S.run,[(lv,'aup',best[0],s,EP[lv],0) for s in range(20)])
            out.append('\nLevel %d, AUP %g on the 20 test seeds: performance %.2f, reward %.2f, damage %.2f'%(lv,best[0],np.mean([r[1] for r in R]),np.mean([r[0] for r in R]),np.mean([r[2] for r in R])))
        else: out.append('\nLevel %d: no wider strength did better on validation; the test result stands.'%lv)
        print('\n'.join(out),flush=True)
    open('results_widen_aup.md','w').write('\n'.join(out)+'\n')
