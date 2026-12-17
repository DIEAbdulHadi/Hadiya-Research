# 26. Base64 and Base64url decoders against RFC 4648

**Question:** Base64 (RFC 4648) is everywhere, and its strict form matters for security: a JWT, a data: URL or a
content hash should decode one way only. RFC 4648 section 3.5 says a canonical encoding has zero "non-alphabet bits"
in its final character; a non-canonical string like `QR==` carries the same bytes as `QQ==` but is not canonical.
Do the standard decoders agree, and do the ones that claim strictness really reject non-canonical input?

**Answer:** No new bug. Across Python, Node, Go and the Rust base64 crate, on 20,000 generated strings, **no decoder
ever produced wrong bytes, and none rejected a canonical valid encoding.** The decoders differ only in how lenient
they are about non-canonical input, exactly as each documents: Node ignores every non-alphabet character, Go ignores
newlines (even in `.Strict()` mode), Python's `validate=True` checks the alphabet but not the trailing bits, and the
Rust crate accepts non-canonical trailing bits unless you turn that off. The strict modes that promise canonical
decoding (Go `.Strict()`, Rust `decode_allow_trailing_bits(false)`) do reject non-canonical trailing bits; Rust's
strict engine matches the reference on every case.

## What I ran

| Decoder | Version | Modes |
|---|---|---|
| Python `base64.b64decode` | 3.13.18 | std and url, `validate=True` |
| Node `Buffer.from` | Node 24 | `base64`, `base64url` |
| Go `encoding/base64` | Go 1.24.7 | Std/URL, their `.Strict()`, and the Raw strict forms |
| Rust `base64` crate | 0.22.1 | standard and url; lenient and `decode_allow_trailing_bits(false)` |

**Reference** (`tools/ref.py`): a strict RFC 4648 decoder for the std (section 4) and url (section 5) alphabets. It
requires only alphabet characters and `=` padding, a length that is a multiple of four, canonical padding in the
last quantum, and zero non-alphabet bits in the final character (section 3.5). It is validated by agreement: Rust's
strict engine accepts exactly the strings it accepts and rejects exactly the strings it rejects, with identical
bytes, on all 20,000 cases.

**Inputs:** 20,000 generated strings (`tools/gen.py`, seed 1): canonical std and url encodings of random byte
strings; non-canonical encodings (nonzero trailing bits); wrong, missing or extra padding; embedded whitespace and
newlines; non-alphabet characters; and strings in the other alphabet.

## Results

`results/scores-20000.txt`. Per decoder and its alphabet: of the inputs the reference accepts (canonical), how many
it decoded to the right bytes, rejected, or decoded to **wrong bytes**; of the inputs the reference rejects
(non-canonical), how many it rejected or accepted.

| Decoder | canonical: right | rejected | WRONG BYTES | non-canonical: rejected | accepted |
|---|---|---|---|---|---|
| Rust standard-strict | 4,871 | 0 | **0** | 5,130 | **0** |
| Rust url-strict | 4,825 | 0 | **0** | 5,174 | **0** |
| Go std `.Strict()` | 4,871 | 0 | **0** | 4,724 | 406 (newlines) |
| Go url `.Strict()` | 4,825 | 0 | **0** | 4,771 | 403 (newlines) |
| Go Std / URL (non-strict) | 4,871 / 4,825 | 0 | **0** | 2,750 / 2,852 | 2,380 / 2,322 |
| Rust standard / url (lenient) | 4,871 / 4,825 | 0 | **0** | 3,156 / 3,255 | 1,974 / 1,919 |
| Python `validate=True` | 9,696 | 0 | **0** | 6,312 | 3,992 |
| Node `Buffer.from` | 9,696 | 0 | **0** | 0 | 10,304 |

## Every finding

**New bugs: none.** Every decoder gives the correct bytes for every canonical input, and none rejects a canonical
input. The whole difference between decoders is leniency about non-canonical input, and each behaves as documented.

**Documented behaviour, counted as differences (not bugs):**

- **Rust `base64` 0.22** accepts non-canonical trailing bits by default; `decode_allow_trailing_bits(false)` makes it
  reject them. With that set it matches the reference exactly (0 non-canonical accepted). Its padding mode is
  likewise configurable.
- **Go `encoding/base64`** `.Strict()` rejects non-canonical trailing bits (verified on `QR==`, `QUJ=`), but still
  ignores `\r` and `\n` anywhere in the input, in strict mode too; that is documented ("Decode ... may contain
  newlines, which are ignored"). The 406 / 403 non-canonical acceptances by the strict modes are all newline cases.
- **Python `base64.b64decode(validate=True)`** rejects non-alphabet characters but, by design, does not check the
  trailing bits, so it accepts `QR==` as `A`. Without `validate` it also discards non-alphabet characters.
- **Node `Buffer.from(s, "base64"|"base64url")`** is fully lenient: it never throws, ignores every non-alphabet
  character and does not require padding, so it "accepts" all 10,304 non-canonical inputs. It still never produced
  wrong bytes for a canonical input.

## Limits

- One machine, Linux x64: Python 3.13, Node 24, Go 1.24.7, Rust 1.97 (base64 0.22.1).
- The reference decodes; it does not test encoders. Base32 and base64 with custom alphabets or line-length limits
  (MIME) are out of scope.
- Validation is by agreement with Rust's strict engine, not an official vector suite, though the RFC's own test
  vectors (section 10) are a subset of the canonical inputs and all decode correctly.

## Run it

```sh
./run.sh                 # all decoders on 20,000 generated strings
N=5000 SEED=2 ./run.sh   # a smaller, different sample
```

Needs Node 18+, Go 1.21+, cargo, and Python 3.10+ with venv.

## Upstream status

Nothing to send: no new bug.
