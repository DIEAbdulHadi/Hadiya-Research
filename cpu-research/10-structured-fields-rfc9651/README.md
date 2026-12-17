# 10. HTTP Structured Fields (RFC 9651) libraries

**Question.** Structured Field Values are the typed syntax that new HTTP headers use (Priority,
Cache-Status, Signature, Client Hints and more). RFC 9651 (September 2024) replaced RFC 8941 and
added two types, Date (`@1659578233`) and Display String (`%"f%c3%bc"`). Do the libraries follow it,
and do they get right what the official test suite does not check?

**Libraries.** http_sfv 0.9.9 (Python, by the RFC's editor), structured-headers 2.1.1 and
structured-field-values 2.0.4 plus its main branch (JavaScript), httpsfv v1.1.2 (Go) and sfv 0.17.0 (Rust).

**Method.**
1. Score each library on the official suite (httpwg/structured-field-tests, d263143, 1,607 parsing
   tests). A test passes on the expected value, or on failure where it must or may fail. Round trip:
   the library's serialisation of what it parsed must equal the canonical form.
2. Generate 50,000 fields (`tools/gen.py`): every type, random whitespace, parameters, inner lists,
   field values split over two lines, and a small random change in about 15% of them.
3. Go and Rust both pass the whole suite, so where they agree they are the reference. Every
   difference is grouped by cause (`tools/sortdiff.py`), shrunk by hand, and checked against the
   RFC text and the library's tracker.
4. Fix what is clear, then check the fix on the suite, the 50,000 fields and, where it runs without
   installing the project's own development dependencies, the project's own tests.

## Results

### Official suite (1,607 parsing tests)

| Library | Parsing | Round trip | After my fixes |
|---|---|---|---|
| httpsfv (Go) | 1,607 | 731/731 | |
| sfv (Rust) | 1,607 | 733/733 | |
| structured-headers (JS) | 1,605 | 689/730 | 1,607 |
| http_sfv (Python) | 1,599 | 724/727 | 1,607, and 730/730 |
| structured-field-values (JS) 2.0.4 / main | 1,576 / 1,594 | 679/720 | main: 1,597 |

The 41 round-trip failures of the two JavaScript libraries are Decimals such as `1.0` that come back
as `1`: JavaScript has one number type. That is a limit of the language, not a bug.
structured-field-values describes itself as RFC 8941 plus the Date type, so it has no Display String
type; its 10 remaining failures are that. Full lists: `results/suite-d263143-scores.txt`.

### New bugs (not caught by the suite): 3, each with a tested fix

1. **structured-headers: a Date only parses at the very end of the field.** The date parser reads to
   the end of the input and fails on any non-digit, so `@1, a`, `@1;x=2` and `(@1 @2)` all fail. The
   suite only has Dates on their own. On my fields this broke 5,848 of 50,000 (every one with a Date
   that is not last). The fix stops at the first non-digit and refuses `@1.5`.
2. **structured-field-values: `@1.0` is accepted as a Date.** RFC 9651 says a Date that parses as a
   Decimal must fail. The library checks `Number.isInteger(value)`, which is true for 1.0. The suite
   only tests `@1659578233.12`.
3. **http_sfv: Dates are read in the machine's local time zone.** `datetime.fromtimestamp(value)`
   without a time zone gives a local, naive time, so `@0` reads as 05:30 on a machine at UTC+05:30. It is
   also why the minimum Date the RFC requires (0001-01-01, `@-62135596800`) fails even in UTC.

### Suite failures nobody has reported: 8, fixed

- **http_sfv**, its own test runner pins a suite from years ago, so these do not show in its CI:
  a 16-digit Integer with leading zeros is accepted when it ends the field (the length is counted one
  short); `1.` is accepted (the check compares the last character with `-` instead of `.`); `=` is
  accepted in the middle of a Byte Sequence; the Display String serialiser writes `%a` instead of
  `%0a` and leaves 0x1f and 0x7f unescaped; and an empty List or Dictionary fails to parse (its own
  runner counts that test as passed because it checks the value without checking for the error).
- **structured-headers and structured-field-values:** a Date beyond what a JavaScript Date can hold
  (`@999999999999999`) becomes "Invalid Date" and serialises as `@NaN`. The fixes make it fail
  instead, which RFC 9651 allows (it only requires years 1 to 9999).
- **structured-field-values:** non-ASCII characters are accepted in a String.

Checks: `results/before-after.txt`. http_sfv: suite 1,599 to 1,607; its own runner with the current
suite 2,300 to 2,308 of 2,308; 1,275 generated answers changed, all to the Go and Rust answer.
structured-headers: 5,760 changed, 5,666 to the Go and Rust answer, 0 away (the rest are fields where
Go and Rust disagree). structured-field-values: 583 changed, 375 to the Go and Rust answer, 1 away
(a Dictionary that now fails because of an out-of-range Date), 207 out-of-range Dates that now fail.
I could not run the two JavaScript projects' own tests without installing their development
dependencies, so I tested by making the same change in the published build.

### Go and Rust

They agree on 49,611 of 50,000 fields. All 389 disagreements are Go refusing base64 without `=`
padding, which RFC 9651 says parsers SHOULD NOT do; the suite allows it (`can_fail`).

### Other differences, not bugs

- http_sfv refuses Dates outside Python's years 1 to 9999 (allowed) and accepts extra `=` padding
  (`:eg===:`), which Go and Rust refuse.
- structured-field-values main reads a Display String as a plain JavaScript string, so
  `%"foo"` serialises back as `"foo"`.

## What went wrong along the way

- My first scoring counted the libraries that raise an error when asked to serialise an empty List
  as round-trip failures. RFC 9651 says an empty List or Dictionary is not serialised at all, so the
  scorer now accepts that.
- The Python harness runs with `TZ=UTC`, so the unfixed http_sfv is measured at its best; the
  local-time bug shows in any other time zone (I ran its own runner with `TZ=Asia/Kolkata`).

## Rerun

```sh
./run.sh               # suite scores + 50,000 generated fields
N=5000 SEED=2 ./run.sh
```

## Upstream status

None of the fixes has been sent upstream yet.
