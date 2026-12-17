# Problem 10, every outcome (pass, fail, tie, dead end)

Kept in order, nothing removed. Dates are 2026.

| Date | What | Outcome |
|---|---|---|
| 9 Dec | My simulation on dieabdulhadi.online: relaxing barrier, TAU 90 days, changing world | Pass in its own world: 54.3% against ACT-R 50.9% (d = 0.5, untuned), ahead in 10 of 10 worlds |
| 9 Dec | Same simulation, fixed gain per use (no relaxation) | Fail in the changing world: 37.5% |
| 9 Dec | Same simulation, gain by how far a memory had faded (spacing) | Fail: 26.9% stable, 26.4% changing |
| 9 Dec | TAU 30 and 180 days instead of 90 | Weaker in the changing world (53.6%, 51.8%) |
| 16 Dec | Proof A, the math (`proof/`) | Pass: the rule is exactly c × fading count - ln(time since last use); the switch delay grows with the log of the old habit (ACT-R: in proportion); checked exactly, my own example switches on day 198.25 against ACT-R's 216.25 |
| 16 Dec | Same math, short old habit and a new memory used often | ACT-R switches faster: 21.5 days against my 28.5 for a 60-day daily habit replaced by a daily one |
| 16 Dec | Real data, 7 commit histories, both rules tuned | **Fail:** 33.11% against ACT-R 34.38%, behind on 10 of 10 splits, on the time split and on 7 of 7 projects |
| 16 Dec | Real data, both rules at published settings | Tie: -0.38 points (4 of 10 splits significant against me; the time split -0.04, p = 0.89) |
| 16 Dec | Real data, against newest-first and a fading count alone | Pass: +2.73 and +1.37 points on all 10 splits |
| 16 Dec | Real data, events where the need had moved (exploratory, looks at the answer) | Mine 17.53% against ACT-R 0.5's 13.18%, but ACT-R 0.8 18.05% and newest-first 20.76% |
| 16 Dec | Real data, LoCoMo | Tie: no rule adds to word matching; the benchmark does not test use history |
| 16 Dec | LongMemEval | Dead end for now: data host unreachable from my machine |
| 16 Dec | Small embedding models for LoCoMo retrieval | Dead end for now: same host; lexical retrieval used instead |
| 16 Dec | Code mistake found and fixed before any result: ACT-R decay 1.0 divided by zero in the old-use formula | Fixed (logarithm case); results use exact sums, so the formula is not used in them |
| 16 Dec | ACT-R approximation check (newest 100 uses exact, older by formula) | Changes the rank on 0.03% to 0.17% of Django events; not used, exact sums used instead |

## What would change the verdict

- A record where needs change sharply and often (for example a person's app or contact use over years) might favour forgetting old use completely; the commit histories did not.
- A version of my rule with a long tail (relaxation that slows with time instead of a single TAU) would move it towards ACT-R; that would be a new rule and would need its own test on held-out data.
