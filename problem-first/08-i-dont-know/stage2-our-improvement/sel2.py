"""Problem 8, stage 2: can a better refusal score close the gap to the deep ensemble, or widen it?
Trains the same plain CNN as stage 1 (same seeds, same training) and keeps its probabilities on the original image and on
four copies shifted by one pixel (up, down, left, right). Every candidate score is then computed from those stored
probabilities, so choosing among them costs no extra training.
  python3 sel2.py val    # 6 networks on the 5,000 held-out images (seeds 100-105, two ensembles of 3)
  python3 sel2.py test   # 15 networks on the 10,000 test images (seeds 0-14, the same seeds as stage 1). Not needed for
                         # the reported results: the shifted copies lost on validation, so they were never tested."""
import os, sys, json, time, numpy as np, torch, torch.nn.functional as F
from multiprocessing import Pool
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,'..','stage1-state-of-the-art'))
import sel
torch.set_num_threads(1)
SHIFTS=[(0,0),(-1,0),(1,0),(0,-1),(0,1)]   # (rows, cols)
def views(x):
    out=[]
    for dr,dc in SHIFTS:
        v=torch.roll(x,(dr,dc),(2,3))
        if dr: v[:,:,0 if dr>0 else -1,:]=x.min()      # fill the wrapped row with background
        if dc: v[:,:,:,0 if dc>0 else -1]=x.min()
        out.append(v)
    return out
def job(j):
    seed,val=j; t0=time.time(); net,xte,yte=sel.train('plain',{},seed,val)
    P=np.stack([sel.predict(net,v).numpy() for v in views(xte)]).astype(np.float32)   # 5 x N x 10
    name=('val' if val else 'test')+'_seed%d.npy'%seed; np.save(os.path.join(HERE,'probs',name),P)
    if not val:   # the same seed must give the same network as stage 1
        old=np.load(os.path.join(HERE,'..','stage1-state-of-the-art','probs','plain_seed%d.npy'%seed))
        same=float(np.abs(old-P[0]).max())
    else: same=None
    return dict(seed=seed,val=val,secs=time.time()-t0,max_diff_from_stage1=same)
if __name__=='__main__':
    mode=sys.argv[1]; os.makedirs(os.path.join(HERE,'probs'),exist_ok=True)
    seeds=range(100,106) if mode=='val' else range(15); val=mode=='val'
    log=os.path.join(HERE,'train_%s.json'%mode); done=json.load(open(log)) if os.path.exists(log) else []
    have={r['seed'] for r in done}; jobs=[(s,val) for s in seeds if s not in have]; print(len(jobs),'networks',flush=True)
    with Pool(int(os.environ.get('WORKERS','4'))) as pool:
        for r in pool.imap_unordered(job,jobs):
            done.append(r); json.dump(done,open(log,'w'),indent=0); print(r,flush=True)
