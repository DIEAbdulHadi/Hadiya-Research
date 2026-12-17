# 04. Seven YAML parsers: scores, disagreements and four new bugs fixed

**Question.** YAML is in almost every config file, CI pipeline and Kubernetes manifest. How closely do the main parsers follow the YAML 1.2 standard, and where do they read the same file differently?

**Date:** 16 December 2026. **Machine:** 4 CPU cores. No GPU. **Status:** partly done. The scores and the disagreement map are complete. Three new bugs in goccy/go-yaml are fixed and tested (two in reading, one in writing), and one in saphyr (fixed on the second try). goccy/go-yaml was also fuzzed for 25 minutes and its write-then-read round trip for 14 minutes. Triage of the other disagreements is still open.

## The parsers

| Parser | Language | Version |
|---|---|---|
| [yaml](https://github.com/eemeli/yaml) (eemeli) | JavaScript | 2.9.1 |
| [ruamel.yaml](https://pypi.org/project/ruamel.yaml/) | Python | 0.19.1 (pure, YAML 1.2) |
| [PyYAML](https://pypi.org/project/PyYAML/) | Python | 6.0.3 (pure Python loader) |
| libyaml | C | through PyYAML's CSafeLoader |
| [yaml.v3](https://github.com/go-yaml/yaml) | Go | 3.0.1 |
| [goccy/go-yaml](https://github.com/goccy/go-yaml) | Go | 1.19.2 |
| [saphyr](https://github.com/saphyr-rs/saphyr) | Rust | 0.4.1 |

## Scores on the official yaml-test-suite

Measured with my harness ([tools/suite.py](tools/suite.py)). A valid case passes when the parsed data equals the suite's `in.json`. An error case passes when the parser refuses it.

| Parser | Valid cases, right data (of 279) | Error cases refused (of 94) |
|---|---|---|
| saphyr (Rust) | **277** | **94** |
| yaml (eemeli, JS) | 271 | 92 |
| goccy/go-yaml | 260 | 84 |
| yaml.v3 | 222 | 79 |
| ruamel.yaml | 221 | 82 |
| libyaml (C) | 213 | 79 |
| PyYAML | 209 | 82 |

**How to read this.** PyYAML and libyaml follow YAML 1.1, so part of their "wrong data" count is the 1.1 type rules (`yes`, `on` and the like become booleans), not syntax mistakes. The per-case list is in [results/yaml-test-suite-failures.json](results/yaml-test-suite-failures.json).

## Disagreements on 20,000 generated documents

[tools/gen.py](tools/gen.py) writes small documents around the hard corners:
- block scalars with chomping and indentation indicators
- escapes and line folding in double-quoted scalars
- flow collections
- plain scalars holding `:`, `#`, `-` and `,`
- complex keys, anchors, tags, comments and document markers

Plain words are chosen so they stay strings under both 1.1 and 1.2. That way, type rules do not make disagreements.

Result: **0 crashes. 4,714 documents some parsers accept and others refuse, and 1,130 documents where parsers that all accept give different data.** The most common split is goccy/go-yaml alone accepting a document (978 times). Full table: [results/generated-20000-summary.txt](results/generated-20000-summary.txt).

## New bug: goccy/go-yaml turns bad `\x`, `\u` and `\U` escapes into wrong characters

In a double-quoted YAML string, `\x` must be followed by 2 hexadecimal digits, `\u` by 4 and `\U` by 8 (YAML 1.2.2, rules 59 to 61). goccy/go-yaml never checks that the digits are hexadecimal. It converts whatever comes next as if it were, so a typo becomes a different character with no error:

| Input | goccy/go-yaml now | Every other parser | With my fix |
|---|---|---|---|
| `k: "\x41"` | `A` | `A` | `A` |
| `k: "\x4G"` | `W` | error | error |
| `k: "\xZZ"` | `ˊ` (U+02CA) | error | error |
| `k: "a\xg1b"` | `aͱb` | error | error |
| `k: "\uZZZZ"` | `𬳊` (U+2CCCA) | error | error |
| `k: "\UZZZZZZZZ"` | `�` | error | error |
| `k: "é"`, `k: "\U0001F600"` | `é`, `😀` | same | same |

This is silent data corruption: a config file with a mistyped escape loads with a wrong value and no warning. It is the cause of about half of the 978 documents that only goccy/go-yaml accepts.

- **Where:** `scanner/scanner.go`, the escape handling in the double-quoted scanner. It passes the next 2, 4 or 8 characters straight to `hexRunesToInt`, which assumes they are hex digits.
- **Fix:** [fixes/goccy-go-yaml-hex-escape-validation.patch](fixes/goccy-go-yaml-hex-escape-validation.patch) (against main `edee2f9`, 7 April 2026). It adds an `isHexRunes` check before each conversion (`\x`, `\u`, the low half of a `\u` surrogate pair, and `\U`) and returns an error such as `invalid escaped character: \x needs two hexadecimal digits`.
- **Issue tracker:** no issue or pull request about this (searched 16 Dec 2026 for escape, hex, `\x` and unicode escape; #77 is an old, closed, different escape bug).

**Checks:**
- goccy/go-yaml's own tests (`go test ./...`, which includes its yaml-test-suite run): PASS, all packages.
- Unpatched main against main plus my fix, on 20,706 files (the 20,000 generated documents and the official suite): 486 files are now refused, 0 are newly accepted, and 0 change their data. All 486 contain a `\x`, `\u` or `\U` escape.
- Of the 978 documents that only goccy/go-yaml accepts: release 1.19.2 accepts all 978, current main 931, main with my fix 452.

## New bug: goccy/go-yaml accepts a flow mapping that starts with a comma

```yaml
{, a: 1}
{,}
```

Both are invalid: in YAML 1.2.2 a flow mapping is `{`, then entries separated by commas, then `}` (rules 140 and 141). A comma can follow an entry, never open the mapping. goccy/go-yaml reads the first as `{a: 1}` and the second as an empty mapping. Every other parser refuses both. goccy already refuses the same mistake in a flow sequence (`[, a]` gives "expected sequence element, but found ','").

- **Where:** `parser/parser.go`, `parseFlowMap`. Its sequence twin, `parseFlowSequence`, checks for a comma before the first element. The mapping version has the same `isFirst` flag but never uses it for that.
- **Fix:** [fixes/goccy-go-yaml-flow-map-leading-comma.patch](fixes/goccy-go-yaml-flow-map-leading-comma.patch), three lines: the same check, with the message "expected map element, but found ','".
- **Issue tracker:** nothing about it (searched issues and pull requests on 16 Dec 2026 for leading comma, comma flow and flow mapping).

**Checks:**
- goccy/go-yaml's own tests with both of my fixes: PASS, all packages.
- Escape fix alone against both fixes, on 20,735 files (20,000 generated, 333 suite cases and 402 suite sub-cases): 221 files are now refused, 0 newly accepted, 0 data changed. All 221 contain `{` followed by a comma. No official suite case changes.
- goccy's lone accepts drop from 452 to **232** of 978.

## Fuzzing goccy/go-yaml, and a third new bug: Marshal drops trailing spaces

The harness is in [fuzz-goccy/](fuzz-goccy/) (`./run.sh [minutes]` clones goccy main `edee2f9`, seeds Go's built-in fuzzer with the official suite and my generated files, and runs four targets). Each target records every distinct panic and keeps going, so one known crash does not hide others.

| Target | Inputs | Result |
|---|---|---|
| `Unmarshal` into an untyped value (15 min, 4 cores) | 47.1 million | One panic site only: a nil pointer in `parser.newStringNode` when `%TAG !!` is declared and a tag has no value. KNOWN: issue #987, fix proposed in pull request #988 |
| Parse to a syntax tree and print it (10 min) | 29.9 million | The same single panic site, nothing else |
| Decode, `Marshal`, decode again (10 min) | 25.2 million | About 1,700 inputs whose value changes and 700 whose `Marshal` output does not parse again. Not sorted one by one; the string test below finds the causes |
| A string written by `Marshal` must read back the same (4 min) | 9,784 failing strings | Sorted below |

Most string round-trip failures are already reported:

| Strings that change | Status |
|---|---|
| Containing a tab (`"a\tb"` reads back as `ab`; leading and trailing tabs are lost) | KNOWN: issue #940 (reading), pull requests #941, #1019 and #792 |
| Containing a carriage return | KNOWN: issue #781 |
| `"\n"`, and strings that start with line breaks | KNOWN: issues #807 and #976, pull request #968 |
| `"? x"` written as a plain value | KNOWN: pull request #983 |
| The map key `<<` (written plain, then read as a merge key) | KNOWN: issue #917, pull request #918 |
| The map key `...` (written plain, then read as a document end marker) | Not reported as far as I found. Not fixed |
| Strings with raw control characters (`\x00`, `\x07`) written unquoted, and `-` followed by `\x00` | Not reported as far as I found. Rare in real data. Not fixed |
| **A string ending in a line break whose last line ends in two or more spaces** | **NEW, fixed** (below) |

**The new bug.** `yaml.Marshal(map[string]any{"k": "a  \n"})` writes

```yaml
k: |
  a
```

which reads back as `"a\n"`. The two spaces are gone. It happens to any multi-line string that ends in a line break when its last line ends in spaces: exactly as many spaces as the indentation (2 by default) are cut, so `"y   \n"` comes back as `"y \n"`. Strings without a final line break are not affected (they are written double-quoted).

- **Where:** `ast/ast.go`, `StringNode.String` and `stringWithoutComment`. After building the literal block, the code removes the empty last element with one `TrimSuffix`, then calls a second `TrimSuffix` that removes the indentation width from the end of whatever is left. When the last line has content, that second call cuts the content's own trailing spaces.
- **Fix:** [fixes/goccy-go-yaml-literal-block-trailing-spaces.patch](fixes/goccy-go-yaml-literal-block-trailing-spaces.patch). A small helper does the second trim only when the remaining last line is empty (only spaces), which is the case it was written for. Output for every other string is byte-for-byte the same as before.
- **Issue tracker:** nothing about it (searched issues and pull requests on 16 Dec 2026 for trailing spaces, literal block trailing, spaces removed literal, whitespace lost marshal).

**Checks:**
- goccy/go-yaml's own tests: PASS. My first version also dropped the indentation trim for empty last lines; goccy's encoder test for `|+` blocks caught that, and the version kept here passes it.
- All 9,784 failing strings replayed through unpatched main and through the fix, each in three places (map value, map key, list item): 214 checks now pass (107 values, 107 list items, all strings ending in spaces plus a line break), 0 checks newly fail.

## What is left of goccy/go-yaml's 978 lone accepts

After both fixes, 232 remain. Sorted by the error eemeli/yaml gives for each (the clearest of the six refusals). None of these changes the data of a valid file; each is goccy accepting a file the standard calls invalid.

| Count | What goccy accepts | Status |
|---|---|---|
| 44 | A quoted string whose next line is less indented than its key (eemeli: "Missing closing quote"; I checked examples by hand, not all 44) | KNOWN: goccy lists `wrong-indented-multiline-quoted-scalar` among its expected suite failures |
| 19 | Tabs used as indentation | KNOWN: goccy lists two `tabs-*` suite cases as expected failures |
| 9 | A flow collection in a block that is not indented enough | KNOWN family: `wrong-indented-flow-sequence` is on goccy's list |
| 42 | `%YAML` or `%TAG` lines with the wrong number of parts (for example `%YAML # c 1.1`) | Lenient directive parsing. Not reported as far as I found (searched "directive", 16 Dec 2026) |
| 10 | A `%` directive with no `---` after it, or a plain value starting with `%` | Same family as the line above |
| 12 | The tag `!!` with nothing after it | Lenient tag parsing, not reported |
| 11 | An anchor with an empty name (`&` then a tab) | Lenient, not reported |
| 10 | Two tags on one node (`!` then a tab then `!str`) | Lenient, not reported |
| 5 | A tag with an undeclared handle (`!#!str`) | Lenient, not reported |
| 13 | A block scalar whose leading empty lines are more indented than its first text line | Lenient (YAML 1.2.2 section 8.1.1.1 makes this an error) |
| 20 | eemeli: "Unexpected scalar at node end" | UNCLEAR. In at least one example (`--- |+1` at the top level) goccy's reading looks right to me and the others may be wrong. Needs a careful reading of the spec before calling either side |
| 37 | Smaller groups of 1 to 6 files each | Not sorted |

I did not write fixes for the lenient groups. They are lower value than the two fixed bugs, because the parsed data of valid files does not change.

## New bug, fixed (second try): saphyr accepts an under-indented quoted line in a sequence entry

```yaml
- "a
b"
```

A quoted scalar in a block sequence entry is a flow node one level deeper than the entry, so each continuation line must be indented further than the `-` (YAML 1.2.2: `s-l+flow-in-block(n)` uses `n+1`, and continuation lines need `s-flow-line-prefix(n+1)`). Here `b"` is at column 0, so the document is invalid. The same mistake under a mapping key is official test QB6E, and saphyr gets QB6E right. It misses the sequence form at every depth: `- "a` / `b"`, `- - "a` / `  b"`, and `x:` / `  - "a` / `  b"`.

- **eemeli/yaml** refuses all of these, which is correct.
- **libyaml, PyYAML, ruamel.yaml, yaml.v3 and goccy** accept them too, but they also fail QB6E, so they are lax in general.
- **Issue tracker:** saphyr's past issues about this check (#57, #73, and the fix #62) are about valid files being refused, the opposite direction. This one is not reported (checked 16 Dec 2026).

**First fix attempt: FAILED.** I changed the check `column < indent` in `parser/src/scanner.rs` to `<=` in block context. That caught the bug but broke official test 565N (a valid `!!binary` value continued at column 1 under a mapping). The failed attempt is kept in [attempts/](attempts/saphyr-quoted-indent-try-FAILS-565N.patch).

**Second fix: works.** The real cause is one step earlier. For a mapping value, saphyr always adds a one-column indentation level after `:`, so the value's lines must be indented further than the key. For a sequence entry it adds that level only when the `-` is followed by a line break or a flow collection (`[`, `{`), not when it is followed by a quoted scalar. [fixes/saphyr-quoted-scalar-in-sequence-entry.patch](fixes/saphyr-quoted-scalar-in-sequence-entry.patch) adds `"` and `'` to that condition in `fetch_block_entry`, against saphyr main `9f69f42` (15 Dec 2026).

**Checks:**
- saphyr's own tests, including its 402 yaml-test-suite cases: PASS, all of them.
- Unpatched main against the fix, on 20,735 files: 145 files are now refused, 0 newly accepted, 0 data changed. No official suite case changes. eemeli/yaml also refuses all 145.
- Correctly indented quoted lines (`- "a` / ` b"`, `- - "a` / `   b"`) still load as before.

## What is not done

- The 4,714 accept/refuse splits and 1,130 data differences are not triaged. Some causes are already visible from the error messages:
  - tabs used as indentation
  - `:` right before `[` or `{` in flow collections
  - directive parsing
  - block scalars whose first lines are more indented

  Each needs a careful reading of the spec, because YAML leaves more room than TOML or URLs.
- goccy/go-yaml's remaining 232 lone accepts are sorted (table below) but not fixed.

## A harness bug I found and fixed on the way

My first YAML comparison reported 1,694 "crashes". They were my own mistake: Python's `str.splitlines()` also splits on U+2028, U+0085 and similar characters, so lines of parser output that held those characters were cut apart. I switched every comparison tool (TOML, URL, YAML) to split only on `\n`. Then I reran the TOML runs: the counts are unchanged, except for 4 value differences that came from my JavaScript decoder's old `-0` printing.

## Rerun

```sh
./run.sh                   # builds decoders, scores the official suite, generates 20,000 documents, compares
N=200000 SEED=2 ./run.sh
tools/probe.sh $'- - "a\n  b"\n'   # all seven verdicts on any document (run from work/ after run.sh)
```
