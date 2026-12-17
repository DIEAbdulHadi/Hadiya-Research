# 08. JSONPath libraries against RFC 9535

**Question.** JSONPath became a standard in February 2024 (RFC 9535), and an official compliance test
suite (CTS) tracks it. How well do the libraries people actually use follow it, and what do they get
wrong that the suite does not catch?

**Libraries (8, four languages).** json-p3 3.1.0 and jsonpath-rfc9535 1.3.0 (JavaScript),
@jsonjoy.com/json-path 18.30.0 (JavaScript), python-jsonpath 2.4.1 in strict mode and
jsonpath-rfc9535 2.2.0 (Python), theory/jsonpath v0.20.0 (Go), serde_json_path 0.7.2 and
jsonpath-rust 1.0.13 (Rust). jsonpath-rust main (ae0501e) was also built from source.

**Method.**
1. Score every library on the CTS at its newest commit (9c3681e, 2026-12-09, 753 tests). An invalid
   query only passes if the library raises an error.
2. Generate 50,000 queries from the RFC grammar, with near-misses mixed in, each with its own
   document (`tools/gen.py`). Run 7 libraries on all of them (jsonjoy is left out, see below) and
   compare answers as sorted lists, because RFC 9535 leaves the order of object members open.
3. Every case where one library disagrees with all the others is shrunk by hand, checked against the
   RFC text, and searched for in that library's issue tracker and main branch.
4. Where the cause is clear, write a fix and check it three ways: the project's own tests, the CTS,
   and the 50,000 queries (does each changed answer move to what the other libraries say?).

## Results

### Compliance suite (753 tests)

| Library | Passed | What fails |
|---|---|---|
| theory/jsonpath (Go) | 751 | 2 whitespace tests added 2026-12-09 |
| json-p3 (JS) | 747 | 6 `^`/`$` tests added 2026-12-09 |
| jsonpath-rfc9535 (Python) | 747 | the same 6 |
| python-jsonpath (Python, strict) | 747 | the same 6 |
| serde_json_path (Rust) | 745 | the same 6 + the 2 whitespace tests |
| jsonpath-rust (Rust) 1.0.13 | 735 | 18; main ae0501e: 736 |
| jsonpath-rfc9535 (JS) | 701 | 52 |
| @jsonjoy.com/json-path (JS) | 491 | 262 |

Eight of the failing tests were added to the suite one week before this study (2026-12-09): `^` and
`$` are ordinary characters in `match()`/`search()` (543-546, 571-572), and whitespace inside a
singular query such as `@[ 0 ]` makes it non-singular (599-600). Only theory/jsonpath already
handles the first change. These are suite changes the libraries have not caught up with yet, not
bugs I found. Full list: `results/cts-9c3681e-scores.txt`.

jsonjoy's README calls it an "implementation based on RFC 9535"; it passes 491 of 753 (65%). I did not take it into
the generated comparison, where it would be the odd one out on almost every query.

### New bugs: 9, each with a tested fix

**python-jsonpath 2.4.1 (6), `fixes/python-jsonpath-strict-rfc9535-fixes.patch`**
1. The existence test on the current node, `$[?@]`, drops `false`, `0` and `""`: for a primitive
   value it tests truthiness instead of existence. `$[?@]` on `[false, 0, "", null, 1]` gives
   `[null, 1]`; RFC 9535 selects all five. `$[?!@]` is wrong the same way.
2. Slices apply to strings: `$[0:2]` on `"abc"` gives `["a", "b"]`. Every other selector checks
   for strings; the slice selector does not. RFC 9535 slices arrays only.
3. A slice right after a comma is misread: `$[0,:2]` and `$[2,:-1:1]` are syntax errors, while
   `$[0, :2]` (with a space) works. The parser looks two tokens ahead for a colon and finds the
   one after the comma.
4. `!@ < 1` and chained comparisons such as `@ < 1 < 2` are accepted. RFC 9535 allows only
   literals, singular queries and value functions on either side of a comparison. The library
   already rejected a parenthesised group there, but not these two.
5. `<>` is accepted in strict mode, where it is not RFC syntax, and in both modes it always
   evaluates to false: it is lexed and parsed but the comparison has no case for it. The
   library's own test named "filter with <>" uses `!=`, so it never ran. The fix makes it a syntax
   error in strict mode and an alias of `!=` otherwise.
6. For the empty query `""`, building the error message raises `ValueError`, so printing the error
   crashes.

Checks: the project's 3,259 tests (with the CTS and its own normalized-paths suite) pass before and
after; CTS 747 before and after; on the 50,000 queries, 897 answers changed, all 897 to what the
other libraries say, 0 away. After the fix python-jsonpath has no lone disagreements left.

**jsonpath-rfc9535 for JavaScript 1.3.0 (2)**
7. A slice whose empty step is followed by a space selects nothing: `$[1:3: ]` gives `[]`, and
   `$[:: ]` gives `[]`. The grammar takes the space as the step text, and `parseInt("")` is NaN.
   `fixes/jsonpath-rfc9535-js-slice-empty-step-space.patch` (one line in the grammar).
8. Negative-step slices normalize negative indices twice: `$[1:-3:-1]` on `["a","b"]` gives `[]`
   (should be `["b","a"]`), and `$[-5::-1]` on `["a","b","c"]` gives `["b","a"]` (should be `[]`).
   `fixes/jsonpath-rfc9535-js-negative-step-slice-double-normalize.patch`.

Checks: CTS 701 before and after (none of these slices is in the suite); on the 50,000 queries 18
answers changed, 17 to the other libraries' answer and 0 away; the last one is a query the library
should refuse anyway (it does not check function types). I tested by making the same change in the
published build. I did not run the project's own tests: rebuilding its parser needs the peggy
dev dependency, which I did not install.

**jsonpath-rfc9535 for Python 2.2.0 (1)**
9. The same empty-query error message crash as 6 (here `IndexError`).
   `fixes/jsonpath-rfc9535-py-empty-query-error-message.patch`. Its 2,170 tests pass before and after.

### A compliance claim that does not hold up

jsonpath-rfc9535 (JS) says it passes the whole CTS "with a 100% success rate (tested against commit
05f6cac)". Scored strictly on that same commit it passes 651 of 687. All 36 failures are invalid
queries (indices beyond 2^53, wrong function argument types) that return `[]` instead of raising an
error, which RFC 9535 requires. Its own compliance test counts an invalid query as passed when
`query()` returns `[]`, which is how it reaches 100%. On my 50,000 queries it is the only library
that accepts 1,480 invalid ones. `results/cts-05f6cac-jsonpath-rfc9535-js.txt`.

### Already known, or already fixed

- jsonpath-rust: `count()` of an empty result is not 0 (besok/jsonpath-rust#131); function result
  and argument types not checked (#86 family, CTS 493, 505, 508, 511, 512, 579, and 1,214 generated
  queries together with the JS library); a filter on `@` inside a filter (CTS 127) is fixed on main
  (ae0501e). It accepts a trailing space after a segment (CTS 598, added 2026-12-09; 261 generated
  queries). It returns `$..['a','d']` grouped by selector instead of node by node (CTS 44-45); I
  found no issue for this one.
- serde_json_path: `<=` and `>=` with both sides empty give false (hiltontj/serde_json_path#131).
- jsonpath-rfc9535 (JS): chained `&&` was fixed on main in June 2026 (7933dea), but npm still ships
  1.3.0 from April 2025. Unicode scalar ordering, surrogate-pair `length()` and `ab|cd` alternation
  fail newer suite tests (added 2026-12-01 and 2026-12-09).

### Generated queries: the whole picture

50,000 queries. Before fixes: 44,405 all agree, 1,573 differ only in order, 1,348 split.
After my fixes (and jsonpath-rust main): 45,123 agree, 1,768 differ only in order, 1,346 split.
Every lone disagreement and every split case is sorted into a cause in
`results/generated-50000-summary.txt`; none is left unexplained. No library crashed or panicked.

## What went wrong along the way

- My first JS adapters were wrong: for json-p3 I took `.values()` of an array (an iterator), and for
  jsonjoy I kept node objects instead of their values. Fixed before any result was used.
- My first after-fix run of python-jsonpath failed 8 suite tests. The cause was my harness: it left
  out the optional `regex` package, so the library fell back to Python's `re`. With `regex` on the
  path the score is 747 before and after.
- My first existence-test fix routed `@` through the library's normal query path, which reads a
  string input as JSON text ("123" became 123). The project's tests caught it; the final fix builds
  the node directly.

## Rerun

```sh
./run.sh                 # CTS scores + 50,000 generated queries
N=5000 SEED=2 ./run.sh
```

Needs git, node with npm, python3 with pip, go and cargo. `tools/beforeafter.py` and
`tools/pyjp_at.py` repeat the before/after checks once a patched checkout exists.

## Upstream status

None of the 9 fixes has been sent upstream yet.
