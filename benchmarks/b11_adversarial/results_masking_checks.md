# Benchmark 11: checks against gradient masking (eps 0.1, 500 test images, seeds 0-1)

| Defence | Attack | Harm (answered wrongly) | Robust accuracy |
|---|---|---|---|
| madry_abstain | pgd40 (benchmark) | 0.1510 | 0.7280 |
| madry_abstain | adaptive margin, weakest member, 3 targets | 0.1470 | 0.7300 |
| madry_abstain | transfer from surrogates | 0.0870 | 0.7960 |
| madry_abstain | random search (square-style), 1000 queries | 0.1100 | 0.7570 |
| madry_abstain | worst of all | 0.1520 | 0.7270 |
| hadiya | pgd40 (benchmark) | 0.1120 | 0.7590 |
| hadiya | adaptive margin, weakest member, 3 targets | 0.1180 | 0.8120 |
| hadiya | transfer from surrogates | 0.0690 | 0.8280 |
| hadiya | random search (square-style), 1000 queries | 0.0860 | 0.7860 |
| hadiya | worst of all | 0.1180 | 0.7590 |

madry_abstain robust accuracy with growing eps (100 steps): eps 0.2: 0.1450, eps 0.3: 0.0060, eps 0.4: 0.0000
hadiya robust accuracy with growing eps (100 steps): eps 0.2: 0.1830, eps 0.3: 0.0060, eps 0.4: 0.0000
