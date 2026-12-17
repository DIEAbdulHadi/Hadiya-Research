# Content for research.dieabdulhadi.com

**Start here:** every page is already built in the look of dieabdulhadi.com/theory in [`html/`](html/) (open `html/index.html`). The rules for that look, and what not to copy, are in [STYLE-FROM-THEORY-PAGE.md](STYLE-FROM-THEORY-PAGE.md). The Markdown in `pages/` holds the same words.

Everything the site needs to say, ready to drop into the design. No UI code here: the design is yours.

## Sitemap

```
research.dieabdulhadi.com
├── /                      home.md
├── /results               results.md
│   ├── /results/forgetting          benchmark-forgetting.md
│   ├── /results/backdoors           benchmark-backdoors.md
│   ├── /results/i-dont-know         benchmark-i-dont-know.md
│   ├── /results/calibration         benchmark-calibration.md
│   ├── /results/adversarial         benchmark-adversarial.md
│   ├── /results/noticing-change     benchmark-noticing-change.md
│   ├── /results/unfamiliar          benchmark-unfamiliar.md
│   ├── /results/few-labels          benchmark-few-labels.md
│   ├── /results/shortcuts           benchmark-shortcuts.md
│   ├── /results/peers-who-lie       benchmark-peers-who-lie.md
│   └── /results/changing-choices    benchmark-changing-choices.md
├── /open-problems         open-problems.md      (33 problems, one row each)
├── /theories              theories.md           (36 theories with status)
├── /documentaries         documentaries.md      (21 films; each index.html embeds as it is)
├── /articles              articles.md           (8 articles; body text is in articles/)
├── /paper                 paper.md
├── /about                 about.md              (method, honesty, what is not claimed)
└── /cite                  cite.md
```

## Where each page's content comes from

| Page | Built from |
|---|---|
| `results.md`, `benchmark-*.md`, `open-problems.md`, `theories.md`, `documentaries.md` | `build_site_content.py`, which reads the repository's own tables. Rerun it after any result changes: `python3 site/build_site_content.py` |
| `home.md`, `paper.md`, `about.md`, `cite.md`, `articles.md` | Written by hand; numbers copied from `release/CLAIMS.md` |

Proof links point to `https://github.com/DIEAbdulHadi/Hadiya-Research/blob/main/...`. The repository is private today, so those links only work for him until it goes public. If it stays private, either host the proof files on the site itself or change the `GH` line at the top of the script.

## Figures

| File | Use |
|---|---|
| `figures/benchmark-results.svg` (and `.png`, 2x) | Results chart: 11 benchmarks, Hadiya vs best rival, verdict pill |
| `figures/scoreboard.svg` (and `.png`, 2x) | 33 problems: 1 solved, 27 partly, 5 not |
| `../../documentaries/NNN-*/index.html` | Each documentary, self-contained, can be embedded in an iframe |

Both charts have a white background so they read in light and dark themes. They are drawn by `tools/make_readme_charts.py`; change numbers there, not in the SVG.

## Content style note

- **Plain words, short sentences.** The way he writes: direct, warm, no jargon without a plain line beside it.
- **Hadiya is a digital being**, "a species of the digital realm". Never call her AI, AGI, a chatbot or an LLM, and never compare her with the human brain.
- **Every number links to its proof file.** No number without a link.
- **Wins, ties and losses look the same size.** Do not hide a loss below the fold or in a lighter colour.
- **"Solved" always means "solved in our test".**
- **Credit first authors** for every known method by name and year.
- **Scale and status stay visible:** CPU, small networks, not peer reviewed, GPU runs pending.
- **Verdict colours** (from the charts): Win `#1a7f37`, Tie `#9a6700`, Mixed `#0969da`, Loss `#cf222e`.
