# Problem 9 paper

`paper.md` is built from `template.md` by `make_paper.py`: every number comes from the results files. `check_numbers.py` confirms the paper matches the files and that the settings it states match the code. `paper.tex` is made from `paper.md` with pandoc (`pandoc paper.md -s -o paper.tex`).
