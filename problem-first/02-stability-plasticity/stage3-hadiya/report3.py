"""Stage 3 table for problem 2: Hadiya's night on top of the stage-2 method, chosen on seeds 100-102 (200 tasks),
tested on seeds 0-4 (500 tasks) against the stage-2 method and against L2 Init alone, paired by seed. Writes results.md."""
import os, sys, json, numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,'..','..','..','benchmarks')); import lib
sys.path.insert(0,HERE); from h3 import chosen3
SEL=json.load(open(os.path.join(HERE,'select3.json'))); T3=json.load(open(os.path.join(HERE,'test3.json')))
T2=json.load(open(os.path.join(HERE,'..','stage2-our-improvement','test.json'))); T1=json.load(open(os.path.join(HERE,'..','stage1-state-of-the-art','test.json')))
g,val=chosen3(SEL)
h={r['job'][1]:r for r in T3}; s2={r['job'][2]:r for r in T2}; s1={r['job'][2]:r for r in T1 if r['job'][0]=='l2init'}
seeds=sorted(set(h)&set(s2)&set(s1)); assert len(seeds)==5, seeds
name=lambda d:', '.join(k+' '+str(v) for k,v in d.items() if v) or 'no night'
md=['# Stage 3: Hadiya\'s night on top of the stage-2 method','','Produced by `python3 report3.py`.','','## Choice on held-out seeds 100-102 (first 200 tasks)','','| Night | Average online accuracy |','|---|---|']
md+=['| %s%s | %.2f |'%(name(json.loads(k)),' **(chosen)**' if json.loads(k)==g else '',100*v) for k,v in sorted(val.items(),key=lambda kv:-kv[1])]
md+=['','## Test seeds 0-4, all 500 tasks','','| Method | All 500 tasks | Last 50 tasks |','|---|---|---|']
S={}
for lab,D in (('Hadiya: stage 2 + her night (%s)'%name(g),h),('Stage 2: L2 Init + ReDo',s2),('Stage 1 best: L2 Init',s1)):
    md.append('| %s | %.2f (%.2f) | %.2f (%.2f) |'%(lab,100*np.mean([D[s]['total'] for s in seeds]),100*np.std([D[s]['total'] for s in seeds],ddof=1),100*np.mean([D[s]['last50'] for s in seeds]),100*np.std([D[s]['last50'] for s in seeds],ddof=1)))
md+=['','Mean (standard deviation) over 5 seeds, %.','','## Paired by seed','']
for lab,D,key in (('Hadiya minus stage 2',s2,'vs_stage2'),('Hadiya minus L2 Init',s1,'vs_l2init')):
    for m in ('total','last50'):
        t=lib.paired_test([100*h[s][m] for s in seeds],[100*D[s][m] for s in seeds]); S[f'{key}_{m}']=t
        md.append('- **%s, %s:** %+.2f points [%+.2f, %+.2f], p = %.2g'%(lab,'all 500 tasks' if m=='total' else 'last 50 tasks',t['diff'],t['ci_low'],t['ci_high'],t['p_t']))
json.dump(dict(chosen=g,validation=val,hadiya={m:100*np.mean([h[s][m] for s in seeds]) for m in ('total','last50')},stage2={m:100*np.mean([s2[s][m] for s in seeds]) for m in ('total','last50')},l2init={m:100*np.mean([s1[s][m] for s in seeds]) for m in ('total','last50')},tests=S),open(os.path.join(HERE,'summary3.json'),'w'),indent=1)
open(os.path.join(HERE,'results.md'),'w').write('\n'.join(md)); print('\n'.join(md))
