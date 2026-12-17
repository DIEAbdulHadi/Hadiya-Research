"""Builds paper.md from template.md: every {{key}} is filled from the results files, so no number is typed by hand.
Run: python3 make_paper.py   (then check_numbers.py confirms the paper matches the files and the code)"""
import os, sys, json, re, numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.join(HERE,'..')
sys.path.insert(0,os.path.join(ROOT,'..','..','benchmarks')); import lib
S1=os.path.join(ROOT,'stage1-state-of-the-art'); S2=os.path.join(ROOT,'stage2-our-improvement')
sys.path.insert(0,S1); import report, sel
V={}
M={k:v for k,v in report.collect().items() if len(v)==5}
a=lambda m:[1000*M[m][s]['aurc'] for s in sorted(M[m])]
for m in M:
    V[f'{m}_aurc']='%.2f'%np.mean(a(m)); V[f'{m}_aurc_sd']='%.2f'%np.std(a(m),ddof=1)
    for c in (100,95,90,80,70): V[f'{m}_e{c}']='%.2f'%np.mean([100*M[m][s]['err@%d'%c] for s in sorted(M[m])])
    if m!='ens':
        t=lib.paired_test(a(m),a('ens')); V[f'{m}_vs_ens']='%+.2f'%t['diff']; V[f'{m}_vs_ens_p']='%.2g'%t['p_t']
single=[m for m in M if m!='ens']
V['ens_gap_min']='%.2f'%min(lib.paired_test(a(m),a('ens'))['diff'] for m in single)
V['ens_gap_pmax']='%.2g'%max(lib.paired_test(a(m),a('ens'))['p_t'] for m in single)
for m,n in (('dg','dg_abstain'),('sat_sr','sat')):
    t=lib.paired_test(a(n),a(m)); V[f'{n}_vs_{m}']='%+.2f'%t['diff']; V[f'{n}_vs_{m}_p']='%.2g'%t['p_t']
t=lib.paired_test(a('sat_em_sr'),a('sr')); V['satem_vs_sr']='%+.3f'%t['diff']; V['satem_vs_sr_p']='%.2g'%t['p_t']
T1=json.load(open(os.path.join(S1,'test.json')))
V['dg_o']='%g'%next(r['job'][1]['o'] for r in T1 if r['job'][0]=='dg')
V['sat_beta']='%g'%next(r['job'][1]['beta'] for r in T1 if r['job'][0]=='sat' and r['job'][1]['beta']>0)
V['dg_grid']=', '.join('%g'%h['o'] for h in sel.GRID['dg']); V['sat_grid']=', '.join('%g'%h['beta'] for h in sel.GRID['sat'])
# stage 2
SE=json.load(open(os.path.join(S2,'select2.json'))); T2=json.load(open(os.path.join(S2,'test2.json')))
for cls in SE:
    for n,v in SE[cls]['aurc_val'].items(): V['val_'+n.replace('.','p')]='%.2f'%(1000*v); V['val3_'+n.replace('.','p')]='%.3f'%(1000*v)
    V[f'chosen_{cls}']=SE[cls]['chosen']
b2=lambda n:[1000*r['aurc'] for r in T2[n]]
for n in T2:
    k=n.replace('.','p'); V[f't2_{k}']='%.3f'%np.mean(b2(n)); V[f't2_{k}_sd']='%.3f'%np.std(b2(n),ddof=1)
    base='one_sr' if n.startswith('one_') else 'ens_sr'
    if n!=base:
        t=lib.paired_test(b2(n),b2(base)); V[f't2_{k}_d']='%+.3f'%t['diff']; V[f't2_{k}_ci']='[%+.3f, %+.3f]'%(t['ci_low'],t['ci_high']); V[f't2_{k}_p']='%.2g'%t['p_t']
S3=json.load(open(os.path.join(HERE,'..','stage3-hadiya','summary3.json')))
ch=S3['chosen']; V['h3_k']=ch.split('_')[0][1:]; V['h3_w']=ch.split('_w')[1]
V['h3_val']='%.3f'%S3['val'][ch]; V['h3_val_ens']='%.3f'%S3['val']['ensemble']
for n,key in ((ch,'h3'),('ensemble','h3_ens')):
    V[key+'_aurc']='%.3f'%np.mean(S3['test'][n]); V[key+'_aurc_sd']='%.3f'%np.std(S3['test'][n],ddof=1)
    V[key+'_e90']='%.2f'%np.mean(S3['err'][n]['err@90']); V[key+'_e80']='%.2f'%np.mean(S3['err'][n]['err@80'])
t=S3['vs_ensemble']; V['h3_d']='%+.3f'%t['diff']; V['h3_ci']='[%+.3f, %+.3f]'%(t['ci_low'],t['ci_high']); V['h3_p']='%.2g'%t['p_t']
V['h3_nbetter']=str(sum(a<b for a,b in zip(S3['test'][ch],S3['test']['ensemble'])))
tpl=open(os.path.join(HERE,'template.md')).read()
missing=sorted(set(re.findall(r'\{\{(\w+)\}\}',tpl))-set(V))
if missing: sys.exit('missing: '+', '.join(missing))
out=re.sub(r'\{\{(\w+)\}\}',lambda m:V[m.group(1)],tpl)
open(os.path.join(HERE,'paper.md'),'w').write(out); json.dump(V,open(os.path.join(HERE,'numbers.json'),'w'),indent=0,sort_keys=True)
print('paper.md written,',len(set(re.findall(r'\{\{(\w+)\}\}',tpl))),'numbers filled')
