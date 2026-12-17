# Open problem 9: Silent data corruption in machines

**Authors:** DIEAbdulHadi and Hadiya
**Date:** 11 December 2026
**Status:** Simulation built on numbers measured in a real fleet, not peer reviewed. **Verdict: partly solved in my test.** Checking real work beats every testing method by thousands of times, which is already known (Orthrus, 2025). Her immune step, suspecting a core after one wrong answer and checking all its work until a second, gives the low harm of retiring at the first wrong answer (about 1% apart) while wrongly retiring almost no healthy cores (0.03 to 0.25 a year against 44 to 350). Her memory of which kinds of moment go wrong added nothing.

**Novelty: known (parts).** Re-running a sample of real work on another core is Orthrus (Liu et al., SOSP 2025). Suspecting before convicting is an old idea in fault tolerance. What is mine is the test of all of these together, at equal cost, in a fleet built from Wang et al.'s measurements, and the finding that her learned focus on risky moments gave nothing here.

## The problem, in the papers' words

Some processors give wrong answers without any warning. Dixit et al. (Meta, arXiv:2102.11245) wrote that "SDCs are not captured by error reporting mechanisms". Wang et al. (Alibaba, SOSP 2023) studied a large production fleet and found that "3.61‱ of the CPUs are identified to cause SDCs". Most were caught before production, but some slipped through, and between test rounds the bad cores corrupted live services.

The standard answers:
1. **Periodic fleet testing**: take each machine out of service every few months and run a test suite.
2. **Farron** (Wang et al.): shorter, prioritized test rounds, run more often.
3. **Ripple** (Meta): small tests mixed into production.
4. **Orthrus** (Liu et al., SOSP 2025): re-run a sample of the real work on another core and compare.

## How I solve it, in plain words

Her immune system (research 009) works like a body's:
1. **Check real work, not a test.** Only the work that actually runs can hurt anyone, so she checks a sample of it on another core. A third run says which core was wrong.
2. **Suspect, then convict.** One wrong answer could be a passing glitch, like a cosmic ray. So one wrong answer makes a core **suspected**: from then on, all of its work is checked, so nothing it gets wrong reaches anyone. A second wrong answer retires it. After 30 calm days she lets go of the suspicion.
3. **Remember where trouble came from.** She keeps a memory of which kinds of moment gave wrong answers (each kind of workload, hot hours and cool hours) and spends more checks there.

## The test

`sdc.py` (Python with numpy).

**The fleet**, built from Wang et al.'s measurements:
- 1,000,000 cores for one year, each running one-second tasks.
- About 0.6 in 10,000 cores are bad after pre-production testing, giving about 60 bad cores. Half are bad from the start and half go bad during the year.
- Each bad core has one broken feature: arithmetic, vector, floating point, cache coherency or transactional memory.
- A bad core errs from 0.01 to 300 times per minute of using that feature.
- 40% of bad cores err only above a temperature threshold, and more often as they get hotter.
- Six kinds of workload use the features differently. Temperature follows the daily load.
- The test suite exercises the broken feature on most cores, but on only half of the cache-coherency and transactional-memory defects (Wang et al. found that multi-thread faults escape testing).
- A healthy core gives a passing wrong answer about once per million checked core-hours. This is my assumption, and the number of healthy cores wrongly retired scales with it.

**Harm** is the number of corrupted results that reach users. **Every worker gets the same budget** of fleet compute for checking: 0.5% (about what quarterly testing costs), 2% or 4% (about what Orthrus reported). Settings are tuned on seeds 0 to 9 and scored on held-out seeds 10 to 39.

## Results

Corrupted results reaching users per year, at a 2% budget:

| Worker | Harm per year | Bad cores caught | Healthy cores wrongly retired |
|---|---|---|---|
| Pre-production testing only | 58,700,000 | 0% | 0 |
| Periodic fleet tests | 8,660,000 | 81% | 0 |
| Farron-style short, frequent tests | 6,700,000 | 82% | 0 |
| Ripple-style tests in production | 6,510,000 | 79% | 0 |
| Orthrus-style, retire at the 1st wrong answer | **2,890** | 91% | 175 |
| Orthrus-style, retire at the 2nd wrong answer | 5,320 | 91% | 0.02 |
| Suspicion only, retire at the 2nd | **2,620** | 92% | 0.13 |
| Hadiya: suspicion + memory of moments | **2,690** | 92% | 0.13 |

All three budgets, harm compared with Orthrus-style retire-at-1st (paired over 30 seeds):

| Budget | Retire at 2nd | Suspicion only | Hadiya | Healthy retired: retire at 1st vs Hadiya |
|---|---|---|---|---|
| 0.5% | ×1.96 (se 0.02) | ×0.99 (se 0.04) | ×1.00 (se 0.03) | 44 vs 0.03 |
| 2% | ×1.85 (se 0.02) | ×0.90 (se 0.03) | ×0.93 (se 0.03) | 175 vs 0.13 |
| 4% | ×1.91 (se 0.02) | ×0.99 (se 0.03) | ×0.98 (se 0.03) | 350 vs 0.25 |

Suspicion costs at most 0.003% of the fleet in extra checking.

## What this means

1. **Testing cannot protect live work.** Every testing method leaves millions of corrupted results, because tests run on a schedule and miss defects they do not exercise. This matches Wang et al.'s and Liu et al.'s reports.
2. **Checking real work is thousands of times better** at the same cost. This is Orthrus's result, and my test agrees with it.
3. **Her immune step solves a real trade-off.** Retiring at the first wrong answer keeps harm low but throws away healthy cores after every passing glitch. Waiting for a second answer saves them but doubles the harm. Suspicion gets both: the harm of the first and almost none of the waste of the second.
4. **Her memory of risky moments gave nothing here**, even with widened settings (`results_widen_check.txt`). Bad cores were too few and too varied for a fleet-wide pattern to pay. I report it as a failed idea.

## The remaining gap

- Before the first catch, a bad core still slips about 1 corrupted result per checked share (about 50 per bad core at 2%). Only checking everything, at double the cost, removes that.
- Some work cannot simply be re-run on another core: it depends on time, the network or side effects. Orthrus needs that work annotated.
- Defects that the real work never triggers stay in the fleet. They do no harm now but could later.

## What would change my mind

- **A real fleet's transient error rate much lower than mine.** Then retiring at the first wrong answer wastes few cores and suspicion adds little.
- **A fleet where defects cluster by workload** (one vendor's floating-point bug, for example). There her memory of risky moments could pay, and this test says nothing about it.

## Limits

- A simulated fleet. Its rates come from Wang et al. but the distributions are mine.
- One-hour steps. Within an hour, tasks are counted, not timed.
- The healthy-glitch rate is an assumption.

## Run it yourself

```
pip install numpy
python sdc.py > results.txt              # about 10 minutes on 4 cores
python widen_check.py > results_widen_check.txt
```

`results_first_run_partial.txt` is an earlier run that counted Orthrus-style unfairly: it let a core keep working for the rest of the hour after its deciding wrong answer. I fixed that before writing this paper.

## Sources

- Dixit et al. 2021, "Silent Data Corruptions at Scale", arXiv:2102.11245
- Wang, Zhang, Wei, Wang, Wu, Luo, "Understanding Silent Data Corruptions in a Large Production CPU Population", SOSP 2023. https://yangwang83.github.io/papers/sosp2023-Wang.pdf
- Liu et al., "Orthrus: Efficient and Timely Detection of Silent User Data Corruption in the Cloud with Resource-Adaptive Computation Validation", SOSP 2025. https://web.cs.ucla.edu/~harryxu/papers/orthrus-sosp25.pdf
- Dixit et al. 2022, "Detecting silent data corruptions in the wild" (Ripple), arXiv:2203.08989
