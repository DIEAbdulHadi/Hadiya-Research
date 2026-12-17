"""Builds paper.md from template.md: every {{key}} is filled from the results files, so no number is typed by hand.
Run: python3 make_paper.py   (then check_numbers.py confirms the paper matches the files and the code)"""
import os, sys, json, re, numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.join(HERE,'..')
sys.path.insert(0,os.path.join(ROOT,'..','..','benchmarks')); import lib
M=json.load(open(os.path.join(ROOT,'stage1-state-of-the-art','metrics.json')))
T2=json.load(open(os.path.join(ROOT,'stage2-our-improvement','test2.json'))); S2=json.load(open(os.path.join(ROOT,'stage2-our-improvement','select2.json')))
V={}; ANG=list(range(0,181,15))
def per(m,key,which):
    return [ (M[m][k][0][key] if which=='clean' else np.mean([a[key] for a in M[m][k][1:]])) for k in sorted(M[m])]
for m in M:
    for key,d in (('ece',2),('nll',3),('brier',3),('acc',2)):
        for w in ('clean','shift'):
            v=per(m,key,w); V[f'{m}_{w}_{key}']='%.*f'%(d,np.mean(v)); V[f'{m}_{w}_{key}_sd']='%.*f'%(d,np.std(v,ddof=1))
    for i,a in enumerate(ANG):
        V[f'{m}_ece_{a}']='%.1f'%np.mean([M[m][k][i]['ece'] for k in M[m]]); V[f'{m}_acc_{a}']='%.1f'%np.mean([M[m][k][i]['acc'] for k in M[m]])
def test(a,b,key='ece',w='shift',name=None):
    t=lib.paired_test(per(a,key,w),per(b,key,w)); n=name or f'{a}_vs_{b}_{w}'; V[n]='%+.2f'%t['diff']; V[n+'_p']='%.2g'%t['p_t']
for a,b in (('ts','plain'),('ens','plain'),('ens','ts'),('focal_ts','focal'),('ls','focal')): test(a,b)
test('ts','plain',w='clean')
V['acc90_min']='%.1f'%min(np.mean([M[m][k][6]['acc'] for k in M[m]]) for m in M); V['acc90_max']='%.1f'%max(np.mean([M[m][k][6]['acc'] for k in M[m]]) for m in M)
for cls in T2:
    for n,R in T2[cls].items():
        for part in ('clean','shifted','all'):
            if part in R[0]:
                for key,d in (('ece',2),('nll',3),('brier',3)):
                    v=[r[part][key] for r in R]; V[f's2_{cls}_{n}_{part}_{key}']='%.*f'%(d,np.mean(v)); V[f's2_{cls}_{n}_{part}_{key}_sd']='%.*f'%(d,np.std(v,ddof=1))
        if n not in ('ts_clean','none'):
            t=lib.paired_test([r['all']['ece'] for r in R],[r['all']['ece'] for r in T2[cls]['ts_clean']])
            V[f's2_{cls}_{n}_d']='%+.2f'%t['diff']; V[f's2_{cls}_{n}_ci']='[%+.2f, %+.2f]'%(t['ci_low'],t['ci_high']); V[f's2_{cls}_{n}_p']='%.2g'%t['p_t']
    for n,v in S2[cls]['val_all_angles_ece'].items(): V[f'val_{cls}_{n}']='%.2f'%v
    V[f'chosen_{cls}']=S2[cls]['chosen']
S3=json.load(open(os.path.join(ROOT,'stage3-hadiya','summary3.json')))
for cls in ('one','ens'):
    for n in ('both_shift','odd_shift','ats_shift'):
        for part in ('clean','shifted','all'):
            v=S3[cls][n][part]['ece']; V[f'h3_{cls}_{n}_{part}']='%.2f'%np.mean(v); V[f'h3_{cls}_{n}_{part}_sd']='%.2f'%np.std(v,ddof=1)
        if n!='ats_shift': V[f'h3_val_{cls}_{n}']='%.2f'%S3[cls]['val'][n]
    V[f'h3_val_{cls}_ats_shift']='%.2f'%S3[cls]['val']['ats_shift']; V[f'h3_{cls}_chosen']=S3[cls]['chosen']
    for part in ('all','clean','shifted'):
        t=S3[cls][f'both_shift_vs_ats_{part}']; V[f'h3_{cls}_d_{part}']='%+.2f'%t['diff']; V[f'h3_{cls}_ci_{part}']='[%+.2f, %+.2f]'%(t['ci_low'],t['ci_high']); V[f'h3_{cls}_p_{part}']='%.2g'%t['p_t']
    V[f'h3_{cls}_nbetter']=str(sum(a<b for a,b in zip(S3[cls]['both_shift']['all']['ece'],S3[cls]['ats_shift']['all']['ece'])))
tpl=open(os.path.join(HERE,'template.md')).read()
missing=sorted(set(re.findall(r'\{\{(\w+)\}\}',tpl))-set(V))
if missing: sys.exit('missing: '+', '.join(missing))
out=re.sub(r'\{\{(\w+)\}\}',lambda m:V[m.group(1)],tpl)
open(os.path.join(HERE,'paper.md'),'w').write(out); json.dump(V,open(os.path.join(HERE,'numbers.json'),'w'),indent=0,sort_keys=True)
print('paper.md written,',len(set(re.findall(r'\{\{(\w+)\}\}',tpl))),'numbers filled')
