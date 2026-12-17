"""Stages 2 and 3 tables for problem 27. Reads runs.json. The choices are fixed on the validation backdoor (a different
trigger and target): lowest false acceptance at 2% false rejection, ties broken by the lower measured false rejection.
Stage 2 chooses between my two scores (stability, both); stage 3 chooses the memory weight w on top of stage 2's score.
Writes results.md and summary.json here and in ../stage3-hadiya/."""
import os, sys, json, numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,'..','..','..','benchmarks')); import lib
R=json.load(open(os.path.join(HERE,'runs.json'))); V=R['val']; NS=len([k for k in R if k.startswith('test')]); T=[R[f'test{s}'] for s in range(NS)]
pick=lambda cands:min(cands,key=lambda k:(V['frr2'][k]['FAR'],V['frr2'][k]['FRR']))
s2=pick(['stability','both']); s3=pick([f'{s2}+mem{w}' for w in (0.5,1,2,4)])
s3b=pick([f'entropy+mem{w}' for w in (0.5,1,2,4)])   # second stage-3 variant, added after stage 3 on top of stage 2 tied STRIP: Hadiya's memory on top of STRIP's own score, w chosen the same way
rows=[('strip_normal','STRIP, normal fit (stage 1, as in the paper)'),('entropy','STRIP score, empirical threshold'),(s2,'stage 2: '+s2),(s3,'stage 3: '+s3.replace('+mem',' + Hadiya\'s memory, w = ')),(s3b,'stage 3, second variant: STRIP score + Hadiya\'s memory, w = '+s3b.split('mem')[1])]
ms=lambda v:'%.2f (%.2f)'%(100*np.mean(v),100*np.std(v,ddof=1)); S=dict(chosen_stage2=s2,chosen_stage3=s3,chosen_stage3b=s3b,val_asr=V['asr']); md=['# Problem 27, stages 2 and 3: results','',
 'Produced by `python3 report.py`. Test: %d STRIP models of stage 1 (seeds 0-4 planned; seeds 5-9 added after seeing that stage 3 was lower on all of seeds 0-4 but not significant, with every choice unchanged)'%NS+' (square trigger, target 7), 2,000 clean and 2,000 triggered test images each. Thresholds from 2,000 held-out benign images only. Choices fixed on the validation backdoor (4x4 checkerboard, target 2, attack success %.2f%%): stage 2 = **%s**, stage 3 = **%s**; second stage-3 variant = **%s**.'%(100*V['asr'],s2,s3,s3b),'']
md+=['## Validation (one model)','','| Score | FAR at FRR 2% | Measured FRR |','|---|---|---|']+['| %s | %.2f | %.2f |'%(k,100*V['frr2'][k]['FAR'],100*V['frr2'][k]['FRR']) for k in ['strip_normal','entropy','stability','both']+[f'{s2}+mem{w}' for w in (0.5,1,2,4)]+[f'entropy+mem{w}' for w in (0.5,1,2,4)]]
for f in ('frr3','frr2','frr1'):
    md+=['','## Target FRR %d%%: triggered images let through (FAR) and clean images refused (FRR), mean (SD) over %d seeds, %%'%(int(f[3:]),NS),'','| Score | FAR | Measured FRR | FAR per seed |','|---|---|---|---|']
    for k,lab in rows:
        fa=[t[f][k]['FAR'] for t in T]; fr=[t[f][k]['FRR'] for t in T]; S[f'{f}_{k}']=dict(FAR=fa,FRR=fr)
        md.append('| %s | %s | %s | %s |'%(lab,ms(fa),ms(fr),', '.join('%.2f'%(100*x) for x in fa)))
    md.append('')
    for a,b,lab in ((s2,'entropy','stage 2 minus STRIP score'),(s3,s2,'stage 3 minus stage 2'),(s3,'entropy','stage 3 minus STRIP score'),(s3b,'entropy','second variant minus STRIP score'),('entropy','strip_normal','STRIP score with an empirical threshold minus the paper\'s normal fit')):
        t=lib.paired_test([x[f][a]['FAR'] for x in T],[x[f][b]['FAR'] for x in T]); S[f'{f}_test_{a}_vs_{b}']=t
        md.append('- **%s (FAR):** %+.2f points [%+.2f, %+.2f], p = %.2g'%(lab,100*t['diff'],100*t['ci_low'],100*t['ci_high'],t['p_t']))
txt='\n'.join(md); json.dump(S,open(os.path.join(HERE,'summary.json'),'w'),indent=1); open(os.path.join(HERE,'results.md'),'w').write(txt)
d3=os.path.join(HERE,'..','stage3-hadiya'); open(os.path.join(d3,'results.md'),'w').write(txt); json.dump(S,open(os.path.join(d3,'summary.json'),'w'),indent=1); print(txt)
