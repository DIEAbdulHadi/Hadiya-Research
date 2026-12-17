# 02. Five TOML parsers, one input: finding bugs by disagreement

**Question.** The most-used TOML parsers in Rust, Go, JavaScript and Python all pass the official conformance suite. Do they still disagree on input the suite never shows them? Where two parsers disagree, at least one of them is wrong.

**Date:** 16 December 2026. **Machine:** 4 CPU cores. No GPU.

## The parsers

| Parser | Language | Version | Where it is used |
|---|---|---|---|
| [toml](https://crates.io/crates/toml) | Rust | 1.2.3 | Cargo and most of the Rust ecosystem |
| [BurntSushi/toml](https://github.com/BurntSushi/toml) | Go | 1.6.0 | the classic Go TOML library, also in Google's OSS-Fuzz |
| [pelletier/go-toml v2](https://github.com/pelletier/go-toml) | Go | 2.4.3 | Hugo and many Go tools |
| [smol-toml](https://github.com/squirrelchat/smol-toml) | JavaScript | 1.9.1 | the fast, spec-compliant JS parser |
| tomllib | Python 3.13 | standard library | every Python project that reads `pyproject.toml` |

## Method

1. One small decoder per parser ([decoders/](decoders/)) turns each document into the same tagged JSON (type and value for every leaf), or an error.
2. [tools/gen.py](tools/gen.py) writes small TOML documents aimed at the places where parsers tend to slip:
   - backslash runs right before a closing quote, and quote runs at the end of strings
   - every escape form, including TOML 1.1's `\e` and `\x`
   - number forms with signs, prefixes, underscores and exponents
   - date-times at their limits (Feb 29 and 30, hour 24, second 60, odd offsets)
   - dotted keys mixed with `[table]` and `[[array]]` headers
3. [tools/difftoml.py](tools/difftoml.py) runs all five parsers on every file and normalises the values. Line-ending style, JavaScript's millisecond clock and other differences the spec allows are not counted. It then reports every file where they disagree. [tools/classify.py](tools/classify.py) sorts each disagreement into a known cause, or flags it as new.
4. For each new disagreement: reduce it to one line, decide from the TOML spec which parser is wrong, find the root cause in that parser's source, check its issue tracker, write a fix, and run the project's own tests plus all 222,663 documents through the fixed version.

Inputs: the 560 official toml-test cases (v1.6.0), the 2,103 inputs my tomlc99 fuzzing found ([01-fuzzing](../01-fuzzing/)), and 220,000 generated documents (seeds 1 and 2). Full counts per run are in [results/summary.txt](results/summary.txt).

## New bugs (not in any issue tracker on 16 Dec 2026)

### 1. BurntSushi/toml silently drops values from an array under an empty key (already reported)

**Correction, 17 December 2026:** this one was already reported. An open pull request in BurntSushi/toml, [#492](https://github.com/BurntSushi/toml/pull/492) (29 June 2026, by another contributor), fixes the same root cause in `setType`. My 16 December check missed it because it searched for the symptom, not the cause. It is no longer counted as a new bug.


```toml
x."" = [{a = 1}, 2, 3]
```

Decodes to `x."" = [{a = 1}]`. The `2` and `3` vanish with no error. The other four parsers keep all three values, and so does BurntSushi itself when the key is not empty (`x.y = [...]`).

**Root cause** (`parse.go`, `setType`): the function skipped the key when it was the empty string, because `""` was also used to mean "no key". So the array's type was recorded under `x` instead of `x.""`. The inline table inside the array then made the decoder think `x.""` was an array of tables, and it kept only the tables.

**Fix:** record a value's type under its key always, and give `[table]` headers their own `setTableType`.

### 2. BurntSushi/toml accepts an escaped backslash followed by six quotes

```toml
a = """x\\""""""
```

`\\` is an escaped backslash, so the six quotes that follow are all real quotes. That is three too many before the closing `"""`, and the document is invalid. Rust toml, go-toml v2, smol-toml and Python all reject it. BurntSushi accepted it as `x\"""`.

**Root cause** (`lex.go`, `lexMultilineString`): to allow `"""lol \""""""` (an escaped quote, then five quotes), the lexer tests whether a backslash comes right before the quote run. It never asks whether that backslash is itself escaped.

**Fix:** count the backslashes before the run. An odd count escapes the first quote, an even count does not. It is the same family of bug I found and fixed in tomlc99 ([01-fuzzing](../01-fuzzing/fixes/tomlc99/FIXES.md), fix 5), so it is worth checking in every hand-written TOML lexer.

### 3. smol-toml accepts an offset without a colon at the end of a file, then writes back a wrong value

**Sent upstream:** [squirrelchat/smol-toml#77](https://github.com/squirrelchat/smol-toml/pull/77) (17 December 2026), with a regression test; smol-toml's own suite passes (152 tests). **Closed, not merged** the same day: the maintainer treats it as a quirk of the legacy `Date` mode and will not fix it. Our own check after that: in the newer Temporal mode (`useLegacyDate: false`, smol-toml 1.9.1) the colon-less offset is also accepted at the very end of a document and rejected anywhere else, but Temporal writes it back correctly, so the wrong round-trip happens in the legacy mode only.

```toml
a = 2000-01-01T00:00:00+0530
```

(with no newline after it). TOML offsets must be `+HH:MM`. smol-toml accepts this. Its own `stringify` then writes `a = 1999-12-31T19:00:00.0000+0530`, which is a different time and is not valid TOML. smol-toml cannot read back what it just wrote.

**Root cause** (`src/extract.ts`, `parseDate`): on `+` or `-` it slices the next six characters as the offset without checking their shape. JavaScript's `Date` is lenient enough to accept `+0530` when it is the last thing in the file.

**Fix:** require exactly `[+-]HH:MM` before slicing.

## Fixes and how I checked them

| Fix | Project's own tests | All 222,663 documents, before vs after |
|---|---|---|
| [burntsushi-toml-both-fixes.patch](fixes/burntsushi-toml-both-fixes.patch) (bugs 1 and 2) | `go test` passes, including its full toml-test 1.1 run | 115 invalid documents now rejected, 16 values corrected, 0 newly accepted. Each changed file now matches Rust toml and go-toml v2, except 4 that belong to BurntSushi's known issue #451. |
| [smol-toml-offset-format.patch](fixes/smol-toml-offset-format.patch) (bug 3) | passes: 152 tests on main, plus a new test that fails without the fix (run 17 Dec 2026) | exactly 1 file changes verdict, the bug case; every other file gives the same result |

`burntsushi-toml-escaped-backslash-quote-run.patch` is bug 2 on its own, if the two need to be offered separately.

## Known bugs I found again (already reported, so not mine)

- **BurntSushi/toml** accepts redefining a table or key through dotted keys. For example `a.b = 1` then `a = 2` silently drops `a = 2`. This is issues #451 and #470, and its own test skip list.
- **BurntSushi/toml** accepts the offsets `+24:00` and `+05:60`, and turns the second into `+06:00` (issue #542).
- **smol-toml** rolls impossible dates over: `2023-02-30` becomes March 2 (issue #74). That issue is closed, but 1.9.1, the latest, still does it.

## Disagreements the spec allows, or leaves open

- **Python's tomllib** reads TOML 1.0, the others 1.1, so it rejects `\e`, `\x41`, times without seconds and multi-line inline tables. That is correct for 1.0.
- **Python** turns CRLF inside multi-line strings into LF. The spec allows that.
- **JavaScript (BigInt) and Python** accept integers beyond 64 bits. The spec only requires an error when a value can't be stored exactly, and those two can store it.
- **Float overflow:** `1e400` becomes infinity in JS and Python but is an error in Rust and Go. The spec does not say.
- **Leap seconds:** Rust toml accepts second `60`, as RFC 3339 allows. The other four reject it.
- **Dotted keys after headers:**
  ```toml
  [a.a.b]
  [a]
  a.c = 1
  ```
  Rust, BurntSushi and Python accept this. go-toml v2 and smol-toml reject it. The spec doesn't settle it either way.
- **Deep nesting:** Python's tomllib raises `RecursionError` instead of `TOMLDecodeError` at about 500 levels of nested arrays. A program that only catches `TOMLDecodeError` will crash on such a file. I did not check whether CPython has an issue for this.

## Rerun

```sh
./run.sh                    # builds the decoders, generates 20,000 documents, compares, classifies
N=200000 SEED=2 ./run.sh    # the larger run
```

Needs cargo, Go, Node with npm, and Python 3.11 or newer. `tools/probe.sh 'a = 1' 'b = 2'` shows all five verdicts for any documents you type.

## Upstream status

The three fixes (two for BurntSushi/toml, one for smol-toml) have not been sent to the projects yet.
