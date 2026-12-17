"""Checks paper.md: (1) rebuilding it from the results files gives exactly the same text; (2) the stated protocol matches the code."""
import os, sys, subprocess
HERE=os.path.dirname(os.path.abspath(__file__))
old=open(os.path.join(HERE,'paper.md')).read()
subprocess.run([sys.executable,os.path.join(HERE,'make_paper.py')],check=True,capture_output=True)
new=open(os.path.join(HERE,'paper.md')).read(); ok=old==new; print('paper.md matches the results files:',ok)
src=open(os.path.join(HERE,'..','stage1-state-of-the-art','plast.py')).read(); errs=[]
for c,m in (("range(0,10000,16)" in src,'batch 16 over 10,000 images'),("rng.choice(len(Y),10000" in src,'10,000 images'),("per_task[-50:]" in src,'last 50 tasks'),("torch.optim.Adam" in src,'Adam')):
    if not c: errs.append(m)
print('Protocol matches the code:',not errs,errs); sys.exit(0 if ok and not errs else 1)
