# 06. Five SemVer libraries against the SemVer 2.0.0 spec: clean, apart from documented limits

**Question.** Package managers decide which dependency version to install by parsing and ordering version strings such as `1.0.0-rc.1+build`. Do the main libraries parse and order them the way the Semantic Versioning 2.0.0 spec says?

**Date:** 16 December 2026. **Machine:** 4 CPU cores. No GPU. **Status:** done. **Result: no new bug.** Every difference is a documented choice, a documented size limit, or already reported.

## Method

- **Reference:** my own implementation written from the spec's grammar and precedence rules ([tools/ref.py](tools/ref.py)). It passes every example in the spec (`python3 -I tools/ref.py` runs the self-test).
- **Libraries:**

| Library | Language | Version | Mode |
|---|---|---|---|
| node-semver (used by npm) | JavaScript | 7.8.6 | `loose: false` |
| python-semver | Python | 3.2.1 | `Version.parse` |
| golang.org/x/mod/semver (used by Go modules) | Go | v0.44.0 | input given with the `v` prefix it requires |
| Masterminds/semver | Go | v3.5.0 | `StrictNewVersion` |
| semver (used by Cargo) | Rust | 1.0.28 | `Version::parse`, `cmp_precedence` |

- **Cases:** [tools/gen.py](tools/gen.py) writes 100,000 version strings around the edges (leading zeros, empty identifiers, hyphens, numbers past 2^53 and 2^64, prefixes, whitespace, wrong number of parts) and 100,000 pairs of mostly valid versions for ordering (numeric against alphanumeric identifiers, different lengths, build metadata).

## Results

| Library | Differences from the reference | What they are |
|---|---|---|
| python-semver | **0** | PASS |
| Rust semver | 591 | Refuses numbers above 2^64 − 1. Documented limit (`u64`) |
| Masterminds/semver | 591 + 4 | The same `u64` limit for the core. The 4 orderings involve a prerelease identifier above 2^64 − 1, which it compares as text instead of as a number: KNOWN, issues #315 and #326 |
| node-semver | 4,762 | Accepts a leading `v`, `=` or spaces, and a trailing newline (documented: "A leading "=" or "v" character is stripped off and ignored"); refuses numbers above 2^53 − 1 (documented `MAX_SAFE_INTEGER` limit) |
| golang.org/x/mod/semver | 1,442 | Accepts `v1` and `v1.2` as short forms (documented), so `1` and `1.2` pass |

All five order every pair of valid versions the same way as the spec, except the 4 known Masterminds cases. Build metadata is ignored for ordering everywhere, as the spec requires. No crash or panic.

Full counts: [results/200000-cases-summary.txt](results/200000-cases-summary.txt). Examples of each kind: [results/examples-by-library.json](results/examples-by-library.json).

## What this means

For SemVer, the popular libraries are in good shape. Their differences come from choices they document. A tool that moves versions between ecosystems still has to know those choices. For example, `1.2` is valid for Go modules and invalid for Cargo, and npm reads `v1.2.3` as `1.2.3`.

## Rerun

```sh
./run.sh
NP=20000 NC=20000 SEED=2 ./run.sh
```
