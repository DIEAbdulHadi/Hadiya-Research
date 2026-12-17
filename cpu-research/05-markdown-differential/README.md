# 05. Nine Markdown renderers against CommonMark: seven new bugs fixed

**Question.** Markdown is how most of the web's comments, docs and READMEs are written. Eight popular renderers say they follow the CommonMark standard. Do they render the same text the same way?

**Date:** 16 December 2026. **Machine:** 4 CPU cores. No GPU. **Status:** done for this round. Seven new bugs fixed and tested: two in goldmark, two in comrak, and three in cmark, the C reference implementation.

## The renderers

| Renderer | Language | Version | Claims full CommonMark |
|---|---|---|---|
| cmark (reference) | C | main `67e0430` (6 Dec 2026), reports 0.31.2 | yes |
| commonmark.js (reference) | JavaScript | 0.31.2 | yes |
| markdown-it | JavaScript | 15.1.0, `commonmark` preset | yes |
| micromark | JavaScript | 4.0.3 | yes |
| markdown-it-py | Python | 4.3.0, `commonmark` preset | yes |
| goldmark | Go | v2.2.0 (15 Dec 2026) | yes |
| pulldown-cmark | Rust | 0.13.6 | yes |
| comrak | Rust | 1.4.0 (and main `01ca5d8` for the fixes) | yes |
| marked | JavaScript | 18.4.2, `gfm: false` | no (included for comparison) |

Raw HTML is allowed in every renderer, because the spec's examples expect it to pass through.

## Scores on the official spec

The spec's examples are extracted by my own script ([tools/spec_extract.py](tools/spec_extract.py)). Outputs are compared after an HTML normalizer ([tools/normalize.py](tools/normalize.py)) that ignores attribute order, entity spelling and whitespace between block tags.

| Renderer | CommonMark 0.31.2 (652 examples) | spec main `8a5f764` (655 examples) |
|---|---|---|
| cmark, comrak, goldmark, pulldown-cmark, markdown-it, markdown-it-py | **652** | 655 |
| commonmark.js, micromark | **652** | 654 |
| marked | 640 | 643 |

Every renderer that claims CommonMark passes the released spec completely. The one example commonmark.js and micromark miss on the spec's main branch was added after 0.31.2: a symbol outside the Basic Multilingual Plane (U+1E2FF) must count as punctuation. micromark already has it reported (pull request #190). So the official examples alone show no differences between these renderers.

## Generated documents

[tools/gen.py](tools/gen.py) mutates the spec's own examples and glues together risky fragments (emphasis runs, brackets, raw HTML openers, entities, list markers, Unicode spaces and punctuation). Every document ends in a line break, because the renderers differ on a last line without one and that difference says nothing about correctness.

**Method.** A document counts only when the two reference implementations, cmark and commonmark.js, give the same output. Any other renderer that differs from both of them is a candidate bug. [tools/minimize.py](tools/minimize.py) then shrinks each candidate to the smallest document that still shows the difference. I checked each shrunk case against the spec text and against the project's issue tracker.

Results on 100,000 documents ([results/generated-100000-summary.txt](results/generated-100000-summary.txt)):

| Renderer | Differs from both references |
|---|---|
| comrak 1.4.0 | 613 |
| goldmark v2.2.0 | 357 |
| markdown-it | 718 |
| markdown-it-py | 671 |
| micromark | 849 |
| pulldown-cmark | 341 |
| marked (does not claim CommonMark) | 4,297 |
| the two references disagree with each other | 1,103 |

No renderer crashed or hung. The shrunk cases are in [results/shrunk-differences-by-renderer.txt](results/shrunk-differences-by-renderer.txt).

## New bug 1 (goldmark): link destinations with unbalanced parentheses, and text disappears

```markdown
[x]: (a
```

The spec says a link destination may contain parentheses only if they are escaped or balanced (section 6.3). `(a` is not a valid destination, so this line is not a link definition. It is an ordinary paragraph. goldmark accepts it as a definition. **The line disappears from the output**, and any later `[x]` links to `(a`. The same happens to `[x]: a(` and `[x]: ((a)`, and to inline links that have a title: `[a](( "t")` becomes a link.

- **Where:** `parser/link.go`, `parseLinkDestination`. It counts open parentheses but never checks that the count is back to zero at the end.
- **Fix:** [fixes/goldmark-link-destination-unbalanced-parens.patch](fixes/goldmark-link-destination-unbalanced-parens.patch): refuse the destination when parentheses are still open.
- **Issue tracker:** no report (searched 16 Dec 2026; the closest are #602 and #619, other link definition bugs, both closed).
- **Checks:** goldmark's own tests pass (`go test ./...`, all packages). On 130,000 generated documents, 98 outputs change, all 98 now match both references, and none moves away. All 652 spec examples still pass.

## New bug 2 (goldmark): `<?>` is read as a complete processing instruction

A processing instruction is `<?`, then text without `?>`, then `?>`. In `<?>` the only `?` is part of the opener, so there is no closer and the text stays text. goldmark finds `?>` by searching from the start of the opener and reuses the `?`.

- **Where:** `parser/raw_html.go`, `parseUntil`, used for processing instructions, declarations and CDATA.
- **Fix:** [fixes/goldmark-processing-instruction-overlap.patch](fixes/goldmark-processing-instruction-overlap.patch): start the search for the closer after the opener.
- **Issue tracker:** no report.
- **Checks:** goldmark's tests pass. With both goldmark fixes, 39 more outputs change, all toward both references, none away. Spec unchanged.

## New bug 3 (comrak): inline declarations still follow the old rule

```markdown
a <!doctype html> and <!X>
```

CommonMark 0.30 (2021) changed what counts as a declaration in inline HTML: `<!`, an ASCII letter, any text without `>`, then `>`. comrak's inline scanner still uses the 0.29 rule (one or more **uppercase** letters, then **whitespace**), so `<!doctype html>`, `<!x y>` and `<!X>` are escaped as text. comrak already fixed the same rule for HTML **blocks** (issue #655, October 2025), but not for inline HTML.

- **Where:** `src/scanners.re`, the `declaration` rule (`[A-Z]+ spacechar+ [^>\xff]*`). It is still there on main `01ca5d8`, 15 Dec 2026.
- **Fix:** [fixes/comrak-inline-declaration-0.31.patch](fixes/comrak-inline-declaration-0.31.patch). The rule becomes `[A-Za-z] [^>\xff]*`, the same as cmark's. `src/scanners.rs` is regenerated with re2rust 4.6, the version comrak uses (I first checked that regenerating the unchanged file reproduces it byte for byte).
- **Issue tracker:** no report for inline declarations.
- **Checks:** comrak's own tests pass (1,888 plus 222). Against unpatched main, on 130,000 generated documents: 691 outputs change, all 691 now match both references, none moves away. All 652 spec examples still pass.

## New bug 4 (comrak): an HTML tag on a lazy line ends a list item or block quote

```markdown
- item text
<span>
```

The second line is a lazy continuation of the paragraph inside the list item. An HTML block of type 7 (a plain tag such as `<span>`) cannot interrupt a paragraph, so the line belongs to the paragraph: `<li>item text <span></li>`. comrak closes the list and starts an HTML block. The same happens inside a block quote.

- **Where:** `src/parser/mod.rs`, `detect_html_block`. It checks that the container is not a paragraph, but cmark also checks `!maybe_lazy` (the line might continue a paragraph lazily). comrak drops that second check.
- **Fix:** [fixes/comrak-lazy-html-block-7.patch](fixes/comrak-lazy-html-block-7.patch): pass `maybe_lazy` through and add the same check.
- **Issue tracker:** no report.
- **Checks:** comrak's tests pass. With both comrak fixes, 63 more outputs change, all toward both references, none away. Spec unchanged.

## The two reference implementations, checked against each other

On 1,103 of the 100,000 documents cmark and commonmark.js disagree. I took the side the other renderers take: when pulldown-cmark, markdown-it and the rest agree with one reference, the other reference is the odd one out.

**commonmark.js stands alone (810 documents).** Nearly all come from JavaScript's `\s`, which counts Unicode spaces such as U+FEFF and U+2000 as whitespace. commonmark.js drops a U+FEFF anywhere at the edge of a paragraph line, and reads `<i >` as an HTML tag. KNOWN: issue #132 (open since 2017) and the related #315.

**cmark stands alone (82 documents).**

| Case | Status |
|---|---|
| A link inside a link (`[[]()[]]()`, `[[ref] []][ref]`) | KNOWN: pull request #640 |
| A second code span of the same length is missed after a failed one (`` `f``r``]``b`` ``) | KNOWN: pull requests #632 and #677 |
| Entities decoded inside autolinks (`<MO:&#5;>`) | UNCLEAR: the spec says entities are recognized "in any context besides code spans or code blocks", which could include autolinks. Not counted |
| **`<![CDATA[]]]>` refused** (the content is `]`, then the closer `]]>`) | **NEW**. The `cdata` regex cannot end a run of three `]` |
| **`<???>` refused** (`<?`, content `?`, closer `?>`) | **NEW**. Same kind of regex problem in `processinginstruction` |
| **An empty list item followed by a line of only spaces keeps the next line** (`-`, then `  `, then `  z` puts `z` inside the item) | **NEW**. A list item can begin with at most one blank line (spec 5.2, example 280). The rule works for an empty line but not for a line of spaces, because the indentation check passes first |

**Fix for the three cmark bugs:** [fixes/cmark-cdata-pi-closers-and-blank-list-item.patch](fixes/cmark-cdata-pi-closers-and-blank-list-item.patch), against cmark main `67e0430`.
- In `src/inlines.c`, CDATA and processing instructions now end at the first `]]>` or `?>` after the opener, found by a small direct search (`S_find_closer`). The regex is still used to check the CDATA opener. When no closer exists, the same skip flags as before stop later scans, so the work stays linear.
- In `src/blocks.c`, `parse_node_item_prefix` ends an item that is still empty after its blank opening line when another blank line comes, before the indentation check.

**Checks:**
- cmark's own test suite (`ctest`: spec, pathological inputs, regressions, round trip, API, entities, smart punctuation): 10 of 10 pass.
- On 130,000 generated documents, 14 outputs change. All 14 now match commonmark.js, none moves away, and 13 of them also match pulldown-cmark and markdown-it.
- `<?>`, `<??>`, `<?x?>`, `<![CDATA[]]>` and an unclosed `<![CDATA[a` render exactly as before. The spec examples are unchanged.

## Already reported by others (found again)

| Renderer | What | Where it is reported |
|---|---|---|
| markdown-it, markdown-it-py | `>` then a line indented 4 spaces: the second line is lost | markdown-it #1229 |
| markdown-it, markdown-it-py | Lines after a link reference definition | #1213, #1228 (fix #1241) |
| markdown-it, markdown-it-py, micromark, pulldown-cmark | Code spans keep the indentation of a continuation line | markdown-it #1217 (fix #1233), micromark #266 (fix #267), fixed on pulldown-cmark main |
| markdown-it | Link destination details (`&#0;`, NBSP) | likely within #1226 (not checked line by line) |
| micromark | Emphasis runs and the multiple-of-3 rule | pull request #231 |
| micromark | Line endings in code after a definition; an empty nested list item interrupting a paragraph | #260, #252. Two more shrunk cases (an extra line break in a fenced block at the end of a list item, a lazy `<e>` line in a block quote) look related to #201 and #241, not confirmed |
| pulldown-cmark | `<![CDATA[]>` repeats text after the paragraph | fixed on main (I checked main `a9dc6d9`; probably pull request #1169), not yet released |
| pulldown-cmark | Continuation-line indentation inside inline HTML | pull request #1189 |
| comrak 1.4.0 | `<p` at the very end of a file | #986, fixed on main |
| comrak 1.4.0 | The same code span bug as cmark | #996, fixed on main |

## Not counted, and why

- **A byte order mark (U+FEFF) at the very start.** cmark skips it, most others print it. The spec only says this since its main branch (`8a5f764`, after 0.31.2), so it is not a 0.31.2 requirement.
- **Numeric references to control characters** (`&#3;`). markdown-it and micromark print U+FFFD, the references print the character. The spec replaces only invalid code points and U+0000, but HTML itself forbids these characters, so I treat this as a deliberate choice, not a bug.
- **Carriage returns and a last line without a line break.** My first run (30,000 documents, [results/generated-30000-with-eof-and-cr-summary.txt](results/generated-30000-with-eof-and-cr-summary.txt)) mixed these in. The renderers differ there in ways the spec does not settle, so the main run leaves them out. One clear case from that run, goldmark ignoring a lone `\r` as a line ending, still needs a separate check.
- **Seen but not checked further:** goldmark keeps the spaces of a whitespace-only line inside an indented code fence; micromark misses the shortcut link in `[foo][` followed by a blank line and a definition.

## Rerun

```sh
./run.sh                    # builds all nine renderers, scores the spec, 100,000 documents
N=20000 SEED=3 ./run.sh
```

Needs git, cmake, a C compiler, Node with npm, Python with pip, Go (1.25 is fetched automatically) and cargo. The fixes apply to goldmark v2.2.0 (`988c1c9`), comrak main (`01ca5d8`) and cmark main (`67e0430`).

## Upstream status

The seven fixes have not been sent to the projects yet.
