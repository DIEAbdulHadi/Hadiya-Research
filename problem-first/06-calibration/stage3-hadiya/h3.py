"""Problem 6 (calibration under rotation), stage 3: Hadiya's "how odd is this moment" rule, on top of the stage-2 method.

Stage 2 chose an adaptive temperature, log T = a + b * (standardised entropy of the prediction), fitted on the held-out
images at all 13 angles. Hadiya keeps a record of how often she is right by how odd a moment is, where oddness is how far
the moment lies from what she lived (first tested on its own in benchmarks/b07_calibration/). Here that becomes a second
input to the temperature: the mean distance from the image to its 10 nearest training images in the network's own
features (the 128 units before the output layer). Candidates, fitted and chosen exactly as in stage 2:
  ats_shift      stage 2's choice (entropy only), refitted here: gives exactly stage 2's numbers
  odd_shift      log T = a + c * (standardised oddness)
  both_shift     log T = a + b * entropy + c * oddness
For the ensemble of 3, oddness is the mean of the members' oddness.
This script retrains the same 15 plain networks of stage 1 (same seeds; outputs checked against the saved logits) and
keeps each image's oddness at every angle.
  python3 h3.py          # 15 networks, about 40 minutes on 4 CPU cores
  python3 report3.py"""
import os, sys, json, time, numpy as np, torch, torch.nn.functional as F
from multiprocessing import Pool
HERE=os.path.dirname(os.path.abspath(__file__)); S1=os.path.join(HERE,'..','stage1-state-of-the-art'); sys.path.insert(0,S1)
import cal
torch.set_num_threads(1)
def feats(net,x):
    with torch.no_grad():
        net.eval(); out=[]
        for i in range(0,len(x),2000):
            h=cal.norm(x[i:i+2000]); h=F.relu(net.c1(h)); h=F.max_pool2d(F.relu(net.c2(h)),2); out.append(F.relu(net.f1(h.flatten(1))))
        return torch.cat(out)
def oddness(Fq,Ftr,k=10):
    return torch.cat([torch.cdist(Fq[i:i+1000],Ftr).topk(k,largest=False).values.mean(1) for i in range(0,len(Fq),1000)])
def job(seed):
    t0=time.time(); net,xva,xte=cal.train('plain',seed); xtr=cal.data()[0]; Ftr=feats(net,xtr); out={}; diff=0.
    old=np.load(os.path.join(S1,'logits','plain_seed%d.npz'%seed))
    for split,x in (('val',xva),('test',xte)):
        O=[]
        for k,a in enumerate(cal.ANGLES):
            xr=cal.rotate(x,a); O.append(oddness(feats(net,xr),Ftr).numpy().astype(np.float32))
            if a in (0,90): diff=max(diff,float(np.abs(cal.logits(net,xr).astype(np.float32)-old[split][k].astype(np.float32)).max()))
        out[split]=np.stack(O)
    np.savez_compressed(os.path.join(HERE,'odd','plain_seed%d.npz'%seed),**out)
    return dict(seed=seed,secs=time.time()-t0,max_logit_diff_from_saved=diff)
if __name__=='__main__':
    log=os.path.join(HERE,'runs3.json'); done=json.load(open(log)) if os.path.exists(log) else []; have={r['seed'] for r in done}
    jobs=[s for s in range(15) if s not in have]; print(len(jobs),'networks',flush=True)
    with Pool(4) as pool:
        for r in pool.imap_unordered(job,jobs):
            done.append(r); json.dump(done,open(log,'w'),indent=0); print(r,flush=True)
