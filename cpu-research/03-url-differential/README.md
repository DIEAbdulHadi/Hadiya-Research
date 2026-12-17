# 03. Four URL parsers against the URL Standard

**Question.** Browsers, servers and tools all parse URLs. When two parsers read the same link differently, a check done with one can be fooled by the other. Do the main parsers that implement the WHATWG URL Standard agree with its reference implementation on inputs beyond the official tests?

**Date:** 16 December 2026. **Machine:** 4 CPU cores. No GPU.

## The parsers

| Parser | Version | Role here |
|---|---|---|
| [whatwg-url](https://github.com/jsdom/whatwg-url) | 17.3.2 | the reference implementation, kept by the people who write the Standard |
| [Ada](https://github.com/ada-url/ada) (through the `ada-url` Python package) | 4.1.1 | the fast C++ parser in Node.js, current release |
| Node.js built-in `URL` | Node 22.23.5, Ada 2.9.2 | what Node 22 (an LTS release) actually ships |
| [rust-url](https://github.com/servo/rust-url) (`url` crate) | 2.5.9 and `main` at `270d956` (14 Dec 2026) | the URL parser of the Rust ecosystem, from Servo |

## Method

Every parser reads each `(input, base)` pair and returns the nine WHATWG parts: href, protocol, username, password, hostname, port, pathname, search and hash, or a failure. [tools/diffurl.py](tools/diffurl.py) compares each parser with the reference.

Inputs:
- the 987 official web-platform-tests URL cases
- 100,000 mutations of them from [tools/gen.py](tools/gen.py), which splices in the pieces the Standard treats specially: backslashes, `%2e` dots, `@` signs, Windows drive letters, IPv4 and IPv6 forms, tabs and newlines, full-width and IDNA characters, and odd ports and schemes

## Results

| Parser | Official cases differing from reference (of 987) | Generated cases differing (of 100,000) |
|---|---|---|
| Ada 4.1.1 (current) | **0** | **0** |
| Node 22 built-in (Ada 2.9.2) | 15 | 1,219 |
| rust-url 2.5.9 (release) | 59 | 1,966 |
| rust-url `main` | 57 | 1,931 |
| rust-url `main` + my fix | 57 | 1,927 |

**Ada (current) matches the reference on every one of the 100,987 cases.** That is a clean pass and a real result in itself.

**Node 22's URL differs from the Standard in 1,234 of the 100,987 cases**, because it ships the older Ada 2.9.2:
- 837 keep spaces at the end of an opaque path, which the Standard now encodes
- 259 reject `xn--` hostnames the Standard now accepts
- 135 accept inputs the Standard now rejects

All of these are already fixed in current Ada, so they are not new bugs. They do mean that a program on Node 22 can read a URL differently from a current browser.

**rust-url's differences** come mostly from issues its maintainers already know about:
- `file:` URLs drop empty path segments, so `file://h//a` becomes `file://h/a` (expected-failures list, issues #1160 and #1101)
- a relative reference starting `///` is refused (issue #1164)
- backslashes are treated as path separators in non-special URLs
- Windows drive letters written `C|`, already fixed on `main` but not yet released

## Bug found independently: rust-url accepts an empty host after an `@` at the end of the input

**Correction, 17 December 2026:** someone else got here first. An open pull request in rust-url, [#1194](https://github.com/servo/rust-url/pull/1194) (7 December 2026, by another contributor), already reports and fixes this same bug. My 16 December check searched the issue tracker but not open pull requests, so it missed it. The finding and fix below stand as an independent confirmation, not a new bug, and it is no longer counted as one.


```
sc://@        -> rust-url: sc://      Standard: failure
sc://:@       -> rust-url: sc://      Standard: failure
foo://@\0     -> rust-url: foo://     Standard: failure
```

The Standard says that if an `@` was seen and the host after it is empty, parsing fails. That holds when the host ends at `/`, `?`, `#` or the end of the input. rust-url handles the first three but not the end of the input, so it accepts these URLs and silently throws the `@` part away. The official tests only have `sc://@/`, which rust-url gets right, so they never catch it. No issue in rust-url's tracker covered it on 16 Dec 2026, but an open pull request did (see the correction above).

**Root cause** (`url/src/parser.rs`, `parse_userinfo`): the code quotes the Standard ("c is the EOF code point, U+002F ...") but only tests `/`, `?`, `#` and `\` when a character exists. It skips the EOF case. It also checks only when the userinfo is empty, so `sc://:@` slips through by another path.

**Fix:** [fixes/rust-url-empty-host-after-at-sign.patch](fixes/rust-url-empty-host-after-at-sign.patch), against `main` at `270d956`. After the last `@`, the parser now fails if the host is empty in any of the four cases.

**Checks:**
- rust-url's own tests pass (`cargo test`: unit tests, the web-platform-tests harness and its expected-failure list).
- On all 100,987 cases, exactly 4 results change, and all 4 now match the reference.

Severity is low: it is a validation gap, not a way to reach a different host.

## Limits and dead ends

- Python's own `urllib.parse` and Go's `net/url` follow RFC 3986, not the WHATWG Standard, so differences there are by design. I left them out.
- Lone UTF-16 surrogates in inputs were taken out of the generator, because Rust strings cannot hold them. The official cases that contain them still ran.
- rust-url's known differences were sorted by matching them to its expected-failures file and open issues. A few of the 1,927 remaining differences may hide another bug inside a known family. Separating those is the next step for this study.

## Rerun

```sh
./run.sh                  # builds the decoders, fetches the official cases, generates 100,000 mutations, compares
N=500000 SEED=2 ./run.sh
```

Needs cargo, Node with npm, and Python with pip.

## Upstream status

The fix has not been sent to rust-url yet.
