# My fixes for tomlc99 (TOML 1.0 conformance)

**Library:** [cktan/tomlc99](https://github.com/cktan/tomlc99) at commit `62ce93c` (4 Nov 2026).
**Patch:** [tomlc99-toml-1.0-conformance.patch](tomlc99-toml-1.0-conformance.patch) (changes `toml.c`, `toml_json.c` and four expected-output files in `stdex/`).
**Check it yourself:** `./check.sh` (clones the library, applies the patch, runs everything below before and after).

## Result

| Test | Before | After |
|---|---|---|
| Official toml-test, TOML 1.0.0, valid documents (must parse) | 178 / 185 | **182 / 185** |
| Official toml-test, TOML 1.0.0, invalid documents (must be rejected) | 293 / 371 | **371 / 371** |
| Total | 471 / 556 (84.7%) | **553 / 556 (99.5%)** |
| tomlc99's own unit test | passes | passes |
| tomlc99's own example files | 61 of 62 match | 61 of 62 match (same one) |
| 15 minutes of sanitizer fuzzing on 4 cores (ASan + UBSan) | | no crashes |

The 3 valid documents still failing all hold the escape `\u0000`, a NUL character. tomlc99 hands strings back as C strings, which end at the first NUL, so it cannot return such a string without changing its public API. I left that alone on purpose.

The one example file that differs (`stdex/float6.toml`) differed before my patch too: it prints `-nan` as `nan`, which depends on the C library, and my patch does not touch it.

## What I changed, and why

Every change follows the TOML 1.0.0 specification. Before each fix, the library either refused a correct file or quietly handed the program a wrong value.

### Correct files that were refused

1. **Lower-case hex in `\u` and `\U` escapes.** `"\u00e9"` was refused with "expect hex char". Only `0-9A-F` was accepted. The spec allows either case. Fixed in the scanner and in the string decoder.
2. **Apostrophes inside a basic string.** `a = "it'''s"` was refused with "triple-s-quote inside string lit". Inside a `"..."` string, apostrophes are ordinary characters. This is the spec's own example, and tomlc99 kept that example in its tests with the error recorded as the expected output (`stdex/string8.toml.res`). I removed the check and updated the expected output.
3. **U+FFFE and U+FFFF.** `"\uffff"` was refused. They are valid Unicode scalar values. Code points above U+10FFFF are now refused in escapes instead. The public helper `toml_ucs_to_utf8` keeps its old behaviour, so its unit test still passes.
4. **Escaped newlines in quoted keys.** `"\n" = 1` was refused as a bad key. The spec allows any escape in a quoted key. A multi-line string used as a key is now refused, because it can never be a key.
5. **A multi-line string that ends with an escaped backslash.** `a = """C:\\temp\\"""` was refused as "unterminated". The scanner treated any backslash before the closing `"""` as escaping it, even when that backslash was itself escaped. Now it counts the run of backslashes: an odd run escapes the quote, an even run does not. **The official test suite does not cover this case, and nobody has reported it** (I searched the project's issues and pull requests on 16 Dec 2026). The same bug made the reverse mistake too: `a = """x\\"""y"""` was accepted as one string.

### Wrong files that were accepted (and returned wrong values)

6. **Integers.**
   - `0x`, `0o` and `0b` with no digits returned 0.
   - `0x_1` returned 1.
   - `+0xff` and `-0xff` were accepted, but signs are not allowed on prefixed integers.
   - `0x-1` returned -1 and `0x0x1` returned 1, because the text went straight to C's `strtoll`, which accepts its own signs and prefixes.
   - Now every character after the prefix must be a digit of that base. An underscore must sit between two digits.
   - A decimal value beyond the 64-bit range, such as `9223372036854775808`, is now an error. Before, it fell through to the float parser and came back as an approximate double.
7. **Floats.** These were accepted:
   - capitalised `Inf` and `NaN`, and `in_f`
   - underscores next to the exponent (`1e_23`, `1_e2`)
   - integer-looking values (above)

   Now a float needs a fraction or an exponent. Underscores sit only between digits, and only lower-case `inf` and `nan` count as special values.
8. **Dates and times.** `1979-13-01`, `1979-02-30`, `2023-02-29`, day 68, hour 25, minute 61, second 61 and offset `+25:00` all came back as timestamps. Now months, days (with leap years), hours, minutes, seconds (60 allowed for a leap second) and offsets are range-checked.
   - An offset now needs a full date-time and the form `Z` or `+HH:MM`, so the local time `19:32:10z` is refused.
   - A `.` before fractional seconds must have digits after it.
9. **Whole-document checks.**
   - The document must be valid UTF-8: no overlong forms, no surrogates, nothing above U+10FFFF.
   - Raw control characters are refused everywhere, comments included. The only exceptions are tab, LF, and CR when it begins a CRLF.
   - `toml_parse_file` now refuses a file with a NUL byte inside it. Before, everything after the NUL was silently dropped.
10. **Multi-line strings that end in too many quotes.** `'''6 apostrophes: ''''''` was accepted. At most two quote characters may come right before the closing three.
11. **Tables.**
    - A trailing comma in an inline table is refused.
    - A `[a.b]` header cannot add to `a` when `a` is an inline table, or a table inside a static array: both are complete once written.
    - Dotted keys cannot add to a table that a `[header]` already defined.
12. **Values are checked when the document is parsed.** tomlc99 used to store each value as raw text and check it only when the program asked for it. So `toml_parse` reported success on a document holding `a = 0x`, and the error surfaced later, or never if that key was never read. Now `toml_parse` refuses any document holding a value no getter could read.

Also: the `toml_json` tool (used by the conformance suite) printed control characters raw, which is not valid JSON. It now writes them as `\u00XX`.

## Behaviour change to know about

Fix 12 makes `toml_parse` stricter. A program that relied on tomlc99 accepting a broken value it never reads will now get an error. That is what the TOML spec requires, and it is the point of the fix, but it is the one change a maintainer will want to weigh.
