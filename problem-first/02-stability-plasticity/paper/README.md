# Paper: problem 2 (stability and plasticity), problem first

- `paper.md`: the paper. Built from `template.md` by `make_paper.py`, which fills every number from the results files. Do not edit `paper.md` by hand; edit `template.md` and rebuild.
- `check_numbers.py`: rebuilds the paper and confirms nothing changed, and checks the stated settings against the code.
- `paper.tex`: LaTeX made with `pandoc paper.md -s -o paper.tex`.
- `numbers.json`: every filled number, by name.

Written to the rules in `../../HOW-TO-WRITE-A-PAPER.md`. Author: Dudekula Abdul Hadi.
