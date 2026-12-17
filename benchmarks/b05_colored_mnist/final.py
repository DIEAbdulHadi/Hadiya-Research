"""Reruns cmnist.py's chosen settings (runs are deterministic per seed), saves every seed's test accuracy
as CSV and writes the proof tables (results_proof.md) for both ways of choosing settings."""
import sys, os, re, ast, numpy as np
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from multiprocessing import Pool
import cmnist as c, lib, report
if __name__=='__main__':
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    chosen={'train':{},'oracle':{}}
    for line in open('results.txt'):
        m=re.match(r'(\w+)\s+[\d.]+ \+- [\d.]+\s+(\{.*?\})\s+[\d.]+ \+- [\d.]+\s+(\{.*?\})',line)
        if m: chosen['train'][m.group(1)]=ast.literal_eval(m.group(2)); chosen['oracle'][m.group(1)]=ast.literal_eval(m.group(3))
    pool=Pool(4); cache={}; md=['# Benchmark 5: Colored MNIST, proof tables','','Test-environment accuracy (colour flipped 90% of the time), seeds 0-4. Paper (Arjovsky et al. 2019): ERM 17%, IRM 67%, grayscale 73%, best possible 75%.','']; rows=[]
    for mode,title in [('train','Settings chosen on the training environments (no test information)'),('oracle','IRM with settings chosen on the test environment (oracle), to check the reproduction of the paper')]:
        per={}
        for meth,P in chosen[mode].items():
            if mode=='oracle' and meth not in ('irm',): continue   # oracle choice only to check the IRM reproduction
            key=(meth,str(P))
            if key not in cache: cache[key]=[x[2] for x in pool.map(c.run,[(meth,P,s) for s in range(5)])]
            per[meth]=cache[key]
        md.append(report.report(title,per)); rows+=report.raw_rows(per,range(5),{'selection':mode})
    lib.write_csv('results_per_seed.csv',rows); open('results_proof.md','w').write('\n'.join(md)); print('\n'.join(md))
