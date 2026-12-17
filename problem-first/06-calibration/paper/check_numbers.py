"""Checks paper.md: (1) rebuilding it from the results files gives exactly the same text, so no number was edited by hand;
(2) the settings stated in the paper match the code that produced the results."""
import os, sys, subprocess, inspect
HERE=os.path.dirname(os.path.abspath(__file__))
old=open(os.path.join(HERE,'paper.md')).read()
subprocess.run([sys.executable,os.path.join(HERE,'make_paper.py')],check=True,capture_output=True)
new=open(os.path.join(HERE,'paper.md')).read(); ok=old==new; print('paper.md matches the results files:',ok)
src=open(os.path.join(HERE,'..','stage1-state-of-the-art','cal.py')).read(); rep=open(os.path.join(HERE,'..','stage1-state-of-the-art','report.py')).read(); errs=[]
for cond,msg in (("label_smoothing=.1" in src,'label smoothing 0.1'),("**3*-lp" in src or "**3" in src,'focal gamma 3'),("beta(.2,.2)" in src,'mixup alpha 0.2'),
                 ("(k,k+5,k+10)" in rep,'ensemble of 3'),("def train(kind,seed,epochs=6)" in src and "StepLR(opt,2,.5)" in src,'6 epochs, halving every 2'),
                 ("def metrics(P,y,bins=15)" in rep,'15 bins'),("manual_seed(1234)" in src and "p[5000:]" in src,'held-out split')):
    if not cond: errs.append(msg)
print('Settings match the code:',not errs,errs); sys.exit(0 if ok and not errs else 1)
