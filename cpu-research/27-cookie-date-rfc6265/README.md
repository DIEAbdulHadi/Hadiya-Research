# 27. Cookie-date parsing against RFC 6265

**Question:** When a browser or HTTP client reads a `Set-Cookie` with an `Expires` attribute, RFC 6265 section 5.1.1
says exactly how to turn that date string into a time: split on delimiters, take the first token that looks like a
time, a day-of-month, a month name, or a year, apply a two-digit-year rule (70-99 is 19xx, 0-69 is 20xx),
range-check, and build a UTC time. The algorithm is deliberately lenient about order and junk. Do the cookie
libraries implement it, and do they agree on when a cookie expires?

**Answer:** No new bug. tough-cookie (the cookie library behind most of the Node ecosystem) implements RFC 6265
section 5.1.1 exactly: on 20,000 generated date strings it matches the reference on every one, accepting the same
6,437 and parsing each to the same instant. Python and Go do not use this algorithm and never mis-parse a date to a
wrong instant in a way that is their fault: Go's `net/http` accepts only a few fixed layouts, and Python's
`http.cookiejar` uses its older Netscape-era parser. The one divergence worth recording is that Python reads a
two-digit year like `73` as **2073**, where RFC 6265 (and browsers) read it as **1973** — a real difference in when
a cookie expires, but Python's documented heuristic, not a bug.

## What I ran

| Parser | Version | What it is |
|---|---|---|
| tough-cookie `parseDate` | 6.1.1 | the RFC 6265 section 5.1.1 algorithm |
| Python `http.cookiejar.http2time` | 3.13.18 | the stdlib cookie jar's own HTTP-date parser (Netscape / RFC 2965 era) |
| Go `net/http` Set-Cookie `Expires` | Go 1.24.7 | a small fixed set of time layouts |

**Reference** (`tools/ref.py`): RFC 6265 section 5.1.1, returning a UTC timestamp or failure. It splits on the RFC's
delimiter bytes, fills the first matching time / day-of-month / month / year token, applies the two-digit-year rule,
range-checks (day 1-31, year >= 1601, hour <= 23, minute and second <= 59) and builds the UTC time, failing a
day-of-month that has no calendar date (such as 31 Feb).

**Inputs:** 20,000 generated cookie-date strings (`tools/gen.py`, seed 1): valid dates in many layouts and
delimiters, one- and two-digit time fields, two- and four-digit years, trailing non-digits on numbers (`09th`),
reordered and extra tokens, out-of-range fields, leap-second `:60`, and missing components.

## Results

`results/run-N20000.txt`.

| Parser | accepts | both accept (with reference) | parsed to a different instant |
|---|---|---|---|
| tough-cookie | 6,437 | 6,437 | **0** |
| Python `http2time` | 173 | 131 | 7 |
| Go `net/http` | 0 | 0 | 0 |

## Every finding

**New bugs: none.**

- **tough-cookie** is a faithful RFC 6265 section 5.1.1 implementation: it accepts exactly the strings the reference
  accepts and parses every one to the same instant, including the quirks the algorithm is meant to handle (junk
  tokens, reordered fields, trailing non-digits, two-digit years, `31 Feb` rejected, leap-second `:60` rejected).
  Across 20,000 inputs there was not one difference. This is the implementation browsers and the reference agree
  with, so it validates the reference as much as the reference validates it.

**Recorded divergences (not bugs):**

- **Python `http.cookiejar.http2time`** reads a two-digit year by a different rule: `73` becomes 2073, where RFC 6265
  and browsers make it 1973. On the six both-accepted cases that differ by about a century this is the cause (the
  seventh is a malformed string both parsers read loosely in different ways). `http.cookiejar` is Python's
  Netscape/RFC 2965 jar, not an RFC 6265 parser, and its two-digit-year window is a documented heuristic; but the
  effect is real: a cookie a browser would treat as long expired, Python keeps as valid for another century. It
  accepts far fewer of the lenient RFC forms (173 of 6,437) because it expects a narrower date shape.
- **Go `net/http`** parses `Expires` with a small fixed set of layouts and rejects anything else, so it accepted
  none of the generated RFC-valid-but-oddly-delimited forms. It never mis-parsed one to a wrong instant. This is a
  deliberately strict, non-5.1.1 approach, not a fault.

## Limits

- One machine, Linux x64: Node 24 (tough-cookie 6.1.1), Python 3.13, Go 1.24.7.
- Only the `Expires` date algorithm is tested here, not the whole `Set-Cookie` attribute parse (Max-Age, Domain,
  Path, SameSite), which is a separate study if pursued.
- The reference fails a day-of-month with no calendar date (31 Feb); the RFC's abstract construction does not say to
  normalize, and tough-cookie agrees (fails it), so this choice is confirmed, not assumed.

## Run it

```sh
./run.sh                 # three parsers on 20,000 generated cookie-date strings
N=5000 SEED=2 ./run.sh   # a smaller, different sample
```

Needs Node 18+ with npm, Python 3.10+ and Go 1.21+.

## Upstream status

Nothing to send: no new bug. The Python two-digit-year divergence is recorded for the handoff, not filed.
