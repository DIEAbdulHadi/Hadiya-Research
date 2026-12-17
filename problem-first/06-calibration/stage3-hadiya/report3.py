"""Stage 3 table for problem 6: Hadiya's oddness as an input to the temperature, on top of stage 2's adaptive temperature.
Fitted on the held-out images at all 13 angles and chosen by held-out ECE over all angles, exactly as in stage 2;
the test images are used once. Writes select3.json, summary3.json and results.md."""
import os, sys, json, numpy as np, torch
HERE=os.path.dirname(os.path.abspath(__file__)); S2=os.path.join(HERE,'..','stage2-our-improvement')
sys.path.insert(0,S2); import cal2
from cal2 import logp_of, fit, apply, score, softmax, lib, ANGLES, data
def odd_of(seeds,split):
    """mean over members of each member's standardised oddness (standardised on its own held-out images, all angles)"""
    O=[]
    for s in seeds:
        d=np.load(os.path.join(HERE,'odd','plain_seed%d.npz'%s)); v=d['val']; O.append((d[split]-v.mean())/(v.std()+1e-9))
    return np.mean(O,0)
def fit3(Z,y,O,useH):
    Zt=torch.tensor(Z.reshape(-1,10),dtype=torch.float64); yt=torch.tensor(np.tile(y,Z.shape[0])); o=torch.tensor(O.reshape(-1),dtype=torch.float64)
    H=-(Zt.exp()*Zt).sum(1); mu,sd=float(H.mean()),float(H.std())+1e-9; u=(H-mu)/sd; om,osd=float(o.mean()),float(o.std())+1e-9; w=(o-om)/osd
    p=torch.zeros(3,dtype=torch.float64,requires_grad=True); opt=torch.optim.LBFGS([p],max_iter=200,line_search_fn='strong_wolfe')
    def closure():
        opt.zero_grad(); T=torch.exp(p[0]+(p[1]*u if useH else 0*u)+p[2]*w); l=torch.nn.functional.cross_entropy(Zt/T[:,None],yt); l.backward(); return l
    opt.step(closure); a,b,c=p.detach().tolist(); return (a,b if useH else 0.,mu,sd,c,om,osd)
def apply3(Z,O,prm):
    a,b,mu,sd,c,om,osd=prm; H=-(np.exp(Z)*Z).sum(-1); T=np.exp(a+b*(H-mu)/sd+c*(O-om)/osd); return softmax(Z/T[...,None])
if __name__=='__main__':
    _,_,_,yv,_,yt=data(); yv=yv.numpy(); yt=yt.numpy()
    groups={'one':[(k,) for k in range(5)],'ens':[(k,k+5,k+10) for k in range(5)]}; sel={}; test={}
    for cls,G in groups.items():
        vals={}; tests={}
        for g in G:
            Zv=logp_of('plain',g,'val'); Zt=logp_of('plain',g,'test'); Ov=odd_of(g,'val'); Ot=odd_of(g,'test')
            prm=fit(Zv,yv,True); vals.setdefault('ats_shift',[]).append(score(apply(Zv,prm),yv)['all']['ece']); tests.setdefault('ats_shift',[]).append(score(apply(Zt,prm),yt))
            prm=fit(Zv[:1],yv,False); tests.setdefault('ts_clean',[]).append(score(apply(Zt,prm),yt))
            for n,useH in (('odd_shift',False),('both_shift',True)):
                prm=fit3(Zv,yv,Ov,useH); vals.setdefault(n,[]).append(score(apply3(Zv,Ov,prm),yv)['all']['ece']); tests.setdefault(n,[]).append(dict(score(apply3(Zt,Ot,prm),yt),params=list(prm)))
        v={n:float(np.mean(x)) for n,x in vals.items()}; ch=min(v,key=lambda n:(round(v[n],2),n!='ats_shift'))   # ties go to stage 2's fix
        sel[cls]=dict(val_all_angles_ece=v,chosen=ch); test[cls]=tests
    json.dump(sel,open(os.path.join(HERE,'select3.json'),'w'),indent=1)
    md=['# Stage 3: Hadiya\'s oddness in the temperature','','Produced by `python3 report3.py`. ECE in %, mean (SD) over 5 seeds; paired t-tests by seed.','']; S={}
    for cls,title in (('one','One network'),('ens','Deep ensemble of 3')):
        T=test[cls]; ch=sel[cls]['chosen']
        md+=['## '+title,'','Held-out ECE over all 13 angles: '+', '.join('%s %.2f'%(n,x) for n,x in sorted(sel[cls]['val_all_angles_ece'].items(),key=lambda t:t[1]))+'. Chosen: **%s**.'%ch,'',
             '| Fix | Clean ECE | Shifted ECE | Shifted NLL | ECE, all 13 angles |','|---|---|---|---|---|']
        f=lambda n,part,m,d=2:'%.*f (%.*f)'%(d,np.mean([r[part][m] for r in T[n]]),d,np.std([r[part][m] for r in T[n]],ddof=1))
        for n in ('odd_shift','both_shift','ats_shift','ts_clean'):
            md.append('| %s%s | %s | %s | %s | %s |'%(n,' (chosen)' if n==ch else '',f(n,'clean','ece'),f(n,'shifted','ece'),f(n,'shifted','nll',3),f(n,'all','ece')))
        S[cls]={n:{part:{m:[r[part][m] for r in T[n]] for m in ('ece','nll','brier')} for part in ('clean','shifted','all')} for n in T}
        S[cls]['chosen']=ch; S[cls]['val']=sel[cls]['val_all_angles_ece']; md.append('')
        for n in ('odd_shift','both_shift'):
            for part in ('all','clean','shifted'):
                t=lib.paired_test([r[part]['ece'] for r in T[n]],[r[part]['ece'] for r in T['ats_shift']]); S[cls]['%s_vs_ats_%s'%(n,part)]=t
                md.append('- **%s minus stage 2 (ats_shift), %s ECE:** %+.2f [%+.2f, %+.2f], p = %.2g'%(n,part,t['diff'],t['ci_low'],t['ci_high'],t['p_t']))
        md.append('')
    json.dump(S,open(os.path.join(HERE,'summary3.json'),'w'),indent=0)
    open(os.path.join(HERE,'results.md'),'w').write('\n'.join(md)); print('\n'.join(md))
