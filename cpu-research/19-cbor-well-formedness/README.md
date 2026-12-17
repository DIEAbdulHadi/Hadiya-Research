# 19. Nine CBOR decoders against RFC 8949 well-formedness

**Question:** CBOR (RFC 8949) says exactly which byte sequences are well-formed, and a decoder must refuse the rest.
Do the most used decoders in Python, JavaScript, Go, Rust and Ruby do that, and do they accept every well-formed item?

**Answer:** Four decoders had bugs nobody had reported, and I fixed and tested all four:

| Library | Bug | Fixed by |
|---|---|---|
| minicbor (Rust) 2.3.1 and main | `Decoder::skip` accepts a break byte where none may stand, and two-byte simple values below 32. It accepts 11 of the 92 not-well-formed examples in RFC 8949 appendix F and 310 of my mutated items. | `fixes/minicbor-skip-well-formed.patch` |
| cbor gem (Ruby) 0.6.2.2 and main | Accepts indefinite-length string chunks that are themselves indefinite, and two-byte simple values below 32. 6 of the 92 appendix F examples, 24 mutated items. | `fixes/cbor-ruby-well-formed.patch` |
| cbor-x (JS) 1.6.9 and main | `f8 14` to `f8 17` decode as false, true, null and undefined, though RFC 8949 section 3.3 says a simple value below 32 must use the one-byte form. 3 mutated items. | `fixes/cbor-x-two-byte-simple-values.patch` |
| cbor (JS, node-cbor) 11.0.1 and main | Refuses every tag number of 2^31 or more ("Tag must be a positive integer: 2147483648", "Invalid tag type (bigint)"), though a tag number can be any unsigned 64-bit integer, and cannot encode one either. 7,060 of my 50,000 well-formed items are refused for this alone. | `fixes/node-cbor-64-bit-tag-numbers.patch` |

The other five decoders had no new bug. What they get wrong is already reported, or is a choice the project made.

## What I ran

| Decoder | Version I tested | Also tested |
|---|---|---|
| cbor2 (Python), C extension and pure Python | 6.3.0 | |
| cbor-x (JS) | 1.6.9 | main b36f2c2 |
| cbor (JS, hildjj/node-cbor) | 11.0.1 | main ff17348 |
| cborg (JS) | 7.0.1 | |
| fxamacker/cbor (Go) | v2.10.0 | |
| ciborium (Rust) | 0.2.2 | main 00279e4 |
| minicbor (Rust), `Decoder::skip` plus a check that nothing is left over | 2.3.1 | main 3ea33ad |
| cbor gem (Ruby, cabo/cbor-ruby) | 0.6.2.2 | main a62ff82 |

Three sets of input:

1. **Test vectors, 616 cases** (`tools/vectors.py`): the 81 examples in RFC 8949 appendix A (must decode), the 92
   not-well-formed examples in appendix F.1 (must be refused), 9 text strings with invalid UTF-8, 6 items followed by
   extra bytes, and 427 truncations of the appendix A examples. The appendix A example `f8 18` (simple value 24) was
   valid under RFC 7049 and is not well-formed under RFC 8949 section 3.3, so I count it on its own as "rfc7049-only".
2. **50,000 generated well-formed items** (`tools/genitems.py`, seed 1): nested definite and indefinite arrays and
   maps, tags, indefinite strings, integers and tag numbers in every head size, floats and simple values.
3. **20,000 mutated items** (`tools/mutate.py`, seed 1): generated items with one to three random edits. My
   well-formedness check (`tools/wellformed.py`, written from the pseudocode in RFC 8949 appendix C) decides which
   are still well-formed: 4,437 are.

## Results

Full tables: `results/vectors-616.txt`, `results/items-50000.txt`, `results/mutated-20000.txt`. `-main` is the
project's git main, `-fixed` is main with my patch.

**Mutated items:**

| Decoder | Accepted though not well-formed | Refused though well-formed | Crashes |
|---|---|---|---|
| cbor2 (C and pure Python) | 3,837 | 520 | 0 |
| cbor-x / with my patch | 3 / **0** | 952 / 952 | 1,199 / 1,199 |
| cbor (node-cbor) / with my patch | 0 / 0 | 459 / **366** | 14 / 14 |
| cborg | 0 | 1,175 | 0 |
| fxamacker/cbor | 0 | 614 | 0 |
| ciborium 0.2.2 / main | 3 / 3 | 804 / 810 | 0 |
| minicbor / with my patch | 310 / **0** | 366 / 366 | 0 |
| cbor gem / with my patch | 24 / **0** | 43 / 43 | 0 |

A "crash" is an error that is not the library's own decode error: a `RangeError` in JavaScript.

**Test vectors:** fxamacker/cbor gets all 616 right. With my patches, minicbor does too, and the cbor gem gets all
but the 9 invalid UTF-8 strings.

**Generated well-formed items:** minicbor accepts all 50,000, and node-cbor does with my patch (42,940 before). The
other decoders refuse some well-formed items for reasons the RFC allows: a validity rule (cbor2 checks the content
of date tags, ciborium checks bignum tags on main), or a feature left out on purpose (see the next section).

## Every finding

**New bugs, fixed and tested (4):**

- **minicbor.** `Decoder::skip` (the version with the `alloc` feature) counted items without tracking what kind of
  container each break closes. It accepted `ff`, `81 ff`, `82 00 ff`, `a1 ff 00`, `a1 00 ff`, `9f 81 ff`,
  `9f 82 9f 81 9f 9f ff ff ff ff` and the two-byte simple values `f8 00`, `f8 01`, `f8 18`, `f8 1f`. My patch keeps
  a stack of open containers (definite counts, indefinite arrays, indefinite maps with a flag for a waiting value),
  allows a break only to close an indefinite array or map with no key waiting, counts a tag as one more item, and
  refuses `f8` with a value below 32. minicbor's unit tests: 6 of 6 pass before and after. 50,000 generated items
  are all consumed exactly, before and after. Not-well-formed vectors accepted: 11 before, 0 after. Limit: the
  `skip` without `alloc` is unchanged, and I did not run the `minicbor-tests` crate, which needs `rand` and
  `serde_cbor`, development dependencies I did not install.
- **cbor gem.** Inside an indefinite-length string it accepted any chunk, including another indefinite string
  (`5f 5f 41 00 ff ff`, `7f 7f 61 00 ff ff`), and it accepted `f8 00` to `f8 1f`. My patch to `ext/cbor/unpacker.c`
  allows only definite strings of the same major type, or the break, inside an indefinite string, and refuses a
  two-byte simple value below 32. I added two specs. Its specs through my RSpec stand-in: 171 pass and 1 fails with
  the patch; on the unpatched code 169 pass and 3 fail (my 2 new specs, and the same 1). The 1 is a gap in the
  stand-in (`should_receive`), not in the gem.
- **cbor-x.** `read()` takes the value after `f8` as the simple value with no check, so `f8 14`, `f8 15`, `f8 16`
  and `f8 17` became false, true, null and undefined. My patch throws "Invalid two-byte encoding of simple value"
  for a value below 32, and adds a test. Its tests through my mocha stand-in (all files but `test-keymap.js`, which
  needs the native `cbor-extract`): 225 pass with the patch; on the unpatched code 224 pass and my new test fails.
  2 more tests fail in the stand-in before and after, because my `deepEqual` compares prototypes and
  chai's does not.
- **node-cbor.** The `Tagged` constructor checked `(tag | 0) !== tag`, which is true for every number of 2^31 or
  more, and refused a bigint outright, and the decoder gives a bigint for tag numbers above 2^53. My patch accepts
  any non-negative safe integer and any bigint up to 2^64 - 1, and teaches the encoder to write a bigint tag number.
  I added a test that decodes and re-encodes tag numbers 2^31 - 1, 2^31, 2^32 - 1, 2^32, 2^53 - 1, 2^53 and
  2^64 - 1. Its tests through my ava and p-event stand-ins (all files but `garbage.ava.js`, which needs the `garbage`
  package), with the project's own test-vectors submodule: 100 of 100 pass with the patch; on the unpatched code my
  new test fails and the other 99 pass. Generated items accepted: 42,940 of 50,000 before, 50,000 after.

**Known bugs found again (7), none fixed in a release:**

- cbor2: `loads` accepts bytes after the item. All 3,837 of its wrong acceptances are this. Reported as #282 and
  #283; 6.3.0 has no option to refuse them.
- cbor-x: indefinite-length byte and text strings are refused (#171), and so are the valid simple values `f0` and
  `f8 ff` (#167). Both are still open.
- ciborium: chunks of an indefinite string that are themselves indefinite are accepted in 0.2.2; fixed on main by
  #176, not released.
- ciborium: two-byte simple values below 32 (`f8 14` to `f8 17`) decode as false, true and null. A pull request for
  this, #140, was closed in October 2024, and main 00279e4 still accepts them.
- ciborium: simple values without a name (`f0`, `f8 ff`) are refused, because `Value` has no variant for them. Asked
  for in #60, still open. This is why it refuses 9,763 of my generated items.
- cborg: invalid UTF-8 in text strings is accepted unless the `strictUtf8` option is on (#223).

**Recorded, not counted as bugs:**

- cbor-x throws a `RangeError` ("Offset is outside the bounds of the DataView") on 121 truncated vectors and 1,199
  mutated items instead of its own end-of-data error. It still refuses the input. The same for node-cbor on 4
  vectors and 14 mutated items with huge lengths.
- cbor-x and cborg accept 8 of the 9 invalid UTF-8 strings, and the cbor gem all 9. RFC 8949 section 5.3.1 allows a
  decoder that does not check validity; cborg has an option for it.
- cborg refuses tags it does not know, simple values, indefinite strings and non-string map keys by design (13
  appendix A examples). fxamacker/cbor refuses map keys that Go maps cannot hold. cbor-x turns maps into objects and
  refuses keys it cannot use as property names. The cbor gem raises `TypeError` on tag 1 (epoch time) with content
  that is not a number, a validity check.
- ciborium main refuses 6 more well-formed mutated items than 0.2.2: bignum tags 2 and 3 over content that is not a
  byte string. That is a validity check #176 added, and it is right.

## Limits

- I tested `decode` with default options only, and minicbor only through `skip`, not through its typed decoders.
- The stand-ins in `tools/standins` (RSpec, mocha with chai's `assert`, ava, p-event) cover only what these
  projects' tests use. The project's own runners may report slightly different counts.
- The JavaScript `cbor2` package (the successor to node-cbor) and serde_cbor, which is no longer maintained, are not
  in this study.

## Run it

```sh
./run.sh                 # build all nine decoders, make the inputs, print the three tables
FIXED=1 ./run.sh         # also clone the five projects, run their own tests before and after my patches, rerun
N=3000 FIXED=1 ./run.sh  # the same with 3,000 generated items (about a minute)
```

Needs Python 3.10+, Node 22.12+ with npm, Go 1.24+, cargo, Ruby 3 with gem and make, and git.

## Upstream status

Not sent yet: none of the four patches has been sent to its project.
