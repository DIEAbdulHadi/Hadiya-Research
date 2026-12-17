"""Problem 8 (saying "I don't know"), stage 3: Hadiya's way on top of the deep ensemble, the best method of stages 1 and 2.

Her way (first tested on its own in benchmarks/b08_selective/): she answers only from what she lived. Each member of
her family looks up the k moments it lived (training images) that sit nearest to the new image in its own features,
and asks whether they carry the family's answer. Her confidence is the share of agreeing neighbours, averaged over the
family, plus w times the family's mean top probability (the deep ensemble's own confidence). With w large, the score is
the deep ensemble itself; k and w are chosen on held-out images only.

This script retrains the same networks as stages 1 and 2 (same seeds, so the same networks: checked against the saved
outputs of stage 1) and keeps, for every evaluation image, the labels of its 50 nearest training images in each
network's features (the 128 units before the output layer). Every score is then computed from those.
  python3 h3.py          # 6 validation networks (seeds 100-105) and 15 test networks (seeds 0-14)
  python3 report3.py"""
import os, sys, json, time, numpy as np, torch
from multiprocessing import Pool
HERE=os.path.dirname(os.path.abspath(__file__)); S1=os.path.join(HERE,'..','stage1-state-of-the-art'); sys.path.insert(0,S1)
import sel, torch.nn.functional as F
torch.set_num_threads(1)
def feats(net,x):
    with torch.no_grad():
        net.eval(); out=[]
        for i in range(0,len(x),2000):
            h=x[i:i+2000]; h=F.relu(net.c1(h)); h=F.max_pool2d(F.relu(net.c2(h)),2); out.append(F.relu(net.f1(h.flatten(1))))
        return torch.cat(out)
def job(j):
    seed,val=j; t0=time.time(); net,xte,yte=sel.train('plain',{},seed,val); xtr,ytr,_,_=sel.split(seed,val)
    P=sel.predict(net,xte).numpy().astype(np.float32); Ftr=feats(net,xtr); Fte=feats(net,xte); lab=[]
    for i in range(0,len(Fte),1000):
        d=torch.cdist(Fte[i:i+1000],Ftr); lab.append(ytr[d.topk(50,largest=False).indices])
    lab=torch.cat(lab).numpy().astype(np.int8); tag=('val' if val else 'test')+'_seed%d'%seed
    np.save(os.path.join(HERE,'nn',tag+'_nnlabels.npy'),lab); np.save(os.path.join(HERE,'nn',tag+'_probs.npy'),P)
    same=None
    if not val: same=float(np.abs(np.load(os.path.join(S1,'probs','plain_seed%d.npy'%seed))-P).max())
    else:
        f=os.path.join(HERE,'..','stage2-our-improvement','probs','val_seed%d.npy'%seed)
        if os.path.exists(f): same=float(np.abs(np.load(f)[0]-P).max())
    return dict(seed=seed,val=val,secs=time.time()-t0,max_diff_from_saved=same)
if __name__=='__main__':
    out=os.path.join(HERE,'runs3.json'); done=json.load(open(out)) if os.path.exists(out) else []; have={(r['seed'],r['val']) for r in done}
    jobs=[(s,True) for s in range(100,106)]+[(s,False) for s in range(15)]; jobs=[j for j in jobs if j not in have]; print(len(jobs),'networks',flush=True)
    with Pool(4) as pool:
        for r in pool.imap_unordered(job,jobs):
            done.append(r); json.dump(done,open(out,'w'),indent=0); print(r,flush=True)
