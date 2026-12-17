"""Finishes benchmark 4 to the proof standard. Four settings chose an edge of their grid in backdoor_bench.py
(spectral eps 0.05, activation-clustering frac 0.35, trusted-filter threshold 0.3, her z 3); their grids are
widened and re-chosen on the same tuning seeds (100, 101; all three poisoning rates). Then every defence is
rerun on the 8 test seeds per rate, every seed's numbers are saved, and the proof tables are written for clean
accuracy, attack success and their difference."""
import numpy as np, re, json, sys, os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from multiprocessing import Pool
import backdoor_bench as b, lib, report
WIDE={'spectral':[{'eps':e} for e in [.01,.02,.05,.1]],'activation':[{'frac':f} for f in [.35,.45,.5]],
      'trusted':[{'t':t} for t in [.3,.5,.7,.9]],'hadiya':[{'z':z} for z in [1,2,3,5]]}
def chosen():
    best={}
    for line in open('results.txt'):
        m=re.match(r'(\w+)\s+rate .*\| (\{.*\})\s*$',line)
        if m: best[m.group(1)]=eval(m.group(2))
    return best
if __name__=='__main__':
    pool=Pool(4); out=[]; say=lambda *a:(out.append(' '.join(map(str,a))),print(*a,flush=True)); best=chosen()
    for meth,g in WIDE.items():
        sc=sorted([(np.mean([a-c for a,c,_,_ in pool.map(b.run,[(meth,P,s,rt) for s in (100,101) for rt in b.RATES])]),P) for P in g],key=lambda x:-x[0])
        best[meth]=sc[0][1]; say('widened',meth,'chose',best[meth],'accuracy minus attack success %.4f'%sc[0][0])
    seeds=list(range(8)); rows=[]; per={}
    for meth,P in best.items():
        res=pool.map(b.run,[(meth,P,s,rt) for rt in b.RATES for s in seeds])
        per[meth]=np.array(res).reshape(len(b.RATES),len(seeds),4)
        for i,rt in enumerate(b.RATES):
            for j,s in enumerate(seeds):
                acc,asr,kept,lost=per[meth][i,j]; rows.append(dict(defence=meth,rate=rt,seed=s,accuracy=acc,attack_success=asr,poison_kept=kept,clean_lost=lost))
    lib.write_csv('results_per_seed.csv',rows)
    md=['# Benchmark 4: BadNets backdoors on MNIST, proof tables','','8 seeds per poisoning rate; official MNIST test set. Settings: '+json.dumps({k:v for k,v in best.items()}),'']
    for i,rt in enumerate(b.RATES):
        md.append(report.report('Poisoning rate %.1f: attack success (lower is better)'%rt,{m:per[m][i,:,1] for m in best},higher_better=False))
        md.append(report.report('Poisoning rate %.1f: clean accuracy'%rt,{m:per[m][i,:,0] for m in best}))
        md.append(report.report('Poisoning rate %.1f: clean accuracy minus attack success'%rt,{m:per[m][i,:,0]-per[m][i,:,1] for m in best}))
    open('results_proof.md','w').write('\n'.join(md)); open('results_final.txt','w').write('\n'.join(out)+'\n')
