# Benchmark 12: widened settings

| Method | Setting | Validation plasticity | Better than the first grid? |
|---|---|---|---|
| l2 | `{'lr': 0.1, 'wd': 0.03}` | 0.8085 | no |
| l2 | `{'lr': 0.1, 'wd': 0.1}` | 0.6716 | no |
| snp | `{'lr': 0.1, 'shrink': 0.0001, 'noise': 0.003}` | 0.7785 | no |
| snp | `{'lr': 0.1, 'shrink': 0.001, 'noise': 0.001}` | 0.8390 | no |
| snp | `{'lr': 0.1, 'shrink': 0.001, 'noise': 0.003}` | 0.8322 | no |
| hadiya | `{'lr': 0.1, 'night': 25, 'silent': 0.01, 'renew': 0.05, 'down': 0.02}` | 0.8485 | yes |
| hadiya | `{'lr': 0.1, 'night': 25, 'silent': 0.01, 'renew': 0.02, 'down': 0.05}` | 0.8494 | yes |
| hadiya | `{'lr': 0.1, 'night': 25, 'silent': 0.01, 'renew': 0.05, 'down': 0.05}` | 0.8494 | yes |

hadiya with `{'lr': 0.1, 'night': 25, 'silent': 0.01, 'renew': 0.05, 'down': 0.05}` on the 5 test seeds: plasticity 0.8488 (per seed [0.8492, 0.8493, 0.8476, 0.8494, 0.8485])
