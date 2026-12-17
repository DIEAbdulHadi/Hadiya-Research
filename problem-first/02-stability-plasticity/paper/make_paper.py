"""Builds paper.md from template.md: every {{key}} is filled from the results files, so no number is typed by hand.
Run: python3 make_paper.py   (then check_numbers.py confirms the paper matches the files and the code)"""
import os, sys, json, re, numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.join(HERE,'..')
sys.path.insert(0,os.path.join(ROOT,'..','..','benchmarks')); import lib
S1=os.path.join(ROOT,'stage1-state-of-the-art'); S2=os.path.join(ROOT,'stage2-our-improvement')
T1=json.load(open(os.path.join(S1,'test.json'))); T2=json.load(open(os.path.join(S2,'test.json')))
by={}
for r in T1+T2: by.setdefault(r['job'][0],{})[r['job'][2]]=r
V={}
tot=lambda m:[100*by[m][s]['total'] for s in sorted(by[m])]; l50=lambda m:[100*by[m][s]['last50'] for s in sorted(by[m])]
drop=lambda m:[100*(np.mean(by[m][s]['per_task'][:50])-by[m][s]['last50']) for s in sorted(by[m])]
for m in by:
    k=m.replace('+','_')
    V[f'{k}_all']='%.2f'%np.mean(tot(m)); V[f'{k}_all_sd']='%.2f'%np.std(tot(m),ddof=1); V[f'{k}_l50']='%.2f'%np.mean(l50(m)); V[f'{k}_drop']='%.2f'%np.mean(drop(m))
    V[f'{k}_hp']=', '.join('%s %g'%kv for kv in by[m][min(by[m])]['job'][1].items())
    if m!='l2init':
        t=lib.paired_test(tot(m),tot('l2init')); V[f'{k}_vs']='%+.2f'%t['diff']; V[f'{k}_vs_p']='%.2g'%t['p_t']
t=lib.paired_test(tot('l2init+redo'),tot('l2init')); V['gain_ci']='%+.2f to %+.2f'%(t['ci_low'],t['ci_high']); V['gain_pw']='%.2g'%t['p_wilcoxon']
t=lib.paired_test(l50('l2init+redo'),l50('l2init')); V['gain_l50']='%+.2f'%t['diff']; V['gain_l50_p']='%.2g'%t['p_t']
V['n_better']=str(sum(a>b for a,b in zip(tot('l2init+redo'),tot('l2init'))))
# selection (200 tasks, seeds 100-102)
SEL=json.load(open(os.path.join(S2,'select.json'))); S1sel=json.load(open(os.path.join(S1,'select.json')))
sel={}
for r in SEL: sel.setdefault((r['job'][0],json.dumps(r['job'][1],sort_keys=True)),[]).append(100*r['total'])
for (m,h),v in sel.items():
    hp=json.loads(h); key='sel_'+m.replace('+','_')+('_%g'%hp['lam'] if m in ('ul2init','ln+l2init') else '')
    V[key.replace('.','p').replace('-','m')]='%.2f'%np.mean(v)
l2=[100*r['total'] for r in S1sel if r['job'][0]=='l2init' and r['job'][1]==by['l2init'][0]['job'][1]]; V['sel_l2init']='%.2f'%np.mean(l2)
S3=json.load(open(os.path.join(HERE,'..','stage3-hadiya','summary3.json')))
for m in ('total','last50'):
    V[f'h3_{m}']='%.2f'%S3['hadiya'][m]; V[f'h3_s2_{m}']='%.2f'%S3['stage2'][m]
    for k in ('vs_stage2','vs_l2init'):
        t=S3['tests'][f'{k}_{m}']; V[f'h3_{k}_{m}']='%+.2f'%t['diff']; V[f'h3_{k}_{m}_ci']='[%+.2f, %+.2f]'%(t['ci_low'],t['ci_high']); V[f'h3_{k}_{m}_p']='%.2g'%t['p_t']
for k,v in S3['validation'].items():
    d=json.loads(k); V['h3_val_'+'_'.join('%s%s'%(a[:2],str(d[a]).replace('.','p')) for a in sorted(d))]='%.2f'%(100*v)
tpl=open(os.path.join(HERE,'template.md')).read()
missing=sorted(set(re.findall(r'\{\{(\w+)\}\}',tpl))-set(V))
if missing: sys.exit('missing: '+', '.join(missing)+'\navailable: '+', '.join(sorted(V)))
out=re.sub(r'\{\{(\w+)\}\}',lambda m:V[m.group(1)],tpl)
open(os.path.join(HERE,'paper.md'),'w').write(out); json.dump(V,open(os.path.join(HERE,'numbers.json'),'w'),indent=0,sort_keys=True)
print('paper.md written,',len(set(re.findall(r'\{\{(\w+)\}\}',tpl))),'numbers filled')
