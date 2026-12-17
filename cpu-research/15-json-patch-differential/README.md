# 15. Nine JSON Patch libraries against RFC 6902 and RFC 6901

**Question.** JSON Patch (RFC 6902) is how many APIs apply partial updates (`PATCH` requests, Kubernetes, editors that sync documents). Do the libraries people use apply the same patch the same way, and where they differ, who is wrong?

**Answer.** No. On 60,000 generated patches the nine libraries split 15,403 times on accept or reject and gave different documents 1,559 times. Python's `jsonpatch` and the Rust `json-patch` never stood alone. I found **6 new bugs and fixed them with tests**: 4 in fast-json-patch (the most used JavaScript library) and 2 in rfc6902. One more new bug, in json-joy's validator, has a one-line fix that I checked on the suite and the generated cases only. Everything else I traced was already reported, already fixed in a newer release, or lenient by design.

## What I tested

| Library | Language | Version | Notes |
|---|---|---|---|
| jsonpatch (python-json-patch) | Python | 1.49 (jsonpointer 3.12) | |
| fast-json-patch | JavaScript | 3.1.3 (repo a2366f1) | called with validation on |
| rfc6902 | JavaScript | 6.0.0 (repo 0f23241) | |
| json-joy | JavaScript | 18.30.0 | `applyPatch`, and again with its own `validateOperations` first |
| jsonpatch (dharmafly) | JavaScript | 3.1.0 | npm metadata last changed June 2022 |
| json-patch (bruth) | JavaScript | 0.7.0 | npm metadata last changed June 2022 |
| immutable-json-patch | JavaScript | 6.0.3 | |
| evanphx/json-patch v5 | Go | 5.9.11 | used by Kubernetes; `EnsurePathExistsOnAdd` off |
| json-patch | Rust | 6.0.0 | |

Inputs: the official [json-patch-tests](https://github.com/json-patch/json-patch-tests) suite at 2a928f9 (108 enabled cases) and 60,000 patches from `tools/gen.py` (seed 1): small documents with keys that need escaping (`a/b`, `m~n`, `~`, `""`, `-`, `01`), every operation, and about a quarter of the patches mutated (bad pointers, missing members, wrong types, moves into children).

## Official suite (108 cases)

| Library | Passed | What fails |
|---|---|---|
| python-jsonpatch, rfc6902, dharmafly, Rust json-patch | 108 | |
| fast-json-patch | 106 | leading-zero array index in `test` (KNOWN, open pull request #331) |
| json-joy | 105 | pointer without "/", `add` and `replace` without `value` (it validates in a separate step) |
| json-joy with `validateOperations` | 101 | refuses an empty patch (by design), and `replace` without `value` passes (NEW, below) |
| Go evanphx/json-patch | 102 | out-of-range index (KNOWN #222), `""` key (KNOWN #225), `test` without `value` (KNOWN #223), leading zeros |
| bruth json-patch | 101 | missing or null `path`, pointer without "/", leading zeros, copy shares objects |
| immutable-json-patch | 89 | 19 lenient acceptances (out-of-range indices, missing members, missing parents) |

## New bugs

### fast-json-patch: 4 new, fixed (the patch is in `private/fixes/`)

1. **One more `move` bug, kept in `private/` until disclosure is decided.**
2. **A validated `move` or `copy` to the root does not check `from`.** `{"op":"copy","from":"/missing","path":""}` turns the whole document into `undefined` and `validate()` reports no error. Copying from `/a/0` when `/a` is the string `"xy"` returns `"x"`.
3. **A `from` without a leading "/" is ignored.** `{"op":"move","from":"a","path":"/b"}` passes validation and does nothing.
4. **Invalid `~` escapes are accepted under validation.** RFC 6901 allows only `~0` and `~1`; `/~`, `/a~2` and `/m~n` pass.

The patch checks `from` on validated root moves and copies, refuses a `from` that is not empty and does not start with "/", and refuses `~` not followed by `0` or `1` in validated pointers. It changes `src/` and the built `commonjs/` and `module/` files that the tests import, and adds 22 tests.

- Own tests (through my jasmine stand-in): 290 of 290 before, 312 of 312 after. My 22 new tests fail 17 times on the released code.
- Generated patches: the 106 crashes are gone, and fast-json-patch stands alone accepting 209 times instead of 337. Against Python and Rust only, the disagreements drop from 1,446 to 746.
- Official suite: 106 before and after (the two leading-zero cases are #331).
- What still differs: documents that are not objects or arrays (KNOWN, issue #340 and open pull request #341), leading-zero and empty array indices (KNOWN, #331), its own `_get` operation (by design), `remove` of the whole document (it gives `null`; Python refuses; the RFC does not settle it).

### rfc6902: 2 new, fixed (`fixes/rfc6902-test-value-and-escapes.patch`)

5. **`test` without `value` passes when the location is missing**, because both sides are `undefined`. RFC 6902 section 4.6 requires `value`. Its own spec data already expects a `test` without `value` to fail, so the fix makes it fail every time.
6. **Invalid `~` escapes are accepted.** `/~2` is read as the key `~2`. The fix makes `Pointer.fromJSON` refuse them as it refuses a pointer without "/".

- Own tests (through my ava stand-in): 331 of 333 before, 333 of 335 after with my 2 new tests. The same 2 fail before and after because my stand-in's deep equality is stricter than ava's (an Invalid Date, and an array hole).
- Generated patches: rfc6902 stands alone 55 times before, 0 after. Against Python and Rust only, 585 disagreements become 137, and all 137 are `remove` of the whole document, which comes from my harness (below), not from rfc6902.

### json-joy: 1 new, fix checked only outside its own tests

7. **`validateOperations` lets `replace` through without `value`**, while it refuses `add` and `test` without one. The one-line fix (`fixes/json-joy-18.30.0-replace-needs-value.diff`, against the built 18.30.0 package) makes it pass suite case 078 (101 to 102) and changes 37 of the 60,000 generated cases, all to rejections. I did not run json-joy's own tests (a monorepo whose test runner is a development dependency I did not install), so I count this one as recorded, not as a tested fix.

## Already known or by design

| Library | What | Status |
|---|---|---|
| fast-json-patch | validation skipped for `0`, `false`, `""`; child operations on non-container roots | KNOWN: issue #340, open pull request #341 |
| fast-json-patch | leading-zero and empty array indices | KNOWN: open pull request #331 |
| Go evanphx/json-patch | `test` on the whole document without `value` panics (nil pointer) | KNOWN: open pull request #223 |
| Go evanphx/json-patch | out-of-range indices padded with nulls | KNOWN: open pull request #222 |
| Go evanphx/json-patch | `""` treated as the root, so `//` paths and `copy "" to ""` go wrong | KNOWN: open pull request #225 |
| Go evanphx/json-patch | refuses whole-document operations on numbers and strings | by design (it works on objects and arrays) |
| Rust json-patch 4.2.0 | panics on rollback of a failed move | already FIXED in 6.0.0 (#61, #64, #66). My first build pinned version 4 by mistake; 6.0.0 has 0 panics and 108 of 108 |
| json-joy | non-string `path` (`1`, `true`, `{}`) removes the whole document | by design: `applyPatch` does not validate; `validateOperations` refuses these |
| immutable-json-patch | 8,033 lone acceptances, 606 lone values | lenient: the samples I read remove missing members and accept pointers without "/" without an error. NOT TRACED one by one |
| dharmafly jsonpatch | 785 lone acceptances (for example removing `/-/0` inside a string does nothing) | NOT TRACED: no release in years |
| bruth json-patch | 248 crashes (circular results from copy), 577 lone rejections | NOT TRACED: no release in years |

## Kept private

One fast-json-patch finding, and the patch that fixes all four fast-json-patch bugs, are in `private/` until disclosure is decided.

## My mistakes and limits

- My first rfc6902 harness boxed the document under `/doc` so that whole-document operations work, which turned a pointer without "/" (`a`) into a valid one (`/doca`). That made rfc6902 look like it failed suite case 076. I fixed the harness to refuse such pointers as rfc6902 itself does; it then scores 108 of 108. The same boxing makes `remove ""` succeed in my harness, which explains the 137 remaining rfc6902 differences.
- My first Rust build used json-patch 4.2.0 instead of 6.0.0 (above).
- json-joy is compared without its validator in the nine-way table, the same way the other libraries are called (one call, no separate validation step). With `validateOperations` first, it stands alone once in 60,000 cases.
- fast-json-patch's duplex tests did not run (they import a development dependency I did not install).
- Only Node.js 22, CPython 3, Go 1.24 and Rust stable on Linux.

## Reproduce

```
./run.sh                    # suite + 60,000 generated patches, released versions
FIXED=1 N=3000 ./run.sh     # also the projects' own tests before and after my patches, and the patched rerun
```

Needs Python 3.10+, Node 22.7+ with npm, Go 1.24+ and cargo. Results of my full run are in `results/`.

## Upstream status

Not sent yet.
