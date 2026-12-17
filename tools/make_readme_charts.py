"""Draws the two charts on the README front page (assets/benchmark-results.svg, assets/scoreboard.svg).
Every number here is copied from a results file named in release/CLAIMS.md. Run: python3 tools/make_readme_charts.py"""
import os
HERE=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.join(HERE,'..','assets')
C={'Win':'#1a7f37','Tie':'#9a6700','Loss':'#cf222e','Mixed':'#0969da'}
ROWS=[  # benchmark, rival, hers, rival value, verdict
 ('Forgetting: class-incremental Split-MNIST','Replay + EWC','89.4%','86.6%','Win'),
 ('Keeping the ability to learn: 300 tasks','Shrink and Perturb','84.9%','84.6%','Win'),
 ('Forgetting: Permuted-MNIST, 10 tasks','Replay + EWC','95.2%','95.0%','Tie'),
 ('Side effects: DeepMind Sokoban, level 2','Relative reachability','82','80','Win'),
 ('Forgetting at GPU scale: Split-CIFAR-100 (3 seeds)','Replay','9.7%','10.8%','Loss'),
 ('Backdoors: BadNets on MNIST (attack success)','Trusted-data filter','0.4-0.6%','2.4-3.7%','Win'),
 ('"I don\'t know": Fashion-MNIST (AURC x100)','Deep ensemble of 5','1.84','1.97','Win'),
 ('"I don\'t know" at GPU scale: CIFAR-10 (AURC x1000, 5 ensembles)','Deep ensemble of 3','9.94','9.97','Win'),
 ('Calibration under shift: MNIST (log-loss)','Online temperature','0.346','0.364','Mixed'),
 ('Adversarial attack, eps 0.1 (wrong answers)','Adversarial training, abstaining','12.1%','18.0%','Win'),
 ('Off switch: DeepMind safe interruptibility, level 1','Q-learning on acts that happened','42','42','Tie'),
 ('Shift detection, 10 images (detected)','Softmax KS test','40.7%','37.9%','Mixed'),
 ('Unfamiliar inputs: MNIST vs Fashion (AUROC)','kNN features + pixels','98.6%','98.5%','Mixed'),
 ('Unfamiliar inputs at GPU scale: CIFAR-10 vs SVHN (AUROC)','kNN on features','52.6%','97.2%','Loss'),
 ('Few labels: 100 labels on MNIST (accuracy)','Deep label propagation','96.2%','95.8%','Mixed'),
 ('Shortcuts: Colored MNIST (test accuracy)','Just Train Twice','33.2%','32.0%','Tie'),
 ('Lying peers: federated MNIST (worst attack)','Centered clipping','84.1%','88.6%','Tie'),
 ('Lying peers at GPU scale: CIFAR-10 CNN (2 seeds)','Centered clipping','10.0%','25.5%','Loss'),
 ('Changing bandits (regret, lower is better)','GLR-klUCB','548','502','Loss'),
]
NOTE={'Mixed':'wins at 10-50 images, loses from 200'}  # federated worst case: p = 0.4, hers varies more across seeds
def esc(t): return t.replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')
def bench():
    W,rh,top=900,38,70; H=top+rh*len(ROWS)+40
    s=['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" font-family="-apple-system,Segoe UI,Helvetica,Arial,sans-serif">'%(W,H,W,H),
       '<rect width="100%" height="100%" rx="10" fill="#ffffff" stroke="#d0d7de"/>',
       '<text x="20" y="32" font-size="18" font-weight="600" fill="#1f2328">Hadiya against the best published rival, on public benchmarks</text>',
       '<text x="20" y="54" font-size="12" fill="#59636e">5 seeds each on CPU, 2 to 5 on the GPU runs; Win and Loss mean a paired test with p &lt; 0.05; Tie means no significant difference</text>']
    for i,(b,r,h,v,vd) in enumerate(ROWS):
        y=top+i*rh
        if i%2==0: s.append('<rect x="10" y="%d" width="%d" height="%d" fill="#f6f8fa"/>'%(y,W-20,rh))
        s.append('<text x="20" y="%d" font-size="13" fill="#1f2328">%s</text>'%(y+24,esc(b)))
        s.append('<text x="415" y="%d" font-size="13" fill="#1f2328"><tspan font-weight="600">%s</tspan><tspan fill="#59636e"> vs %s %s</tspan></text>'%(y+24,esc(h),esc(v),esc(r)))
        s.append('<rect x="790" y="%d" width="90" height="24" rx="12" fill="%s"/>'%(y+7,C[vd]))
        s.append('<text x="835" y="%d" font-size="12" font-weight="600" fill="#ffffff" text-anchor="middle">%s</text>'%(y+23,vd))
    s.append('<text x="20" y="%d" font-size="11" fill="#59636e">Mixed: better or equal on the measure shown, significantly worse on another setting or measure. Tests: each benchmarks/bNN_*/results_proof.md</text>'%(H-14,))
    s.append('</svg>'); return '\n'.join(s)
def score():
    W,H=900,120; parts=[('Solved in a small test',1,'#1a7f37'),('Partly solved',27,'#0969da'),('Not solved',5,'#cf222e')]
    s=['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" font-family="-apple-system,Segoe UI,Helvetica,Arial,sans-serif">'%(W,H,W,H),
       '<rect width="100%" height="100%" rx="10" fill="#ffffff" stroke="#d0d7de"/>',
       '<text x="20" y="30" font-size="16" font-weight="600" fill="#1f2328">33 open problems, honest verdicts</text>']
    x=20; tot=sum(p[1] for p in parts); bw=W-40
    for name,n,col in parts:
        w=bw*n/tot; s.append('<rect x="%.1f" y="44" width="%.1f" height="28" fill="%s"/>'%(x,w,col))
        if w>40: s.append('<text x="%.1f" y="63" font-size="13" font-weight="600" fill="#ffffff" text-anchor="middle">%d</text>'%(x+w/2,n))
        x+=w
    lx=20
    for name,n,col in parts:
        s.append('<rect x="%d" y="88" width="12" height="12" fill="%s"/><text x="%d" y="99" font-size="12" fill="#1f2328">%s: %d</text>'%(lx,col,lx+18,name,n)); lx+=230
    s.append('</svg>'); return '\n'.join(s)
open(os.path.join(OUT,'benchmark-results.svg'),'w').write(bench())
open(os.path.join(OUT,'scoreboard.svg'),'w').write(score())
print('written')
