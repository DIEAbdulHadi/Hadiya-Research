"""Stages 2 and 3 table for problem 9 (model collapse). Reads runs.json and select.json; writes results.md and summary.json
here, and results.md and summary.json in ../stage3-hadiya/."""
import os, sys, json, numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,'..','..','..','benchmarks')); import lib
R=json.load(open(os.path.join(HERE,'runs.json'))); SEL=json.load(open(os.path.join(HERE,'select.json')))
M=('pool','dw','dwnear'); by={m:sorted([r for r in R if r['method']==m],key=lambda r:r['seed']) for m in M}
assert all(len(v)==5 for v in by.values()), {m:len(v) for m,v in by.items()}
assert [r['seed'] for r in by['pool']]==[r['seed'] for r in by['dw']]==[r['seed'] for r in by['dwnear']]
G=len(by['pool'][0]['gens']); L=G-1
get=lambda m,k,g:[r['gens'][g][k] for r in by[m]]
real=get('pool','test_nll',0); trusted=[r['trusted']['test_nll'] for r in by['pool']]
for m in M: assert np.allclose(get(m,'test_nll',0),real)
name={'pool':'pool, unfiltered','dw':'stage 2: detector weighting','dwnear':'stage 3: Hadiya\'s nearness filter + weighting'}
md=['# Problem 9, stages 2 and 3: results','','Produced by `python3 report2.py`. Test seeds 0-4; settings chosen beforehand on validation seed 100, scored on 5,000 held-out real images (`select.json`).',
    'Test loss = negative evidence lower bound on the 10,000 real MNIST test images, nats per image (lower is better).','',
    '## Settings chosen on held-out real images (seed 100, last generation)','','| Method | Setting | Held-out loss at generation %d |'%L,'|---|---|---|']
for r in SEL: md.append('| %s | %s | %.2f |'%(r['method'],'clip %s'%r['C'] if r['method']=='dw' else ('quantile %s, clip %s'%(r['Q'],r['C']) if r['method']=='dwnear' else '-'),r['gens'][-1]['test_nll']))
md+=['','## Test loss by generation, mean (SD)','','| Generation | '+' | '.join(name[m] for m in M)+' |','|---|---|---|---|']
for g in range(G): md.append('| %d | '%g+' | '.join('%.1f (%.1f)'%(np.mean(get(m,'test_nll',g)),np.std(get(m,'test_nll',g),ddof=1)) for m in M)+' |')
md+=['','Real images only (generation 0, the ceiling if every real image could be told apart): %.1f (%.1f). Trusted images only (1,000): %.1f (%.1f).'%(np.mean(real),np.std(real,ddof=1),np.mean(trusted),np.std(trusted,ddof=1)),
     '','## Last generation','','| Method | Test loss | Digit mix | Confidence | Real share of the training weight | Real share of what is kept |','|---|---|---|---|---|---|']
def pool_real_share(g): return 54000/(54000+54000*g)
for m in M:
    rw='%.3f'%np.mean(get(m,'real_weight_share',L)) if m!='pool' else '%.3f'%((54000+1000)/(55000+54000*L))
    kr='%.3f'%np.mean(get(m,'kept_real_frac',L)) if m!='pool' else '%.3f'%pool_real_share(L)
    md.append('| %s | %.2f | %.3f | %.3f | %s | %s |'%(name[m],np.mean(get(m,'test_nll',L)),np.mean(get(m,'entropy',L)),np.mean(get(m,'conf',L)),rw,kr))
md+=['','Generation 0: digit mix %.3f, confidence %.3f.'%(np.mean(get('pool','entropy',0)),np.mean(get('pool','conf',0))),'','## Paired tests (test loss, 5 seeds)','']
T={}
mean_curve=lambda m:[np.mean([r['gens'][g]['test_nll'] for g in range(1,G)]) for r in by[m]]
for a,b,lab in (('dw','pool','stage 2 minus pool, last generation'),('dwnear','dw','stage 3 minus stage 2, last generation'),('dwnear','pool','stage 3 minus pool, last generation')):
    t=lib.paired_test(get(a,'test_nll',L),get(b,'test_nll',L)); T[a+'_minus_'+b+'_last']=t
    md.append('- **%s:** %+.2f nats [%+.2f, %+.2f], p = %.2g'%(lab,t['diff'],t['ci_low'],t['ci_high'],t['p_t']))
for a,b,lab in (('dw','pool','stage 2 minus pool, mean over generations 1-%d'%L),('dwnear','dw','stage 3 minus stage 2, mean over generations 1-%d'%L)):
    t=lib.paired_test(mean_curve(a),mean_curve(b)); T[a+'_minus_'+b+'_mean']=t
    md.append('- **%s:** %+.2f nats [%+.2f, %+.2f], p = %.2g'%(lab,t['diff'],t['ci_low'],t['ci_high'],t['p_t']))
for a,lab in (('dw','stage 2 minus real only, last generation'),('dw','stage 2 minus trusted only, last generation')):
    other=real if 'real' in lab else trusted; t=lib.paired_test(get(a,'test_nll',L),other); T[lab]=t
    md.append('- **%s:** %+.2f nats [%+.2f, %+.2f], p = %.2g'%(lab,t['diff'],t['ci_low'],t['ci_high'],t['p_t']))
S=dict(test_nll={m:[[r['gens'][g]['test_nll'] for g in range(G)] for r in by[m]] for m in M},real_only=real,trusted_only=trusted,
       entropy_last={m:get(m,'entropy',L) for m in M},conf_last={m:get(m,'conf',L) for m in M},tests=T,
       chosen=dict(C=by['dw'][0]['C'],Q=by['dwnear'][0]['Q']))
json.dump(S,open(os.path.join(HERE,'summary.json'),'w'),indent=1); txt='\n'.join(md)
open(os.path.join(HERE,'results.md'),'w').write(txt); s3=os.path.join(HERE,'..','stage3-hadiya'); os.makedirs(s3,exist_ok=True)
open(os.path.join(s3,'results.md'),'w').write(txt); json.dump(S,open(os.path.join(s3,'summary.json'),'w'),indent=1); print(txt)
