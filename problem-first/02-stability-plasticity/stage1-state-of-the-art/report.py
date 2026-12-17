"""Stage 1 table: each method with its chosen setting, 5 test seeds, 500 tasks of Permuted MNIST (Kumar et al. 2023 protocol).
'All tasks' = average online accuracy over all 500 tasks; 'last 50' = over tasks 451-500 (ability to learn at the end);
'drop' = first 50 tasks minus last 50 (how much ability to learn was lost)."""
import os, sys, json, numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,'..','..','..','benchmarks')); import lib
NAMES={'adam':'Adam (baseline)','l2':'L2 toward zero','l2init':'L2 Init (Kumar et al. 2023)','snp':'Shrink and perturb (Ash and Adams 2020)',
 'cbp':'Continual backprop (Dohare et al. 2024)','redo':'ReDo (Sokar et al. 2023)','layernorm':'Layer norm','crelu':'Concatenated ReLU','ln_l2':'Layer norm + L2 (Lyle et al. 2024)'}
def load(f='test.json'):
    R=json.load(open(os.path.join(HERE,f))); by={}
    for r in R: by.setdefault(r['job'][0],{})[r['job'][2]]=r
    return by
if __name__=='__main__':
    by=load(); best=max(by,key=lambda m:np.mean([r['total'] for r in by[m].values()]))
    md=['# Stage 1: loss of plasticity, Permuted MNIST, 500 tasks','','Produced by `python3 report.py` from `test.json`. Online accuracy (%), mean (SD) over 5 test seeds.','',
        '| Method | Setting (chosen on seeds 100-102) | All 500 tasks | Last 50 tasks | Drop, first 50 to last 50 | Against the best, all tasks |','|---|---|---|---|---|---|']
    for m in sorted(by,key=lambda m:-np.mean([r['total'] for r in by[m].values()])):
        seeds=sorted(by[m]); tot=[100*by[m][s]['total'] for s in seeds]; l50=[100*by[m][s]['last50'] for s in seeds]
        drop=[100*(np.mean(by[m][s]['per_task'][:50])-by[m][s]['last50']) for s in seeds]
        if m==best: c='best'
        else:
            b=[100*by[best][s]['total'] for s in seeds]; t=lib.paired_test(tot,b); c='%+.2f, p %.2g'%(t['diff'],t['p_t'])
        h={k:v for k,v in by[m][seeds[0]]['job'][1].items()}
        md.append('| %s | %s | %.2f (%.2f) | %.2f (%.2f) | %.2f | %s |'%(NAMES.get(m,m),', '.join('%s %g'%kv for kv in h.items()),np.mean(tot),np.std(tot,ddof=1),np.mean(l50),np.std(l50,ddof=1),np.mean(drop),c))
    open(os.path.join(HERE,'results.md'),'w').write('\n'.join(md)); print('\n'.join(md))
