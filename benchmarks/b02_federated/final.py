"""Finishes benchmark 2 to the proof standard. (1) Two settings chose the edge of their grid in federated.py
(centered clipping's radius 0.1, her half-life 5 rounds); their grids are widened and re-chosen on the same
tuning seeds (100-102). (2) Every combiner is rerun on the ten test seeds (runs are deterministic per seed),
every seed's accuracy is saved, and the proof tables are written: mean, SD and 95% CI per combiner and
attack, the worst case over attacks, and paired tests of hers against each other combiner."""
import numpy as np, re, json, sys, os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from multiprocessing import Pool
import federated as f, lib, report
WIDE={'cclip':[{'tau':t} for t in [.01,.03,.1,.3]],'hadiya':[{'h':h,'forgive':fo} for h in [1,2,3,5,8] for fo in [.5,.9,.99]]}
if __name__=='__main__':
    pool=Pool(4); out=[]; say=lambda *a:(out.append(' '.join(map(str,a))),print(*a,flush=True))
    best={m:g[0] for m,g in f.GRID.items() if len(g)==1}
    for meth,g in WIDE.items():
        sc=sorted([(np.mean(pool.map(f.run,[(meth,a,P,s) for a in f.ATT for s in (100,101,102)])),P) for P in g],key=lambda x:-x[0])
        best[meth]=sc[0][1]; say('widened',meth,'chose',json.dumps(best[meth]),'tuning mean %.4f'%sc[0][0])
    seeds=list(range(10)); per={}; rows=[]
    for meth in f.GRID:
        R=np.array(pool.map(f.run,[(meth,a,best[meth],s) for a in f.ATT for s in seeds])).reshape(len(f.ATT),len(seeds)); per[meth]=R
        for i,a in enumerate(f.ATT):
            for j,s in enumerate(seeds): rows.append(dict(combiner=meth,attack=a,seed=s,accuracy=float(R[i,j])))
    lib.write_csv('results_per_seed.csv',rows)
    md=['# Benchmark 2: poisoned peers (federated MNIST), proof tables','','100 clients, 20 attackers, 300 rounds; official MNIST test set; seeds 0-9. Settings: '+json.dumps(best),'']
    for i,a in enumerate(f.ATT): md.append(report.report('Attack: %s (test accuracy)'%a,{m:per[m][i] for m in f.GRID}))
    worst={m:per[m].min(0) for m in f.GRID}      # per seed, the worst attack
    md.append(report.report('Worst attack for each seed (test accuracy)',worst))
    open('results_proof.md','w').write('\n'.join(md)); open('results_final.txt','w').write('\n'.join(out)+'\n')
    print('\n'.join(md))
