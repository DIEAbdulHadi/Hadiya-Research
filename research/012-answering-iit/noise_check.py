"""012: why IIT 4.0 gives zero for deterministic circuits here: a 3-node XOR circuit,
exact and with 10% noise, under IIT 4.0 and IIT 3.0 (PyPhi 2.0)."""
import os, numpy as np, itertools
os.environ['PYPHI_WELCOME_OFF']='1'; os.environ['PYPHI_AGENT_NOTE_OFF']='1'
import pyphi
pyphi.config.PROGRESS_BARS = False
N=3
def step(s): return (s[1]^s[2], s[0]^s[2], s[0]^s[1])
tpm=np.zeros((2**N,N))
for idx in range(2**N):
    s=tuple((idx>>i)&1 for i in range(N)); tpm[idx]=step(s)
sub=pyphi.Substrate(tpm=tpm); st=step((1,0,0))
r=pyphi.analyze(sub,st,compute='sia'); print('IIT4 det XOR3', r.phi, r.reasons)
try: print(r.explain()[:1500])
except Exception as e: print('explain err', e)
# noisy version
eps=0.1
tpm2=np.clip(tpm*(1-2*eps)+eps,0,1)
sub2=pyphi.Substrate(tpm=tpm2)
r2=pyphi.analyze(sub2,st,compute='sia'); print('IIT4 noisy XOR3 (10% noise)', r2.phi)
r3=pyphi.analyze(sub,st,compute='sia',formalism='IIT_3_0'); print('IIT3 det XOR3', r3.phi)
