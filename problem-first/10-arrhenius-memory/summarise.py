"""Write results.txt for the three real-data tests from their JSON results."""
import json, sys
import numpy as np

def git(path):
    r = json.load(open(path)); fs = r["folder_splits"]; L = []
    L.append(f"projects: " + ", ".join(f"{k} ({v['commits_used']} commits, {v['eligible_events']} eligible, {v['scored_events']} scored)" for k, v in r["projects"].items()))
    L.append(f"scored events {r['events']}; mean candidates per event {r['mean_candidates']:.1f}; chance recall@1 {r['chance_recall@1']:.4f}")
    L.append("10 folder splits (tune on half the folders, test on the other half): mean over splits [min, max]")
    for k in ["arrhenius_published", "arrhenius_tuned", "actr_published", "actr_tuned", "decayed_count_tuned", "newest_first", "most_used"]:
        a = np.array([[s[k]["recall@1"], s[k]["recall@5"], s[k]["mean_rank"]] for s in fs])
        L.append(f"  {k:22s} recall@1 {a[:,0].mean():.4f} [{a[:,0].min():.4f}, {a[:,0].max():.4f}]  recall@5 {a[:,1].mean():.4f}  mean rank {a[:,2].mean():.3f}  settings {sorted(set(s[k]['setting'] for s in fs))}")
    for c in ["arrhenius_tuned_minus_actr_tuned", "arrhenius_published_minus_actr_published", "arrhenius_tuned_minus_newest_first", "arrhenius_tuned_minus_decayed_count_tuned"]:
        d1 = np.array([s[c]["recall@1"]["diff"] for s in fs]); p1 = [s[c]["recall@1"]["p_folder_signflip"] for s in fs]
        d5 = np.array([s[c]["recall@5"]["diff"] for s in fs]); dr = np.array([s[c]["mean_rank"]["diff"] for s in fs])
        L.append(f"  {c}: recall@1 diff mean {d1.mean():+.4f} [{d1.min():+.4f}, {d1.max():+.4f}], ahead in {(d1>0).sum()}/10 splits, behind in {(d1<0).sum()}/10, p (folder sign-flip) range [{min(p1):.4g}, {max(p1):.4g}], splits with p<0.05: {sum(p<0.05 for p in p1)}; recall@5 diff {d5.mean():+.4f}; mean-rank diff {dr.mean():+.3f}")
    t = r["time_split"]
    L.append("time split (tune on each project's earlier half of events, test on the later half):")
    for k in ["arrhenius_published", "arrhenius_tuned", "actr_published", "actr_tuned", "decayed_count_tuned", "newest_first", "most_used"]:
        L.append(f"  {k:22s} recall@1 {t[k]['recall@1']:.4f} recall@5 {t[k]['recall@5']:.4f} mean rank {t[k]['mean_rank']:.3f} ({t[k]['setting']})")
    for c in ["arrhenius_tuned_minus_actr_tuned", "arrhenius_published_minus_actr_published"]:
        x = t[c]["recall@1"]; L.append(f"  {c}: recall@1 {x['diff']:+.4f} 95% CI {x['ci95_folder_bootstrap'][0]:+.4f} to {x['ci95_folder_bootstrap'][1]:+.4f}, p {x['p_folder_signflip']:.4g}")
    L.append("each project held out (settings tuned on the other six):")
    for p, x in r["per_project"].items():
        c = x["arrhenius_tuned_minus_actr_tuned"]["recall@1"]; c2 = x["arrhenius_published_minus_actr_published"]["recall@1"]
        L.append(f"  {p:13s} arrhenius tuned {x['arrhenius_tuned']['recall@1']:.4f}, actr tuned {x['actr_tuned']['recall@1']:.4f}, diff {c['diff']:+.4f} (p {c['p_folder_signflip']:.4g}); published vs published diff {c2['diff']:+.4f} (p {c2['p_folder_signflip']:.4g}); newest {x['newest_first']['recall@1']:.4f}; most used {x['most_used']['recall@1']:.4f}")
    return L

def locomo(path):
    r = json.load(open(path)); fs = r["0.5"]; L = ["LoCoMo, 10 conversations, categories 1-4, 10 random halves of the questions (tune / test)"]
    for k in ["bm25", "arr_published", "arr_tuned", "actr_0.5", "actr_tuned", "newest", "mostused"]:
        a = np.array([[s[k]["r1"], s[k]["r5"], s[k]["mean_rank"]] for s in fs])
        L.append(f"  {k:14s} recall@1 {a[:,0].mean():.4f}  recall@5 {a[:,1].mean():.4f}  mean rank of best evidence turn {a[:,2].mean():.2f}  weight w chosen {[s[k]['setting'][1] for s in fs]}")
    d = np.array([s["arr_minus_actr"]["r1"] for s in fs]); p = [s["arr_minus_actr"]["p_r1"] for s in fs]
    L.append(f"  arrhenius tuned minus actr tuned recall@1: mean {d.mean():+.4f} [{d.min():+.4f}, {d.max():+.4f}], Wilcoxon p min {min(p):.3g}")
    d = np.array([s["arr_minus_bm25"]["r1"] for s in fs]); p = [s["arr_minus_bm25"]["p_r1"] for s in fs]
    L.append(f"  arrhenius tuned minus BM25 alone recall@1: mean {d.mean():+.4f} [{d.min():+.4f}, {d.max():+.4f}], Wilcoxon p min {min(p):.3g}")
    return L

def meld(path):
    r = json.load(open(path)); sp = r["splits"]; L = [f"MELD: {r['dialogues']} dialogues, {r['utterances']} utterances predicted; 10 random halves of the dialogues (tune / test)"]
    for k in ["prior", "switch", "movavg", "halflife", "level", "halflife_secs"]:
        a = np.array([[s[k]["logloss"], s[k]["accuracy"], s[k]["macro_f1"]] for s in sp])
        sets = sorted({json.dumps(s[k]["setting"], sort_keys=True) for s in sp})
        L.append(f"  {k:14s} log-loss {a[:,0].mean():.4f}  accuracy {a[:,1].mean():.4f}  macro-F1 {a[:,2].mean():.4f}  settings {sets}")
    for c in ["halflife_minus_switch", "halflife_minus_movavg", "halflife_minus_prior", "halflife_minus_level", "halflife_secs_minus_halflife"]:
        d = np.array([s[c]["logloss_diff"] for s in sp]); p = [s[c]["p_dialogue_signflip"] for s in sp]
        L.append(f"  {c}: log-loss diff mean {d.mean():+.4f} [{d.min():+.4f}, {d.max():+.4f}], lower in {(d<0).sum()}/10 splits, p (dialogue sign-flip) [{min(p):.4g}, {max(p):.4g}], splits p<0.05: {sum(x<0.05 for x in p)}")
    o = r["meld_official_split"]
    L.append("MELD's own split (train+dev tune, test):")
    for k in ["prior", "switch", "movavg", "halflife", "level", "halflife_secs"]:
        L.append(f"  {k:14s} log-loss {o[k]['logloss']:.4f} accuracy {o[k]['accuracy']:.4f} macro-F1 {o[k]['macro_f1']:.4f} ({o[k]['setting']})")
    for c in ["halflife_minus_switch", "halflife_minus_movavg"]:
        L.append(f"  {c}: log-loss {o[c]['logloss_diff']:+.4f} p {o[c]['p_dialogue_signflip']:.4g}")
    return L

kind, path = sys.argv[1], sys.argv[2]
print("\n".join({"git": git, "locomo": locomo, "meld": meld}[kind](path)))
