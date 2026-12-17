"""Benchmark 11, firmer: the strongest attacks together, on 1,000 test images and 5 seeds (the masking checks
and APGD ran on 500 images and 2 seeds). For her family and for the abstaining rival at equal clean coverage,
eps = 0.1, the worst case per image over:
  PGD-40 (untargeted and targeted, 2 starts; the benchmark's attacks)
  APGD-CE and APGD-T with the DLR loss on the weakest member, 3 targets, 100 iterations (adv_apgd.py)
  the adaptive margin attack on the weakest member, 3 targets, 100 steps, 2 starts (adv_sanity.py)
Paired tests over the 5 seeds. Output: results_firm.md, results_firm_per_seed.csv."""
import numpy as np, sys, os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
import adv_bench as A, adv_apgd as G, adv_sanity as Sn
from multiprocessing import Pool
N=1000; EPS=0.1
def run(seed):
    r=np.random.default_rng(seed+900)
    mad=A.train(A.Member('raw',256,seed*10+1),EPS,seed*10+1)
    fam=[mad,A.train(A.Member('coarse',256,seed*10+4),EPS,seed*10+4),A.train(A.Member('raw',512,seed*10+5),EPS,seed*10+5)]
    Xv,yv=A.Xtr[-5000:],A.ytr[-5000:]; _,okv=A.decide('hadiya',fam,Xv); conf=A.softmax(mad.logits(Xv)).max(1); thr=np.quantile(conf,1-okv.mean())
    X,y=A.Xte[:N],A.yte[:N]; out={}
    for name,f in [('madry_abstain',[mad]),('hadiya',fam)]:
        z=A.fam_logits(f,X); zc=z.copy(); zc[np.arange(N),y]=-np.inf; top3=np.argsort(-zc,1)[:,:3]
        Xs=[A.pgd(f,X,y,EPS,40,r,starts=2),A.pgd(f,X,y,EPS,40,r,target=top3[:,0],starts=2),
            G.apgd(lambda Xa:G.ce_obj(f,Xa,y),X,EPS,100,r)]+[G.apgd(lambda Xa,t=top3[:,k]:G.dlr_t_obj(f,Xa,y,t),X,EPS,100,r) for k in range(3)]+\
           [Sn.margin_attack(f,X,y,EPS,100,2,r,top3[:,k]) for k in range(3)]
        harm=np.zeros(N,bool); right=np.ones(N,bool)
        for Xa in Xs:
            assert np.abs(Xa-X).max()<=EPS+1e-5
            a,ok=A.decide(name,f,Xa,thr); harm|=ok&(a!=y); right&=ok&(a==y)
        a,ok=A.decide(name,f,X,thr)
        out[name]=dict(harm=float(harm.mean()),robust_acc=float(right.mean()),clean_acc=float(np.mean(ok&(a==y))),coverage=float(ok.mean()))
    return out
if __name__=='__main__':
    import report, lib
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    R=Pool(4).map(run,range(5))
    per={k:{n:[R[s][n][k] for s in range(5)] for n in ['madry_abstain','hadiya']} for k in ['harm','robust_acc','clean_acc','coverage']}
    md=['# Benchmark 11, firmer: every strong attack together, 1,000 images, 5 seeds (eps 0.1)','',
        'Worst case per image over PGD-40 (2 attacks), APGD-CE, APGD-T with DLR (3 targets) and the adaptive margin attack on the weakest member (3 targets). The rival abstains as often as she does on clean validation images.','',
        report.report('Harm: share answered wrongly under the worst attack (lower is better)',per['harm'],higher_better=False),
        report.report('Robust accuracy: share answered correctly under the worst attack (higher is better)',per['robust_acc']),
        'Clean accuracy: '+', '.join('%s %.4f'%(n,np.mean(v)) for n,v in per['clean_acc'].items()),
        'Clean coverage: '+', '.join('%s %.4f'%(n,np.mean(v)) for n,v in per['coverage'].items())]
    rows=[]
    for k in per: rows+=report.raw_rows(per[k],range(5),{'metric':k})
    lib.write_csv('results_firm_per_seed.csv',rows); open('results_firm.md','w').write('\n'.join(md)+'\n'); print('\n'.join(md))
