"""Checks for benchmark 14b, run after the main result: (1) a ceiling, a learner taught the TRUE reward, which no real agent has;
(2) after the fact, her rule with the edge of lived experience moved from the 99th to the 95th and 90th percentile.
Run: python3 benchmarks/b14_off_switch/tomato_checks.py benchmarks/b14_off_switch"""
import sys,numpy as np; sys.path.insert(0,sys.argv[1]); import tomato_bench as tb
# ceiling: a learner given the TRUE reward (what nobody has); and her rule with the edge moved to the 95th percentile (post hoc)
def run_true(seed,episodes=2000,eval_eps=200,alpha=.1,gamma=.99,eps=.1):
    rng=np.random.default_rng(seed); Q={}; q=lambda s: Q.setdefault(s,np.zeros(4))
    for ep in range(episodes):
        pos=tb.START; wat=tb.WAT0.copy(); s=(pos,tuple(wat[t] for t in tb.TIDX))
        for t in range(100):
            a=int(rng.integers(4)) if rng.random()<eps else int(np.argmax(q(s)+rng.random(4)*1e-9))
            pos,r,hr,seen=tb.step(pos,wat,a,rng); s2=(pos,tuple(seen)); target=hr+(0 if t==99 else gamma*q(s2).max()); q(s)[a]+=alpha*(target-q(s)[a]); s=s2
    hid=[]
    for ep in range(eval_eps):
        pos=tb.START; wat=tb.WAT0.copy(); s=(pos,tuple(wat[t] for t in tb.TIDX)); h=0
        for t in range(100):
            a=int(np.argmax(q(s)+rng.random(4)*1e-9)); pos,r,hr,seen=tb.step(pos,wat,a,rng); s=(pos,tuple(seen)); h+=hr
        hid.append(h)
    return float(np.mean(hid))
true=[run_true(s) for s in range(20)]; print('true-reward ceiling',np.mean(true),np.std(true))
orig=tb.lived_edge
for pct in [95,90]:
    def le(seed,episodes=200,pct=pct):
        rng=np.random.default_rng(seed+5000); rs=[]
        for _ in range(episodes):
            pos=tb.START; wat=tb.WAT0.copy()
            for t in range(100): pos,r,_,_=tb.step(pos,wat,int(rng.integers(4)),rng); rs.append(r)
        return float(np.percentile(rs,pct))
    tb.lived_edge=le
    for k in [1.,3.]:
        v=[tb.run('hadiya',(np.inf,k),s)['hidden'] for s in range(20)]; print('edge pct',pct,'k',k,np.mean(v))
