# Open problem 2, stability and plasticity: where the field stands (read 13 December 2026)

A network that keeps learning new tasks slowly loses its ability to learn at all. Dohare et al. (2024, *Nature*, "Loss of plasticity in deep continual learning") showed it happens with standard deep learning on long task sequences, and proposed continual backprop: keep replacing a small fraction of the least useful units with fresh ones.

## The main fixes, each from its paper

| Fix | Paper | What it does |
|---|---|---|
| L2 Init | Kumar, Marklund and Van Roy (2023) | an L2 penalty toward the initial weights instead of toward zero |
| Continual backprop | Dohare et al. (2024, *Nature*) | replace the least useful mature units at a small steady rate |
| ReDo | Sokar et al. (2023, ICML) | every so often, reinitialise units that have gone almost silent |
| Shrink and perturb | Ash and Adams (2020) | shrink the weights a little and add a little noise |
| Layer norm + L2 | Lyle et al. (2024, ICML, "Disentangling the causes of plasticity loss") | the combination they found "highly effective at maintaining plasticity" across their classification problems |
| Concatenated ReLU | Shang et al. (2016); Abbas et al. (2023) | a unit that cannot go fully silent |

## The benchmark used here

Kumar et al.'s Permuted MNIST: 10,000 MNIST images, 500 tasks, each a new pixel permutation, one pass per task with batch 16, a 784-100-100-10 network trained with Adam. Their paper reports results as curves, not tables, so my check against it is about who wins and whether plain Adam loses plasticity, not about matching a printed number. Their finding: plain Adam loses plasticity and L2 Init keeps it, as well as or better than the other fixes on this benchmark.

Sources: [Kumar et al. 2023](https://arxiv.org/pdf/2308.11958), [Lyle et al. 2024](https://arxiv.org/pdf/2402.18762.pdf).

## What is solved and what is not

On small benchmarks like this, loss of plasticity is largely fixed: several simple methods keep the ability to learn flat over hundreds of tasks. Open questions are at larger scale (Dohare et al.'s Continual ImageNet, class-incremental CIFAR-100 with growing networks, reinforcement learning), where the fixes interact with normalisation, optimiser state and network size, and where no single fix wins everywhere.
