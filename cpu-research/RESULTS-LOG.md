# CPU research: every outcome

Everything I tried in the CPU-only line, good and bad, in the order I did it. **NEW** means nobody had reported it when I checked the project's issues. **KNOWN** means it was already reported or already in the project's own lists. **PASS** means the parser did what the standard says. **FAIL** means it did not. **DEAD END** means it gave nothing usable. **LIMIT** marks something I could not check.

## 01. Fuzzing four C libraries (14 Dec 2026)

| What | Outcome |
|---|---|
| parson (JSON), 8.5 million inputs, ASan + UBSan, round-trip oracle | PASS: no crash, every round trip held |
| tomlc99 (TOML), 4.9 million inputs | PASS on memory safety: no crash |
| tinyexpr (math expressions), 10.5 million inputs | PASS: no crash |
| picohttpparser (HTTP), 179.5 million inputs | PASS: no crash |
| Memory-safety bugs found in 10 minutes per library | DEAD END: none. Ten minutes is short; longer runs are still open |
| tomlc99 vs Python tomllib on the fuzz corpus | FAIL (tomlc99): 75 disagreements, all traced to standard violations |
| tomlc99 on the official TOML 1.0.0 suite | FAIL: 471 of 556 (7 valid files refused, 78 invalid files accepted) |
| Those 85 failures | KNOWN in effect: no issue filed, but the official suite contains every one, and tomlc99 keeps one of them in its own tests with the wrong result as expected |
| tomlc99 accepts the integer `0x-1` as -1 and `0x0x1` as 1 | NEW (found while fixing; not covered by the official suite) |

## 01. Fixing tomlc99 (16 Dec 2026)

| What | Outcome |
|---|---|
| My patch on the official TOML 1.0.0 suite | PASS: 553 of 556 (all 371 invalid files refused) |
| The 3 that still fail | LIMIT: they need a NUL character inside a string, and tomlc99 returns C strings, which cannot hold one. Fixing it needs a new API |
| tomlc99's unit test | PASS |
| tomlc99's 62 example files | 61 match, same as before. `float6` prints `-nan` as `nan` with or without my patch (depends on the C library) |
| 15 minutes of fuzzing on 4 cores on the patched code (72 million inputs) | PASS: no crash |
| Multi-line string ending in an escaped backslash (`"""C:\\temp\\"""`) refused, and `"""x\\"""y"""` accepted | NEW bug, fixed (fix 5 in FIXES.md) |
| First version of my "too many closing quotes" check | FAIL: it refused a valid case (`"""lol\""""""`). Rewritten as a helper that counts escapes; that version passes |
| First version of the Unicode range change | FAIL: it broke tomlc99's unit test, which expects the public helper to encode values past U+10FFFF. Moved the check into the string decoder; unit test passes |
| Stricter `toml_parse` (values checked while parsing) | Changes behaviour: a program relying on tomlc99 to accept a broken value it never reads now gets an error. Correct per the standard, and noted for the maintainer |

## 02. Five TOML parsers compared (16 Dec 2026)

| What | Outcome |
|---|---|
| Rust toml, go-toml v2 | PASS: no bug of their own found in 222,663 documents |
| BurntSushi/toml: `x."" = [{a=1}, 2, 3]` drops `2` and `3` silently | NEW bug, fixed; BurntSushi's `go test` passes |
| BurntSushi/toml: escaped backslash then six quotes accepted | NEW bug, fixed; same family as the tomlc99 one |
| BurntSushi/toml: both fixes on all 222,663 documents | PASS: 115 invalid documents now refused, 16 values corrected, nothing newly accepted. Each changed file now matches Rust toml and go-toml v2, apart from 4 in the known #451 family |
| smol-toml: `+0530` offset at end of file accepted, and `stringify` writes back a different, invalid time | NEW bug, fixed. Only the bug case changes across all documents |
| smol-toml's own test suite on my fix | LIMIT: not run. It needs pnpm, and I did not install it |
| BurntSushi/toml: dotted keys can redefine tables and values (`a.b = 1` then `a = 2` loses `2`) | KNOWN (#451, #470, its test skip list) |
| BurntSushi/toml: offsets `+24:00` and `+05:60` accepted | KNOWN (#542) |
| smol-toml: impossible dates roll over (`2023-02-30` becomes 2 March) | KNOWN (#74). Closed, but still in 1.9.1 and `main` |
| Python tomllib refuses TOML 1.1 features | Not a bug: it implements TOML 1.0 |
| Python tomllib changes CRLF to LF inside multi-line strings | Not a bug: the standard allows it |
| JavaScript and Python accept integers over 64 bits | Not a bug: they store them exactly, which the standard allows |
| `1e400` becomes infinity in JavaScript and Python, an error in Rust and Go | Standard does not say. Recorded, not counted as a bug |
| Rust toml alone accepts second `60` (leap second) | Standard unclear (RFC 3339 allows it). Recorded, not counted |
| `[a.a.b]`, `[a]`, `a.c = 1`: three parsers accept, two refuse | Standard unclear. Recorded, not counted |
| Python tomllib raises `RecursionError` instead of `TOMLDecodeError` at about 500 levels of nesting | Real weakness. LIMIT: I did not check CPython's issue tracker, so its status is unknown |
| @iarna/toml (JavaScript) | DEAD END: dropped. Last release 2019, unmaintained |
| JavaScript `-0.0` read as `0` | My harness's fault (it printed `-0` as `0`), not smol-toml's. Fixed in the decoder |

## 03. Four URL parsers against the URL Standard (16 Dec 2026)

| What | Outcome |
|---|---|
| Ada 4.1.1 (current) vs the reference, 100,987 cases | PASS: 0 differences |
| Node 22's built-in URL (Ada 2.9.2) | FAIL: 1,234 differences, all already fixed in current Ada. KNOWN: an old bundled version, not a new bug |
| rust-url, `file:` URLs drop empty path segments | KNOWN (expected-failures list, #1160, #1101) |
| rust-url refuses relative `///` references | KNOWN (#1164) |
| rust-url, Windows drive letter `C\|` | KNOWN, already fixed on `main`, not yet released |
| rust-url accepts `sc://@` and `sc://:@` (empty host after `@` at end of input) | Found independently (correction 17 Dec 2026: already reported in open PR #1194, 7 Dec 2026), fixed. rust-url's `cargo test` passes; exactly 4 of 100,987 results change, all to the reference's answer |
| Python urllib and Go net/url | Left out on purpose: they follow RFC 3986, not the WHATWG Standard |
| Lone UTF-16 surrogates in generated inputs | LIMIT: taken out, because Rust strings cannot hold them |
| Remaining 1,927 rust-url differences | LIMIT: sorted into known families by pattern. Another bug may hide inside one, and that is not checked yet |

## 04. Seven YAML parsers (16 Dec 2026)

| What | Outcome |
|---|---|
| saphyr (Rust) on the official yaml-test-suite | PASS: 277 of 279 valid with right data, 94 of 94 errors refused (best of the seven) |
| eemeli/yaml (JS) | 271 of 279, 92 of 94 |
| goccy/go-yaml | 260 of 279, 84 of 94 |
| yaml.v3, ruamel.yaml, libyaml, PyYAML | 209 to 222 of 279, 79 to 82 of 94 (part of the PyYAML/libyaml gap is YAML 1.1 type rules) |
| 20,000 generated documents | 0 crashes; 4,714 accept/refuse splits and 1,130 data differences |
| saphyr accepts `- - "a` / `  b"` (under-indented quoted continuation in nested sequences) | NEW, likely bug (spec 1.2.2, and eemeli/yaml refuses it). Later confirmed at every depth, `- "a` / `b"` included |
| My fix attempt for it (`<=` in the indentation check) | FAILED: breaks official case 565N. Kept as a failed attempt, not a fix |
| Second fix: add the missing one-column indent after `-` when a quoted scalar follows (as saphyr already does after `:`) | PASS: saphyr tests pass (402 suite cases); 145 files now refused, 0 accepted, 0 changed; eemeli/yaml refuses all 145 too |
| Triage of the 4,714 + 1,130 disagreements | NOT DONE: open work |
| goccy/go-yaml turns a bad `\x`, `\u` or `\U` escape into a wrong character (`"\x4G"` loads as `W`, no error) | NEW bug (no issue or pull request found, 16 Dec 2026) |
| My fix: check the digits are hexadecimal before converting | PASS: goccy's own tests pass; vs unpatched main on 20,706 files, 486 now refused (all hold such an escape), 0 newly accepted, 0 data changed |
| goccy/go-yaml accepts a flow mapping that starts with a comma (`{, a: 1}` loads as `{a: 1}`, `{,}` as `{}`) | NEW bug (no issue or pull request found, 16 Dec 2026). Its flow-sequence parser already refuses the same mistake |
| My fix: the sequence parser's first-element check, added to the mapping parser | PASS: goccy's own tests pass; on 20,735 files, 221 now refused (all start a flow mapping with a comma), 0 newly accepted, 0 data changed, no suite case changes |
| goccy/go-yaml alone accepts 978 documents | 1.19.2 accepts 978, main 931, main with my two fixes 232 |
| Those 232, sorted | KNOWN families: 72 (under-indented quoted lines, tabs as indentation, under-indented flow collections, all on goccy's own expected-failure list). Lenient, not reported, data of valid files unaffected: 103 (bad directives, empty `!!` tag, empty anchor name, two tags, undeclared tag handle, block scalar leading lines). UNCLEAR: 20 (goccy may be right in at least one). Not sorted: 37 |
| Fixes for the lenient groups | NOT DONE: judged lower value than bugs that change data |
| Go fuzzing of goccy/go-yaml main: decode (47.1M inputs) and parse-and-print (29.9M) | One panic site only, KNOWN (#987, fix proposed in #988). No new crash |
| Decode, Marshal, decode again (25.2M inputs) | FAIL: about 1,700 values change and 700 outputs do not parse again. Not sorted one by one |
| String write-then-read test: 9,784 failing strings | Mostly KNOWN: tabs (#940, #1019, #792), carriage returns (#781), leading line breaks (#807, #976), `? x` (#983), key `<<` (#917). Not reported, not fixed: key `...`, raw control characters |
| Marshal cuts trailing spaces from the last line of a string that ends in a line break (`"a  \n"` comes back as `"a\n"`) | NEW bug (no issue or pull request found, 16 Dec 2026) |
| My fix: trim indentation only from an empty last line | PASS: goccy's tests pass (my first version failed goccy's `\|+` encoder test and was corrected); 214 string checks now pass, 0 newly fail |
| My comparison tools split lines on U+2028 and similar | My bug, fixed in all three tools. TOML reruns unchanged apart from the JS `-0` fix |

## 05. Nine Markdown renderers (16 Dec 2026)

| What | Outcome |
|---|---|
| All 8 renderers that claim CommonMark, on the 652 examples of 0.31.2 | PASS: 652 of 652 each. marked (no claim): 640 |
| Spec main branch (655 examples) | commonmark.js and micromark miss 1 example added after 0.31.2 (non-BMP symbol as punctuation; micromark #190 KNOWN) |
| 100,000 generated documents | 0 crashes, 0 hangs. References agree on 98,897. Differences from both references: comrak 613, goldmark 357, markdown-it 718, markdown-it-py 671, micromark 849, pulldown-cmark 341, marked 4,297 |
| goldmark: link destination with unbalanced parentheses accepted (`[x]: (a` vanishes and defines a link) | NEW bug |
| My fix (refuse open parentheses at the end) | PASS: goldmark tests pass; 98 outputs change, all now match both references, 0 move away; spec still 652 |
| goldmark: `<?>` read as a complete processing instruction | NEW bug |
| My fix (search for the closer after the opener) | PASS: tests pass; 39 outputs change, all toward the references |
| comrak: inline declarations use the pre-2021 rule (`<!doctype html>` inline escaped) | NEW bug (block version fixed as #655; inline never) |
| My fix (cmark's rule, scanners regenerated with re2rust 4.6) | PASS: comrak tests pass (2,110); vs main, 691 outputs change, all now match both references, 0 away |
| comrak: an HTML tag on a lazy line ends a list item or block quote | NEW bug (cmark's `!maybe_lazy` check is missing) |
| My fix (add the check) | PASS: tests pass; 63 outputs change, all toward the references |
| cmark (C reference): `<![CDATA[]]]>` refused, `<???>` refused, empty list item plus a line of spaces keeps the next line | NEW, 3 edge bugs |
| My fix (find the first closer directly; end an empty item at a second blank line) | PASS: cmark's 10 test groups pass, including pathological inputs; 14 outputs change, all now match commonmark.js, 0 away |
| cmark: nested links; missed second code span | KNOWN (#640; #632, #677) |
| cmark: entities in autolinks | UNCLEAR (spec wording allows either reading) |
| commonmark.js: Unicode spaces treated as whitespace (U+FEFF dropped, `<i\u2000>` read as a tag) | KNOWN (#132, #315) |
| markdown-it, markdown-it-py, micromark, pulldown-cmark, comrak 1.4.0: other differences | KNOWN: markdown-it #1229 #1213 #1228 #1217 #1226; micromark #231 #266 #260 #252; pulldown-cmark fixed on main or #1189; comrak #986 #996 fixed on main |
| BOM at the start; `&#3;` printed as U+FFFD; carriage returns; last line without a line break | Not counted: not a 0.31.2 requirement, a deliberate choice, or not settled by the spec |
| My first comparison used goldmark v1.8.7 | My mistake: goldmark's current line is v2 (new module path). v1 still misses lowercase declarations (#636, fixed in v2). Rerun on v2.2.0 |
| My first comrak before/after compared the crates.io release with patched main | My mistake: it mixed in main's own fixes (code spans). Redone against unpatched main |
| Seen, not checked further | goldmark: whitespace-only line in an indented fence keeps its spaces; micromark: `[foo][` shortcut link; goldmark: a lone `\r` is not a line ending |

## 06. Five SemVer libraries (16 Dec 2026)

| What | Outcome |
|---|---|
| My reference from the SemVer 2.0.0 grammar | PASS on every example in the spec |
| python-semver 3.2.1 on 200,000 cases | PASS: 0 differences |
| Rust semver 1.0.28 | 591 refusals of numbers above 2^64 − 1: documented limit |
| Masterminds/semver v3.5.0 | Same limit, plus 4 orderings with prerelease numbers above 2^64 − 1: KNOWN (#315, #326) |
| node-semver 7.8.6 | Strips `v`, `=` and spaces, refuses numbers above 2^53 − 1: documented |
| golang.org/x/mod/semver v0.44.0 | Accepts `v1`, `v1.2` short forms: documented |
| New bugs | DEAD END: none. All libraries order valid versions as the spec says |

## 07. Eight RFC 3339 timestamp parsers (16 Dec 2026)

| What | Outcome |
|---|---|
| My reference from RFC 3339 | PASS: RFC examples, and equal to Python `datetime` on 200,000 random valid timestamps |
| chrono | PASS apart from accepting a space separator (allowed by the RFC's note) |
| time (Rust) | Accepts any separator character: deliberate (comment in its parser) |
| Go `time.Parse` and `UnmarshalText` | Accept one-digit hours, commas, `+24:00`, `+23:60`: KNOWN, strict checks disabled on purpose (go.dev/issue/54580) |
| jiff | Wider Temporal grammar on purpose; nanosecond limit; second 60 read as 59 (documented) |
| ciso8601, dateutil, fromisoformat | Python limits (microseconds, year 1+, no second 60); the last two do not claim RFC 3339 |
| New bugs | DEAD END: none. No crash |
| My reference used `\d`, which matches non-ASCII digits | My mistake, found before writing up; fixed with ASCII matching |
| My script labelled `0000-02-29` invalid (Python's `calendar` has no year 0) | My mistake in a label only; fixed |

## 08. Eight JSONPath (RFC 9535) libraries (16 Dec 2026)

| What | Outcome |
|---|---|
| Compliance suite 9c3681e (753 tests) | theory/jsonpath 751, json-p3 747, jsonpath-rfc9535 (Python) 747, python-jsonpath 747, serde_json_path 745, jsonpath-rust 735 (main 736), jsonpath-rfc9535 (JS) 701, jsonjoy 491 |
| Suite tests added 2026-12-09 (`^`/`$` ordinary in regex, whitespace in singular queries) | Most libraries not updated yet: counted as suite changes, not as bugs I found |
| python-jsonpath: `$[?@]` drops false, 0 and "" | NEW, FIXED, tested |
| python-jsonpath: slices apply to strings | NEW, FIXED, tested |
| python-jsonpath: `$[0,:2]` is a syntax error | NEW, FIXED, tested |
| python-jsonpath: `!@ < 1` and `@ < 1 < 2` accepted | NEW, FIXED, tested |
| python-jsonpath: `<>` accepted in strict mode and always false | NEW, FIXED, tested |
| python-jsonpath: error message for `""` crashes | NEW, FIXED, tested |
| python-jsonpath fixes, combined | 897 generated answers changed, 897 toward the other libraries, 0 away; its 3,259 tests pass; suite 747 before and after |
| jsonpath-rfc9535 (JS): `$[1:3: ]` selects nothing | NEW, FIXED, tested on the published build |
| jsonpath-rfc9535 (JS): negative-step slices normalize twice | NEW, FIXED, tested on the published build |
| jsonpath-rfc9535 (JS) fixes, combined | 18 answers changed, 17 toward, 0 away, 1 on a query it should refuse; suite 701 before and after; its own tests NOT RUN (needs peggy) |
| jsonpath-rfc9535 (JS) "100% of the suite at 05f6cac" | DOES NOT HOLD: 651/687 scored strictly; its test counts `[]` as a pass for invalid queries |
| jsonpath-rfc9535 (Python): error message for `""` crashes | NEW, FIXED, tested (2,170 tests pass) |
| jsonpath-rust: count() of empty, type checks, nested filter | KNOWN (#131, #86), nested filter fixed on main |
| jsonpath-rust: `$..['a','d']` order (CTS 44-45) | Suite failure; no issue found in its tracker |
| serde_json_path: `<=`/`>=` with both sides empty | KNOWN (#131) |
| jsonjoy | 491/753 although its README says "based on RFC 9535"; left out of the generated comparison |
| 50,000 generated queries | Every disagreement sorted into a cause; none left unexplained. No crash or panic |
| My first JS adapters (json-p3 iterator, jsonjoy nodes) | My mistake, fixed before any result was used |
| My after-fix run without the `regex` package | My mistake: looked like 8 regressions; rerun with it: 747 before and after |
| My first existence fix read strings as JSON | Caught by the project's tests; replaced |

## 09. Five .gitignore libraries against git (16 Dec 2026)

| What | Outcome |
|---|---|
| Reference | git 2.56.1 built from source; `git check-ignore` on real trees |
| 20,000 one-pattern cases (137,461 paths), wrong paths | pathspec main 91, JS `ignore` 91, go-git main 96, Rust `ignore` 193, pathspec 1.1.1 466 (+483 files refused), sabhiram 2,382, go-git v5 2,789 |
| 10,000 multi-pattern cases (70,095 paths), wrong paths | pathspec main 212, JS 212, Rust 222, go-git main 318, pathspec 1.1.1 1,002, sabhiram 3,540, go-git v5 4,314 |
| git compares bytes, so `?` never matches `é` | Git differs from its own docs; every library matches characters. Not a library bug |
| git reads `***` as `**` | Git differs from its own docs ("other consecutive asterisks are regular"); Rust follows the docs, go-git main follows git |
| `x/**` and the directory `x` itself | git gives two answers (`check-ignore x` vs `x/`); recorded as a difference |
| git 2.43 as reference | WRONG REFERENCE: its `a**/**` bug (fixed in 2.52.0) made 3 correct libraries look wrong; rebuilt on 2.56.1 |
| pathspec 1.1.1 (trailing `\`, tabs, `***`) | FIXED ON MAIN, not released |
| go-git v5 (`/**`, `[!a]`, many more) | Mostly FIXED ON MAIN (v6), not released |
| go-git main: `!dir` re-includes files inside dir | KNOWN (#2112) |
| go-git main: `a\  ` escaped space | KNOWN, open PR #2656 |
| go-git main: `a\/b` does not match `a/b` | Not reported; minor; no fix written |
| Rust: `a\/` matches directories `a` | Deliberate in the crate (#2236) |
| sabhiram: `?`, regex characters | KNOWN (#20, PR #26) |
| sabhiram: `/**`, `[!a]`, leading spaces | Not in its tracker; library unmaintained since 2021; NO FIX written |
| New bugs | NONE that are not already reported or fixed upstream |
| My first JS run used case-insensitive mode | My mistake; rerun with `ignorecase: false` |

## 10. Five HTTP Structured Field (RFC 9651) libraries (16 Dec 2026)

| What | Outcome |
|---|---|
| Official suite d263143 (1,607 parsing tests) | httpsfv (Go) 1,607, sfv (Rust) 1,607, structured-headers 1,605, http_sfv 1,599, structured-field-values 1,576 (main 1,594) |
| structured-headers: a Date only parses at the end of the field | NEW, FIXED, tested on the published build |
| structured-field-values: `@1.0` accepted as a Date | NEW, FIXED on main, tested |
| http_sfv: Dates read in local time (and year 1 fails) | NEW, FIXED, tested |
| http_sfv: 16-digit Integer with leading zeros, `1.`, `=` mid Byte Sequence, Display String escaping, empty List/Dictionary | SUITE FAILURES, not reported, FIXED (suite 1,607; own runner 2,308/2,308) |
| JS libraries: out-of-range Date becomes `@NaN` | SUITE FAILURE, FIXED in both (now fails, as RFC allows) |
| structured-field-values: non-ASCII in String | SUITE FAILURE, FIXED on main |
| JS round trip of `1.0` as `1` | LIMIT of JavaScript numbers, not a bug |
| Go refuses base64 without padding | Allowed (RFC: SHOULD NOT fail; suite: can_fail) |
| 50,000 generated fields | Every difference sorted; fixes moved 1,275 + 5,666 + 375 answers to the Go and Rust answer, 1 away (an out-of-range Date now fails a whole Dictionary) |
| JS projects' own tests | NOT RUN: need their development dependencies |
| My first round-trip scoring of empty Lists | My mistake; an empty List is not serialised, scorer fixed |

## 11. Seven KDL 2.0 parsers (16 Dec 2026)

| What | Outcome |
|---|---|
| Official suite 89c1087 (338 tests) | kdl-py, kdljs, @bgotink/kdl, gokdl2, kdl-rb 338; kdl-rs 333 (its issue #146); ckdl 332 (its issue #12, spec debates kdl-org/kdl#573 and #511, one unreported) |
| kdl-rb: unclosed `/*` hangs forever | KNOWN (#29, closed, but the fix never landed), FIXED |
| kdl-rb: 12 more (newline characters swallowed into names, `"\\u{41}"` read as `A`, malformed `\u` kept, `c {} // note` rejected, block comment not whitespace, `+y` rejected, `-.5` accepted, lone `/` accepted, trailing `_` rejected, escaped whitespace before a newline or CRLF rejected, multi-line final line not checked) | NEW, FIXED in one patch; own tests 777 to 791, all pass |
| kdljs: escapes above U+FFFF give the wrong character; six-digit escapes rejected | NEW x2, FIXED; own tests 355 to 357, all pass |
| gokdl2 main: CR/CRLF kept in multi-line strings; other newlines rejected there and accepted in quoted strings; disallowed characters accepted; escaped non-ASCII whitespace rejected | NEW x5, FIXED; own tests pass except 3 that already fail on main |
| kdl-rs: bare `-inf` accepted as a name | NEW, FIXED; own tests NOT RUN (need dev crates), checked on suite and generated documents |
| ckdl: `\u{}` reads as NUL; decimals off by one step; seven-digit escapes accepted | NEW x3, NOT FIXED (project inactive since Feb 2026) |
| gokdl2: values behind `/-` unchecked; `/- {};` rejected. kdljs: `##"""##` accepted | NEW x3, NOT FIXED |
| kdl-py: decimal digits stored as a double | LIMIT |
| 40,000 generated documents | splits fell from 4,046 accept/reject and 770 value to 1,692 and 116; 3,354 results moved to the majority, 23 away (all explained by the unfixed `/-` and raw-string gaps) |
| Java kdl4j | NOT TESTED: Maven Central search unreachable from my machine |

## 12. Seven JSON5 parsers (16 Dec 2026)

| What | Outcome |
|---|---|
| Official suite ceb24d4 (114 tests) | json5 (JS) and the Rust json5 crate 114; dpranke json5 and pyjson5 112 (the `-0` limit only); json-five 110; titanous/json5 110 (its #10, Unicode keys); serde_json5 108 (signed hex, `+Infinity`) |
| json-five: escaped backslash read again as an escape (`"\\x41"` gives `A`) | NEW, FIXED |
| json-five: invalid escapes `\8`, `\9`, `\u12`, bare `\u`, `\x4` accepted | NEW, FIXED |
| json-five: `true`, `false`, `null`, `Infinity`, `NaN` and exponent-like names (`e400`) rejected as keys | NEW x2, FIXED |
| json-five: raw newline after an escaped backslash accepted (1.1.2 drops it silently) | NEW, FIXED |
| json-five: invalid key names accepted (`\u0031`, a leading combining mark) | NEW, FIXED |
| json-five: comments ended by CR/U+2028/U+2029, U+2028/U+2029 in strings, Unicode spaces | KNOWN (#61, #62, #63), FIXED in the same patch; own tests 507 to 538, all pass; suite 110 to 112 |
| json-five on 40,000 generated documents | never stands alone after the patch (was 282 / 89 / 7); 4,295 results moved to the majority, 108 away (all lone escaped surrogates, where it now matches the JS reference) |
| pyjson5: `-0e7` loses its sign and `0e` accepted; `0.e5` rejected; `-.`, `.e5` accepted | NEW x3, NOT FIXED (needs Cython to build) |
| titanous/json5: JSON5 whitespace rejected; `\x41` rejected | NEW x2, NOT FIXED (inactive since Jan 2023; tests need otto) |
| serde_json5: signed hex and `+Infinity` rejected | NEW x2, NOT FIXED |
| dpranke json5 0.17.3: `\u0031` keys accepted | KNOWN (#161), fixed on main (main has 0 lone results) |
| `-0` as integer 0 in Python; lone surrogates in Go and Rust | LIMIT |
| json5 (JS) and the Rust json5 crate | never stood alone once: best references |

## 13. Ten TOML 1.1 parsers (16 Dec 2026)

| What | Outcome |
|---|---|
| toml-test 96fd088, 720 TOML 1.1 cases | tomli, rtoml, js-toml, go-toml, rust-toml, tomlc17 720; toml-eslint-parser 717; smol-toml 714; tomlkit 712 (main 717); BurntSushi 702 |
| smol-toml: quotes after a line-ending backslash dropped (`"""x` + backslash + newline + four quotes gives `x`, not `x"`) | NEW, FIXED |
| smol-toml, js-toml, toml-eslint-parser: a fraction of 10+ digits starting with a zero shifts the time (`.0300457898` becomes .300) because V8's `Date` misreads it | NEW x3, FIXED (one change each); own tests 151 to 153 (smol-toml), 246 to 247 (js-toml), new test for toml-eslint-parser; on 3,000 targeted documents 1,495 wrong times went to 0 |
| tomlkit: `a.b = 1`, `[a.c]`, `[a]` accepted | NEW, NOT FIXED (close to #745) |
| tomlkit: `[[a.b]]`, `[[c]]`, `[a.b.d]` rejected | KNOWN family (#577, #437) |
| tomlkit 0.15.3: non-ASCII digits in numbers; vertical tab after a number | KNOWN (#727, fixed on main; #743, open) |
| toml-eslint-parser: lone CR accepted | KNOWN (#305, closed as not planned) |
| smol-toml: impossible dates roll over | KNOWN (#74, closed as not planned on 15 Dec 2026) |
| tomlc17: `1e-400` rejected instead of 0.0 | DESIGN (deliberate, per its source) |
| BurntSushi: the empty-key array bug from study 02 found again | still in 1.6.0; my study 02 fix not sent yet |
| pytomlpp, @ltd/j-toml | NOT TESTED: TOML 1.0 only |
| My JS decoder dropped a leading BOM (2 suite cases looked wrong for smol-toml) | MY MISTAKE, FIXED |
| Study 02's generator had three escapes written as raw characters (`\u00e9`, `\u00E9`, `\uFFFF`), so it never produced them | MY MISTAKE, FIXED in study 13's generator; study 02's results stand for what they tested |

## 14. The V8 long-fraction date bug and the JS libraries that inherit it (16 Dec 2026)

| What | Outcome |
|---|---|
| Root cause of study 13's wrong times | NEW: V8's date parser (`ReadUnsignedNumeral` skips leading zeros, `ReadMilliseconds` caps the length at 9), so `new Date("...59.0300457898Z")` gives .300. NOT FIXED (V8 cannot be built here); a fix is described in the README |
| Survey: 15 libraries, 3,000 timestamps | wrong instants: `new Date` 627, dayjs 542, joi 627, zod coerce 627, yup 274, toml-node 476, @iarna/toml 476, smol-toml/js-toml/toml-eslint-parser 627 each (fixed in study 13); moment, luxon, date-fns and yaml 0 |
| dayjs: offset strings passed whole to `Date` | NEW, FIXED (same patch also fixes its known #1923, `.5` read as 5 ms); own tests 449 to 451, the same 46 stand-in failures before and after |
| joi `date()`: strings passed whole to `Date` | NEW, FIXED; date tests 20 to 21 under my stand-ins, the same 38 stand-in failures before and after |
| toml-node: offset date-times passed whole to `Date` | NEW, FIXED in the grammar and the generated parser; own tests 78 to 79 |
| zod `coerce.date()` | BY DESIGN (documented as `new Date(input)`) |
| yup: `.2` read as 2 ms | KNOWN (#2339, several open pull requests) |
| @iarna/toml | NOT FIXED (no release since April 2020) |
| Chrome, Deno, Firefox, Safari | NOT TESTED (Node.js 22 only) |

## 15. Nine JSON Patch libraries (16 Dec 2026)

| What | Outcome |
|---|---|
| Official suite json-patch-tests (108 cases) | PASS 108: python-jsonpatch, rfc6902, dharmafly, Rust json-patch. fast-json-patch 106, json-joy 105 (101 with its validator), Go evanphx 102, bruth 101, immutable-json-patch 89 |
| 60,000 generated patches | 15,403 accept/reject splits, 1,559 value differences; Python and Rust never alone |
| fast-json-patch: one more `move` bug | NEW, FIXED, kept private until disclosure is decided |
| fast-json-patch: validated `move`/`copy` to the root never checks `from` (document becomes `undefined`) | NEW, FIXED |
| fast-json-patch: `from` without "/" passes validation and does nothing | NEW, FIXED |
| fast-json-patch: invalid `~` escapes pass validation | NEW, FIXED |
| fast-json-patch patch | own tests 290/290 before, 312/312 after (22 new tests, 17 fail on the released code); 106 self-containing results to 0; lone acceptances 337 to 209; against Python and Rust 1,446 to 746 |
| rfc6902: `test` without `value` passes at a missing location | NEW, FIXED |
| rfc6902: invalid `~` escapes accepted | NEW, FIXED |
| rfc6902 patch | own tests 331/333 before, 333/335 after (same 2 stand-in failures); lone results 55 to 0; against Python and Rust 585 to 137 (all 137 from my harness) |
| json-joy: `validateOperations` passes `replace` without `value` | NEW, NOT FULLY TESTED: one-line fix passes suite case 078 and changes 37 generated cases to rejections; json-joy's own tests not run |
| fast-json-patch: falsy and non-container documents | KNOWN (#340, open PR #341) |
| fast-json-patch: leading-zero and empty array indices | KNOWN (open PR #331) |
| Go evanphx/json-patch: nil-pointer panic on whole-document `test` without value | KNOWN (open PR #223) |
| Go evanphx/json-patch: out-of-range indices padded with nulls | KNOWN (open PR #222) |
| Go evanphx/json-patch: `""` read as the root | KNOWN (open PR #225) |
| Rust json-patch 4.2.0 panics | Already FIXED in 6.0.0; my first build used 4.2.0 by mistake |
| json-joy: non-string `path` removes the whole document | BY DESIGN: `applyPatch` does not validate; `validateOperations` refuses it |
| immutable-json-patch, dharmafly, bruth | NOT TRACED one by one (lenient or unmaintained) |
| My rfc6902 harness turned `a` into `/doca` | MY MISTAKE, fixed; rfc6902 then scores 108/108 |
| fast-json-patch duplex tests | LIMIT: not run (development dependency) |

## 16. Eight CSV readers and seven writers (16 Dec 2026)

| What | Outcome |
|---|---|
| Readers on 15,016 valid RFC 4180 files | PASS (all 15,016): Python csv, csv-parse, d3-dsv, csv-parser, Rust csv |
| papaparse: extra `[""]` row after the final line break (7,447 files) | KNOWN (#447, open since 2018) |
| Go encoding/csv: CRLF inside quoted fields becomes LF (2,296 files) | BY DESIGN (documented) |
| Ruby CSV 3.3.7: row separator guessed from a line break inside quotes (1,325 files refused or wrong) | KNOWN (#389); FIXED on main by #410 (15 Dec 2026), not released; main gets all 1,325 right |
| Empty lines and 3,966 broken files | Documented choices differ; no crash or hang in any reader |
| Writers: all seven produce valid RFC 4180 | PASS |
| d3-dsv writes a one-empty-field row as an empty line; 1,391 of 20,000 tables lose their last row in its own write-then-read; `csvParse(csvFormat(data, ["d"]))` returns no rows | NEW, FIXED. Own tests 136/136 before, 138/138 after (3 existing expectations encoded the lossy output and were changed). Changes output |
| papaparse: `unparse([[""]])` is `""`, read back as no rows (356 of 20,000 tables) | NEW, NOT FIXED: open pull requests #1211, #1220 and #1185 touch the same code |
| csv-spectrum test data for d3-dsv | LIMIT: stubbed out, so that test checks nothing before or after |
| Streaming parsers | NOT TESTED |

## 17. Eight cron libraries (16 Dec 2026)

| What | Outcome |
|---|---|
| 12,613 unambiguous expressions, next 3 run times (UTC) | PASS (all): croniter, cronsim, gronx, croner (Rust) |
| cron-parser refuses repeated values (`7,7`, `0,*/15`): 5,093 | BY DESIGN since #445 |
| croner (JS) refuses steps larger than the field range: 860 | BY DESIGN (#488); croner for Rust accepts them |
| robfig/cron refuses weekday 7: 2,005 | KNOWN (#122, open PR #522) |
| robfig/cron: a list containing `*` counts as unrestricted: 39 wrong | KNOWN family (star bit, #471, #448) |
| cron (kelektiv): a full-coverage day field counts as unrestricted: 370 wrong | KNOWN (open PR #1070) |
| `*/n` in a day field: only cronsim and gronx follow Vixie | BY DESIGN in the others |
| croniter and gronx accept reversed ranges | lenient, not traced |
| New bugs | DEAD END: none |
| Time zones and daylight saving | NOT TESTED |

## 18. Eleven form-encoded query string parsers (16 Dec 2026)

| What | Outcome |
|---|---|
| 20,000 query strings against the WHATWG urlencoded parser | PASS (all): whatwg-url, Python parse_qsl, Rust form_urlencoded |
| Node URLSearchParams and querystring mangle non-ASCII text next to an escape that decodes to invalid UTF-8 (`😀%80` becomes `=\0\uFFFD`) | KNOWN (#67307, closed 8 Nov 2026) but still present in Node 22.23.5 and 26.15.0 |
| fast-querystring, qs, query-string, Rack, Go, Ruby URI differences | BY DESIGN or documented |
| My harness: leading `?` stripped by URLSearchParams | MY MISTAKE, fixed; whatwg-url then perfect |
| New bugs | DEAD END: none |

## 19. Nine CBOR decoders against RFC 8949 (16 Dec 2026)

| What | Outcome |
|---|---|
| 616 test vectors (RFC 8949 appendix A and F.1, invalid UTF-8, trailing bytes, truncations) | PASS (all): fxamacker/cbor. With my patches also minicbor, and the cbor gem except the 9 invalid UTF-8 strings |
| 50,000 generated well-formed items | PASS (all): minicbor; node-cbor with my patch (42,940 before) |
| 20,000 mutated items (4,437 still well-formed) | No wrong acceptance: node-cbor, cborg, fxamacker; and minicbor, the cbor gem and cbor-x with my patches |
| minicbor: `Decoder::skip` accepts misplaced breaks and two-byte simple values below 32 (11 of 92 F.1 vectors, 310 mutated items) | NEW, FIXED; own tests 6/6 before and after; 0 wrong acceptances after |
| cbor gem: indefinite strings accept indefinite chunks; two-byte simple values below 32 accepted (6 F.1 vectors, 24 mutated) | NEW, FIXED; specs 169 pass + 3 fail before (2 are my new specs), 171 pass + 1 fail after (the 1 is a stand-in gap) |
| cbor-x: `f8 14` to `f8 17` decode as false, true, null, undefined | NEW, FIXED; own tests 224 before, 225 after (my new test fails before); 2 stand-in failures before and after |
| node-cbor: tag numbers of 2^31 and above refused, and cannot be encoded | NEW, FIXED; own tests 99 before (my new test fails), 100/100 after; 7,060 of 50,000 items refused before, 0 after |
| cbor2: bytes after the item accepted (all 3,837 of its wrong acceptances) | KNOWN (#282, #283) |
| cbor-x: indefinite strings refused; `f0` and `f8 ff` refused | KNOWN (#171, #167), open |
| ciborium: indefinite chunks inside indefinite strings accepted | KNOWN, fixed on main by #176, not released |
| ciborium: two-byte simple values below 32 accepted | KNOWN (#140, closed Oct 2024; main still accepts) |
| ciborium: unnamed simple values refused (9,763 generated items) | KNOWN (#60), open |
| cborg: invalid UTF-8 accepted by default | KNOWN (#223, `strictUtf8` option) |
| cbor-x and node-cbor throw `RangeError` on truncated or huge input (cbor-x 1,199 mutated, node-cbor 14) | RECORDED, not counted: the input is still refused |
| cborg, fxamacker, cbor-x, cbor gem refusing some well-formed items (tags, map keys, validity) | BY DESIGN |
| ciborium main refuses bignum tags over non-byte-string content (6 items) | BY DESIGN, correct validity check |
| My first mutated set was made by a script I did not keep | MY MISTAKE, fixed: wrote `tools/mutate.py`, regenerated the set and reran every decoder on it |
| minicbor-tests crate, cbor-x `test-keymap.js`, node-cbor `garbage.ava.js` | NOT RUN: they need development dependencies I did not install |

## 20. Twelve IP address parsers (16 Dec 2026)

| What | Outcome |
|---|---|
| 50,000 strings (27,948 valid by RFC 3986) against my reference, which agrees with glibc inet_pton on all 50,000 | PASS (all valid read right, no invalid accepted): glibc inet_pton, Python ipaddress, Go netip, Go net, Rust std, Node net.isIP, is-ip |
| ipaddr.js 2.5.0 reads `::a.b.c.d` (IPv4-compatible) as `::ffff:a.b.c.d` (380 strings) | KNOWN (#219), fixed on main by #220, not on npm |
| Ruby IPAddr 1.2.6 (bundled with Ruby 3.3) refuses `::` + five groups + dotted IPv4 (94 strings) | KNOWN, fixed by #136 in ipaddr gem 1.3.2 |
| node-ip `isV6Format` accepts non-addresses (7,072 strings) | KNOWN (#59, #67, #80, #135), open |
| Go netip accepts zone IDs containing `%` (656 strings) | KNOWN (#71362), open |
| One more finding in an npm package | NEW, FIXED, kept private until disclosure is decided (see the private folder) |
| ipaddr.js lenient IPv4 forms, Ruby brackets and prefixes, ip-address prefixes | BY DESIGN, documented |
| Zone ID text (Python accepts newline or NUL, ip-address accepts an empty zone), IPv6 output text of glibc, Ruby, Go net, ip-address, ipaddr.js | RECORDED, not counted |
| Ruby ipaddr main `IPSocket.valid_v6?` keeps the old colon limits | RECORDED, NOT RUN: only defined without AF_INET6 |

## 21. Nine URI template libraries (16 Dec 2026)

| What | Outcome |
|---|---|
| Official uritemplate-test suite (270 cases) | PASS (all): Ruby addressable. iri-string 269 (refuses a non-ASCII literal, documented) |
| My RFC 6570 reference | PASS: all 270 suite cases |
| iri-string: named, exploded empty item gets "=" (`;list=`) | NEW, FIXED |
| iri-string: pct-encoded variable names encoded again in list and dict expansions | NEW, FIXED; own template tests 7 + 1 fail before, 8/8 after; generated wrong 101 to 5 (the 5 are a prefix reading) |
| url-template: pct-encoded variable names encoded again | NEW, FIXED |
| url-template: named, exploded empty item gets "=" | NEW, FIXED |
| url-template: dict member names lose reserved characters under `+` and `#` | NEW, FIXED |
| url-template: one more finding | NEW, FIXED, kept private until disclosure is decided |
| url-template patch | own tests 42 before, 45 after (3 new tests fail before); suite file 117/117 both (run with `with`, Node 22 refuses its `assert`) |
| Python uritemplate: non-ASCII literals not encoded; empty list/dict defined; reserved expansion stops encoding after one pct-escape | KNOWN (#169/#153, #164, #163/#151/#165), open |
| url-template: empty list/dict defined; prefixes count UTF-16 units | KNOWN (pull requests #85, #87), open |
| uri-template (Python), uri-templates, uritemplate (JS), yosida95, jtacoma | RECORDED, NOT TRACED: no release since 2023 or earlier; jtacoma panics on 11 suite cases |
| Addressable re-encodes a second `#` and refuses results that are not URIs | BY DESIGN (it returns a URI object) |
| iri-string tests other than tests/template.rs | NOT RUN: need serde_test and criterion, development dependencies I did not install |

## 22. WHATWG MIME types in Node and its fetch (16 Dec 2026)

| What | Outcome |
|---|---|
| My reference (MIME Sniffing 4.4/4.5, Fetch "extract a MIME type") on the 958 WPT cases | PASS: all 958 |
| whatwg-mimetype 5.0.0 | PASS: 958/958 WPT, 30,000/30,000 generated |
| Node `util.MIMEType` on Node 24.24.0 and 26.15.0 | PASS: 958/958 WPT, 30,000/30,000 generated |
| Node 22.23.5 `util.MIMEType`: an open quoted value at the end keeps the input's trailing whitespace (`a/b;x="y  ` gives `x="y  "`; a newline there drops the parameter) | NEW (no report found; Node 24 and 26 are right only because of an October 2026 rewrite, #66369, never backported), FIXED: 29,984 to 30,000 generated; Node's own MIME tests pass before and after, my new test fails before |
| Node 22 `util.MIMEType` is quadratic on long whitespace (80,000 spaces: 5.1 s; Node 24/26 under 10 ms) | KNOWN (pull request #63916, open) |
| undici 6.x and 7.x (Node 22 and 24 `fetch`): `` ` `` not a token character; a value of only whitespace kept when another parameter follows; Unicode `toLowerCase` makes U+212A a `k` | KNOWN: fixed on undici main by #5812 (Sep 2026, 8.x), not backported. 131 of 30,000 generated, 3 WPT |
| My backport of #5812 to undici v7.30.5 | PASS: 131 to 0; undici's own data-uri and infra tests 20/20 before and after; my new test fails before, passes after. No 6.x patch made |
| undici, every version: `Blob` type lowercased whole (`charset=GBK` to `gbk`) | KNOWN: in undici's own WPT expectations. WPT fetch/content-type 38 of 40 on Node 22, 24 and 26 because of it |
| undici, every version: type with a character outside U+0020-U+007E becomes "" (from the Blob constructor) | KNOWN: in undici's own WPT expectations |
| WPT's Blob/File half of the MIME cases (Node's own `Blob`) | NOT SCORED: not a MIME parser |
| Node 22 rebuilt with my patch | NOT DONE: tests ran on the patched `lib/internal/mime.js` loaded on its own |

## 23. Eleven media type parsers against RFC 9110 (16 Dec 2026)

| What | Outcome |
|---|---|
| My RFC 9110 reference, validated by agreement (no official suite) | PASS: Werkzeug, Python email.policy and content-type 3.1.1 each agree on every valid case they accept (20,223 / 17,536 / 20,223, 0 disagreements) |
| content-type 3.1.1 (Express 5), Werkzeug, email.policy.default | PASS on valid input: right type, subtype and values on every valid case (content-type 3.1.1 lenient on invalid by design; email.policy refuses the allowed empty parameter) |
| Any new bug | DEAD END: none. Every difference is documented leniency, documented strictness, a known open issue, or an unmaintained library |
| Go, requests, Python email compat32, Django: backslash kept, not unescaped; a quoted value ending in `\` swallows the next parameter | KNOWN (CPython bpo-43910 / #88076 open since 2021, #25519 unmerged; Tornado #3982; python-multipart #386; Django #36833 / PR #22032). Security-relevant (smuggled multipart filename) but fully public; not written up privately |
| Go refuses `;;` and trailing `;`; compat32 reports an empty parameter as name "" | KNOWN: RFC 9110 allows the empty parameter; neither is a value error |
| rust mime 0.3.17 lowercases parameter values and keeps the backslash; refuses OWS | KNOWN LIMIT: last release 2023, effectively unmaintained |
| content-type 1.0.5, media-typer 0.3.0, rust mediatype 0.20.0: refuse OWS tabs, empty parameters, non-alnum-leading names | BY DESIGN: documented strictness / RFC 6838 restricted names |
| requests `_parse_content_type_header` | BY DESIGN: a regex that strips quotes and never unescapes; used only for the response charset |
| RFC 2231/8187 extended (`*`) names and duplicate names | NOT SCORED: read by other rules (511) or recipient's choice (2,904) |

## 24. Eight BCP 47 language-tag parsers for well-formedness (16 Dec 2026)

| What | Outcome |
|---|---|
| My RFC 5646 well-formedness reference, validated by agreement (no official suite) | PASS: npm bcp47 1.1.2 and Rust language-tags 0.3.2 each match it on all 30,000 generated tags |
| language-tags (npm 2.1.0): `en--US`, `en-`, `de--1996`, `en-GB--oed` pass `.valid()`/`.check()`; everything after an empty subtag is silently dropped; nothing after the first single-letter subtag is structurally checked (so `en-a-k#g` and a trailing hyphen after an extension also pass) | NEW, FIXED: structural scan rejects any empty or non-token subtag anywhere. 482 to 51 malformed accepted of 30,000 (431 fixed); library's own tests pass before and after; 0 well-formed tags affected. Remaining 51 = issue #22 (open), the dangling single-letter family, not targeted |
| language-tags issue #22 (`en-Z` accepted) | KNOWN (open); related single-letter case, distinct from the empty-subtag/bad-char family |
| Go x/text/language | STRICTER BY DESIGN: rejects 5,197 grammatically well-formed tags (unregistered or 4-letter primary language treated as ill-formed); accepts 66, mostly by mapping `_` to `-` |
| langcodes (Python) | STRICTER/LENIENT BY DESIGN: rejects 2,962 well-formed (stricter subtag-shape check with normalize=False), accepts 53 (allows `_`) |
| bcp-47 (npm 3.0.1) | RECORDED, NOT SCORED: forgiving parser, reports no ill-formedness |
| Babel, ECMAScript Intl | RECORDED, NOT SCORED: Babel is CLDR validity; Intl uses the UTS 35 grammar (throws on valid RFC 5646 `x-foo`, `i-klingon` per the ECMAScript spec, not a bug) |

## 25. Content-negotiation libraries against RFC 9110 Accept (16 Dec 2026)

| What | Outcome |
|---|---|
| negotiator 1.1.0 (Express), WebOb 1.8.11, Werkzeug 3.1.9 (Flask) on 20,000 generated (Accept, offers) pairs | PASS: all three exact against the RFC 9110 12.5.1 reference on every unambiguous valid header (15,727/15,727), including the q=0 precedence traps (`*/*;q=1, text/html;q=0` and the reverse) |
| Any new bug | DEAD END: none. The major content-negotiation libraries implement the media-type precedence and q=0 exclusion correctly |
| Invalid q-values (`q=abc`, `q=1.5`, `q=0.1234`): WebOb drops the range, negotiator/Werkzeug mostly clamp | UNDEFINED by RFC (sender grammar only); reported, not scored (3,385 headers) |
| Duplicate / equally specific ranges (`*/*;q=0, */*`): WebOb takes the first, negotiator and Werkzeug the last | UNDEFINED by RFC; reported, not scored (888 valid-q headers) |
| accepts 1.3.9 (wraps negotiator, returns one best pick); @hapi/accept (returns parsed ranges, not a negotiation) | RECORDED, NOT SCORED |
| Accept-Encoding identity: negotiator applies the 12.5.3 default (a bare `*;q=0` excludes identity); Werkzeug's generic parse_accept_header does not know the encoding rule | RECORDED: a generic-parser limitation, not a fault; encoding is a separate study |

## 26. Base64 and Base64url decoders against RFC 4648 (16 Dec 2026)

| What | Outcome |
|---|---|
| Python base64, Node Buffer.from, Go encoding/base64 (Std/URL, .Strict(), Raw strict), Rust base64 0.22 (lenient and trailing-bits-off), on 20,000 generated strings vs a strict RFC 4648 reference | PASS: no decoder ever produced wrong bytes; none rejected a canonical encoding |
| Reference validated by agreement | PASS: Rust's strict engine matches it on every case (accepts exactly the canonical inputs, rejects exactly the rest, same bytes) |
| Any new bug | DEAD END: none. Base64 decoding is mature; differences are all documented leniency |
| Go .Strict() still ignores \r and \n (strict mode too) | KNOWN/DOCUMENTED: the 406/403 non-canonical acceptances by the strict modes are all newline cases; it does reject non-canonical trailing bits (QR==, QUJ=) |
| Python base64 validate=True accepts non-canonical trailing bits (QR== -> A) | KNOWN/DOCUMENTED: validate checks the alphabet, not section 3.5 trailing bits |
| Rust base64 0.22 accepts trailing bits unless decode_allow_trailing_bits(false); Node Buffer.from fully lenient (ignores non-alphabet, no padding needed) | DOCUMENTED leniency |

## 27. Cookie-date parsing against RFC 6265 (16 Dec 2026)

| What | Outcome |
|---|---|
| tough-cookie 6.1.1 parseDate vs the RFC 6265 5.1.1 reference, 20,000 generated cookie-date strings | PASS: matches on every one (accepts the same 6,437, same instant each; 0 differ), including junk tokens, reordered fields, trailing non-digits, 2-digit years, 31 Feb and :60 both rejected. Validates the reference |
| Any new bug | DEAD END: none |
| Python http.cookiejar.http2time: reads 2-digit year 73 as 2073, RFC 6265/browsers 1973 | KNOWN/BY DESIGN divergence (Netscape/RFC 2965 heuristic), recorded: a cookie a browser treats as expired, Python keeps ~a century. Accepts far fewer lenient forms (173) |
| Go net/http Expires: fixed layouts only, accepted 0 of the RFC-valid-but-oddly-delimited forms, never mis-parsed | BY DESIGN (strict, non-5.1.1) |
| Accept-Language (probed earlier, not a study) | RFC 4647 basic-filtering vs lookup latitude, both valid, no clean bug |

## 28. Six JSON Pointer (RFC 6901) libraries (16 Dec 2026)

| What | Outcome |
|---|---|
| wrong-value across all six libraries (serde_json 1.0.157, python jsonpointer 3.12, janl jsonpointer 5.0.1, manuelstofer json-pointer 0.6.2, go-openapi 1.0.4, Ruby hana), 20,000 generated (document, pointer) cases vs a strict RFC 6901 reference | PASS: 0 wrong-value everywhere - no library resolves a valid pointer to the wrong value (escape order ~01 -> key ~1, index parsing, empty-string object keys all correct). python-jsonpointer 20,000/20,000 exact, the only fully strict one |
| janl jsonpointer 5.0.1: whole-document pointer "" on a scalar root | NEW BUG, FIXED: get(scalar, "") throws "Invalid input object." instead of returning the scalar (RFC 6901: "" = the whole document, any type; a top-level scalar is valid JSON); works for object/array/null. 601/20,000 cases. Cause: the typeof-object guard runs before the empty-pointer check. One line moved (fixes/janl-jsonpointer-empty-pointer-scalar-root.patch); 601 fixed, 0 regression across 20,000; a non-empty pointer on a scalar still throws as before. Not sent upstream; no matching tracker issue found (search not exhaustive) |
| bare "~" not part of ~0/~1, e.g. /~ | SHARED LENIENCY, not a bug: serde_json, go-openapi, manuelstofer and janl treat it as a literal key character and resolve it; python-jsonpointer rejects it (strict). By design across mainstream libraries |
| Ruby hana: pointer descent into a scalar root (40/20,000) | MINOR OVER-ACCEPT, recorded not fixed: returns the scalar (or "") instead of erroring; only on malformed input (a pointer into a scalar), never a wrong value for a valid pointer; niche gem |
| leading-zero / signed index, /-, missing leading slash | all libraries reject, matching the RFC |
| one command | run.sh: regenerate cases, run all six decoders, null-aware score, janl before/after on scalar roots. Tested end to end 16 Dec 2026 |

## Totals so far

- New bugs found: 81 confirmed (tomlc99 x2, BurntSushi/toml x1, smol-toml x1, goccy/go-yaml x3, saphyr x1, goldmark x2, comrak x2, cmark x3, python-jsonpath x6, jsonpath-rfc9535 JS x2, jsonpath-rfc9535 Python x1, structured-headers x1, structured-field-values x1, http_sfv x1, kdl-rb x12, kdljs x2, gokdl2 x5, kdl-rs x1, json-five x6, smol-toml x2, js-toml x1, toml-eslint-parser x1, dayjs x1, joi x1, toml-node x1, fast-json-patch x4, rfc6902 x2, d3-dsv x1, minicbor x1, cbor gem x1, cbor-x x1, node-cbor x1, one npm package x1 kept private until disclosure, iri-string x2, url-template x4 (one kept private), Node 22's util.MIMEType x1, language-tags npm x1, janl jsonpointer x1). 17 more new bugs are recorded but not fixed (V8's date parser, the root cause of 7 of the fixed ones; KDL: ckdl x3, gokdl2 x2, kdljs x1; JSON5: pyjson5 x3, titanous/json5 x2, serde_json5 x2; TOML 1.1: tomlkit x1; JSON Patch: json-joy x1, with a one-line fix not run against its own tests; CSV: papaparse x1). Also 8 unreported failures of an official test suite fixed (http_sfv x5, structured-headers x1, structured-field-values x2). The 85 tomlc99 conformance failures are not counted as new, because the official suite already covers them. Correction, 17 Dec 2026: two bugs first counted as new were already reported by others (rust-url, open PR #1194; BurntSushi/toml empty key, open PR #492), so the count went from 83 to 81
- Fixes written and tested: tomlc99, BurntSushi/toml (2), smol-toml, rust-url, goccy/go-yaml (3), goldmark (2), comrak (2), cmark (3), saphyr (on the second try), python-jsonpath (6, one patch), jsonpath-rfc9535 JS (2), jsonpath-rfc9535 Python (1), http_sfv (one patch), structured-headers (one patch), structured-field-values (one patch), kdl-rb (one patch, 13 bugs), kdljs (one patch), gokdl2 (one patch), kdl-rs (one patch), json-five (one patch, 6 new and 3 known bugs), smol-toml (one patch, 2 bugs), js-toml (one patch), toml-eslint-parser (one patch), dayjs (one patch, also its known #1923), joi (one patch), toml-node (one patch), fast-json-patch (one patch, 4 bugs), rfc6902 (one patch, 2 bugs), d3-dsv (one patch), minicbor (one patch), cbor gem (one patch, 2 checks), cbor-x (one patch), node-cbor (one patch), one npm package (one patch, private), iri-string (one patch), url-template (one patch, private), Node v22.x MIME parser (one patch), undici v7.x (a tested backport of its own fix #5812, for 3 known bugs), language-tags npm (one patch: empty and malformed subtags), janl jsonpointer (one line moved: the whole-document pointer "" on scalar roots). Failed fix attempts: saphyr (1, the first try)
- Known bugs found again: 58 (undici 6.x/7.x missing the three fixes of #5812 (counted as 1), undici's Blob lowercasing and Blob emptying of non-ASCII types (both in its WPT expectations), Node 22 MIMEType quadratic whitespace (#63916); Python uritemplate #169, #164, #163; url-template #85, #87; ipaddr.js #219 (fixed on main); Ruby ipaddr #136 (fixed in gem 1.3.2, not in Ruby 3.3's bundled copy); node-ip isV6Format (#59, #67, #80, #135); Go netip zone IDs (#71362); cbor2 #282 and #283; cbor-x #171 and #167; ciborium #176 (fixed on main, not released), #140 (closed, still in main) and #60; cborg #223; Node.js #67307, still in 26.15.0; node-cron #1070; robfig/cron weekday 7 (#122, #522) and its star bit (#471, #448); papaparse #447; Ruby csv #389, fixed on main by #410 but not released; fast-json-patch #340 and #331; evanphx/json-patch #222, #223 and #225; dayjs #1923, fixed in my patch; yup #2339; tomlkit #727, #743 and the #577 family; toml-eslint-parser #305; kdl-rb #29: closed, but still broken; json-five #61, #62 and #63, all three fixed in my patch; titanous/json5 #10, #11 and #12; dpranke json5 #161, fixed on its main branch)
- Studies with no new bug: SemVer, RFC 3339 timestamps, .gitignore, cron, WHATWG urlencoded, media type (RFC 9110), Accept content negotiation (RFC 9110), base64 (RFC 4648), cookie-date (RFC 6265). Memory-safety bugs: 0. Crashes: 1 (goccy/go-yaml, already reported as #987)
- Sent upstream: none yet
