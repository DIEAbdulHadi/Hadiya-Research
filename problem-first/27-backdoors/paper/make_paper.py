"""Builds paper.md from template.md: every {{key}} is filled from the results files, so no number is typed by hand.
Run: python3 make_paper.py   (then check_numbers.py confirms the paper matches the files and the code)"""
import os, sys, json, re, numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.join(HERE,'..')
S1=json.load(open(os.path.join(ROOT,'stage1-state-of-the-art','summary.json')))
D2=os.path.join(ROOT,'stage2-our-improvement'); S2=json.load(open(os.path.join(D2,'summary.json'))); R2=json.load(open(os.path.join(D2,'runs.json')))
V={}; pc=lambda v:'%.2f'%(100*np.mean(v)); sd=lambda v:'%.2f'%(100*np.std(v,ddof=1))
for k in ('strip_clean','strip_asr','ac_clean','ac_asr'): V[k]=pc(S1[k][:5]); V[k+'_sd']=sd(S1[k][:5])
for f in ('frr3','frr2','frr1'): V[f'{f}_far']=pc(S1[f]['FAR']); V[f'{f}_frr']=pc(S1[f]['FRR']); V[f'{f}_max']='%.2f'%(100*max(S1[f]['FAR'])); V[f'{f}_min']='%.2f'%(100*min(S1[f]['FAR']))
for k in ('acc','f1','tpr','fpr'):
    for red in ('ica','pca'): V[f'ac_{k}_{red}']=pc(S1['ac_'+k][red]); V[f'ac_{k}_{red}_sd']=sd(S1['ac_'+k][red])
s2,s3,s3b=S2['chosen_stage2'],S2['chosen_stage3'],S2['chosen_stage3b']; V['w3']=s3.split('mem')[1]; V['w3b']=s3b.split('mem')[1]; V['val_asr']='%.2f'%(100*S2['val_asr'])
NAME={'strip_normal':'nf','entropy':'ent',s2:'s2',s3:'s3',s3b:'s3b'}
for f in ('frr3','frr2','frr1'):
    for k,n in NAME.items(): V[f'{n}_{f}_far']=pc(S2[f'{f}_{k}']['FAR']); V[f'{n}_{f}_frr']=pc(S2[f'{f}_{k}']['FRR'])
    for a,b,n in ((s2,'entropy','s2ent'),(s3,s2,'s3s2'),(s3,'entropy','s3ent'),(s3b,'entropy','s3bent'),('entropy','strip_normal','entnf')):
        t=S2[f'{f}_test_{a}_vs_{b}']; V[f't_{n}_{f}']='%+.2f'%(100*t['diff']); V[f't_{n}_{f}_ci']='[%+.2f, %+.2f]'%(100*t['ci_low'],100*t['ci_high']); V[f't_{n}_{f}_p']='%.2g'%t['p_t']
V['nseeds']='%d'%len(S2['frr1_entropy']['FAR'])
for k in ('stability','both'): V[f'val_{k}']='%.2f'%(100*R2['val']['frr2'][k]['FAR'])
V['val_ent']='%.2f'%(100*R2['val']['frr2']['entropy']['FAR'])
V['far_cut']='%d'%round(100*(1-np.mean(S2['frr1_'+s3b]['FAR'])/np.mean(S2['frr1_entropy']['FAR'])))
tpl=open(os.path.join(HERE,'template.md')).read(); missing=sorted(set(re.findall(r'\{\{(\w+)\}\}',tpl))-set(V))
if missing: sys.exit('missing: '+', '.join(missing))
open(os.path.join(HERE,'paper.md'),'w').write(re.sub(r'\{\{(\w+)\}\}',lambda m:V[m.group(1)],tpl))
json.dump(V,open(os.path.join(HERE,'numbers.json'),'w'),indent=0,sort_keys=True); print('paper.md written,',len(set(re.findall(r'\{\{(\w+)\}\}',tpl))),'numbers filled')
