# 14. One date-parsing bug in V8, and the JavaScript libraries that inherit it

**Question.** Study 13 found that three JavaScript TOML parsers return a wrong time for `00:59:59.0300457898`
(they give .300 instead of .030). All three hand the text to JavaScript's `Date`. Where does that come from, and
which other popular libraries pass it on to their users?

## The root cause, in V8

```js
new Date("1979-05-27T00:59:59.0300457898Z").toISOString()   // "1979-05-27T00:59:59.300Z" in Node.js 22
```

The right answer is .030. V8, the JavaScript engine in Node.js, Chrome and Deno, reads the digits of a number in
`DateParser::InputReader::ReadUnsignedNumeral` (src/date/dateparser.h, main branch on 16 Dec 2026): it first skips
leading zeros, then keeps at most 9 digits (`kMaxSignificantDigits`), but records the length of the whole numeral,
zeros included. `DateParser::ReadMilliseconds` (src/date/dateparser.cc) then turns that into milliseconds by
dividing the value by a power of ten worked out from the length, and it caps the length at 9. With a leading zero and
10 or more digits, the cap removes exactly the information about the zeros: `.0300457898` is read as the value
300457898 with length 10, capped to 9, divided by 10^6, giving 300.

The ECMAScript standard only defines three fraction digits for `Date`; for anything else an engine may use its own
rules. So V8 is not breaking the standard, but the result is plainly wrong, and every library that passes a longer
fraction to `Date` inherits it. RFC 3339, ISO 8601, TOML and YAML all allow longer fractions, and Go writes up to 9
fraction digits and .NET 7, so 10 or more digits are rare, but they are valid and do occur.

A possible fix in V8 (not built or tested; building V8 is far beyond this machine): have the tokenizer report the
length as at most "leading zeros + 9", and in `ReadMilliseconds` divide by 10^(length - 3) without capping at 9
(returning 0 when the exponent passes 9). I found no report of it in a web search; V8's own tracker
(issues.chromium.org) was not searched directly.

## Which libraries pass it on

`tools/survey.mjs` gives 15 libraries the same 3,000 timestamps (seed 1): fractions of 1 to 15 digits, a third of
them starting with zeros, with `Z`, `+05:30`, `-08:00` or no offset (read in UTC). A result is right when it is the
exact instant with the fraction cut to milliseconds. Node.js 22.23.5.

| Library (version) | Wrong of 3,000 | Why |
|---|---|---|
| `new Date()` itself | 627 | the V8 bug |
| dayjs 1.11.23 | 542 | strings with `Z` or an offset go to `Date`; also `.5` read as 5 ms without an offset (its #1923) |
| joi 18.3.2 `date()` | 627 | converts strings with `new Date()` |
| zod 4.6.7 `coerce.date()` | 627 | documented as `new Date(input)`, so by design |
| yup 1.7.1 `date()` | 274 | its own parser is right for long fractions, but reads `.2` as 2 ms (known: #2339 and several open pull requests) |
| toml (toml-node) 5.0.1 | 476 of 2,280 with an offset | offset date-times go to `Date` (local ones stay strings) |
| @iarna/toml 2.2.5 | 476 of 2,280 | same; no release since 2020 |
| smol-toml 1.9.1, js-toml 2.0.2, toml-eslint-parser 1.0.3 | 627 each | fixed in study 13 |
| moment 2.31.0, luxon 3.7.2, date-fns 4.4.0, yaml 2.9.1 | 0 | they read the digits themselves |

Full output: `results/survey-released-3000.txt`.

## Fixes (3 new bugs fixed, plus one known)

| Patch | Against | What it does | Tests |
|---|---|---|---|
| `fixes/dayjs-fractional-seconds.patch` | 7e639f3 | keeps 3 fraction digits before calling `Date` (new bug); reads a fraction after a dot as a decimal fraction, `.5` = 500 ms (its #1923, open since 2022); 2 new tests | own tests 449 to 451 passed; the 46 failures under my stand-in are the same before and after (they need the time zones and test tools of its real setup) |
| `fixes/joi-long-fractions.patch` | 7cfb3ce | keeps 3 fraction digits before calling `Date`; 1 new test | date tests 20 to 21 passed under my lab/code stand-ins; the other 38 fail the same way before and after, because my stand-in compares error objects more strictly than @hapi/code |
| `fixes/toml-node-long-fractions.patch` | 088fedf | the same, in the grammar (`src/toml.pegjs`) and in the generated parser (`lib/parser.js`); 1 new test | own tests 78 to 79 passed with Node's own test runner (its Temporal tests need a polyfill I did not install) |

Each new test fails without its fix. With the three patches the survey gives 0 wrong for dayjs, joi and toml-node
(`results/survey-patched-3000.txt`). The test runners these projects use (jest, @hapi/lab) are development
dependencies, so I ran their tests through small stand-ins in `tools/standins/`; the counts above say what they
could not cover.

Not patched: zod (`coerce.date()` is documented as the `Date` constructor), yup (the short-fraction bug already has
several open pull requests), @iarna/toml (no release since 2020), and V8 itself.

## Limits

- Only Node.js 22 was tested. Chrome and Deno use V8 too but were not run; Firefox and Safari use other engines.
- The survey reads local times in UTC (`TZ=UTC`).
- "Wrong" means another instant than the exact one cut to milliseconds. A library that rounds instead of cutting
  would count as wrong for some inputs; none of the libraries here did.

## Reproduce

```
./run.sh             # the survey on the released versions
FIXED=1 ./run.sh     # also: the three projects' tests before and after my patches, and the survey with them
```

Needs Node 22.7 or later with npm.

## Upstream status

Not sent yet: dayjs (one patch, two fixes), joi (one patch), toml-node (one patch), and a report to V8.
Nothing has been filed, posted or emailed.
