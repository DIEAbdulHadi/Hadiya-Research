"""Problem 7 (adversarial examples), stage 3: Hadiya's family on top of the stage-2 method (PGD adversarial training with
a ramped attack budget).

Her way (first tested on its own in benchmarks/b11_adversarial/): a family of three members that see the same image
differently, each adversarially trained, and she answers only when all three agree; otherwise she says "I don't know".
  raw      the stage-2 network itself (same seed, so the same network as stage 2; checked by its clean accuracy)
  coarse   the same network type looking at a 2x2-averaged copy of the image
  smooth   the same network type looking at a 3x3-averaged (blurred) copy
Each member gets its own seed (s, s+100, s+200) and is trained exactly as in stage 2 through its own view.
The rival is the stage-2 network alone, refusing when its top probability is below a threshold set so that it refuses
as often as the family does on the clean held-out images (equal clean coverage).
Measure under attack: harm = share of attacked test images answered wrongly (a refusal is not harm), and robust
accuracy = share answered correctly. Both are attacked with full knowledge (see attack3.py).
  python3 h3.py train     # 15 networks (about an hour on 4 CPU cores); saves nets/
  python3 attack3.py      # attacks on the first 1,000 test images, 5 seeds
  python3 report3.py"""
import os, sys, json, time, numpy as np, torch, torch.nn as nn, torch.nn.functional as F
from multiprocessing import Pool
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,'..','stage1-state-of-the-art')); sys.path.insert(0,os.path.join(HERE,'..','stage2-our-improvement'))
import adv, adv2
from adv import EPS, pgd, cal
torch.set_num_threads(1)
VIEWS={'raw':0,'coarse':100,'smooth':200}
class Viewed(nn.Module):
    def __init__(s,view): super().__init__(); s.view=view; s.net=adv.Net()
    def see(s,x):
        if s.view=='coarse': return F.interpolate(F.avg_pool2d(x,2),scale_factor=2,mode='nearest')
        if s.view=='smooth': return F.avg_pool2d(F.pad(x,(1,1,1,1),mode='replicate'),3,stride=1)
        return x
    def forward(s,x): return s.net(s.see(x))
def train_job(j):
    view,seed=j; t0=time.time(); adv2.Net=lambda: Viewed(view)
    net,_=adv2.train('pgd_at_ramp',seed+VIEWS[view]); net.eval()
    torch.save(net.state_dict(),os.path.join(HERE,'nets','%s_seed%d.pt'%(view,seed)))
    _,_,_,_,xt,yt=cal.data()
    with torch.no_grad(): clean=100*float((torch.cat([net(xt[i:i+2000]) for i in range(0,10000,2000)]).argmax(1)==yt).float().mean())
    return dict(view=view,seed=seed,clean=clean,secs=time.time()-t0)
def load(view,seed):
    m=Viewed(view); m.load_state_dict(torch.load(os.path.join(HERE,'nets','%s_seed%d.pt'%(view,seed)))); m.eval()
    for p in m.parameters(): p.requires_grad_(False)
    return m
if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='train':
        log=os.path.join(HERE,'train3.json'); done=json.load(open(log)) if os.path.exists(log) else []; have={(r['view'],r['seed']) for r in done}
        jobs=[(v,s) for s in range(5) for v in VIEWS if (v,s) not in have]; print(len(jobs),'networks',flush=True)
        with Pool(4) as pool:
            for r in pool.imap_unordered(train_job,jobs):
                done.append(r); json.dump(done,open(log,'w'),indent=0); print(r,flush=True)
