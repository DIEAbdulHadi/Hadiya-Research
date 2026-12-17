"""Checks paper.md: (1) rebuilding it from the results files gives exactly the same text, so no number was edited by hand;
(2) the settings stated in the paper match the code that produced the results."""
import os, sys, subprocess
HERE=os.path.dirname(os.path.abspath(__file__))
old=open(os.path.join(HERE,'paper.md')).read()
subprocess.run([sys.executable,os.path.join(HERE,'make_paper.py')],check=True,capture_output=True)
new=open(os.path.join(HERE,'paper.md')).read(); ok=old==new; print('paper.md matches the results files:',ok)
a=open(os.path.join(HERE,'..','stage1-state-of-the-art','adv.py')).read(); b=open(os.path.join(HERE,'..','stage2-our-improvement','adv2.py')).read()
c=open(os.path.join(HERE,'..','..','06-calibration','stage1-state-of-the-art','cal.py')).read(); errs=[]
for cond,msg in (("EPS=0.3" in a,'eps 0.3'),("pgd(net,x,y,EPS,.1,5)" in a,'training PGD 5 steps of 0.1'),
                 ("def train(kind,seed,epochs=3)" in a and "def train(kind,seed,epochs=3)" in b,'3 epochs'),
                 ("lr=.05,momentum=.9,weight_decay=5e-4" in a and "StepLR(opt,1,.5)" in a,'lr 0.05 halved every epoch, wd 5e-4'),
                 ("6.*F.kl_div" in a,'TRADES beta 6'),("pgd(net,x,y,EPS,.01,40)" in a and "pgd(net,x,y,EPS,.01,100,restarts=2)" in a,'evaluation attacks'),
                 ("xt[:1000]" in a,'attacks on first 1,000 test images'),("min(1.,(step+1)/per)" in b and ".1*e/EPS" in b,'ramp over first epoch, step scaled'),
                 ("mul_(.999)" in b,'EMA decay 0.999'),("xv[:1000]" in b,'choice on 1,000 held-out images'),
                 ("manual_seed(1234)" in c and "p[5000:]" in c,'held-out split of 5,000')):
    if not cond: errs.append(msg)
d3=os.path.join(HERE,'..','stage3-hadiya')
if os.path.exists(os.path.join(d3,'summary3.json')):
    h=open(os.path.join(d3,'h3.py')).read(); k=open(os.path.join(d3,'attack3.py')).read()
    for cond,msg in (("avg_pool2d(x,2)" in h and "avg_pool2d(F.pad(x,(1,1,1,1),mode='replicate'),3,stride=1)" in h,'stage 3 views'),
                     ("'STEPS','100'" in k and "alpha=.01" in k and "'NATT','1000'" in k,'stage 3 attacks: PGD-100, step 0.01, 1,000 images'),
                     ("range(3)" in k and "range(2)" in k,'stage 3: 3 targeted labels, 2 untargeted starts'),
                     ("torch.quantile(pv,1-cov)" in k,'stage 3: equal clean coverage on held-out images')):
        if not cond: errs.append(msg)
print('Settings match the code:',not errs,errs); sys.exit(0 if ok and not errs else 1)
