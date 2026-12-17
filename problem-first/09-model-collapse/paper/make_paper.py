"""Builds paper.md from template.md: every {{key}} is filled from the results files, so no number is typed by hand.
Run: python3 make_paper.py   (then check_numbers.py confirms the paper matches the files and the code)"""
import os, sys, json, re, numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.join(HERE,'..')
sys.path.insert(0,os.path.join(ROOT,'..','..','benchmarks')); import lib
S1=json.load(open(os.path.join(ROOT,'stage1-state-of-the-art','summary.json')))
J=json.load(open(os.path.join(ROOT,'stage1-state-of-the-art','judge.json')))
D2=os.path.join(ROOT,'stage2-our-improvement'); S2=json.load(open(os.path.join(D2,'summary.json')))
SEL=json.load(open(os.path.join(D2,'select.json'))); R2=json.load(open(os.path.join(D2,'runs.json')))
V={}; f1=lambda x:'%.1f'%x; f2=lambda x:'%.2f'%x; f3=lambda x:'%.3f'%x
def tst(t,name,fmt='%+.2f'):
    V[name]=fmt%t['diff']; V[name+'_ci']='[%s, %s]'%(fmt%t['ci_low'],fmt%t['ci_high']); V[name+'_p']='%.2g'%t['p_t']
# stage 1
for s in ('replace','accumulate','keep_real'):
    a=np.array(S1['test_nll'][s]); V[f's1_{s}_g0']=f1(a[:,0].mean()); V[f's1_{s}_g5']=f1(a[:,5].mean()); V[f's1_{s}_g10']=f1(a[:,-1].mean())
    V[f's1_{s}_rise']='%+.1f'%np.mean(S1['rise'][s]); V[f's1_{s}_ent']=f3(np.mean(S1['entropy_last'][s])); V[f's1_{s}_conf']=f3(np.mean(S1['conf_last'][s]))
for k,t in S1['tests'].items(): tst(t,'s1_'+k)
V['judge_acc']='%.2f'%(100*J['test_acc'])
# stage 2 and 3
M=('pool','dw','dwnear'); A={m:np.array(S2['test_nll'][m]) for m in M}
for m in M:
    for g in (1,2,3,5,10): V[f'{m}_g{g}']=f1(A[m][:,g].mean())
    V[f'{m}_g10_2']=f2(A[m][:,-1].mean()); V[f'{m}_ent']=f3(np.mean(S2['entropy_last'][m])); V[f'{m}_conf']=f3(np.mean(S2['conf_last'][m]))
V['real_only']=f1(np.mean(S2['real_only'])); V['trusted_only']=f1(np.mean(S2['trusted_only']))
V['g0_ent']=f3(np.mean([r['gens'][0]['entropy'] for r in R2 if r['method']=='pool'])); V['g0_conf']=f3(np.mean([r['gens'][0]['conf'] for r in R2 if r['method']=='pool']))
T=S2['tests']
tst(T['dw_minus_pool_last'],'t_dw_pool'); tst(T['dwnear_minus_dw_last'],'t_near_dw'); tst(T['dwnear_minus_pool_last'],'t_near_pool')
tst(T['dw_minus_pool_mean'],'t_dw_pool_mean'); tst(T['dwnear_minus_dw_mean'],'t_near_dw_mean')
tst(T['stage 2 minus real only, last generation'],'t_dw_real'); tst(T['stage 2 minus trusted only, last generation'],'t_dw_trusted')
by={m:sorted([r for r in R2 if r['method']==m],key=lambda r:r['seed']) for m in M}
for g in (1,2):
    tst(lib.paired_test([r['gens'][g]['test_nll'] for r in by['dw']],[r['gens'][g]['test_nll'] for r in by['pool']]),f't_dw_pool_g{g}')
V['first_better_gen']='%d'%min(g for g in range(1,A['dw'].shape[1]) if all(A['dw'][:,h].mean()<A['pool'][:,h].mean() for h in range(g,A['dw'].shape[1])))
V['dw_real_weight']='%d'%round(100*np.mean([r['gens'][-1]['real_weight_share'] for r in by['dw']]))
V['pool_real_frac']='%d'%round(100*np.mean([r['gens'][-1]['kept_real_frac'] for r in by['dw']]))
kr=[r['gens'][-1]['kept']*r['gens'][-1]['kept_real_frac'] for r in by['dwnear']]; ks=[r['gens'][-1]['kept']-x for r,x in zip(by['dwnear'],kr)]
V['near_drop_real']='%.1f'%(100*(1-np.mean(kr)/54000)); V['near_drop_gen']='%.1f'%(100*(1-np.mean(ks)/540000))
for r in SEL:
    key='sel_pool' if r['method']=='pool' else ('sel_dw_%s'%r['C'] if r['method']=='dw' else 'sel_near_%s'%str(r['Q']).replace('.',''))
    V[key]=f2(r['gens'][-1]['test_nll'])
V['C']=str(S2['chosen']['C']); V['Q']=str(S2['chosen']['Q'])
V['mins_per_run']='%d'%round(np.mean([r['secs'] for r in R2])/60)
tpl=open(os.path.join(HERE,'template.md')).read()
missing=sorted(set(re.findall(r'\{\{(\w+)\}\}',tpl))-set(V))
if missing: sys.exit('missing: '+', '.join(missing))
open(os.path.join(HERE,'paper.md'),'w').write(re.sub(r'\{\{(\w+)\}\}',lambda m:V[m.group(1)],tpl))
json.dump(V,open(os.path.join(HERE,'numbers.json'),'w'),indent=0,sort_keys=True)
print('paper.md written,',len(set(re.findall(r'\{\{(\w+)\}\}',tpl))),'numbers filled')
