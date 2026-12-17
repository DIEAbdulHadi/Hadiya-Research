# Benchmark 11: the two main attacks of AutoAttack, in numpy (eps 0.1, 500 test images, seeds 0-1)

APGD-CE and APGD-T (DLR) as in Croce and Hein (2020), aimed at each whole defence; see adv_apgd.py for the details and the one simplification (DLR denominator held fixed within a step).

| Defence | Attack | Harm (answered wrongly) | Robust accuracy |
|---|---|---|---|
| madry_abstain | PGD-40 (benchmark) | 0.1500 | 0.7260 |
| madry_abstain | APGD-CE (100 it.) | 0.1240 | 0.7280 |
| madry_abstain | APGD-T, DLR, 3 targets (100 it.) | 0.1460 | 0.7300 |
| madry_abstain | APGD-CE + APGD-T together | 0.1460 | 0.7270 |
| madry_abstain | worst of all | 0.1510 | 0.7250 |
| hadiya | PGD-40 (benchmark) | 0.1120 | 0.7590 |
| hadiya | APGD-CE (100 it.) | 0.0930 | 0.7640 |
| hadiya | APGD-T, DLR, 3 targets (100 it.) | 0.1190 | 0.8100 |
| hadiya | APGD-CE + APGD-T together | 0.1190 | 0.7640 |
| hadiya | worst of all | 0.1190 | 0.7590 |

Per seed (harm, worst of all): madry_abstain [0.138, 0.164]; hadiya [0.124, 0.114]
