"""Stage 1 tables for problem 27 (backdoors). Reads runs.json; writes results.md and summary.json."""
import os, json, numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); R=json.load(open(os.path.join(HERE,'runs.json')))
by={s:sorted([r for r in R if r['setting']==s],key=lambda r:r['seed']) for s in ('strip','ac')}
assert len(by['ac'])==5 and len(by['strip']) in (5,10)
by5={s:v[:5] for s,v in by.items()}   # seeds 0-4, the first planned set
ms=lambda v:'%.2f (%.2f)'%(100*np.mean(v),100*np.std(v,ddof=1)); S={}
md=['# Problem 27, stage 1: results','','Produced by `python3 report.py`. Seeds 0-4; mean (SD), in %. (Seeds 5-9 of the STRIP setting were added later for stage 3 and are in `runs.json`.)','','## STRIP setting (Gao et al. 2019)','',
    '| Measure | Mine | Paper |','|---|---|---|',
    '| Clean accuracy | %s | 98.86 |'%ms([r['clean_acc'] for r in by5['strip']]),'| Attack success | %s | 99.86 |'%ms([r['asr'] for r in by5['strip']]),'',
    '| Target FRR | Measured FRR | FAR (mine) | FAR (paper) | FAR per seed |','|---|---|---|---|---|']
paper={'frr3':0.75,'frr2':1.1,'frr1':1.85}
for f in ('frr3','frr2','frr1'):
    fr=[r['det'][f]['FRR'] for r in by5['strip']]; fa=[r['det'][f]['FAR'] for r in by5['strip']]; S[f]=dict(FRR=fr,FAR=fa)
    md.append('| %d%% | %s | %s | %.2f | %s |'%(int(f[3:]),ms(fr),ms(fa),paper[f],', '.join('%.2f'%(100*x) for x in fa)))
md+=['','## Activation clustering setting (Chen et al. 2019)','','| Measure | Mine, ICA (as the paper describes) | Mine, PCA to 10 dimensions instead | Paper |','|---|---|---|---|',
     '| Clean accuracy | %s | | |'%ms([r['clean_acc'] for r in by['ac']]),'| Attack success | %s | | |'%ms([r['asr'] for r in by['ac']])]
for k,lab,pp in (('acc','Detection accuracy','99.97'),('f1','Detection F1','99.96'),('tpr','Poisoned images caught',''),('fpr','Clean images flagged','')):
    a=[r['det']['ica'][k] for r in by['ac']]; b=[r['det']['pca'][k] for r in by['ac']]; S['ac_'+k]=dict(ica=a,pca=b)
    md.append('| %s | %s | %s | %s |'%(lab,ms(a),ms(b),pp))
S.update(strip_clean=[r['clean_acc'] for r in by5['strip']],strip_asr=[r['asr'] for r in by5['strip']],ac_clean=[r['clean_acc'] for r in by['ac']],ac_asr=[r['asr'] for r in by['ac']])
json.dump(S,open(os.path.join(HERE,'summary.json'),'w'),indent=1); open(os.path.join(HERE,'results.md'),'w').write('\n'.join(md)); print('\n'.join(md))
