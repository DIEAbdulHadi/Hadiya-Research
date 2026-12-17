"""Proof A, the math: when does a once-heavily-used memory fall below a newly needed one, under my Arrhenius rule and
under ACT-R base-level learning? Checks every formula in PROOF.md against exact computation with my published
settings (EA_NEW 36000, EA_FELT 6000, EA_USE 1500 J/mol, TAU 90 days, A 1e6 per day, T 310 K).
  python3 arrhenius_math.py     # prints every check; writes checks.json"""
import json, math, os
R,A,T=8.314,1.0e6,310.0; EA_NEW,EA_FELT,EA_USE,TAU=36000.,6000.,1500.,90.
RT=R*T; C=EA_USE/RT
class Mem:
    """the rule exactly as in snippet.py on dieabdulhadi.online"""
    def __init__(s,day,felt=False): s.last=day; s.start=s.ea=EA_NEW+(EA_FELT if felt else 0)
    def barrier(s,day): return s.start+(s.ea-s.start)*math.exp(-(day-s.last)/TAU)
    def reach(s,day): return -A*math.exp(-s.barrier(day)/RT)*(day-s.last)
    def use(s,day): s.ea=s.barrier(day)+EA_USE; s.last=day
def arr_score(uses,day,felt=False,start=None):
    """closed form (PROOF.md, result 1): reach ranks exactly as C * sum_j exp(-(day-t_j)/TAU) - ln(day - last use) + felt offset"""
    last=max(uses) if uses else start
    return C*sum(math.exp(-(day-t)/TAU) for t in uses)-math.log(day-last)+(EA_FELT/RT if felt else 0)
def actr(uses,day,d=0.5): return math.log(sum((day-t)**-d for t in uses))
out={}
# result 1: the closed form ranks memories exactly as the rule does (check on random use histories)
import random; random.seed(1); worst=0.; agree=0; trials=2000
for _ in range(trials):
    hist=[]
    for m in range(2):
        felt=random.random()<.3; d0=random.uniform(0,50); M=Mem(d0,felt); us=[]
        t=d0
        for _ in range(random.randint(0,60)):
            t+=random.expovariate(random.uniform(.05,1)); 
            if t>400: break
            M.use(t); us.append(t)
        hist.append((M,us,felt,d0))
    day=max(max(h[1]) if h[1] else h[3] for h in hist)+random.uniform(.5,200)
    exact=[h[0].reach(day) for h in hist]; closed=[arr_score(h[1],day,h[2],h[3]) for h in hist]
    # log of -reach = ln(A) - start/RT - extra/RT + ln(dt): compare up to the shared constant
    for (M,us,felt,d0),e,c in zip(hist,exact,closed):
        lhs=math.log(-e); rhs=math.log(A)-EA_NEW/RT-c
        worst=max(worst,abs(lhs-rhs))
    agree+=(exact[0]>exact[1])==(closed[0]>closed[1])
out['result1_closed_form_max_abs_error']=worst; out['result1_ranking_agreement']=agree/trials
print('result 1: log-reach = const - score, max error %.2e; same ranking in %d of %d random pairs'%(worst,agree,trials))
# result 2: steady-state extra barrier for one use every d days = EA_USE/(1-exp(-d/TAU))
for d in (1,2,3,7):
    M=Mem(0); [M.use(k*d) for k in range(1,2000)]; got=M.ea-M.start; want=EA_USE/(1-math.exp(-d/TAU))
    out['result2_d%d'%d]=[got,want]; print('result 2: use every %d days: extra barrier %.0f J/mol, formula %.0f'%(d,got,want))
print('  c = EA_USE/RT = %.4f; a new memory forgets at k = %.3f per day (half-life %.2f days)'%(C,A*math.exp(-EA_NEW/RT),math.log(2)/(A*math.exp(-EA_NEW/RT))))
out['c']=C
# result 3: the snippet's own story (old office used on odd days 1-149; new office from day 150, every 3 days)
def story(lam_old_gap,old_end,new_gap,switch,horizon=2000,step=.25):
    old=[d for d in range(1,old_end+1,lam_old_gap)]; new=[switch+k*new_gap for k in range(0,10000) if switch+k*new_gap<=horizon]
    def first(rule):
        day=switch+step
        while day<horizon:
            un=[t for t in new if t<day]; 
            if un and rule(un,day)>rule(old,day): return day
            day+=step
        return None
    Ma,Mb=Mem(0),Mem(switch)
    for t in old: Ma.use(t)
    exact=None; day=switch+step; i=0; nu=sorted(new)
    while day<horizon:
        while i<len(nu) and nu[i]<day: Mb.use(nu[i]); i+=1
        if i and Mb.reach(day)>Ma.reach(day): exact=day; break
        day+=step
    return dict(arrhenius_closed=first(lambda u,d:arr_score(u,d)),arrhenius_rule=exact,actr=first(actr))
s=story(2,149,3,150); out['result3_snippet_story']=s
print('result 3: snippet story: the new office first wins on day %s (rule), %s (closed form); ACT-R on day %s'%(s['arrhenius_rule'],s['arrhenius_closed'],s['actr']))
# result 4: approximations for the switch time, against exact, over a grid of old use rates, old durations and new rates
rows=[]
for og in (1,2,4,8):
    for oe in (60,180,365):
        for ng in (1,3,7):
            sw=oe+1; e=story(og,oe,ng,sw,horizon=sw+4000,step=.5)
            n_old=len(range(1,oe+1,og)); lo,ln_=1/og,1/ng
            EO=sum(math.exp(-(oe-t)/TAU) for t in range(1,oe+1,og))
            # Arrhenius estimate: new wins when C*E_N(D) - ln(delta) > C*E_O*exp(-D/TAU) - ln(D); delta ~ new gap/2
            def f(D): EN=ln_*TAU*(1-math.exp(-D/TAU)); return C*EN-math.log(ng/2)-(C*EO*math.exp(-D/TAU)-math.log(D))
            lo_,hi=0.01,5000.
            if f(hi)<0: arr_est=None
            else:
                for _ in range(100):
                    mid=(lo_+hi)/2; lo_,hi=(mid,hi) if f(mid)<0 else (lo_,mid)
                arr_est=hi
            act_est=n_old/(2*ln_)   # ACT-R, valid when the old use rate is well above twice the new one
            rows.append(dict(old_gap=og,old_days=oe,new_gap=ng,old_uses=n_old,arr_exact=None if e['arrhenius_rule'] is None else e['arrhenius_rule']-sw,
                             arr_estimate=arr_est,actr_exact=None if e['actr'] is None else e['actr']-sw,actr_estimate=act_est))
out['result4_grid']=rows
print('result 4: days after the switch until the new memory wins')
print('  old gap  old days  new gap  old uses | Arrhenius exact  estimate | ACT-R exact  n_old/(2 rate_new)')
for r in rows: print('  %6d  %8d  %7d  %8d | %15s  %8s | %11s  %8.0f'%(r['old_gap'],r['old_days'],r['new_gap'],r['old_uses'],r['arr_exact'],None if r['arr_estimate'] is None else round(r['arr_estimate'],1),r['actr_exact'],r['actr_estimate']))
json.dump(out,open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'checks.json'),'w'),indent=1)
