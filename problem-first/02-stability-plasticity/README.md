# Problem 2: stability and plasticity, problem first

- [`SURVEY.md`](SURVEY.md): the main fixes for loss of plasticity and where the field stands.
- [`stage1-state-of-the-art/`](stage1-state-of-the-art/): 8 fixes rebuilt and scored; L2 Init is the best, as its paper found.
- [`stage2-our-improvement/`](stage2-our-improvement/): L2 Init + ReDo adds a small, significant gain; my own new rule did not help.
- [`paper/`](paper/paper.md): both stages written up as a paper, every number filled from the results files and checked.
- [`stage3-hadiya/`](stage3-hadiya/): Hadiya's night on top of my stage-2 method. Her slight nightly scaling down of weights adds +0.06 points over all 500 tasks (p = 0.026, all 5 seeds in its favour); rehearsing old tasks hurt. Hadiya's earlier work on this problem stays in `open-problems/02-stability-plasticity/` and `benchmarks/b12_plasticity/`.
