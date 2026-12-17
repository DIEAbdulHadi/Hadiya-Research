# The paper

- `paper.md`: the paper in plain Markdown. This is the version to edit.
- `main.tex`: the same paper in LaTeX, made from `paper.md` with pandoc. arXiv and most workshops want LaTeX.

## Rebuild the LaTeX after editing paper.md

```
tail -n +5 paper.md > /tmp/body.md
pandoc meta.yaml /tmp/body.md -s -o main.tex
```

## Make the PDF

The easiest way is Overleaf (free): New Project, Upload Project, choose `main.tex`, then press Recompile. Or, with TeX Live installed: `pdflatex main.tex` twice.

The LaTeX was not compiled here, because this machine has no TeX. Check the PDF once before you submit.
