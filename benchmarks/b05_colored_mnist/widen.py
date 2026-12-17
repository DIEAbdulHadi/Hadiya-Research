"""Widens the settings at the edge of cmnist.py's grid for Just Train Twice and hers (longer first stage,
smaller upweighting), chooses again on the training environments only, and rewrites the proof table if the
choice changes. Output: results_widen.txt."""
import sys, os, numpy as np
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from multiprocessing import Pool
import cmnist as c, lib, report
if __name__=='__main__':
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    pool=Pool(2); out=[]
    old=[{'T1':200,'up':5}]; new=[{'T1':t,'up':u} for t in [200,400] for u in [2,5] if not (t==200 and u==5)]
    per={}
    for meth in ['jtt','hadiya']:
        res={str(P):np.array(pool.map(c.run,[(meth,P,s) for s in range(5)])) for P in old+new}
        best=max(res,key=lambda k:res[k][:,0].mean())
        for k,v in res.items(): out.append('%s %-22s train-env validation %.4f  test %.4f'%(meth,k,v[:,0].mean(),v[:,2].mean()))
        out.append('%s chose %s'%(meth,best)); per[meth]=list(res[best][:,2])
    out.append(report.report('Widened grid, settings chosen on the training environments',per))
    open('results_widen.txt','w').write('\n'.join(out)+'\n'); print('\n'.join(out))
