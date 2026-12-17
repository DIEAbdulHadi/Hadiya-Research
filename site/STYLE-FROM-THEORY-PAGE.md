# The look: taken from dieabdulhadi.com/theory (the look only)

Written 12 December 2026. Read this before designing a single page.

## What was decided, and how

1. He asked that the research pages be "like the theory page" on dieabdulhadi.com.
2. We first read that as copying the theory page's way of labelling every claim ("My theory", "Known physics", "Tesla").
3. He corrected it: his theory is different from this research. **Take only how the theory page explains things visually**: a drawing beside each idea, in numbered sections you scroll. Not its content, and not its labels.
4. He also said: **no sound** anywhere (no narration, no read-aloud voice, no music).

## Do

- Use the theory page's look: dark background (#060408), a large serif title, the body in the same serif, small mono text for tags, captions inside drawings and the navigation.
- Open each page the same way: title, a short lede, a dictionary-style definition box (*term*, a small part-of-speech tag, a one-line meaning), then a small "Scroll".
- Lay each page out as numbered sections (I, II, III …). Each has a small round tag, a heading, a few short paragraphs, then **a line drawing in a thin-bordered card with an italic one-line caption**.
- Put formulas under a dashed line. Each formula is in italics, with a tag and one plain sentence saying what it means.
- Fade sections in gently as they scroll into view, and respect "reduce motion".
- Use the tags this research already uses: The problem, Her way, The test, Public benchmark, The result, Win / Tie / Loss, Every number, Honest limits, What would prove it wrong, Run it yourself, Sources.

## Do not

- Do not copy text, drawings or claims from the theory page. The research says only what the repository says.
- Do not use the theory page's own tags ("My theory", "Known physics", "Tesla", "Past known physics") for research results.
- Do not add sound of any kind.
- Do not leave an idea without its drawing. Sections that are lists of steps or references (Run it yourself, Sources, Honest limits) may stay as text, like the theory page's last section.

## Ready-made

- **Every page, already built in this look:** [`site/html/`](html/). 80 pages: home, results, 11 benchmark pages, 33 open-problem pages, 20 studies, 8 articles, theories, paper and documentaries. Open `html/index.html` in a browser.
- **The kit:** `html/assets/theme.css` (colours, type, cards, tags) and `html/assets/theme.js` (fade-in, and the slow field of points in the hero). Colours were read by eye from the live page, so use the site's own CSS where it differs.
- **The drawings** are generated, so they stay true to the numbers: `tools/theory_site/draw.py` (the shapes) and `tools/theory_site/build.py` (which drawing goes where). After any number changes, run `python3 tools/theory_site/build.py`.
- **Documentaries:** each `documentaries/NNN-*/index.html` is now a silent page in the same look, with one moving drawing per scene.
