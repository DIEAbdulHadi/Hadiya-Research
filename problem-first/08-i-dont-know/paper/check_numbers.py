"""Checks paper.md: (1) rebuilding it from the results files gives exactly the same text, so no number was edited by hand;
(2) the settings in Appendix A and Section 3 match the code that produced the results."""
import os, sys, subprocess, json
HERE=os.path.dirname(os.path.abspath(__file__))
old=open(os.path.join(HERE,'paper.md')).read()
subprocess.run([sys.executable,os.path.join(HERE,'make_paper.py')],check=True,capture_output=True)
new=open(os.path.join(HERE,'paper.md')).read(); ok=old==new; print('paper.md matches the results files:',ok)
S1=os.path.join(HERE,'..','stage1-state-of-the-art'); sys.path.insert(0,S1); import inspect, sel
src=inspect.getsource(sel); errs=[]
def want(c,m):
    if not c: errs.append(m)
want("T[b]=.9*T[b]+.1*" in src,'SAT momentum 0.9')
want("int(.2*epochs)" in src and "epochs=10" in src,'warm-up 2 of 10 epochs')
want("mc=20" in src,'20 dropout passes')
want("lr=.05,momentum=.9,weight_decay=5e-4" in src and "StepLR(opt,3,.5)" in src,'optimiser')
want("manual_seed(1234)" in src and "p[5000:],p[:5000]" in src,'held-out split')
rep=inspect.getsource(__import__('report')); want("(k,k+5,k+10)" in rep,'ensemble of 3')
want("Ensemble size | 3" in new and "SAT target momentum | 0.9" in new and "MC dropout passes | 20" in new,'appendix rows')
print('Settings match the code:',not errs,errs); sys.exit(0 if ok and not errs else 1)
