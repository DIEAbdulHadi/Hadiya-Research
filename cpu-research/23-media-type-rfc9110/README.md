# 23. Eleven media type parsers against RFC 9110

**Question:** Every web framework reads the `Content-Type` header. RFC 9110 section 8.3.1 says exactly how:
`type "/" subtype *( OWS ";" OWS [ parameter ] )`, where a parameter value is a token or a quoted-string, and a
quoted-pair (`\` + one character) stands for that one character. Do the parsers that Express, Flask, Django, Go and
the Rust HTTP stack use follow it?

**Answer:** No new bug. Every difference from the standard is either documented leniency, documented strictness, a
known and still-open issue, or an unmaintained library. The parser Express 5 uses (`content-type` 3.1.1) and the ones
Flask (Werkzeug) and Python's `email.policy` use are exact on every valid header; the first is lenient on invalid
ones by design. The widest real difference, shared by Go, Python's older `email` parser, Django and requests, is that
a backslash inside a quoted value is kept instead of being unescaped, which also lets a quoted value that ends in a
backslash swallow the next parameter. That is a known cross-ecosystem problem (CPython bugs.python.org/issue43910,
open since 2021; Tornado #3982; python-multipart #386; Django ticket #36833).

## What I ran

| Parser | Where it is used | Version |
|---|---|---|
| content-type `.parse` | Express 5, body-parser 2 | 3.1.1 (Sept 2026) |
| content-type `.parse` | Express 4, body-parser 1 | 1.0.5 |
| media-typer `.parse` | type-is in Express 4 | 0.3.0 |
| `mime.ParseMediaType` | Go standard library | Go 1.24.7 |
| mime `Mime::from_str` | hyper/reqwest ecosystem | 0.3.17 |
| mediatype `MediaTypeBuf` | Rust | 0.20.0 |
| `email.message.Message` (compat32) | Python standard library | 3.13.18 |
| `email.policy.default` header registry | Python standard library | 3.13.18 |
| `werkzeug.http.parse_options_header` | Flask | Werkzeug 3.1.9 |
| `django.utils.http.parse_header_parameters` | Django | 6.1.4 |
| requests `_parse_content_type_header` | requests (response encoding) | 2.34.2 |

**Reference** (`tools/ref.py`): the media-type grammar of RFC 9110 (section 8.3.1), with token (5.6.2),
quoted-string and quoted-pair (5.6.4), parameters (5.6.6) and OWS (5.6.3). Type, subtype and parameter names are
lowercased; values are returned unquoted with quoted-pairs resolved. There is no official RFC 9110 media-type test
suite, so the reference is validated by agreement: on 30,000 generated strings, Werkzeug, Python's `email.policy` and
Express's content-type 3.1.1 each agree with it on **every** valid case they accept (20,223, 17,536 and 20,223; zero
disagreements).

**Inputs:** 30,000 generated strings (`tools/gen.py`, seed 1), about two thirds valid: token and quoted values with
every qdtext and quoted-pair kind, OWS around `;`, empty parameters (`;;` and trailing `;`), mixed case, obs-text
(0x80-0xFF), and non-Latin-1 characters; the rest with one edit (space around `=`, a missing quote, a control
character, a comma, an empty value) that may break them.

`tools/explain.py` names the cause of each difference by trying known readings one at a time (backslash kept unless
before a tspecial; quoted-pair not unescaped; empty parameter reported as the name `""`; refuses OWS tabs, empty
parameters, leading/trailing whitespace, whitespace before `;`, obs-text, or names not starting with a letter or
digit) and reporting the first that reproduces the library's output.

## Results

`results/scores-30000.txt`, `results/explained-30000.txt`, `results/run-N30000.txt`. Valid cases with a repeated
parameter name (RFC 9110 leaves the choice of which wins to the recipient) or a name containing `*` (RFC 2231 /
RFC 8187 extended parameters, which several of these parsers read by those rules) are not scored: 20,223 valid,
6,362 invalid, 2,904 duplicate-name and 511 extended out of 30,000.

| Parser | valid: right / wrong / refused | invalid: accepted / refused |
|---|---|---|
| content-type 3.1.1 (Express 5) | 20,223 / 0 / 0 | 6,362 / 0 |
| Werkzeug (Flask) | 20,223 / 0 / 0 | 6,088 / 274 |
| email.policy.default | 17,536 / 0 / 2,687 | 1,167 / 5,195 |
| email.message (compat32) | 10,482 / 9,741 / 0 | 5,848 / 514 |
| Django | 13,764 / 6,459 / 0 | 6,052 / 310 |
| requests | 12,298 / 7,925 / 0 | 6,088 / 274 |
| Go mime.ParseMediaType | 12,714 / 5,732 / 1,777 | 828 / 5,534 |
| content-type 1.0.5 (Express 4) | 6,695 / 0 / 13,528 | 74 / 6,288 |
| media-typer 0.3.0 | 1,885 / 9 / 18,329 | 29 / 6,333 |
| rust mediatype 0.20.0 | 5,419 / 0 / 14,804 | 49 / 6,313 |
| rust mime 0.3.17 | 834 / 223 / 19,166 | 3 / 6,359 |

## Every finding

**New bugs: none.**

**Exact on valid input (3):** content-type 3.1.1 (Express 5), Werkzeug and `email.policy.default` return the right
type, subtype and parameter values for every valid header. content-type 3.1.1 accepts invalid headers too; its README
says so ("The parser is lenient and does not validate or throw on malformed input"), and it never mis-reads a valid
one. `email.policy` refuses `;;` and a trailing `;` (an empty parameter, which RFC 9110 allows) but is otherwise
exact.

**Known or documented behaviour, counted as differences (not new):**

- **Backslash kept, not unescaped** (Go, requests, Python `email` compat32, Django). RFC 9110 5.6.4 says a recipient
  must treat a quoted-pair as the octet after the backslash. These keep the backslash (`"\k"` stays `\k`). A side
  effect: a quoted value ending in a backslash (`name="a\"`) runs into the next parameter, so `name="a\"; filename="x"`
  is read as one parameter `name` with value `a"; filename="x`. This is the long-known escaped-quote family:
  CPython bugs.python.org/issue43910 and github issue #88076 (open since 2021, pull request #25519 unmerged); Tornado
  #3982; python-multipart #386; Django ticket #36833 and pull request #22032 (`split_header_value`, open). Django's
  `parse_header_parameters` now calls Python's `email` parser (after CVE-2026-84429 simplified it), so it inherits the
  behaviour. 4,000-9,700 of the valid cases per parser.
- **Go, Python `email` compat32: an empty parameter reported or refused.** Go refuses `;;` and a trailing `;` (1,777
  cases). compat32 reports it as a parameter with the empty name `""` (3,282 cases). RFC 9110 allows the empty
  parameter; neither is a value error.
- **rust mime 0.3.17 lowercases parameter values** (`charset=UTF-8` becomes `utf-8`) and keeps the backslash, and
  refuses any OWS tab, leading/trailing space, or space before `;`. It is a known limitation of a crate whose last
  release was 0.3.17 in 2023; 223 "wrong" (value case) and 19,166 refused.
- **content-type 1.0.5, media-typer 0.3.0, rust mediatype 0.20.0 are strict:** they refuse OWS tabs, empty parameters,
  and (media-typer, mediatype) a type or subtype that does not start with a letter or digit (RFC 6838 restricted
  names, stricter than RFC 9110's token). All documented or by construction. media-typer also drops an empty suffix
  (`image/1C+` becomes `image/1c`), 9 cases.
- **requests** is a regex that strips quotes and surrounding spaces and never unescapes; it is not a conformance
  parser and is used only to find a response's charset.

**Recorded, not counted:** RFC 2231 / RFC 8187 extended parameters (`name*=UTF-8''...` and `name*0=`) are read by
Go, Werkzeug, Django and Python's `email` by those rules, so a plain RFC 9110 reading of a `*` name does not apply;
511 such cases are set aside. Duplicate parameter names (2,904) are set aside because RFC 9110 does not say which
wins.

## Limits

- One machine, Linux x64: Node 24, Go 1.24.7, Rust 1.97 (mime 0.3.17, mediatype 0.20.0), Python 3.13.18, Werkzeug
  3.1.9, Django 6.1.4, requests 2.34.2.
- There is no official RFC 9110 media-type conformance suite; the reference is validated only by three independent
  parsers agreeing with it on every valid case, not by an outside oracle.
- Values are compared after unquoting. RFC 2231 continuations and extended parameters, and duplicate names, are out
  of scope.
- The escaped-quote family is security-relevant (a smuggled `filename` in multipart) but fully known and public, so I
  did not write it up privately or build an exploit; it is recorded here with its issue numbers.

## Run it

```sh
./run.sh                 # eleven parsers on 30,000 generated strings, with each difference named
N=5000 SEED=2 ./run.sh   # a smaller, different sample
```

Needs Node 18+ with npm, Go 1.21+, cargo, Python 3.10+ with venv, and git.

## Upstream status

Nothing to send: no new bug.
