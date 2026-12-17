# Tools

- `build_documentary.py`: builds a documentary from its `scenes.json`: a silent page you scroll, with a moving drawing beside each scene.
  Run from the repo root: `python tools/build_documentary.py documentaries/005-hadiya-2014-to-2023/scenes.json 005 documentaries/005-hadiya-2014-to-2023`
  It writes `index.html` (the page) and `script.md`, and removes any `sound` field from the scenes (no sound anywhere).
- `documentary_page_template.html`: the page, in the look of dieabdulhadi.com/theory. Each scene id in scenes.json needs a drawing function in the `DRAW` object; add new ones for new documentaries.
- `smoke_test_documentary.js`: runs every scene's drawing code in Node with browser stubs to catch errors: `node tools/smoke_test_documentary.js documentaries/006-what-is-a-digital-being/index.html`

- `theory_site/build.py`: builds every research page into `site/html/` in the look of dieabdulhadi.com/theory (numbered sections, a line drawing beside each explanation, captions, fade-in, no sound). `theory_site/draw.py` holds the drawings. Run: `python3 tools/theory_site/build.py`
- `theory_site/check_pages.py`: opens every page in a headless browser, takes screenshots and reports errors.
