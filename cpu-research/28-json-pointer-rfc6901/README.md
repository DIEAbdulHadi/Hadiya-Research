# 28. JSON Pointer (RFC 6901) across six implementations

**Question.** Given a JSON document and a JSON Pointer, do the popular pointer
libraries resolve the pointer the way RFC 6901 says, or do they disagree in a way
that returns the wrong value, fails on a valid pointer, or accepts a malformed one?

**How.** I wrote a strict RFC 6901 evaluator from the spec's grammar (`tools/ref.py`):
empty string = the whole document (any type); a non-empty pointer must start with
`/`; each reference-token is decoded by replacing `~1` with `/` first and then `~0`
with `~`; a `~` not part of `~0`/`~1` is a format error; array indices must be `0`
or `[1-9][0-9]*` (no leading zeros, no sign), `-` references the nonexistent
element after the last (an error on retrieval); descending into a scalar is an
error. The reference passes all nine RFC 6901 §5 worked examples and the escape-order,
leading-zero, dash and bad-escape edge checks.

A generator (`tools/gen.py`) builds 20,000 (document, pointer) pairs biased to the
corners: escape order (`~01`, `~10`, `~00`, `~11`), leading-zero / signed / dash
array indices, invalid escapes (`~`, `~2`, `~x`, trailing `~`), empty reference
tokens (empty-string object keys), missing leading slash, descent into scalars,
unicode and odd keys, and deep nesting. Six decoders resolve each case; a null-aware
scorer (`tools/score.py`) classifies every case as **match**, **wrong-value**
(both resolve but to different values), **over-reject** (RFC resolves, library
errors), or **over-accept** (RFC errors, library resolves). Null-aware means a
library that cannot tell "absent" from "the value is JSON `null`" (Ruby `hana`
returns `nil` for both) is counted correct when the real value is `null`.

Implementations tested (latest at the time):
- **serde_json 1.0.157** — Rust, `Value::pointer` (built in; used everywhere)
- **python jsonpointer 3.12** — Python (stefankoegl)
- **jsonpointer 5.0.1** — JS (janl/node-jsonpointer)
- **json-pointer 0.6.2** — JS (manuelstofer)
- **go-openapi/jsonpointer 1.0.4** — Go
- **hana (latest gem)** — Ruby, the pointer used by Ruby json-patch

## Result: 1 new bug, found and fixed

**janl `jsonpointer` 5.0.1 throws `Error: Invalid input object.` on the
whole-document pointer `""` when the JSON document's root is a scalar**
(string, number, or boolean). RFC 6901 §5: the empty string references the whole
document, whatever its type, and a top-level scalar is valid JSON (RFC 8259). So
`jsonpointer.get(5, "")` must return `5`; it throws. It works when the root is an
object, an array, or `null` (because `typeof null === "object"`).

- **Scope.** 601 of the 20,000 cases, all `ptr == ""` on a scalar root. serde_json,
  go-openapi, manuelstofer's json-pointer, python jsonpointer, and the reference all
  return the scalar. It bites anyone who `get(doc, "")`s a JSON value that might be a
  bare scalar.
- **Cause.** In `get`, the `if (typeof obj !== 'object') throw` guard runs **before**
  the `if (len === 1) return obj` whole-document check, so a scalar root is rejected
  before the empty-pointer case is reached.
- **Fix** (`fixes/janl-jsonpointer-empty-pointer-scalar-root.patch`, one line moved):
  do the `compilePointer` + `len === 1` whole-document return first, then the type
  guard for the descent path. After the fix all 601 resolve correctly, the other
  19,399 cases are unchanged (match 19,396 -> 19,997, zero regression across 20,000),
  and a non-empty pointer on a scalar root still throws exactly as before.
- **Upstream status.** Not sent (his call). A tracker search for the janl repo found
  no matching issue, but that search is not exhaustive.

Verify in one command:

```bash
./run.sh                 # defaults: N=20000 SEED=1
N=5000 SEED=3 ./run.sh   # a different sample
```

It regenerates the cases, runs all six decoders (installing each from its own
registry), prints the null-aware score table, and prints the janl before/after on
scalar roots. Needs python3, node+npm, go, cargo, ruby+gem.

## Everything else: no new bug (recorded in full)

| Finding | Verdict |
|---|---|
| **wrong-value: 0 across all six libraries** | No library ever resolves a valid pointer to the wrong value: escape order (`~01` -> key `~1`, not `/`), array-index parsing, and empty-token (`""`) object keys are correct everywhere. This was the main thing I was hunting; it is clean. |
| python jsonpointer 3.12 | 20,000/20,000 exact match with the strict reference. The only fully RFC-strict implementation here (it rejects a bare `~`). |
| serde_json, go-openapi, manuelstofer json-pointer, **patched** janl | Identical: 19,997 match, 0 wrong-value, 0 over-reject, 3 over-accept (the bare-`~` leniency below). |
| bare `~` (a `~` not followed by `0`/`1`), e.g. `/~` | Strict RFC = format error; serde_json, go-openapi, manuelstofer, and janl all treat the `~` literally as a key character and resolve it. This leniency is shared across almost every mainstream implementation and is by design (they special-case only `~0`/`~1`). **Not a new bug** — documented latitude; python is the strict outlier. |
| Ruby `hana`: scalar-root over-acceptance (40/20,000) | Descending a pointer into a scalar root returns the scalar (or `""`) instead of erroring, e.g. `eval("🙂", "/🙂") -> "🙂"`, `eval("s", "/") -> ""`. Only on malformed input (a pointer into a scalar); it never returns a wrong value for a valid pointer. **Recorded, not fixed** — niche gem, malformed-input latitude. Plus the same bare-`~` leniency. |
| leading-zero array index (`/01`), signed (`/+1`), dash on retrieval (`/-`) | Every library rejects these, matching the RFC. Clean. |
| missing leading slash (`foo`) | Every library rejects it (serde_json returns None, the rest error). Clean. |

**Bottom line.** JSON Pointer is a mature, well-specified format and the mainstream
libraries are solid: no library mis-resolves a valid pointer. The one real defect is
janl `jsonpointer` refusing the whole-document pointer for scalar-root documents,
now fixed and tested. The remaining disagreements are a shared, by-design leniency
toward an unescaped `~` (python is the strict exception) and a minor scalar-root
quirk in Ruby `hana`.
