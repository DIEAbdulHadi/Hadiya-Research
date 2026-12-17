# 07. Eight RFC 3339 timestamp parsers: no new bug, many deliberate differences

**Question.** APIs, logs and databases exchange times as RFC 3339 strings such as `2024-01-01T12:00:00.5+05:30`. Do the main parsers accept the same strings, and do they compute the same instant?

**Date:** 16 December 2026. **Machine:** 4 CPU cores. No GPU. **Status:** done. **Result: no new bug.** Every difference is a documented choice, a precision or range limit of the language, or already known. No crash.

## Method

- **Reference:** my own parser written from RFC 3339 section 5.6 (grammar) and 5.7 (ranges, leap years) ([tools/ref.py](tools/ref.py)). It passes the RFC's own examples and matches Python's `datetime` on 200,000 random valid timestamps (years 1 to 9999, any offset). Choices: `T`/`t` and `Z`/`z` allowed (the RFC's note), a space separator not allowed (the RFC leaves it to agreement between applications), second 60 allowed anywhere and counted as `:59` plus one second, any number of fraction digits.
- **Parsers:**

| Parser | Language | Version |
|---|---|---|
| `time.Parse(time.RFC3339Nano)` and `Time.UnmarshalText` | Go | 1.24.7 |
| chrono `DateTime::parse_from_rfc3339` | Rust | 0.4.46 |
| time `OffsetDateTime::parse(Rfc3339)` | Rust | 0.3.55 |
| jiff `Timestamp` parsing | Rust | 1.1.1 |
| ciso8601 `parse_rfc3339` | Python (C) | 2.4.1 |
| dateutil `isoparse` | Python | 4.0.0 |
| `datetime.fromisoformat` | Python | 3.13 |

- **Cases:** [tools/gen.py](tools/gen.py) writes 200,000 timestamps around the edges (February 29, day 31, hour 24, minute 60, second 60 and 61, offsets `+24:00`, `+23:60`, `+0530`, `+05`, lowercase letters, other separators, commas, more than 9 fraction digits, years 0000 and 10000, non-ASCII digits, whitespace).

## Results ([results/200000-timestamps-by-parser.txt](results/200000-timestamps-by-parser.txt))

| Parser | Differences | What they are |
|---|---|---|
| chrono | 835 | Accepts a space instead of `T`. Allowed by the RFC's note. Otherwise exact, including leap seconds, lowercase letters and more than 9 fraction digits |
| time | 2,986 | Accepts **any** character as the separator (`2024-01-01X00:00:00Z`). A deliberate choice: a comment in its parser reads "RFC3339 allows any separator, not just `T`, not just `space`". Accepts second 60 only at 23:59:60 UTC (closer to the RFC's leap-second rule than my reference) |
| Go (both paths) | 6,704 | Accepts a one-digit hour (`T1:59:59`), a comma before the fraction, and offsets `+24:00` and `+23:60`. Refuses lowercase `t`, `z` and second 60. KNOWN: Go's strict checks exist in the source but are switched off on purpose (`TODO(https://go.dev/issue/54580): Strict parsing is disabled for now`), so `UnmarshalText` (used by `encoding/json`) behaves like `time.Parse` |
| jiff | 5,777 | Uses the wider Temporal and ISO 8601 grammar on purpose: offsets up to ±25:59, commas, `+0530`, `+05`, a space. Refuses more than 9 fraction digits (nanosecond limit) and reads second 60 as 59 (documented) |
| ciso8601 | 7,507 | Python limits: microseconds only, no year 0000, no second 60. Accepts a space. Otherwise follows RFC 3339 |
| dateutil, fromisoformat | 10,652 / 11,565 | General ISO 8601 parsers that do not claim RFC 3339: they accept missing offsets, `+0530`, commas and more |

## Mistakes I made and fixed before writing this

- My reference first used Python's `\d`, which also matches non-ASCII digits such as `٢٠٢٤`. It wrongly called those strings valid. Fixed with ASCII-only matching.
- My hand-computed check value for the RFC's 1937 example was wrong by 10 minutes. Python's `datetime` gave the right value, and so did my parser.
- My comparison script labelled `0000-02-29` as an invalid day, because Python's `calendar` module has no year 0. Year 0000 is a leap year in the proleptic Gregorian calendar, and the reference already knew that. Only the label was wrong; fixed.

## What this means

For RFC 3339 there is no single strict behaviour across languages. The same string can be valid in Rust's `time`, invalid in chrono and valid with a different instant in Go. A service that checks timestamps in one language and stores them with another should pick one parser for validation.

## Rerun

```sh
./run.sh
N=20000 SEED=2 ./run.sh
```
