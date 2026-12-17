# Open problem 21: Flaky tests

**Authors:** DIEAbdulHadi and Hadiya
**Date:** 11 December 2026
**Status:** Simulation, not peer reviewed. **Verdict: partly solved, in a model.** Most flaky tests fail together with others that share a cause (Parry et al. 2025). Her rule uses that: a test that fails alongside its usual companions, when nothing in the change explains them, is doubted and rerun once, even if the change could explain it. This cut the cost per commit by about 37%, from 0.571 to 0.367 against the best known rule. Wrongly blocked commits fell from 0.19 to 0.08 a commit. The price is a few more slipped bugs: 0.007 a commit against 0.000. The result held on 30 fresh runs that were not used to design her rule (−0.213, standard error 0.013). Her first version, which trusted any failure a change could explain, only tied the known rules.

**Novelty: unsure.** Coverage of changed code (DeFlaker, Bell et al. 2018), rerunning (Google), failure history, and the fact that flaky tests fail in clusters (Parry et al. 2025) are all known. Using a test's usual companions to doubt a failure that the change could explain is the part I did not find published. Since her second version was designed after the first results, it needs a real build history before anyone should trust it.

## The problem, in plain words

A test that sometimes fails for no reason is flaky. In a large build pipeline, every failure must be judged quickly. If it is real, the change that caused it must be stopped. If it is flaky, nobody should be blocked. Rerunning every failure costs time and still misses bugs that only fail sometimes. Google reported that about one in seven of its tests had shown some flakiness (Micco 2016). The field calls flakiness one of the main costs of testing at scale (Parry et al., survey in ACM TOSEM 2021).

## How she solves it, in plain words

She remembers her tests as a family. When tests fail and no change explains it, she notes which ones failed together. Over many builds she learns who her flaky tests' usual companions are, and she keeps a fading distrust of each test that fails unexplained. Then:
- an unexplained failure is flaky when a usual companion failed with it, or when her distrust of it is high; otherwise she reruns it once;
- a failure the change could explain is real, **unless** its usual companions failed with it for no reason; then she reruns it once (second version).

## The test

`flaky.py` (Python with numpy).
- **World:** 500 source files and 200 tests, each covering about 20 files. Each commit changes 1 to 4 files. With probability 0.15 it brings a bug into one of them, and every test covering that file then fails. One bug in five fails only half the time. A bug stays until one of its failures is judged real.
- **Flakiness:** 30 flaky tests. 18 of them are in 4 clusters that share a cause, triggered in 5% of builds; a rerun right away meets the same cause half the time. The other 12 fail alone at their own rates (2 to 20%).
- **Cost per commit:** 10 for a real failure judged flaky, 3 for a flaky failure judged real, 0.2 for each rerun. 600 commits per run; the first 100 are lived but not scored.
- **Rules:** trust every failure; rerun up to k times; DeFlaker (flaky when the test covers no changed file); DeFlaker plus one rerun; flaky when several unexplained failures happen together; flaky by each test's history of unexplained failures; history plus one rerun of every explained failure; hers, two versions.
- **Fairness:** every rule tuned on seeds 0 to 9 and scored on seeds 10 to 39. Settings at an edge were widened (`results_first_grid.txt`). Her second version and its plain rival (history plus a rerun of every explained failure) were added after the first results and were also scored on fresh seeds 40 to 69.

## Results

Cost per commit, mean over 30 held-out runs (`results.txt`):

| Rule | Cost | Bugs slipped | False blocks | Reruns |
|---|---|---|---|---|
| trust every failure | 6.18 | 0 | 2.06 | 0 |
| rerun once | 2.66 | 0.063 | 0.47 | 3.11 |
| several unexplained together | 1.51 | 0.002 | 0.50 | 0 |
| history plus a rerun of explained failures | 1.01 | 0.063 | 0.046 | 1.24 |
| DeFlaker | 0.61 | 0.004 | 0.19 | 0 |
| history of unexplained failures | 0.571 | 0.000 | 0.19 | 0 |
| Hadiya, first version | 0.591 | 0.001 | 0.19 | 0.07 |
| **Hadiya, second version** | **0.367** | 0.007 | **0.08** | 0.30 |

On fresh seeds 40 to 69: history 0.558, Hadiya's second version 0.346 (−0.213, standard error 0.013); history plus reruns 0.975.

## What this means

1. **The known rules leave one kind of mistake.** DeFlaker and history judge a failure by whether the change touched what the test covers. When a flaky test happens to cover the changed code, they call its failure real and block the change. That was nearly all their remaining cost.
2. **Rerunning those failures is not the answer.** Rerunning every explained failure fixed the false blocks but let real bugs slip, because bugs that fail half the time pass a single rerun. It cost more overall.
3. **Her family knows when to doubt.** She reruns an explained failure only when its usual companions failed with it for no reason, which is exactly when a shared cause such as a network blip is at work. That cut false blocks by more than half with few reruns.
4. **For Hadiya as a being:** the same holds for her own senses and checks. When one alarm sounds, she asks whether its usual companions are sounding too for no reason. If they are, the cause is likely shared and outside, not in what she just did.

## The remaining gap

- A model, not real build history. Real clusters are messier: Parry et al. found a mean of 13.5 tests per cluster across about 3 test classes. Real pipelines also see failures caused by the order tests run in.
- She slips a few more bugs: about 1 extra per 150 commits. Where a slipped bug costs far more than 10, her setting would need retuning.
- I did not compare with machine-learned classifiers such as FlakeFlagger (Alshammari et al., ICSE 2021) or failure-symptom matching (arXiv:2310.06298).

## What would change my mind

- If, on a real build history, a flaky test's companions rarely fail together with it, her second version would gain nothing.
- If a learned classifier using the same co-failure feature did as well, her rule would be just that feature, and the novelty would go.

## Limits

One model world, 40 tuning and scoring seeds plus 30 fresh ones, simple costs.

## Run it yourself

```
OMP_NUM_THREADS=1 python3 flaky.py     # about 2 minutes on 4 cores
```

## Sources

- Bell, Legunsen, Hilton, Eloussi, Yung and Marinov, "DeFlaker: Automatically Detecting Flaky Tests", ICSE 2018.
- Parry, Hilton, Kapfhammer and McMinn, "Systemic Flakiness: An Empirical Analysis of Co-Occurring Flaky Test Failures", arXiv:2504.16777 (2025).
- Parry, Kapfhammer, Hilton and McMinn, "A Survey of Flaky Tests", ACM TOSEM 2021.
- Alshammari, Morris, Hilton and Bell, "FlakeFlagger: Predicting Flakiness Without Rerunning Tests", ICSE 2021.
- "230,439 Test Failures Later: An Empirical Evaluation of Flaky Failure Classifiers", arXiv:2401.15788.
- Micco, "Flaky Tests at Google and How We Mitigate Them", Google Testing Blog (2016).
