"""Stage 1 table for problem 8. The deep ensemble for test seed k (0-4) averages the plain networks of seeds k, k+5, k+10.
AURC in thousandths (lower is better); selective error in % at each coverage; mean (SD) over 5 seeds; paired tests against
the best method by AURC."""
import os, sys, json, numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,'..','..','..','benchmarks')); import lib
sys.path.insert(0,HERE); from sel import load, rc
NAMES={'sr':'Softmax response (Geifman and El-Yaniv 2017)','doctor':'DOCTOR (Granese et al. 2021)','mcd':'MC dropout, 20 passes (Gal and Ghahramani 2016)',
 'ens':'Deep ensemble of 3 (Lakshminarayanan et al. 2017)','dg':'Deep Gamblers, softmax response (Liu et al. 2019)','dg_abstain':'Deep Gamblers, its abstain output',
 'sat':'SAT, its abstain output (Huang et al. 2020)','sat_sr':'SAT, softmax response','sat_em_sr':'SAT + entropy + softmax response (Feng et al. 2023)'}
def collect():
    R=json.load(open(os.path.join(HERE,'test.json'))); M={}
    for r in R:
        kind,hp,seed,_=r['job']
        if kind=='plain' and seed>=5: continue
        for k,v in r['scores'].items():
            name='sat_em_sr' if (kind=='sat' and hp.get('beta',0)>0 and k=='sat_sr') else k
            if kind=='sat' and hp.get('beta',0)>0 and k=='sat': continue
            M.setdefault(name,{})[seed]=v
    _,yt=load('test'); y=yt.numpy()
    for k in range(5):
        fs=[os.path.join(HERE,'probs','plain_seed%d.npy'%s) for s in (k,k+5,k+10)]
        if all(os.path.exists(f) for f in fs):
            P=np.mean([np.load(f) for f in fs],0); M.setdefault('ens',{})[k]=rc(P.max(1),(P.argmax(1)==y).astype(float))
    return M
if __name__=='__main__':
    M=collect(); M={k:v for k,v in M.items() if len(v)==5}
    best=min(M,key=lambda k:np.mean([v['aurc'] for v in M[k].values()]))
    md=['# Stage 1: selective classification on Fashion-MNIST','','Produced by `python3 report.py`. AURC x 1000 (lower is better) and selective error (%) at each coverage; mean (SD) over 5 test seeds.','',
        '| Method | AURC x1000 | Error at 100% | at 95% | at 90% | at 80% | at 70% | AURC against the best |','|---|---|---|---|---|---|---|---|']
    for k in sorted(M,key=lambda k:np.mean([v['aurc'] for v in M[k].values()])):
        s=sorted(M[k]); a=[1000*M[k][i]['aurc'] for i in s]
        cmp='best' if k==best else (lambda t:'%+.2f, p %.2g'%(t['diff'],t['p_t']))(lib.paired_test(a,[1000*M[best][i]['aurc'] for i in s]))
        e=lambda c:np.mean([100*M[k][i]['err@%d'%c] for i in s])
        md.append('| %s | %.2f (%.2f) | %.2f | %.2f | %.2f | %.2f | %.2f | %s |'%(NAMES.get(k,k),np.mean(a),np.std(a,ddof=1),e(100),e(95),e(90),e(80),e(70),cmp))
    open(os.path.join(HERE,'results.md'),'w').write('\n'.join(md)); print('\n'.join(md))
