# 13. Ten TOML 1.1 parsers: the newer wave

**Question.** TOML 1.1.0 came out with new syntax (inline tables over several lines with trailing commas and
comments, `\e` and `\xHH` escapes, times without seconds). Study 02 compared five of the best-known TOML parsers.
This study looks at the parsers that implemented 1.1 since then, several of them new, against the official TOML 1.1
cases and 100,000 generated documents.

**Parsers (released versions, 16 Dec 2026).**

| Name | Package | Language | Note |
|---|---|---|---|
| tomli | `tomli` 2.5.0 | Python | the code behind Python's `tomllib` |
| tomlkit | `tomlkit` 0.15.3; main cb9cb4c also run | Python | used by Poetry |
| rtoml | `rtoml` 0.14.0 | Python (Rust inside) | |
| js-toml | `js-toml` 2.0.2 | JavaScript | claims "100% compatible with TOML v1.1.0" |
| toml-eslint-parser | `toml-eslint-parser` 1.0.3 | JavaScript | the parser behind eslint-plugin-toml |
| smol-toml | `smol-toml` 1.9.1 | JavaScript | also in study 02 |
| burntsushi | `github.com/BurntSushi/toml` 1.6.0 | Go | also in study 02 |
| go-toml | `github.com/pelletier/go-toml/v2` 2.4.3 | Go | also in study 02 |
| rust-toml | `toml` 1.2.3 (spec 1.1.0) | Rust | also in study 02 |
| tomlc17 | `cktan/tomlc17` 93f6a3e | C and C++ | new; claims full TOML 1.1 |

Not tested: `pytomlpp` (toml++ inside) still reads TOML 1.0 only (`\e` is refused), and `@ltd/j-toml` stops at 1.0.

**Method.** As in studies 02 to 12. Every parser reads every file through a small decoder that prints toml-test's
tagged JSON (`decoders/`). `tools/norm.py` compares results with the allowances TOML and the languages give:
fractions cut to milliseconds (the JS parsers and tomlc17) or microseconds (Python), offset date-times compared as
instants, LF or CRLF in multi-line strings, and js-toml's single JS number type.
1. Official cases: toml-test 96fd088, the 720 files listed for TOML 1.1 (218 valid, 502 invalid).
2. 100,000 generated documents (`tools/gen.py`, seed 1), about 11% of them valid, aimed at escapes, quote and
   backslash runs, number forms, date-times, dotted keys and tables, and the 1.1 additions.
3. 3,000 targeted documents (`tools/fracgen.py`) with fractional seconds of 1 to 15 digits, after the first finding below.
4. Every lone result was reduced (`tools/minimize.py`), checked against the TOML 1.1 spec and the project's tracker.

## Results

### Official TOML 1.1 cases (720)

| Parser | Score | Failures |
|---|---|---|
| tomli, rtoml, js-toml, go-toml, rust-toml, tomlc17 | 720 | none |
| toml-eslint-parser | 717 | a lone CR read as a newline (its issue #305, closed as not planned) |
| smol-toml | 714 | impossible dates such as Feb 30 roll over to March (its #74, closed as not planned on 15 Dec 2026) |
| tomlkit 0.15.3 | 712 | Arabic-Indic digits accepted in numbers (#727, fixed on main, not released); vertical tab after a number (#743, open) |
| tomlkit main | 717 | only #743 |
| burntsushi | 702 | the known families from study 02 (tables redefined after dotted keys, inline tables extended later, `+24:00` offsets) |

### 100,000 generated documents

Released versions: 1,136 accept/reject splits and 22 value splits. Lone results (alone accepting / alone rejecting /
alone on value):

| Parser | Released | Cause |
|---|---|---|
| tomli, rtoml, js-toml, go-toml, rust-toml | 0 / 0 / 0 | |
| tomlkit 0.15.3 | 390 / 1 / 0 | 389 non-ASCII digits (#727); 2 table bugs, below. Main: 1 / 1 / 0 |
| toml-eslint-parser | 51 / 0 / 0 | all lone CR (#305) |
| smol-toml | 103 / 0 / 16 | 103 impossible dates (#74); **16 values: new bug 1 below** |
| burntsushi | 297 / 0 / 5 | known families; the 5 values are the empty-key array bug I fixed in study 02 (not released) |
| tomlc17 | 0 / 41 / 0 | rejects floats that underflow to zero, such as `1e-400`, on purpose (its source says so); every other parser gives 0.0. A design choice, not a bug |

With my patches and tomlkit main: 747 accept/reject splits and 5 value splits (all the BurntSushi bug above).
`results/generated-100000-summary.txt` has every count.

## New bugs, fixed (4 in 3 projects)

### 1. smol-toml drops quotes after a line-ending backslash

```toml
a = """x\
""""
```

The value is `x"`: the line-ending backslash removes the newline, and the first of the four closing quotes is part
of the string. smol-toml 1.9.1 returns `x` (and `x` for five quotes, where the answer is `x""`). The other nine
parsers agree on `x"`. In `parseString`, when the string ends while still inside a line-continuation, the extra
1 or 2 quotes were skipped over but never added.

### 2-4. A fraction of more than 9 digits that starts with a zero shifts the time (smol-toml, js-toml, toml-eslint-parser)

```toml
t = 1979-05-27T00:59:59.0300457898Z
```

The time is 00:59:59.030. smol-toml, js-toml and toml-eslint-parser (the `Date` it gives users) all return
00:59:59.300, 270 ms later; `.0012345678912` becomes .123 instead of .001. TOML allows any number of fraction digits
and lets a parser truncate what it cannot hold, but not change it. All three pass the whole text to JavaScript's
`Date`. Node.js (V8) misreads a fraction of 10 or more digits that starts with a zero; the ECMAScript standard only
defines exactly three fraction digits, so the libraries cannot rely on it. The fix in all three: keep only the first
3 digits before building the `Date` (the truncation TOML allows; `Date` holds milliseconds anyway).

On the 3,000 targeted documents, 1,495 got a wrong time in smol-toml and toml-eslint-parser and 1,119 in js-toml
(its local times were already right); after the fixes all ten parsers agree on all 3,000.

### Patches and tests

| Patch | Against | Own tests |
|---|---|---|
| `fixes/smol-toml-quotes-and-long-fractions.patch` (bugs 1 and 2, 2 new tests) | bba6a4b | 151 to 153 passed, 0 failed; each new test fails without its fix |
| `fixes/js-toml-long-fractions.patch` (bug 3, 1 new test) | 7e5e863 | 246 to 247 passed, 0 failed, the new test fails without the fix |
| `fixes/toml-eslint-parser-long-fractions.patch` (bug 4, 1 new test file) | 12bf5da | my new test passes, and fails without the fix |

The tests ran through a small stand-in for vitest (`decoders/js/tsrun/`), because vitest is a development
dependency I did not install; the TypeScript sources ran on Node 22's own type stripping. Limits of that: js-toml's
`tomlTest.ts` (needs `glob`) was left out and its 7 inline snapshots were not compared; toml-eslint-parser's fixture
tests need `js-yaml` and `@iarna/toml` and were not run (no fixture holds a fraction of 10 or more digits, so its
expected outputs cannot change). On the generated documents the fixes changed 17 smol-toml results and 2
toml-eslint-parser results, all to the majority answer except one with no clear majority. On the official cases all
three keep their scores.

## Recorded, not fixed

| Parser | Finding | Status |
|---|---|---|
| tomlkit 0.15.3 and main | `a.b = 1` / `[a.c]` / `[a]` accepted: `[a]` redefines the table the dotted key created | NEW, NOT FIXED (close to its open #745, but needs no out-of-order table) |
| tomlkit 0.15.3 and main | `[[a.b]]` / `[[c]]` / `[a.b.d]` rejected with KeyAlreadyPresent (valid) | KNOWN family (#577 and #437, open) |
| tomlkit | Arabic-Indic and fullwidth digits read as numbers (`1٠` is 10) | KNOWN (#727), fixed on main, not in 0.15.3 |
| toml-eslint-parser | lone CR read as a newline | KNOWN (#305), closed as not planned |
| smol-toml | Feb 30 rolls over to Mar 2 | KNOWN (#74), closed as not planned |
| tomlc17 | `1e-400` rejected instead of 0.0 | DESIGN (deliberate, says its source) |

I did not try to fix the tomlkit table bugs: its table code has had many related fixes in the last weeks
(#632, #717, #745) and a fix there needs its whole test suite, which needs pytest.

## My own mistakes, found and fixed

- My first JS decoder read files with `TextDecoder`, which drops a leading byte order mark, so smol-toml seemed to
  accept two BOMs in a row (2 official cases). The decoder now keeps the BOM; smol-toml rejects those files. No
  generated document starts with a BOM, so the generated results are unaffected.
- While reusing study 02's generator I found that three of its escapes (`\u00e9`, `\u00E9`, `\uFFFF`) had been
  written into the file as the raw characters, so study 02 never generated those escape forms. This study's
  generator has them; study 02's results are still correct for what they tested.
- My first value comparison treated LF and CRLF inside multi-line strings, and sub-microsecond fractions in the
  Python parsers, as differences. TOML allows both; the comparison now does too (`tools/norm.py`).

## Limits

- JavaScript `Date` holds milliseconds and Python `datetime` microseconds, so finer fractions are only compared to
  that precision.
- js-toml returns one JS number type for integers and floats, so an integer/float mix-up there would not be seen.
- About 11% of the generated documents are valid; the rest test rejection.

## Reproduce

```
./run.sh                    # official cases, 100,000 generated documents, 3,000 fraction documents
N=3000 FIXED=1 ./run.sh     # also: own tests before/after, and every comparison with my patches and tomlkit main
```

Needs cargo, go, Node 22.7 or later with npm, python3, make and a C compiler.

## Upstream status

Not sent yet: smol-toml (one patch, two fixes), js-toml (one patch), toml-eslint-parser (one patch).
Nothing has been filed, posted or emailed.
