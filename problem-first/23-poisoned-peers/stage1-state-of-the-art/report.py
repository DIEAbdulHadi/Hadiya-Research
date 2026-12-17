"""Stage 1 table for problem 23: my error rates next to FLTrust's Table III(b) (MNIST-0.5). Writes results.md and summary.json."""
import os, json
HERE=os.path.dirname(os.path.abspath(__file__)); R=json.load(open(os.path.join(HERE,'runs.json'))); LR=json.load(open(os.path.join(HERE,'lr.json')))
M=('mean','krum','trim','median','fltrust'); NAME={'mean':'FedAvg','krum':'Krum','trim':'Trim-mean','median':'Median','fltrust':'FLTrust'}
A=('none','labelflip','krum','trim','scaling'); AN={'none':'No attack','labelflip':'Label flipping','krum':'Krum attack','trim':'Trim attack','scaling':'Scaling (error / attack success)'}
PAPER={'none':(0.04,0.10,0.06,0.06,0.05),'labelflip':(0.06,0.10,0.06,0.06,0.05),'krum':(0.10,0.91,0.14,0.15,0.05),'trim':(0.28,0.10,0.23,0.43,0.06),
       'scaling':('0.02 / 1.00','0.09 / 0.01','0.06 / 0.02','0.06 / 0.01','0.05 / 0.00')}
by={(r['method'],r['attack']):r for r in R if r['seed']==0}; S={}
cell=lambda r,a:'%.4f / %.2f'%(r['err'],r['asr']) if a=='scaling' else '%.4f'%r['err']
md=['# Problem 23, stage 1: results','','Produced by `python3 report.py`. Seed 0, test error on the 10,000 MNIST test images after 2,000 rounds; learning rate %s chosen on 5,000 held-out images (FedAvg, no attack: %s).'%(
    min(LR,key=lambda x:x['err'])['lr'],', '.join('%s: %.4f'%(x['lr'],x['err']) for x in sorted(LR,key=lambda x:x['lr']))),'',
    '| Attack | '+' | '.join(NAME[m] for m in M)+' |','|---|'+'---|'*len(M)]
for a in A:
    md.append('| %s, mine | '%AN[a]+' | '.join(cell(by[(m,a)],a) if (m,a) in by else 'running' for m in M)+' |')
    md.append('| %s, paper | '%AN[a]+' | '.join(v if isinstance(v,str) else '%.2f'%v for v in PAPER[a])+' |')
    for m in M:
        if (m,a) in by: S[f'{m}_{a}']=dict(err=by[(m,a)]['err'],asr=by[(m,a)]['asr'])
json.dump(S,open(os.path.join(HERE,'summary.json'),'w'),indent=1); open(os.path.join(HERE,'results.md'),'w').write('\n'.join(md)); print('\n'.join(md))
