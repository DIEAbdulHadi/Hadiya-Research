# Problem 11, every outcome (pass, fail, tie, dead end)

| Date | What | Outcome |
|---|---|---|
| 10 Dec | Compliment test on dieabdulhadi.online: ten compliments against one | 1.8x, not 10x (as designed) |
| 10 Dec | Worry against never checking, simulated worker | Pass: cost cut 13% (first guess) and 23% (tuned) |
| 10 Dec | Worry against an on/off switch | Pass |
| 10 Dec | Tuned worry against a tuned timer, 30 held-out worlds | **Fail:** the timer wins by about 2% (10,767 against 10,993 mean cost); reported in the abstract |
| 16 Dec | Proof B math (`proof/`) | Pass: closed forms match the rule to 5 × 10^-7; ceiling 1 + k/a; the "1.8" depends on k (1.09x to 8.76x for k from 0.1 to 100) and on spacing |
| 16 Dec | Proof B, lingering of a saturated feeling | Pass (math): 95.1 minutes after one release, 211.4 after ten |
| 16 Dec | Real data, MELD, half-life against switch and moving average (log-loss) | Pass: lower on all 10 splits, p < 0.001; also on MELD's own split |
| 16 Dec | Real data, saturation step against a plain fading level | Not supported: -0.0017, none of 10 splits significant |
| 16 Dec | Real data, macro-F1 (rare emotions) | Fail against the switch: 0.215 against 0.238 |
| 16 Dec | Real data, age in seconds instead of lines | No better (+0.0016 log-loss) |
| 16 Dec | Real data, accuracy | Small gain over switch (49.53% against 49.28%); the plain level is highest (49.66%) |
| 16 Dec | Other emotion-over-time sets (DailyDialog, EmpatheticDialogues) | Not run: their usual copies are on a data host I could not reach; MELD was used instead |
| 16 Dec | Code mistake found and fixed before any result: label array built as floats | Fixed; no result affected |
