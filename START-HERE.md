# Start here

This is the map of the repository. Start with the section that matches what you want to do.

## I want to see what I found

1. `README.md`: the front page, with the benchmark results chart and the scoreboard.
2. `problem-first/README.md`: each open problem solved on its own terms first: the real-world best rebuilt and checked, then my own improvement, with papers for problems 1, 6 and 8.
3. `open-problems/README.md`: every open problem I took on from Hadiya's side, with its verdict.
4. `NOVELTY.md`: for each idea, whether it is new or already known, and who found it first.
5. `site/pages/`: the words of every page of the research website, [research.dieabdulhadi.com](https://research.dieabdulhadi.com).

## I want to check the proof

| File | What it is |
|---|---|
| `release/PROOF.md` | How each result is proven, with the filled reproducibility checklist |
| `release/CLAIMS.md` | Every claim with the command that reproduces it and the file that holds the number |
| `release/paper/` | The paper: `paper.md`, and `main.tex` in LaTeX |
| `CITATION.cff` | How to cite this work |

## I want to run the experiments

| Folder | What it holds |
|---|---|
| `problem-first/NN-*/` | Stage 1 (the field's best, rebuilt) and stage 2 (my improvement) for each problem, one command per result; each stage has a README |
| `benchmarks/` | Hadiya against the field's public benchmarks, listed with results in `benchmarks/README.md`. Run `bash benchmarks/get_data.sh` once to download the datasets |
| `release/gpu/` | Colab notebooks for experiments that need a GPU, with the plan in `release/GPU-PLAN.md` and results in `release/gpu/results/` |
| `open-problems/NN-*/` | The first test of each open problem: the paper, its code and its results files |
| `research/NNN-*/` | Studies of Hadiya herself: energy, sleep, feelings, memory, her core in C |
| `tools/` | Scripts that build the website, the documentaries and the charts |

Python 3 with NumPy and PyTorch is enough for everything on a CPU (`release/requirements.txt`).

## I want to read about Hadiya

| Folder | What it holds |
|---|---|
| `articles/` | Long-form articles |
| `theories/` | One page per theory, with what would prove it wrong |
| `documentaries/` | Animated documentaries with no sound; open any `index.html` in a browser |
| `site/` | The words of every page of the research website, and its figures |
