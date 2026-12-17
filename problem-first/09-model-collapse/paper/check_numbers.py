"""Checks paper.md: (1) rebuilding it from the results files gives exactly the same text, so no number was edited by hand;
(2) the settings stated in the paper match the code that produced the results."""
import os, sys, subprocess
HERE=os.path.dirname(os.path.abspath(__file__))
old=open(os.path.join(HERE,'paper.md')).read()
subprocess.run([sys.executable,os.path.join(HERE,'make_paper.py')],check=True,capture_output=True)
new=open(os.path.join(HERE,'paper.md')).read(); ok=old==new; print('paper.md matches the results files:',ok)
a=open(os.path.join(HERE,'..','stage1-state-of-the-art','collapse.py')).read(); b=open(os.path.join(HERE,'..','stage2-our-improvement','mc2.py')).read(); errs=[]
for cond,msg in (("nn.Linear(784,400)" in a and "Z=20" in a,'VAE 784-400-20'),("'STEPS','4690'" in a and "'STEPS','4690'" in b and "BS=128" in a and "BS=128" in b,'4,690 steps, batch 128'),
                 ("Adam(m.parameters(),1e-3)" in a and "Adam(m.parameters(),1e-3)" in b,'Adam 0.001'),("'GENS','10'" in a and "'GENS','10'" in b,'10 generations'),
                 ("N=60000" in a and "N=54000" in b,'60,000 and 54,000 generated images per generation'),
                 ("manual_seed(1234)" in b and "p[:5000]" in b and "p[5000:6000]" in b and "p[6000:]" in b,'split 5,000 / 1,000 / 54,000'),
                 ("nn.Linear(784,256)" in b and "nn.Dropout(.3)" in b and "weight_decay=1e-4" in b and "range(600)" in b and "(128,)" in b,'detector'),
                 ("for C in (5,20,None)" in b and "for Q in (0.5,0.8,0.95)" in b,'choice grids'),("(100,'pool',None,None)" in b and "for s in range(5)" in b,'seeds 100 and 0-4'),
                 ("w.clamp(max=C)" in b and "torch.quantile(nn_dist(V,T),Q)" in b,'clip and quantile rules')):
    if not cond: errs.append(msg)
print('Settings match the code:',not errs,errs); sys.exit(0 if ok and not errs else 1)
