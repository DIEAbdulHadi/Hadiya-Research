"""Proof B (feelings as half-lives) on a second public dataset: GoEmotions (Demszky et al. 2020), Reddit comments
labelled by raters with 27 emotions, mapped to Ekman's six plus neutral (the authors' own mapping) - the same seven
emotions as MELD. A "dialogue" is a Reddit thread (link_id), in time order; a speaker is a comment's author.
Each comment's label is the Ekman emotion with the most rater votes (a rater's several labels share one vote);
comments with a tie or marked very unclear are left out. Threads with at least two labelled comments are kept.
The test itself is unchanged from ../11-feelings-half-life/real-data-meld/meld_test.py (same features, models,
grids, logistic regression, cross-fitted tuning and dialogue-level sign-flip test), on 10 random halves of the threads;
"age in seconds" uses the comments' time stamps.
  ./get_data.sh && python3 goemotions_test.py data results.json"""
import os, sys, json, csv, collections, numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,'..','11-feelings-half-life','real-data-meld'))
import meld_test as M
def build(d):
    ek=json.load(open(os.path.join(d,'ekman_mapping.json'))); to={f:e for e,fs in ek.items() for f in fs}; to['neutral']='neutral'
    fine=None; votes=collections.defaultdict(lambda: collections.Counter()); meta={}; unclear=set()
    for i in (1,2,3):
        for r in csv.DictReader(open(os.path.join(d,f'goemotions_{i}.csv'),encoding='utf-8')):
            if fine is None: fine=[k for k in r if k in to]
            if r['example_very_unclear']=='True': unclear.add(r['id']); continue
            labs={to[k] for k in fine if r[k]=='1'}
            for e in labs: votes[r['id']][e]+=1/len(labs)
            meta[r['id']]=(r['link_id'],r['author'],float(r['created_utc']))
    th=collections.defaultdict(list); dropped=0
    for cid,c in votes.items():
        if cid in unclear or not c: dropped+=1; continue
        top=c.most_common(2)
        if len(top)>1 and abs(top[0][1]-top[1][1])<1e-9: dropped+=1; continue
        link,auth,t=meta[cid]; th[link].append((t,auth,M.EMO.index(top[0][0])))
    dials=[]
    for link,u in th.items():
        if len(u)<2: continue
        u.sort(); t0=u[0][0]; dials.append((('thread',link),[(i,a,e,t-t0) for i,(t,a,e) in enumerate(u)]))
    return dials,dropped
def main():
    dials,dropped=build(sys.argv[1]); n=len(dials)
    y_all=np.array([x[2] for _,u in dials for x in u[1:]],dtype=int)
    print('threads',n,'comments predicted',len(y_all),'left out (tie or unclear)',dropped,'class shares',np.round(np.bincount(y_all,minlength=7)/len(y_all),3),flush=True)
    rng=np.random.default_rng(7); cache={}; out={'dialogues':n,'utterances':int(len(y_all)),'left_out':dropped,'splits':[]}
    for s in range(10):
        perm=np.random.default_rng(s).permutation(n)
        out['splits'].append(M.run_split(dials,np.sort(perm[:n//2]),np.sort(perm[n//2:]),rng,cache))
        print('split',s,{k:round(v['logloss'],4) for k,v in out['splits'][-1].items() if 'logloss' in v},flush=True)
    json.dump(out,open(sys.argv[2],'w'),indent=1,default=float)
    sp=out['splits']
    for k in M.GRIDS: print(f"{k:14s} logloss {np.mean([x[k]['logloss'] for x in sp]):.4f} acc {np.mean([x[k]['accuracy'] for x in sp]):.4f} F1 {np.mean([x[k]['macro_f1'] for x in sp]):.4f} settings {[x[k]['setting'] for x in sp][:4]}")
    for c in ['halflife_minus_switch','halflife_minus_movavg','halflife_minus_prior','halflife_minus_level','halflife_secs_minus_halflife']:
        print(c,np.round([x[c]['logloss_diff'] for x in sp],4),'p max',max(x[c]['p_dialogue_signflip'] for x in sp))
if __name__=='__main__': main()
