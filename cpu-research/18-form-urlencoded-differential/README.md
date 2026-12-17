# 18. Eleven form-encoded query string parsers against the WHATWG URL Standard

**Question.** Every web server and HTTP client parses `a=1&b=2` (`application/x-www-form-urlencoded`). The WHATWG URL Standard defines exactly how. Do the parsers people use follow it, especially on invalid escapes and invalid UTF-8?

**Answer.** Three parsers follow it on all 20,000 cases: whatwg-url (the standard's reference implementation), Python's `parse_qsl` and Rust's `form_urlencoded`. Node.js's own `URLSearchParams` and `querystring` corrupt the text around an escape that decodes to invalid UTF-8. For example, `😀%80` becomes `=\0�`. This is already reported (issue #67307, closed on 8 Nov 2026), but I found it still present in Node 26.15.0. Every other difference is a documented design choice. **No new bug in this study.**

## What I tested

| Parser | Language | Version |
|---|---|---|
| `URLSearchParams` and `node:querystring` | Node.js | 22.23.5 (and 26.15.0) |
| whatwg-url `URLSearchParams` | JavaScript | 17.3.2 |
| query-string | JavaScript | 10.0.1 |
| fast-querystring (used by Fastify) | JavaScript | 1.1.2 |
| qs (used by Express) | JavaScript | 6.17.2 (`depth: 0`, no arrays) |
| `urllib.parse.parse_qsl` | Python | 3.13 |
| `net/url.ParseQuery` | Go | 1.24.7 |
| `form_urlencoded` (used by rust-url and serde_urlencoded) | Rust | 1.2.3 |
| `URI.decode_www_form` | Ruby | 3.3.6 |
| `Rack::Utils.parse_query` | Ruby | rack 3.2.9 |

The reference (`tools/gen.py`) follows the standard's steps: split on `&`, skip empty parts, split at the first `=`, turn `+` into a space, percent-decode (a `%` not followed by two hex digits stays), then decode UTF-8 with U+FFFD for invalid bytes. I generated 20,000 strings with escapes, `+`, `;`, `?`, brackets, raw non-ASCII text and emoji. They fall into three groups:

- **valid:** 12,004 strings.
- **invalid-escape:** 4,019 strings with a `%` that is not followed by two hex digits.
- **invalid-utf8:** 3,977 strings whose escapes decode to invalid UTF-8, such as `%E9` or `%ED%A0%80`.

## Results (`results/compare-20000.txt`)

| Parser | valid | invalid-escape | invalid-utf8 |
|---|---|---|---|
| whatwg-url, Python, Rust form_urlencoded | 12,004 right | 4,019 right | 3,977 right |
| Node `URLSearchParams` and `querystring` | 12,004 right | 686-689 wrong | 782 wrong |
| fast-querystring | 12,004 right | 3,091 wrong | 3,977 wrong |
| qs | 804 wrong | 3,149 wrong | 3,977 wrong |
| query-string | 1,473 wrong | 443 wrong | 435 wrong |
| Rack | 400 wrong | 3,986 refused | 107 wrong |
| Go | 1,623 refused | 3,987 refused | 1,297 differ (see below) |
| Ruby `URI.decode_www_form` | 3,040 refused, 617 wrong | mixed | mixed |

## Every difference, traced

| Parser | What | Status |
|---|---|---|
| Node.js `URLSearchParams`, `querystring` | when an escape decodes to invalid UTF-8, the whole component goes through a fallback that writes each UTF-16 code unit as one byte. That drops or mangles every character above U+007F in that component: `é%FF` becomes `��`, `😀%80` becomes `=\0�`, `日本語%80` becomes `�,��`. The issue shows how this can turn harmless text into `../etc/passwd` | KNOWN: issue #67307, closed 8 Nov 2026. Still present in Node 22.23.5 and 26.15.0, which I tested. Malformed escapes like `%zz` next to non-ASCII text are handled correctly in both |
| whatwg-url, Node | the constructor drops one leading `?` | BY THE STANDARD; my harness adds one `?` to compare the parser itself |
| fast-querystring | a component with an invalid escape or invalid UTF-8 is returned undecoded | by design (it falls back to the raw text) |
| qs | skips an empty name (`=`), and leaves components with bad escapes undecoded | by design |
| query-string | trims the input and drops names that are only whitespace or `?` | by design |
| Rack | refuses invalid escapes (raises), drops some whitespace names | by design |
| Go | refuses `;` (since Go 1.17) and invalid escapes; keeps invalid UTF-8 as raw bytes. My harness replaces each run of invalid bytes with one U+FFFD, so 1,297 differ only through my conversion | documented |
| Ruby `URI.decode_www_form` | refuses non-ASCII input, and reads `&` as an empty pair | documented (ASCII-only input) |

## My mistakes and limits

- My first run passed strings that start with `?` straight to `URLSearchParams`, which strips one `?` by design. That made whatwg-url look wrong on 304 valid strings. I fixed the harness, and whatwg-url then matched every case.
- Only parsing, not serializing.
- Express's `extended` mode and qs's nesting are switched off (`depth: 0`), so bracket syntax is not tested.

## Reproduce

```
./run.sh            # 20,000 strings
N=1000 ./run.sh     # quick run
```

Needs Python 3.10+, Node 22+ with npm, Go 1.24+, cargo and Ruby 3 with gem.
