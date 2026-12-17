"""Stage 2 test: the settings chosen on validation (selection_round3_aug_bal.json) scored on the test sets, seeds 0-9,
paired with the stage-1 reruns of the published methods on the same seeds.
  ours          CLS-ER + augmented memories (+ class-balanced buffer where validation chose it)
  derpp_plus    DER++ with the same two additions: a control, to see whether the gain needs CLS-ER underneath
Run: python3 test2.py  (then python3 report2.py)"""
import os, sys, json, numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,'..','stage1-state-of-the-art'))
import cl
from multiprocessing import Pool
def chosen(bench):
    R=json.load(open(os.path.join(HERE,'selection_round3_aug_bal.json'))); by={}
    for r in R:
        b,v,buf,s,_=r['job']
        if b==bench: by.setdefault(buf,{}).setdefault(tuple(v[3:]),[]).append(r['acc'])
    out={}
    for buf,d in by.items():
        best=max(d,key=lambda k:(round(np.mean(d[k]),4),-k[0],-k[1]))   # ties go to the simpler setting
        out[buf]=dict(aug=best[0],bal=best[1])
    return out
def job(j):
    bench,method,buf,seed,over=j; r=cl.run((bench,method,buf,seed,over)); r['job']=[bench,method+'_plus',buf,seed]; r['over']=over; return r
if __name__=='__main__':
    benches=os.environ.get('BENCH','seq-mnist').split(','); out=os.path.join(HERE,'test2.json')
    done=json.load(open(out)) if os.path.exists(out) else []; have={tuple(r['job']) for r in done}
    jobs=[]
    for b in benches:
        ch=chosen(b); print(b,ch,flush=True)
        for buf in (200,500,5120):
            for m in ('clser','derpp'):
                for s in range(10):
                    if (b,m+'_plus',buf,s) not in have: jobs.append((b,m,buf,s,ch[buf]))
    with Pool(int(os.environ.get('WORKERS','1'))) as pool:
        for r in pool.imap_unordered(job,jobs):
            done.append(r); json.dump(done,open(out,'w')); print(r['job'],round(100*r['acc'],2),flush=True)
