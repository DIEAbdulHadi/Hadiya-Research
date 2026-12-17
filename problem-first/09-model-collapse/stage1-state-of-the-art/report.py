"""Stage 1 table for problem 9 (model collapse). Reads runs.json, writes results.md and summary.json."""
import os, sys, json, numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,'..','..','..','benchmarks')); import lib
R=json.load(open(os.path.join(HERE,'runs.json'))); S=('replace','accumulate','keep_real')
by={s:sorted([r for r in R if r['setting']==s],key=lambda r:r['seed']) for s in S}
assert all(len(v)==5 for v in by.values()), {s:len(v) for s,v in by.items()}
G=len(by['replace'][0]['gens'])
get=lambda s,m,g:[r['gens'][g][m] for r in by[s]]
J=json.load(open(os.path.join(HERE,'judge.json')))
md=['# Stage 1: model collapse rebuilt on MNIST','','Produced by `python3 report.py`. 5 seeds per setting; generation 0 is trained on the real images and is shared within a seed.',
    'Test loss = negative evidence lower bound on the 10,000 real MNIST test images, nats per image (lower is better). Digit mix = entropy of the class mix of 10,000 samples as judged by a fixed classifier (test accuracy %.2f%%); 2.303 means every digit equally common.'%(100*J['test_acc']),'',
    '## Test loss by generation, mean (SD)','','| Generation | '+' | '.join(S)+' |','|---|---|---|---|']
for g in range(G): md.append('| %d | '%g+' | '.join('%.1f (%.1f)'%(np.mean(get(s,'test_nll',g)),np.std(get(s,'test_nll',g),ddof=1)) for s in S)+' |')
md+=['','## Samples at the last generation','','| Setting | Digit mix (entropy) | Classifier confidence |','|---|---|---|']
for s in S: md.append('| %s | %.3f (%.3f) | %.3f (%.3f) |'%(s,np.mean(get(s,'entropy',G-1)),np.std(get(s,'entropy',G-1),ddof=1),np.mean(get(s,'conf',G-1)),np.std(get(s,'conf',G-1),ddof=1)))
md+=['','Generation 0 (real data): digit mix %.3f, confidence %.3f.'%(np.mean(get('replace','entropy',0)),np.mean(get('replace','conf',0))),'','## Paired tests at the last generation (test loss)','']
T={}
for a,b in (('replace','accumulate'),('keep_real','accumulate'),('replace','keep_real')):
    t=lib.paired_test(get(a,'test_nll',G-1),get(b,'test_nll',G-1)); T[a+'_minus_'+b]=t
    md.append('- **%s minus %s:** %+.2f nats [%+.2f, %+.2f], p = %.2g'%(a,b,t['diff'],t['ci_low'],t['ci_high'],t['p_t']))
growth={s:[r['gens'][-1]['test_nll']-r['gens'][0]['test_nll'] for r in by[s]] for s in S}
md+=['','Rise in test loss from generation 0 to %d: '%(G-1)+'; '.join('%s %+.1f'%(s,np.mean(v)) for s,v in growth.items())+'.']
json.dump(dict(test_nll={s:[[r['gens'][g]['test_nll'] for g in range(G)] for r in by[s]] for s in S},
               entropy_last={s:get(s,'entropy',G-1) for s in S},conf_last={s:get(s,'conf',G-1) for s in S},tests=T,rise=growth),open(os.path.join(HERE,'summary.json'),'w'),indent=1)
open(os.path.join(HERE,'results.md'),'w').write('\n'.join(md)); print('\n'.join(md))
