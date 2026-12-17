# 01. Fuzzing widely used open-source libraries

**Question.** Can I find real, reproducible, unreported bugs in small C libraries that thousands of projects embed, using only a CPU?

**Date of first pass:** 14 December 2026. **Machine:** 4 CPU cores, clang 18.

## What I tested

I picked four libraries that are widely used and are **not** in Google's OSS-Fuzz (I checked each project name against OSS-Fuzz's project list), so they get far less automated testing than big libraries.

| Library | What it does | Commit tested |
|---|---|---|
| [parson](https://github.com/kgabis/parson) | JSON parser and writer | `ec53fb6` |
| [tomlc99](https://github.com/cktan/tomlc99) | TOML config parser | `62ce93c` |
| [tinyexpr](https://github.com/codeplea/tinyexpr) | Math expression parser and evaluator | `ba2e32b` |
| [picohttpparser](https://github.com/h2o/picohttpparser) | HTTP/1 request, response and chunked-body parser (used by the H2O web server) | `dd573d8` |

## Method

1. **Memory-safety fuzzing.** One libFuzzer harness per library ([harnesses/](harnesses/)), built with AddressSanitizer and UndefinedBehaviorSanitizer so any out-of-bounds read or write, use-after-free, leak, signed overflow or bad shift stops the run. The harnesses go past "parse and throw away":
   - tomlc99: walks every key and reads every value through every typed getter, so the number, string and date conversion code runs too.
   - parson: parse, serialise, parse again and demand the two values are equal (a round-trip oracle), plus deep copy.
   - tinyexpr: compile with bound variables and a two-argument function, evaluate, and also run the one-shot interpreter.
   - picohttpparser: request, response and header parsers, plus the chunked decoder, each also split at a fuzzer-chosen point to test the incremental path.
2. **Differential testing (tomlc99).** I ran every input the fuzzer found against both tomlc99 and Python's `tomllib` (a TOML 1.0 parser) and looked at every disagreement ([tools/diff_toml.py](tools/diff_toml.py)). Then I ran the official conformance suite, [toml-test](https://github.com/toml-lang/toml-test), for TOML 1.0.0.
3. **Triage.** Every disagreement was reduced to a one-line input and checked through tomlc99's typed API with [tools/probe.c](tools/probe.c), then checked against the project's issue and pull-request list.

## Results

### Memory safety: no bugs found

| Library | Inputs run (10 min) | Coverage edges | Crashes |
|---|---|---|---|
| tomlc99 | 4.9 million | 741 | 0 |
| parson | 8.5 million | 576 | 0 |
| tinyexpr | 10.5 million | 269 | 0 |
| picohttpparser | 179.5 million | 229 | 0 |

Ten minutes per library is a short run, so this says these libraries hold up to a first pass, not that they are bug-free. parson's round-trip oracle also held on every input.

### tomlc99 conformance: real, reproducible bugs

tomlc99 says it implements TOML 1.0. On the official toml-test suite for TOML 1.0.0 it fails **85 cases: 7 valid documents rejected and 78 invalid documents accepted** ([full log](results/toml-test-1.0.0-tomlc99-62ce93c.txt), [case list](results/toml-test-failing-cases.txt)). My own fuzz differential found the same families independently. The clearest ones, each reproduced in one line by [tools/check_tomlc99.sh](tools/check_tomlc99.sh):

| Input | TOML 1.0 says | tomlc99 does |
|---|---|---|
| `a = "three apostrophes: '''"` | valid (a basic string may contain apostrophes; this is the spec's own example) | rejects it: `triple-s-quote inside string lit` |
| `a = 0x`, `a = 0o`, `a = 0b` | error (no digits) | returns the integer 0 |
| `a = 0x_1` | error (underscore must sit between digits) | returns 1 |
| `a = 9223372036854775808` | error (integer out of 64-bit range must not be silently changed) | gives no integer, but hands back an approximate double |
| `a = 1979-13-01`, `a = 1979-02-30`, `a = 2023-02-29`, `a = 1979-05-68T07:32:00` | error (no such date) | returns a timestamp with month 13 or day 30, 29 or 68 |
| `a = 25:61:61` | error (no such time) | returns hour 25 |
| `a = 19:32:10z` | error (a local time has no offset) | returns a time with offset `Z` |
| `a = 1979-05-27T07:32:00+25:00` | error (offset out of range) | returns offset `+25:00` |

Also accepted when they must be rejected: bare carriage returns, control characters in comments, invalid UTF-8, and a few float and table forms (all in the case list). Also rejected when valid: some `\u`/`\U` escapes in keys and strings.

**Why this matters.** Every program that reads its configuration through tomlc99 can silently accept a broken date or number, so a typo like `2023-02-29` or `0x` becomes a wrong value instead of an error. The apostrophe bug does the opposite: a correct config file is refused.

**Is it new?** Not fully. None of these has an issue or pull request on the project (46 issues and 58 pull requests checked on 14 Dec 2026; the open ones are about stack overflow on deep nesting, which I left alone). But the official toml-test suite already contains these cases, and tomlc99 even keeps the apostrophe case in its own tests with the error as the expected output (`stdex/string8.toml.res`). So the honest verdict is: **real and reproducible, unreported, but visible to anyone who runs the standard suite.** The value I can add is the fixes, not the discovery.

### My fixes (16 Dec 2026)

I wrote and tested a patch that brings tomlc99 from **471 to 553 of the 556** official TOML 1.0.0 conformance cases. All 371 invalid documents are now rejected. The 3 cases left need a NUL character inside a C string, which tomlc99's API cannot return. tomlc99's own tests still pass, and 15 minutes of sanitizer fuzzing on 4 cores found no crashes in the patched code.

While fixing it I found one bug that the official suite does not cover and nobody has reported: **a multi-line string ending in an escaped backslash, such as a Windows path `"""C:\\temp\\"""`, is refused as unterminated**, and the same bug accepts some malformed strings. I also found that the hex, octal and binary integer parser accepted `0x-1` as -1 and `0x0x1` as 1.

Everything is in [fixes/tomlc99/](fixes/tomlc99/): the patch, [FIXES.md](fixes/tomlc99/FIXES.md) explaining each change, and `check.sh`, which shows before and after in one command.

## Rerun everything

```sh
./run.sh                               # clone the four libraries at the tested commits, build, fuzz 10 min each
SECONDS_EACH=3600 ./run.sh             # longer run
tools/check_tomlc99.sh work/src/tomlc99   # reproduce the tomlc99 table above
```

Needs clang 18 with compiler-rt (on Ubuntu: `apt install clang libclang-rt-18-dev`). The toml-test run needs Go: `go install github.com/toml-lang/toml-test/cmd/toml-test@latest`, then `toml-test -toml=1.0.0 ./toml_json` with tomlc99's own `toml_json` tool.

## Next

1. ~~Write and test fixes for tomlc99~~ Done 16 Dec 2026, see [fixes/tomlc99/](fixes/tomlc99/). Not yet sent to the project.
2. Longer fuzzing runs (hours, not minutes) on these four and on more libraries outside OSS-Fuzz.
3. Differential testing for the other three: parson against another JSON parser on number edge cases, picohttpparser against a second HTTP parser.
