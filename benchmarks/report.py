"""Turns per-seed results into the proof tables: for every method, mean, standard deviation and 95% CI over
seeds; for her method against every other, the paired difference with its 95% CI, the paired t-test and the
Wilcoxon signed-rank p-values. Writes a CSV of raw per-seed values and a Markdown table."""
import numpy as np, lib
def report(title,per_seed,ours='hadiya',higher_better=True,fmt='%.4f'):
    """per_seed: dict method -> list of values over the same seeds (same order)"""
    lines=['### '+title,'','| Method | Mean | SD | 95% CI | n |','|---|---|---|---|---|']
    for m,v in per_seed.items():
        s=lib.stats(v); lines.append(('| %s | '+fmt+' | '+fmt+' | ['+fmt+', '+fmt+'] | %d |')%(('**%s**'%m) if m==ours else m,s['mean'],s['sd'],s['ci_low'],s['ci_high'],s['n']))
    if ours in per_seed:
        lines+=['','| Hers minus | Difference | 95% CI | paired t p | Wilcoxon p | Verdict |','|---|---|---|---|---|---|']
        for m,v in per_seed.items():
            if m==ours: continue
            t=lib.paired_test(per_seed[ours],v); better=t['diff']>0 if higher_better else t['diff']<0
            sig=t['p_t']<.05 and (t['ci_low']>0 or t['ci_high']<0)
            verdict=('win' if better else 'loss') if sig else 'tie (not significant)'
            lines.append(('| %s | '+fmt+' | ['+fmt+', '+fmt+'] | %.3g | %.3g | %s |')%(m,t['diff'],t['ci_low'],t['ci_high'],t['p_t'],t['p_wilcoxon'],verdict))
    return '\n'.join(lines)+'\n'
def raw_rows(per_seed,seeds,extra=None):
    rows=[]
    for m,v in per_seed.items():
        for s,x in zip(seeds,v): rows.append(dict(**(extra or {}),method=m,seed=s,value=x))
    return rows
