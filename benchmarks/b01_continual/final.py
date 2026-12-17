"""Reruns only the scoring stage of continual.py with the settings it chose (runs are deterministic per seed),
saves every seed's result as CSV and writes the proof tables (results_proof.md)."""
import sys, os, json, re, numpy as np
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from multiprocessing import Pool
import continual as c, lib, report
def chosen(sc):
    """read the settings each method used from results_<scenario>.txt (and the widened file if present)"""
    best={}
    for line in open('results_%s.txt'%sc):
        m=re.match(r'\s+(\w+)\s+[\d.]+ \+- [\d.]+\s+(\{.*\})',line)
        if m: best[m.group(1)]=json.loads(m.group(2))
    import glob
    for gf in glob.glob('results_gap_*.txt'):
        for line in open(gf):
            m=re.match(r'%s (\w+)\s+chose (\{.*?\})\s+validation'%sc,line)
            if m: best[m.group(1)]=json.loads(m.group(2))
    wf='results_widen_%s.txt'%sc
    if os.path.exists(wf):
        for line in open(wf):
            m=re.match(r'%s widened (\w+)\s+chose (\{.*?\})\s+validation'%sc,line)
            if m: best[m.group(1)]=json.loads(m.group(2))
    return best
if __name__=='__main__':
    pool=Pool(4); md=['# Benchmark 1: forgetting, proof tables','','Mean accuracy over all tasks after the last task, official MNIST test set, seeds 0-4. Settings as chosen on validation seeds (see results_*.txt).','']; rows=[]
    for sc in sys.argv[1].split(','):
        best=chosen(sc); per={}
        for meth,P in best.items(): per[meth]=[x[0] for x in pool.map(c.run,[(sc,meth,P,s,False) for s in range(5)])]
        md.append(report.report({'split_task':'Split-MNIST, task-incremental','split_class':'Split-MNIST, class-incremental','permuted':'Permuted-MNIST (10 tasks)'}[sc],per))
        rows+=report.raw_rows(per,range(5),{'scenario':sc})
    lib.write_csv('results_per_seed.csv',rows); open('results_proof.md','w').write('\n'.join(md))
    print('\n'.join(md))
