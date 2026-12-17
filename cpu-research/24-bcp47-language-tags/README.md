# 24. Eight BCP 47 language-tag parsers for well-formedness

**Question:** A language tag like `zh-Hant-CN` or `en-a-bbb-x-y` follows the BCP 47 (RFC 5646) grammar. Libraries
across the stack parse and validate these. Do they agree on which tags are well-formed?

**Answer:** **One new bug, fixed with a test.** `language-tags` (npm, millions of downloads a week) accepts malformed
tags as valid: a tag with an empty subtag (a double, leading or trailing hyphen, e.g. `en--US`, `en-`, `de--1996`)
passes `.valid()` / `.check()`, and everything after the empty subtag is silently dropped. The deeper cause is that
the library does no structural check on anything after the first single-letter subtag, so a bad character there
(`en-a-k#g`) or a trailing hyphen after an extension also passes. My fix rejects every empty or non-token subtag
wherever it appears; it turns 431 of the 30,000 generated tags from "valid" to "invalid" and changes nothing that is
well-formed. The remaining malformed tags it still accepts are the dangling single-letter-subtag family already filed
as issue #22. Of the other parsers, the npm `bcp47` and the Rust `language-tags` crate match the reference on all
30,000 tags; Go and Python's `langcodes` are stricter by design.

## What I ran

| Parser | Language | Version | Well-formedness signal |
|---|---|---|---|
| language-tags | JS (npm) | 2.1.0 | `tags(t).valid()` (a registry-validity check) |
| bcp47 | JS (npm) | 1.1.2 | `parse(t)` returns an object or null |
| bcp-47 | JS (npm) | 3.0.1 | forgiving: reports no ill-formedness (shown, not scored) |
| langcodes | Python | 3.5.1 | `Language.get(t, normalize=False)` raises on malformed |
| Babel | Python | 2.19.0 | `Locale.parse` (CLDR validity, not well-formedness; not scored) |
| golang.org/x/text/language | Go | v0.45.0 | `language.Parse` (ill-formed vs ValueError) |
| language-tags | Rust | 0.3.2 | `LanguageTag::parse` (well-formedness) vs `.validate()` |

**Reference** (`tools/ref.py`): the RFC 5646 ABNF of section 2.1 (language with up to three extlang, script,
region, variants, extensions with a singleton a-w/y-z, private use, and the fixed grandfathered lists). It is the
pure grammar: duplicate singletons and duplicate variants are validity rules (sections 2.2.5-2.2.6), not
well-formedness, so they are allowed; an empty subtag, a non-token character, an overlong subtag, and a singleton or
`x` with no following subtag are not. The reference is validated by agreement: on the 30,000 generated tags, npm
`bcp47` and the Rust `language-tags` crate each match it exactly (30,000 / 30,000).

**Inputs:** 30,000 generated tags (`tools/gen.py`, seed 1), about two thirds well-formed, built from the grammar
(every subtag type, mixed case, grandfathered tags); the rest with one edit that may break them: an empty subtag
from a double/leading/trailing hyphen, a 9+ character subtag, `x` as an extension singleton, a duplicate singleton,
a stray non-alphanumeric character, whitespace, or a dangling single-letter subtag.

## Results

`results/scores-30000.txt`, `results/run-N30000-FIXED.txt`. The table counts, against the reference: tags judged the
same (`right`), malformed tags accepted, and well-formed tags rejected.

| Parser | right | accepts malformed | rejects well-formed |
|---|---|---|---|
| bcp47 (npm) | **30,000** | 0 | 0 |
| language-tags (Rust) | **30,000** | 0 | 0 |
| langcodes (Python) | 26,985 | 53 | 2,962 |
| Go x/text/language | 24,737 | 66 | 5,197 |
| language-tags (npm), before my fix | 9,506 | **482** | 20,012 |
| language-tags (npm), after my fix | 9,937 | 51 | 20,012 |

`language-tags`'s `.valid()` is a registry-validity check, so its large "rejects well-formed" count is tags with
unregistered (randomly generated) subtags, not a fault. The column that matters for the bug is "accepts malformed":
482 before, 51 after.

## Every finding

**New bug, fixed and tested (1):**

- **language-tags (npm) accepts malformed tags as valid.** `tags('en--US').valid()`, `tags('en-').valid()`,
  `tags('de--1996').valid()` and `tags('en-GB--oed').valid()` all return `true`. An empty subtag (from a double,
  leading or trailing hyphen) is read as the boundary of a single-letter / private-use sequence, so the scan that
  checks subtags stops there and everything after the empty subtag is dropped: `subtags('en--US')` returns only
  `['en']`. The same "stop at the first single-letter subtag" logic means nothing after an extension or private-use
  singleton is checked at all, so a non-token character there (`en-a-k#g`) or a trailing hyphen after an extension
  also passes. 482 of the 30,000 generated tags (431 empty-subtag, 51 bad-character). Issue #22 (open) reports the
  related single-letter case `en-Z`; the empty-subtag and bad-character cases, and the silent dropping of trailing
  subtags, are not reported.
  Patch `fixes/language-tags-reject-empty-and-malformed-subtags.patch` (against 2.1.0 = repo HEAD 494226a): a
  structural scan over every subtag rejects an empty one or one with a character outside `[A-Za-z0-9]`, wherever it
  appears, before the registry scan that stops at the first singleton. The library's own `valid()` / `invalid()`
  assertions (mirrored in `decoders/js/regression.mjs` from its `test/src/TagTest.js`) pass before and after; the
  nine empty-subtag cases fail before and pass after. Across the 30,000 tags the fix flips 431 from valid to invalid,
  every one malformed, and changes nothing that is well-formed. The 51 it still accepts are the dangling
  single-letter family of issue #22, which this fix does not target.

**Exact on well-formedness (2):** npm `bcp47` 1.1.2 and the Rust `language-tags` crate 0.3.2 match the reference on
all 30,000 tags (`parse` returns null / `Err` for every malformed tag and succeeds for every well-formed one).

**Stricter by design, counted as differences (not bugs):**

- **Go `x/text/language`** rejects 5,197 grammatically well-formed tags: `language.Parse` treats an unregistered or
  four-letter primary language as ill-formed, not merely unregistered. It also accepts 66 tags the reference rejects,
  almost all because it maps `_` to `-` (`vto-fT-6-7Nz_lIQB`).
- **Python `langcodes`** rejects 2,962 well-formed tags (`Language.get(normalize=False)` is stricter about subtag
  shape than the bare grammar) and accepts 53, again mostly by allowing `_`.

**Recorded, not scored:**

- **bcp-47 (npm) 3.0.1** is a deliberately forgiving parser: it returns a (possibly empty) schema for any input and
  reports no ill-formedness through a throw or a warning, so there is nothing to score against a well-formedness
  reference. Its README documents the forgiving behaviour.
- **Babel** `Locale.parse` is a CLDR validity-and-data check, not a grammar check; out of scope here.
- **ECMAScript `Intl.getCanonicalLocales` / `Intl.Locale`** use the Unicode BCP 47 locale identifier grammar
  (UTS 35), not RFC 5646. It throws on a valid RFC 5646 private-use tag (`x-foo`) and on grandfathered irregular
  tags (`i-klingon`, `sgn-BE-FR`), because those are not Unicode locale identifiers. That is per the ECMAScript
  spec, not a bug, so `Intl` is not compared here.

## Limits

- One machine, Linux x64: Node 24, Python 3.13 (langcodes 3.5.1, Babel 2.19.0), Go 1.24.7 (x/text v0.45.0),
  Rust 1.97 (language-tags 0.3.2).
- The reference checks well-formedness (the grammar), not validity (subtags present in the IANA registry) or
  canonical form; those depend on a registry version and are out of scope, as in the earlier `.gitignore` and git
  study.
- The reference is validated by two independent parsers agreeing on every case, not by an official suite (BCP 47 has
  no conformance test suite of the kind the JSON and TOML studies used).

## Run it

```sh
./run.sh                 # eight parsers on 30,000 generated tags
FIXED=1 ./run.sh         # also the language-tags regression test before and after my fix
N=5000 SEED=2 ./run.sh   # a smaller, different sample
```

Needs Node 18+ with npm, Python 3.10+ with venv, Go 1.21+ (the x/text dependency is vendored), cargo, and git.

## Upstream status

Not sent yet: the language-tags patch.
