# Lightning AI versions of the CIFAR forgetting notebooks

These are the same two notebooks as `../gpu04_forgetting_cifar10_problem_first.ipynb` and `../gpu04b_forgetting_cifar10_hadiya.ipynb`, changed only so they run in a Lightning AI Studio instead of Google Colab:

- No Google Drive mount. Results and the CIFAR-10 cache go to `~/DIEHadiya_Research_GPU_results` in the Studio, which survives Studio restarts.
- Everything else (network, settings, seeds, epochs, resume after every finished run) is unchanged.

Run gpu04 first, then gpu04b in the same Studio, so gpu04b finds gpu04's `results.csv`. Copy both `results.csv` files into `../results/` afterwards, as with gpu03.

I have not run these yet: I keep them here for when a Lightning GPU is available.
