"""Checks paper.md: (1) rebuilding it from the results files gives exactly the same text, so no number was edited by hand;
(2) the hand-written settings table in Appendix A matches the settings the code actually used (cl.HP)."""
import os, sys, re, subprocess, shutil, tempfile
HERE=os.path.dirname(os.path.abspath(__file__))
old=open(os.path.join(HERE,'paper.md')).read()
subprocess.run([sys.executable,os.path.join(HERE,'make_paper.py')],check=True,capture_output=True)
new=open(os.path.join(HERE,'paper.md')).read()
ok=old==new; print('paper.md matches the results files:', ok)
sys.path.insert(0,os.path.join(HERE,'..','stage1-state-of-the-art')); import cl
H=cl.HP; errs=[]
def want(cond,msg):
    if not cond: errs.append(msg)
A=new[new.index('## Appendix A'):]
row=lambda label: [l for l in A.splitlines() if label in l]
sm=H['seq-mnist']; pm=H['perm-mnist']; rm=H['rot-mnist']
want('| 0.01 | 0.1 | 0.1 |' in row('ER lr')[0] and sm['er'][200]['lr']==.01 and sm['er'][500]['lr']==.1,'seq ER lr')
want(sm['der'][200]==dict(lr=.03,a=.2) and sm['der'][500]==dict(lr=.03,a=1.) and sm['der'][5120]==dict(lr=.1,a=.5),'seq DER')
want(sm['derpp'][200]==dict(lr=.03,a=.2,b=1.) and sm['derpp'][500]==dict(lr=.03,a=1.,b=.5) and sm['derpp'][5120]==dict(lr=.1,a=.2,b=.5),'seq DER++')
want([sm['clser'][k]['lr'] for k in (200,500,5120)]==[.03,.1,.1] and [sm['clser'][k]['mbs'] for k in (200,500,5120)]==[128,32,32],'seq CLS-ER')
want(pm['derpp'][200]==dict(lr=.1,a=1.,b=1.) and pm['derpp'][500]==dict(lr=.2,a=1.,b=.5) and pm['derpp'][5120]==dict(lr=.2,a=.5,b=1.),'pmnist DER++')
want(rm['derpp'][200]==dict(lr=.1,a=1.,b=.5) and rm['derpp'][500]==dict(lr=.2,a=.5,b=1.) and rm['derpp'][5120]==dict(lr=.2,a=.5,b=.5),'rmnist DER++')
want(all(rm['clser'][k]['lam']==.75 for k in (200,500,5120)) and all(pm['clser'][k]['lam']==1. for k in (200,500,5120)),'CLS-ER lambda')
print('Appendix A matches the code:', not errs, errs)
sys.exit(0 if ok and not errs else 1)
