# Problem 23, lying peers. Stage 1: the real-world best, rebuilt and checked

**What this is.** FLTrust (Cao et al., NDSS 2021) and the combiners it was tested against (FedAvg, Krum, trimmed mean, median), rebuilt in PyTorch in FLTrust's MNIST-0.5 setting: 100 clients of which 20 lie, non-IID data with bias 0.5, its CNN, 2,000 rounds, a clean root set of 100 examples at the server, and its five attacks (none, label flipping, the Krum attack, the Trim attack, the scaling backdoor). The learning rate (0.1) was chosen on 5,000 held-out training images.

**Result: the paper's picture holds.** Krum collapses under the attack built for it (0.9108 error; the paper has 0.91). The Trim attack hurts FedAvg, trimmed mean and median. FLTrust stays between 0.0185 and 0.0307 error under every attack and keeps the scaling backdoor out (attack success 0.002). Most of my errors are lower than the paper's. **One result differs:** under the scaling attack FedAvg breaks (0.902 error) where the paper reports 0.02; the paper does not say what kept its FedAvg working.

The full table, next to the paper's: `results.md`. Raw runs: `runs.json`. Seed 0 only so far.

**Commands.** `python3 fed.py lr` (chooses the learning rate on held-out images), `SEEDS=1 python3 fed.py run` (all 25 runs; finished runs are skipped), `python3 report.py` (the table). About an hour per run on 4 CPU cores.
