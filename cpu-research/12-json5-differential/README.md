# 12. Seven JSON5 parsers compared

**Question.** JSON5 (json5.org) is JSON with comments, trailing commas, single quotes, unquoted keys, hex numbers,
`Infinity` and `NaN`. It is used for config files (Babel, Chromium, many build tools). Do the parsers people
actually install read the same text the same way?

**Parsers tested (released versions, 16 Dec 2026).**

| Name in the results | Package | Language |
|---|---|---|
| json5-js | `json5` 2.2.3 (npm, the reference implementation) | JavaScript |
| dpranke | `json5` 0.17.3 (PyPI); main branch e8ebff3 also run | Python |
| pyjson5 | `pyjson5` 2.0.1 (PyPI, Cython) | Python |
| json-five | `json-five` 1.1.2 (PyPI); main f95e527 patched | Python |
| go-json5 | `github.com/titanous/json5` v1.0.0 | Go |
| rs-json5 | `json5` 1.3.8 (crates.io) | Rust |
| serde_json5 | `serde_json5` 0.2.1 (crates.io, Google) | Rust |

ECMAScript itself (`vm.runInNewContext` on the text in parentheses) is a second reference for values. It is not a voter.

**Method.** Same as studies 02 to 11. Every parser reads every file through a small decoder that prints one JSON line
per file (`decoders/`). Numbers are compared as doubles; objects keep the last value for a repeated key.
1. The official suite, json5/json5-tests at ceb24d4 (114 files, 31 of them must fail): `tools/score.py`.
2. 40,000 generated documents (`tools/gen.py`, seed 1) aimed at the corners where parsers differ: number forms,
   string escapes and line continuations, identifier keys (Unicode letters, escapes, reserved words), comments,
   every ECMAScript whitespace and line terminator, trailing commas, repeated keys. About a quarter get one small
   random change so near-valid input is covered too. `tools/diffj5.py` counts, for each parser, the documents where
   it alone accepts, alone rejects, or alone gives a different value.
3. Every lone result was read by hand, reduced, and checked against the JSON5 spec and the project's tracker.

## Results

### Official suite (114 tests)

| Parser | Score | Failures |
|---|---|---|
| json5-js | 114 | none |
| rs-json5 | 114 | none |
| dpranke | 112 | `-0` and `-0x0` read as integer 0 (Python ints have no negative zero: a limit) |
| pyjson5 | 112 | same `-0` limit |
| json-five 1.1.2 | 110 | the `-0` limit; a line comment ended by CR swallows the next line (issue #61) |
| **json-five with my patch** | **112** | only the `-0` limit |
| go-json5 | 110 | unterminated block comment accepted (its issue #10); Unicode and escaped Unicode keys rejected |
| serde_json5 | 108 | signed hex (`+0x1`, `-0x1`) rejected; `+Infinity` rejected; `-0` read as 0 |

### 40,000 generated documents

| | Accept/reject splits | Value splits |
|---|---|---|
| Released versions | 8,300 | 160 |
| json-five with my patch | 7,925 | 153 |

Lone results per parser (alone accepting / alone rejecting / alone on value):

| Parser | Released | After my json-five patch |
|---|---|---|
| json5-js | 0 / 0 / 0 | 0 / 0 / 0 |
| rs-json5 | 0 / 0 / 0 | 0 / 0 / 0 |
| dpranke 0.17.3 | 4 / 0 / 1 | 0 / 0 / 0 (main branch) |
| json-five | 282 / 89 / 7 | **0 / 0 / 0** |
| pyjson5 | 83 / 9 / 20 | 98 / 9 / 20 |
| serde_json5 | 0 / 177 / 0 | 0 / 210 / 0 |
| go-json5 | 209 / 2,672 / 54 | 229 / 6,227 / 67 |

json5-js (the reference) and the Rust `json5` crate never stood alone once. They are the best references.
Full numbers: `results/`.

## json-five: 9 bugs fixed in one patch (6 new, 3 already reported)

`fixes/json-five-escapes-names-and-whitespace.patch` (against main f95e527; 3 files):

| Bug | Status |
|---|---|
| An escaped backslash is read again as the start of another escape: `"\\x41"` and `"\\u0041"` give `A` instead of `\x41` and `\u0041`. Escapes were undone in three separate passes. | NEW, FIXED (one pass, one regex) |
| Invalid escapes accepted: `\8`, `\9`, `\u12`, a bare `\u`, `\x4` | NEW, FIXED |
| `true`, `false`, `null`, `Infinity` and `NaN` rejected as unquoted keys (JSON5 allows any IdentifierName, reserved words included) | NEW, FIXED |
| Keys that look like an exponent (`e400`, `E2`) rejected | NEW, FIXED |
| A raw newline after an escaped backslash (`"\\` then a newline) accepted; 1.1.2 silently drops the newline instead | NEW, FIXED |
| Invalid names accepted as keys: `\u0031` (a digit), a name starting with U+0300 (a combining mark). The check used `\w`, which also matches digits and marks | NEW, FIXED (ES5.1 IdentifierName rules) |
| Line comment ended by CR, U+2028 or U+2029 swallows the rest of the line | KNOWN (#61), FIXED |
| Unescaped U+2028 and U+2029 in strings rejected | KNOWN (#62), FIXED |
| Unicode space separators (category Zs) not accepted as whitespace | KNOWN (#63), FIXED |

**Tests.** json-five's own suite, run with a small pytest stand-in (`shim/`, because pytest is one of its
development dependencies): 507 passed before, **538 passed after** (31 new tests of mine, 0 failures, the same 2
skipped). 24 of my 31 new test cases fail on 1.1.2. Official suite: 110 to 112.

**Generated documents.** 4,562 of json-five's results changed: 4,295 moved to the answer at least 4 of the other 6
parsers give, 159 had no clear majority, and 108 moved away. All 108 contain a lone escaped surrogate such as
`\udc00`: json-five now gives the same value as json5-js and dpranke, while pyjson5 rejects lone surrogates with a
clear error and the Go and Rust parsers cannot hold one in a string. 1.1.2 rejected these
documents for other reasons that the patch fixes: 84 of them for a Unicode space (#63), the
other 24 for other errors in the same documents (comments ended by CR, U+2028 or U+2029, and several errors at once).

## Recorded, not fixed

| Parser | Finding | Status |
|---|---|---|
| pyjson5 2.0.1 | `0e...` always gives +0.0 (`-0e7` loses its sign) and a bare `0e` is accepted | NEW, NOT FIXED |
| pyjson5 2.0.1 | `0.e5` and `0.E6` rejected (valid JSON5: `0.` is a number) | NEW, NOT FIXED |
| pyjson5 2.0.1 | `-.`, `.e5` and `-.e5` accepted | NEW, NOT FIXED |
| go-json5 (titanous) | JSON5 whitespace rejected: VT, NBSP, BOM, U+2028, U+2029 and the Zs spaces | NEW, NOT FIXED |
| go-json5 | `\x41` escapes rejected | NEW, NOT FIXED |
| serde_json5 0.2.1 | signed hex (`+0x1`, `-0x1`) and `+Infinity` rejected | NEW, NOT FIXED (its issue #12 is a different number problem, large integers) |
| go-json5 | unterminated block comment and a lone `/` accepted; identity escapes | KNOWN (#10, #11, #12) |
| dpranke 0.17.3 | `\u0031` keys accepted | KNOWN (#161), already fixed on main: main has 0 lone results |

The pyjson5 bugs are in `src/_decoder.pyx` (`_decode_number_leading_zero` and `_decode_number_any`). I did not
patch them because building pyjson5 needs Cython, a development dependency I did not install. go-json5 has had no
commits since January 2023 and its tests need `otto`, another development dependency; of its 6,227 lone rejections after my
patch, 5,453 contain JSON5 whitespace that it rejects and 84 more a `\x` escape. The rest come from Unicode keys and
its known issues.

## Limits

- Python's `int` has no negative zero, so `-0` reads as `0` in the three Python parsers. Not a bug.
- Go and Rust strings cannot hold a lone surrogate, so those parsers reject `"\udc00"`. Not counted.
- Values are compared as doubles, so integers past 2^53 are not compared exactly.
- Only released versions were compared, plus json-five and dpranke on main.

## Reproduce

```
./run.sh                     # suite + 40,000 generated documents, released versions
N=2000 FIXED=1 ./run.sh      # also: json-five's own tests before/after, and both comparisons with my patch
```

Needs cargo, go, node with npm, and python3. Everything is fetched at pinned versions and commits.

## Upstream status

Not sent yet: json-five (one patch, nine fixes). Nothing has been filed, posted or emailed.
