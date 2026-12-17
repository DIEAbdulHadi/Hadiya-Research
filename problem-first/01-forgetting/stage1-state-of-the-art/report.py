"""Tables for stage 1: our reruns (mean and SD over 10 seeds) beside the numbers the papers report.
Published numbers: Buzzega et al. 2020 (DER/DER++, Table 2 and Table 4, 10 runs), Arani et al. 2022 (CLS-ER, Table 1),
Zhuo et al. 2023 (SER, Table 2, Domain-IL only). A rerun 'matches' when it is within 2 published SDs (or 2 points)."""
import json, os, numpy as np
HERE=os.path.dirname(os.path.abspath(__file__))
PUB={  # (bench, method, buffer): (mean, sd)
('seq-mnist','sgd',0):(19.60,.04),('seq-mnist','joint',0):(95.57,.24),
('seq-mnist','er',200):(80.43,1.89),('seq-mnist','er',500):(86.12,1.89),('seq-mnist','er',5120):(93.40,1.29),
('seq-mnist','der',200):(84.55,1.64),('seq-mnist','der',500):(90.54,1.18),('seq-mnist','der',5120):(94.90,.57),
('seq-mnist','derpp',200):(85.61,1.40),('seq-mnist','derpp',500):(91.00,1.49),('seq-mnist','derpp',5120):(95.30,1.20),
('seq-mnist','clser',200):(89.54,.21),('seq-mnist','clser',500):(92.05,.32),('seq-mnist','clser',5120):(95.73,.11),
('perm-mnist','sgd',0):(40.70,2.33),('perm-mnist','joint',0):(94.33,.17),
('perm-mnist','er',200):(72.37,.87),('perm-mnist','er',500):(80.60,.86),('perm-mnist','er',5120):(89.90,.13),
('perm-mnist','der',200):(81.74,1.07),('perm-mnist','der',500):(87.29,.46),('perm-mnist','der',5120):(91.66,.11),
('perm-mnist','derpp',200):(83.58,.59),('perm-mnist','derpp',500):(88.21,.39),('perm-mnist','derpp',5120):(92.26,.17),
('perm-mnist','clser',200):(84.63,.40),('perm-mnist','clser',500):(88.30,.14),('perm-mnist','clser',5120):(92.03,.05),
('perm-mnist','ser',200):(82.76,.62),('perm-mnist','ser',500):(88.58,.51),
('rot-mnist','sgd',0):(67.66,8.53),('rot-mnist','joint',0):(95.76,.04),
('rot-mnist','er',200):(85.01,1.90),('rot-mnist','er',500):(88.91,1.44),('rot-mnist','er',5120):(93.45,.56),
('rot-mnist','der',200):(90.04,2.61),('rot-mnist','der',500):(92.24,1.12),('rot-mnist','der',5120):(94.14,.31),
('rot-mnist','derpp',200):(90.43,1.87),('rot-mnist','derpp',500):(92.77,1.05),('rot-mnist','derpp',5120):(94.65,.33),
('rot-mnist','clser',200):(92.26,.18),('rot-mnist','clser',500):(94.06,.07),('rot-mnist','clser',5120):(94.25,.06),
('rot-mnist','ser',200):(91.78,.81),('rot-mnist','ser',500):(92.14,.63)}
NAMES={'sgd':'Fine-tuning (lower bound)','joint':'Joint training (upper bound)','er':'ER','der':'DER','derpp':'DER++','erace':'ER-ACE','clser':'CLS-ER','ser':'SER'}
def table():
    R=json.load(open(os.path.join(HERE,'results.json'))); by={}
    for r in R: by.setdefault(tuple(r['job'][:3]),[]).append(100*r['acc'])
    md=[]
    for bench,title in [('seq-mnist','Seq-MNIST, Class-IL'),('perm-mnist','Permuted MNIST, Domain-IL'),('rot-mnist','Rotated MNIST, Domain-IL')]:
        md+=['### '+title,'','| Method | Buffer | Ours: mean (SD), n | Published: mean (SD) | Matches? |','|---|---|---|---|---|']
        for m in NAMES:
            for buf in ((0,) if m in ('sgd','joint') else (200,500,5120)):
                v=by.get((bench,m,buf))
                if not v: continue
                pub=PUB.get((bench,m,buf)); ok=''
                if pub: ok='yes' if abs(np.mean(v)-pub[0])<=max(2*pub[1],2.) else ('no, higher' if np.mean(v)>pub[0] else 'no, lower')
                md.append('| %s | %s | %.2f (%.2f), %d | %s | %s |'%(NAMES[m],buf or '-',np.mean(v),np.std(v,ddof=1),len(v),('%.2f (%.2f)'%pub) if pub else 'not published here',ok or '-'))
        md.append('')
    return '\n'.join(md),by
if __name__=='__main__':
    md,_=table(); open(os.path.join(HERE,'results_vs_published.md'),'w').write('# Stage 1: reruns against published numbers\n\nProduced by `python3 report.py` from `results.json`.\n\n'+md); print(md)
