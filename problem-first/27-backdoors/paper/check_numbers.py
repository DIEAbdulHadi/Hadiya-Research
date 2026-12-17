"""Checks paper.md: (1) rebuilding it from the results files gives exactly the same text; (2) the stated settings match the code."""
import os, sys, subprocess
HERE=os.path.dirname(os.path.abspath(__file__))
old=open(os.path.join(HERE,'paper.md')).read(); subprocess.run([sys.executable,os.path.join(HERE,'make_paper.py')],check=True,capture_output=True)
ok=old==open(os.path.join(HERE,'paper.md')).read(); print('paper.md matches the results files:',ok)
a=open(os.path.join(HERE,'..','stage1-state-of-the-art','bd.py')).read(); b=open(os.path.join(HERE,'..','stage2-our-improvement','s2.py')).read(); errs=[]
for cond,msg in (("nn.Conv2d(1,16,5)" in a and "nn.Conv2d(16,32,5)" in a and "nn.Linear(32*4*4,128)" in a,'CNN sizes'),
                 ("Adam(m.parameters(),1e-3)" in a and "range(0,len(y),128)" in a and "epochs=20" in a,'Adam 0.001, batch 128, 20 epochs'),
                 ("[:600]" in a and "y[idx]=7" in a and "x[:,:,25:28,25:28]=1." in a,'600 images, target 7, 3x3 square'),
                 ("len(y)//10" in a and "(y[idx]+1)%10" in a,'all-to-all 10%'),("FastICA(10" in a and "PCA(10" in a and "KMeans(2" in a,'10 dimensions, 2-means'),
                 ("N=100" in a and "N=100" in b,'100 superimposed copies'),("k=10" in b,'10 nearest'),("y[idx]=2" in b and "x[:,:,1:5,1:5]" in b,'validation backdoor'),
                 ("H=Xh[:5000]" in b and "B=Xh[5000:7000]" in b and "Xte[:2000]" in b,'held-out and test sets')):
    if not cond: errs.append(msg)
print('Settings match the code:',not errs,errs); sys.exit(0 if ok and not errs else 1)
