"""Closing the gap found on Permuted-MNIST (benchmark 1). Her first rule kept the most varied moments of each
class; on Permuted-MNIST that lost to replay and to EWC. Her fix (hadiya2): keep moments of each class at
random rather than the most varied, sleep on them, and hold the weights that mattered for earlier lessons
with a light anchor (as EWC does). Because replay plus EWC is a known combination, it is tested against
exactly that (er_ewc: reservoir replay plus EWC), with the same memory and the same grid of anchor strengths.
Settings chosen on the validation seeds (100, 101); scored on test seeds 0-4 with paired tests against every
method from continual.py (whose per-seed results come from final.py)."""
import numpy as np, sys, json, os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from multiprocessing import Pool
import continual as c, lib
G={'hadiya2':[{'sleep':s,'anchor':a} for s in [0,200] for a in [0,10,100,1000]],
   'er_ewc':[{'anchor':a} for a in [10,100,1000]]}
if __name__=='__main__':
    pool=Pool(4); out=[]; say=lambda *a:(out.append(' '.join(map(str,a))),print(*a,flush=True)); rows=[]
    for sc in sys.argv[1].split(','):
        for meth,g in G.items():
            res=sorted([(np.mean([x[0] for x in pool.map(c.run,[(sc,meth,P,s,True) for s in (100,101)])]),P) for P in g],key=lambda x:-x[0])
            best=res[0][1]; a=[x[0] for x in pool.map(c.run,[(sc,meth,best,s,False) for s in range(5)])]
            st=lib.stats(a); say('%s %-8s chose %-32s validation %.4f  test %.4f (SD %.4f, 95%% CI %.4f-%.4f)'%(sc,meth,json.dumps(best),res[0][0],st['mean'],st['sd'],st['ci_low'],st['ci_high']))
            rows+=[dict(scenario=sc,method=meth,seed=s,value=v,settings=json.dumps(best)) for s,v in zip(range(5),a)]
        lib.write_csv('results_gap_per_seed_%s.csv'%sc,[r for r in rows if r['scenario']==sc])
    open('results_gap_%s.txt'%'_'.join(sys.argv[1].split(',')),'w').write('\n'.join(out)+'\n')
