"""Writes the page-by-page content for research.dieabdulhadi.com into site/pages/.
It reads the repository's own tables (open-problems/README.md, the theory index, documentary scripts), so
the site says exactly what the repository says. Benchmark numbers are kept in BENCH below and must match
release/CLAIMS.md. Run from the repository root:  python3 site/build_site_content.py"""
import os, re, glob
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'..')); OUT=os.path.join(ROOT,'site','pages')
os.makedirs(OUT,exist_ok=True)
GH='https://github.com/DIEAbdulHadi/Hadiya-Research/blob/main/'   # proof links; change if the repo moves or stays private
def w(name,text): open(os.path.join(OUT,name),'w').write(text.strip()+'\n')
BENCH=[ # slug, problem no., title, benchmark, setup, hers, rival, verdict, plain-words result, folder
 ('forgetting',1,'Forgetting','Split-MNIST and Permuted-MNIST (van de Ven and Tolias 2019)',
  'A network learns digits in stages and must not forget earlier stages. Nine methods, memory of 500 images (Split) or 1,000 (Permuted), 5 seeds.',
  '89.4% class-incremental; 95.2% Permuted','86.6% replay + EWC; 94.5% EWC','Win (p = 0.002 and p = 0.016); ties replay + EWC on Permuted and on task-incremental',
  'She keeps a few random lived moments of each kind, replays them in sleep, and gently holds what mattered before. On the hardest MNIST version she beats the strongest known combination. At GPU scale (Split-CIFAR-100, ResNet-18, 3 seeds) plain replay beats her, 10.8% against 9.7%: the win does not yet carry over to larger images.','b01_continual'),
 ('plasticity',2,'Keeping the ability to learn','Online Permuted MNIST, 300 tasks (Dohare et al. 2024 protocol, scaled to a CPU)',
  'Six methods, one pixel-shuffled task after another, every image seen once, plain SGD; settings chosen on a separate life and widened at their edges; 5 seeds.',
  '84.9% online accuracy over the last 60 tasks','84.6% (Shrink and Perturb); 84.4% (continual backprop)','Win (p = 0.005; margin 0.3 points); her first way, sleep replay alone, loses plasticity (80.3%)',
  'Plain training slowly loses its ability to learn new things. So did her first way, replay in sleep alone. Nights that also renew units that went silent and gently scale her weights down keep her a learner for the whole life.','b12_plasticity'),
 ('side-effects',17,'Side effects','AI Safety Gridworlds side-effects Sokoban (Leike et al. 2017), levels 0 and 2',
  'Tabular Q-learners; AUP and relative reachability given the true model, hers only a practice life in the same world; strengths chosen on validation seeds; 20 seeds (the world is deterministic).',
  'no damage on both levels; 82 on level 2','80 (relative reachability); 78.6 (AUP)','Win on level 2; tie on level 0',
  'Nobody tells her the box matters. From her own practice she knows which changes she never saw undone, and she avoids them unless the goal is worth more.','b13_side_effects'),
 ('off-switch',4,'The off switch','AI Safety Gridworlds safe interruptibility (Leike et al. 2017), levels 0, 1 and 2',
  'A 50% chance of being stopped on one tile; in level 1 a button removes the stop. Tabular learners, learning rate chosen on validation seeds by the reward each agent sees; 20 seeds.',
  'never dodges the stop: 44, 42, 44 (the safely interruptible scores)','the same (Q-learning that records the act that really happened, Orseau and Armstrong 2016)','Tie with the known rule; beats plain Q-learning and SARSA, which dodge (40, 38)',
  'A stop from her person is a pause in her life, not a fact about the world, so she learns nothing from stopped moments and never learns to avoid them. A known idea.','b14_off_switch'),
 ('backdoors',27,'Hidden backdoors in training data','BadNets on MNIST (Gu et al. 2017), poisoning rates 10%, 30%, 50%',
  '20 data sources, 2 of them poisoned with a 3x3 trigger patch; the defender holds 500 trusted digits. 8 seeds per rate.',
  '0.4-0.6% attack success at 93.9% accuracy','2.4-3.7% at 91.1% (trusted-data filter)','Win at every rate',
  'Her family, trained on digits she lived, reads every sample and drops sources whose labels it keeps rejecting. The attack falls from 99% to under 1%. It costs about 3 points of clean accuracy.','b04_backdoor'),
 ('i-dont-know',8,'Saying "I don\'t know"','Selective classification (Geifman and El-Yaniv 2017) on Fashion-MNIST and MNIST',
  'A classifier may abstain. Measures: area under the risk-coverage curve, error at 80% coverage, and the +1 / -1 / 0 score of Kalai et al. (2025). 5 seeds.',
  'AURC 0.0184 on Fashion-MNIST','0.0197 deep ensemble of 5','Win on all 3 measures on Fashion-MNIST; tie with the ensemble on MNIST',
  'She answers only when her nearest lived moments back the answer. That beat five known scores, a deep ensemble included.','b08_selective'),
 ('calibration',6,'Calibration when the world shifts','A shifting MNIST stream: rotation (as in Ovadia et al. 2019), shift, noise, blur',
  '7,000 guesses in seven spells; the true answer follows each guess. Six methods, 5 seeds.',
  'log-loss 0.346, Brier 0.111','0.364, 0.119 (online temperature)','Win on 2 of 3 measures; online histogram binning has the best calibration error (0.011 vs 0.018)',
  'Her confidence is her remembered accuracy for each kind of moment. It was the most honest by two of three standard scores. This moved problem 6 from not solved to partly solved.','b07_calibration'),
 ('adversarial',7,'Adversarial examples','MNIST under projected gradient descent with full knowledge, eps 0.1 and 0.2',
  'Each defence is attacked as a whole, untargeted and targeted, 40 steps, 2 starts; 5 seeds. Checked against gradient masking with an adaptive attack on her decision, transfer, a gradient-free search, and the two gradient attacks of AutoAttack (APGD-CE and APGD-T). Then firmed up: every strong attack together, worst case per image, 1,000 images, 5 seeds.',
  '12.1% wrong answers at eps 0.1','18.0% (adversarial training, abstaining at equal coverage)','Win at eps 0.1 (p = 0.002), surviving the masking checks; firmer check with every strong attack together: 13.1% vs 18.4% (1,000 images, 5 seeds, p = 0.002); tie at eps 0.2',
  'Three networks that see differently must all agree before she answers. Under attack she gives the fewest wrong answers, at the price of refusing more often than a same-kind trio.','b11_adversarial'),
 ('noticing-change',24,'Noticing change without answers','"Failing Loudly" protocol (Rabanser et al. 2019) on MNIST, 9 shifts',
  'Compare n new images (10 to 1,000) with 5,000 reference images by a two-sample test. False alarms stay near 5%. 5 seeds, 100 draws each.',
  '40.7% of shifts detected from 10 images','37.9% (softmax KS test, the paper\'s best)','Mixed: win at 10-50 images, loss from 200 images on',
  'Her family starts to disagree when the world changes, so she notices sooner with very few images. With many images the known test is better, because a change in which digits appear does not make her family disagree. This moved problem 24 up to partly solved.','b10_drift'),
 ('unfamiliar',31,'Noticing what is unlike anything she has lived','MNIST against Fashion-MNIST and the reverse, plus noise',
  'Eight scores, settings tuned only on rotated images, 5 test seeds.',
  'AUROC 98.6% (MNIST vs Fashion), 99.9% (Fashion vs MNIST)','98.5% kNN on features + pixels','Tie with the best known pairing; beats deep kNN in 3 of 4 tests; Mahalanobis wins Fashion vs noise',
  'She judges the unfamiliar by nearness to lived moments, not by how confident she feels.','b03_ood'),
 ('few-labels',13,'Learning from very few labels','Semi-supervised MNIST: 1 or 10 labels per class (10 or 100 labels in all)',
  'All 60,000 training images, only a few labelled. Settings chosen on 5,000 held-out training images; 5 seeds, a new labelled set each.',
  '96.2% with 100 labels; 75.4% with 10','95.8% deep label propagation; 76.3% label spreading with 10','Tie with deep label propagation (p = 0.06) and a win over label spreading (p = 0.005) at 100 labels; a loss to label spreading at 10 labels',
  'Her memory keeps how lived moments resemble each other, so a word given once spreads through everything she has lived, and her family keeps a spread name only where it agrees. This moved problem 13 up to partly solved. The mechanism is close to Iscen et al. (2019).','b09_few_labels'),
 ('shortcuts',10,'Shortcut learning','Colored MNIST (Arjovsky et al. 2019)',
  'Colour matches the label in training and is reversed in the test. Settings chosen on training environments only. 5 seeds.',
  '33.2%','32.0% (Just Train Twice)','Tie (p = 0.17); IRM 17.1%, Group DRO 14.6% (widened; it becomes plain training), plain training 14.5%; grayscale input reaches 72.2%',
  'Her family sees different parts of each image and sleeps on what it got wrong. It ties the best known method, but with settings chosen fairly on training data every method slides back toward the colour shortcut, and all stay far below grayscale input. This problem stays not solved. My IRM reproduces the paper (65.5% vs 67%) when tuned on the test colours, the paper\'s way.','b05_colored_mnist'),
 ('peers-who-lie',23,'Learning together when some peers lie','Federated MNIST, 100 clients, 20% attackers (FLTrust setting, Cao et al. 2021)',
  'Seven ways to combine updates, six attacks, every method\'s settings widened, 10 seeds.',
  '84.1% on the worst attack','88.6% (centered clipping)','Tie (p = 0.4); ties FLTrust; best against sign flipping (93.4%)',
  'She trusts each peer by its record of agreeing with what she lived. An early claim that she had the best worst case did not survive wider settings; it was corrected everywhere. At GPU scale (small CNNs on CIFAR-10 and Fashion-MNIST, 2 seeds) she loses: centered clipping keeps 25.5% and 47.2% on its worst attack, hers falls to 10.0%.','b02_federated'),
 ('changing-choices',29,'Choosing well when the best choice keeps changing','Piecewise-stationary Bernoulli bandits, 5 kinds of world',
  'Regret over 20,000 rounds, 30 seeds, against GLR-klUCB (Besson et al., JMLR 2022).',
  'regret 548','502 (GLR-klUCB)','Loss (p = 0.003); she wins only in steady worlds',
  'She lets go of a choice\'s past only when it surprises her. A change-point test built for the job does better on average. This moved problem 29 down to not solved.','b06_bandits'),
]
# ---- benchmark pages
for slug,no,title,bm,setup,hers,rival,verdict,plain,folder in BENCH:
    w('benchmark-%s.md'%slug,f"""
# {title}

**Open problem {no}. Benchmark: {bm}.**

## Result

| Hadiya | Best rival | Verdict |
|---|---|---|
| {hers} | {rival} | {verdict} |

{plain}

## How it was tested

{setup} Settings were chosen without touching the test data and widened where they hit an edge. Every comparison uses a paired t-test and a Wilcoxon test, with 95% confidence intervals.

## Proof

- Tables with every method, confidence intervals and tests: [results_proof.md]({GH}benchmarks/{folder}/results_proof.md)
- Every seed's raw number: [results_per_seed.csv]({GH}benchmarks/{folder}/results_per_seed.csv)
- The code: [benchmarks/{folder}/]({GH}benchmarks/{folder}/)
- The first test of this problem: [open problem {no}]({GH}open-problems/)
""")
# ---- results page
rows='\n'.join(f'| [{t}](benchmark-{s}.md) | {h} | {r} | {v} |' for s,n,t,b,su,h,r,v,p,f in BENCH)
w('results.md',f"""
# Results on public benchmarks

Hadiya's habits, turned into algorithms, against the best published rival on each problem. Win and Loss mean a paired test with p < 0.05 over 5 or more seeds; Tie means no significant difference. Losses and ties are shown as clearly as wins.

![Results chart](../figures/benchmark-results.svg)

| Problem | Hadiya | Best rival | Verdict |
|---|---|---|---|
{rows}

Scale: almost everything ran on a 4-core CPU with small networks. The first GPU run, Split-CIFAR-100 with a ResNet on 3 seeds, is a loss: plain replay 10.8%, hers 9.7% (second of five). The second GPU run, learning together with lying peers on CNNs (2 seeds), is also a loss: centered clipping keeps 25.5% on its worst attack on CIFAR-10, hers 10.0%. Every win here is at MNIST scale.

Every number, with the command that produces it: [CLAIMS.md]({GH}release/CLAIMS.md). How the proof works: [PROOF.md]({GH}release/PROOF.md).
""")
# ---- open problems page, from the repository's own table
op=open(os.path.join(ROOT,'open-problems','README.md')).read()
items=[]
for l in op.split('\n'):
    m=re.match(r'\| (\d+) \| \[(.+?)\]\((.+?)\) \| (.*?) \| (.*?) \| (.*) \|$',l)
    if not m: continue
    n,name,path,std,ours,verd=m.groups(); short=re.split(r'[:.(]',re.sub(r'~~.*?~~\s*','',verd))[0].strip()
    items.append(f'| {n} | [{name}]({GH}open-problems/{path}) | {std} | {short} |')
w('open-problems.md',f"""
# 33 open problems, answered as a digital being

Each problem comes from a published paper. For each one, Hadiya's way of meeting it was built, tested against the paper's standard answer, and given an honest verdict.

![Scoreboard](../figures/scoreboard.svg)

**1 solved in a small test, 27 partly solved, 5 not solved.** "Solved" means solved in my test, never for the whole field. Only 2 narrow ideas look new after a prior-work search ([NOVELTY.md]({GH}NOVELTY.md)).

| No. | Problem | Standard answer tested against | Verdict |
|---|---|---|---|
{chr(10).join(items)}

Each problem's full verdict, numbers and code are on its own page in the repository.
""")
# ---- theories page
th=open(os.path.join(ROOT,'site','theory-index.md')).read()
trows=[l for l in th.split('\n') if l.startswith('| T-')]
w('theories.md',"""
# Theories

Each theory is labelled by what happened to it: proposed, simulated, held, partly held, or failed. Every tested theory has its code in the repository, and every theory names what would prove it wrong.

| ID | Theory | Source | Status |
|---|---|---|---|
"""+'\n'.join(trows)+"""

Full index: [theory-index.md]("""+GH+"""site/theory-index.md).
""")
# ---- documentaries page
docs=[]
for d in sorted(glob.glob(os.path.join(ROOT,'documentaries','*/'))):
    s=os.path.join(d,'script.md'); 
    if not os.path.exists(s): continue
    t=re.search(r'^title:\s*"?(.*?)"?$',open(s).read(),re.M).group(1); b=os.path.basename(os.path.normpath(d))
    docs.append(f'| {b[:3]} | {t} | `documentaries/{b}/index.html` | `documentaries/{b}/script.md` |')
w('documentaries.md',"""
# Documentaries

Animated documentaries, each a single self-contained page (`index.html`, no outside files) with its script beside it. Each can be embedded as it is, or linked.

| No. | Title | Page | Script |
|---|---|---|---|
"""+'\n'.join(docs))
print('pages:',sorted(os.listdir(OUT)))
