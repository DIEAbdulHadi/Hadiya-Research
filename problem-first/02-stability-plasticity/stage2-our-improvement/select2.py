"""Stage 2 selection for problem 2: candidates built on the stage-1 winner, L2 Init, chosen on seeds 100-102 over the
first 200 tasks (the same protocol as stage 1), then the best is scored on test seeds 0-4 over 500 tasks.
  ul2init       ours: every hidden unit is pulled toward its starting weights with a strength that falls with how useful
                it is (usefulness as in continual backprop: mean |activation| times total |outgoing weight|).
                Units the network relies on keep what they learned; idle units are steadily renewed.
  l2init+redo   L2 Init plus recycling of dormant units (two known fixes together)
  l2init+cbp    L2 Init plus continual backprop
  ln+l2init     layer norm plus L2 Init (the Lyle et al. recipe with L2 Init in place of L2)"""
import os, sys, json, numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,'..','stage1-state-of-the-art'))
import plast
from multiprocessing import Pool
CANDS=[('ul2init',dict(lr=1e-3,lam=1e-3)),('ul2init',dict(lr=1e-3,lam=3e-3)),('ul2init',dict(lr=1e-3,lam=3e-4)),
       ('l2init+redo',dict(lr=1e-3,lam=1e-3,T=625,tau=.1)),('l2init+cbp',dict(lr=1e-3,lam=1e-3,rho=3e-3)),
       ('ln+l2init',dict(lr=1e-3,lam=1e-3)),('ln+l2init',dict(lr=1e-3,lam=1e-4))]
if __name__=='__main__':
    mode=sys.argv[1] if len(sys.argv)>1 else 'select'; out=os.path.join(HERE,'%s.json'%mode)
    done=json.load(open(out)) if os.path.exists(out) else []; key=lambda j:json.dumps(j[:3],sort_keys=True); have={key(r['job']) for r in done}
    if mode=='select': jobs=[(m,h,s,200) for m,h in CANDS for s in (100,101,102)]
    else:
        S=json.load(open(os.path.join(HERE,'select.json'))); by={}
        for r in S: by.setdefault(json.dumps(r['job'][:2],sort_keys=True),[]).append(r['total'])
        best=json.loads(max(by,key=lambda k:np.mean(by[k]))); print('chosen',best,flush=True)
        jobs=[(best[0],best[1],s,500) for s in range(5)]
    jobs=[j for j in jobs if key(j) not in have]; print(len(jobs),'runs',flush=True)
    with Pool(4) as pool:
        for r in pool.imap_unordered(plast.run,jobs):
            done.append(r); json.dump(done,open(out,'w')); print(r['job'][:3],round(100*r['total'],2),flush=True)
