# 21. Nine URI template libraries against RFC 6570

**Question:** URI templates (RFC 6570) build API URLs from variables: `/repos/{owner}/{repo}{?page}`. GitHub's API
clients, OpenAPI tools and HTTP libraries use them. Do the libraries people use expand them the way the RFC says?

**Answer:** Only Ruby's Addressable passes all 270 cases of the official test suite, and the Rust crate iri-string
passes all but one (a choice it documents). On 20,000 generated templates every library differs somewhere. I found
**6 new bugs and fixed them with tests**: 2 in iri-string and 4 in url-template (the npm package `url-template`), one
of which is kept private until disclosure is decided. Python's `uritemplate` has three bugs that were already
reported in 2026 and are still open, and url-template two more.

## What I ran

| Library | Language | Version | Last release |
|---|---|---|---|
| uritemplate (python-hyper) | Python | 4.2.0 | June 2025 |
| uri-template | Python | 1.3.0 | June 2023 |
| url-template | JavaScript | 3.1.1 (= git main 6262e8a) | December 2023 |
| uri-templates | JavaScript | 0.2.0 | 2022 or earlier |
| uritemplate | JavaScript | 0.3.4 | 2022 or earlier |
| yosida95/uritemplate | Go | v3.0.2 | last commit April 2022 |
| jtacoma/uritemplates | Go | v1.0.0 | last commit December 2017 |
| iri-string | Rust | 0.7.16 (= git main b8d319c) | December 2026 |
| addressable | Ruby | 2.10.0 | |

**Reference** (`tools/ref.py`): the RFC 6570 syntax (section 2) and expansion (section 3 and appendix A), written
from the RFC. It passes all 270 suite cases. Three readings that the RFC leaves open are accepted both ways: the
order of an associative array's members; whether a prefix in `+` and `#` expansion counts a pct-encoded triplet in
the value as one character (section 2.4.1 says prefixes count characters "to avoid splitting ... within a
pct-encoded triplet"); and whether the name of a pair in a named explode is encoded as a literal (appendix A) or with
the operator's allowed set (the examples of section 3). Like the suite (since 2022), it allows `'` in literals,
which the RFC's grammar leaves out.

**Inputs:** the official suite [uritemplate-test](https://github.com/uri-templates/uritemplate-test) at 4171dac (270
cases, `tools/suite.py`), and 20,000 generated templates with values (`tools/gen.py`, seed 1): every operator, prefix
and explode modifiers, dotted and pct-encoded variable names, literals with reserved, non-ASCII and pct-encoded text,
values with reserved characters, `%`, partial and full pct-encodings, non-ASCII text and emoji, empty strings, empty
lists and dicts; a fifth get one edit that may make them invalid.

`tools/explain.py` names the cause of each difference: it tries each known deviation in the reference (for example
"empty list counts as defined") and reports the first that reproduces the library's output.

## Results

`results/suite-270.txt`, `results/generated-20000.txt`, `results/explained-20000.txt`.

| Library | Suite right (of 270) | Generated: wrong text | refused valid | accepted invalid |
|---|---|---|---|---|
| addressable | **270** | 662 | 596 | 571 |
| iri-string / with my patch | 269 / 269 | 101 / **5** | 3,855 (non-ASCII literals, by design) | 0 |
| uri-template (Python) | 265 | 771 | 3,678 | 801 |
| uritemplate (JS) | 259 | 1,210 | 785 | 689 |
| yosida95 (Go) | 249 | 6,198 | 108 | 2,232 |
| jtacoma (Go) | 239 (11 crashes) | 4,848 | 2,410 (2,716 crashes) | 1,980 |
| uritemplate (Python) | 236 | 4,760 | 0 | 6,084 |
| url-template | 228 | 1,769 | 19 | 6,273 |
| uri-templates (JS) | 226 | 5,846 | 19 | 6,271 |

## Every finding

**New bugs, fixed and tested (6):**

- **iri-string: a named, exploded empty item gets "=".** `{;list*}` with `["", "a"]` gives `;list=;list=a`, and
  `{;keys*}` with `{"x": ""}` gives `;x=`. Appendix A writes the name and then `ifemp`, which is empty for `;`:
  `;list;list=a` and `;x`. (For `?` and `&`, `ifemp` is `=`, so those were right.)
- **iri-string: a variable name with a pct-encoded triplet is encoded a second time** in list and associative array
  expansions, but not in string expansions: `{;%41b*}` gives `;%41b=c;%2541b=d`. Appendix A writes the name "using
  the same encoding process as for literals", which keeps the triplet.
  Patch `fixes/iri-string-named-explode-and-varnames.patch` (against git main b8d319c, the same code as 0.7.16): it
  writes `=` only before a value that is not empty and otherwise `ifemp`, and writes the name as it is in the
  template. One new test. iri-string's `tests/template.rs` with my test: 7 pass and the new one fails before, 8 of 8
  after. Generated: wrong text goes from 101 to 5. The 5 are prefixes that count a pct-encoded multi-octet character
  (`%e2%82%ac`) as one character, which is one more reading of section 2.4.1, so I do not count them.
- **url-template: a variable name with a pct-encoded triplet is encoded again** (`{?%41b}` gives `?%2541b=...`), in
  every named expansion.
- **url-template: a named, exploded empty item gets "="**, the same bug as in iri-string (`{;list*}` gives
  `;list=;list=a`).
- **url-template: the names of associative array members are encoded with the unreserved set in `+` and `#`
  expansion** (`{+keys}` with `{"a;b": "c"}` gives `a%3Bb,c`, though `;` is allowed there and stays in the value).
- **url-template: one more finding, kept private until disclosure is decided.**
  The url-template patch fixes all four and adds tests. It is in `private/` with the fourth finding.
  url-template's own tests (`node --test`): 42 pass before and 45 after, with my 3 new tests failing before. Its
  second test file (`test/uritemplate-test.js`) cannot load on Node 22, because it uses the removed
  `assert { type: 'json' }`; run with `with { type: 'json' }`, it passes 117 of 117 before and after.

**Known bugs found again (5), none fixed in a release:**

- uritemplate (Python): non-ASCII literal text is not pct-encoded (#169, pull request #153, both open). This is
  3,443 of its 4,760 wrong expansions.
- uritemplate (Python): an empty list or dict counts as defined (#164, open).
- uritemplate (Python): in `+` and `#` expansion, once a value contains one valid pct-escape, nothing else in it is
  encoded (#163, pull requests #151 and #165, all open).
- url-template: an empty list or dict counts as defined (pull request #85, open).
- url-template: prefixes count UTF-16 code units, so an emoji can be cut in half and `encodeURIComponent` throws
  "URI malformed" (pull request #87, open).

**Recorded, not counted:**

- iri-string refuses non-ASCII characters in a template's literals (3,855 generated cases and 1 suite case). It
  documents this and has a constructor that pct-encodes them first.
- Addressable returns a URI object, so a second `#` from a literal or a value in `#` expansion is re-encoded as `%23`
  when the URI is printed, and results that do not parse as a URI (`(http://...`) raise `InvalidURIError`. This is
  how it is built, not a template bug. It also accepts invalid templates (`%`, spaces, `<`) as literal text.
- Most libraries ignore a prefix on a list or dict, which RFC 6570 says does not apply to them (the suite expects an
  error), and accept invalid templates as literals.
- uri-template (Python) refuses pct-encoded variable names (`{%41b}`), counts empty lists and dicts as defined, and
  adds `=` to named, exploded empty strings. uri-templates, uritemplate (JS), yosida95 and jtacoma have many
  differences each (see `results/explained-20000.txt`). These libraries have had no release since 2023 or earlier,
  and I did not trace them one by one or search their trackers.
- uri-templates, yosida95 and jtacoma also copy non-ASCII literal text unencoded. The suite tests this only since
  July 2026 (its pull request #67).
- The JavaScript `uritemplate` 0.3.4 throws "URI malformed" on any value that contains an emoji (785 refused).
- jtacoma/uritemplates panics on 11 suite cases and 2,716 generated cases (no release since 2017).

## Limits

- One machine and one version of each runtime: Python 3.13, Node 22, Go 1.24, Rust 1.97, Ruby 3.3.
- iri-string's other tests and the iri-string-tests crate were not run: they need development dependencies
  (serde_test, criterion) that I did not install. Its `tests/template.rs` ran through `decoders/itest`.
- Values are strings, lists of strings and string-to-string dicts. Numbers and booleans are not RFC 6570 types.

## Run it

```sh
./run.sh                 # nine libraries on the suite and 20,000 generated templates
FIXED=1 ./run.sh         # also iri-string's own tests before and after my patch, and its new scores
N=2000 FIXED=1 ./run.sh  # the same on 2,000 generated templates (about 20 seconds after the first build)
```

Needs Python 3.10+, Node 22+ with npm, Go 1.24+, cargo, Ruby 3 with gem, and git.

## Upstream status

Not sent yet: the iri-string patch and the url-template patch (which waits for the disclosure decision).
