# Verification status (16 Dec 2026)

A pass to make sure the repo's bug claims rest on solid, reproducible ground before
the handoff, rather than being taken on trust.

## Structural audit (all 28 studies)

- Every study folder ships a `README.md` and a one-command `run.sh`.
- 48 fix patches across the studies, none zero-byte. Spot of the ones that live in
  subfolders rather than a flat `fixes/`:
  - `01-fuzzing/fixes/tomlc99/`: `FIXES.md`, the 20 KB conformance patch, `check.sh`.
  - `20-ip-address-parsers/private/fixes/node-ip-keep-every-ipv6-group.patch`.
  - `21-uri-template-rfc6570/private/fixes/url-template-encoding-fixes.patch`
    (plus `fixes/iri-string-...patch` in the open folder).
- Totals cross-check: 81 new bugs found with a tested fix (83 before the 17 Dec correction: rust-url and one BurntSushi/toml bug were already reported by others); 17 more new bugs recorded
  without a fix; 9 clean-negative studies (06 SemVer, 07 RFC 3339, 09 .gitignore,
  17 cron, 18 form-urlencoded, 23 media-type, 25 Accept, 26 base64, 27 cookie-date).
  Nothing sent upstream (his decision).

## Functional re-runs done in THIS pass (from a clean clone / install)

- **01-fuzzing: tomlc99 conformance (the headline claim).** `fixes/tomlc99/check.sh`
  re-run from scratch (fresh clone at commit 62ce93c, patch applied, official
  `toml-test` 1.0.0 suite): **before 471/556, after 553/556** (valid 178->182,
  invalid 293->371), tomlc99's own unit test passes, 61/62 example files match (the
  one mismatch, `float6.toml`, differs before the patch too), and the five
  suite-uncovered cases flip to correct. Reproduces exactly as README/FIXES.md state.
- **28-json-pointer-rfc6901.** `run.sh` re-run from scratch (installs each library
  from its registry, builds Go/Rust): janl `jsonpointer` throws on `get(scalar, "")`
  before the fix and returns the scalar after, 0 wrong-value across six libraries,
  python-jsonpointer exact. Reproduces as README states.
- **14-v8-long-fractions.** `FIXED=1 run.sh` re-run from scratch (clones dayjs, joi
  and toml-node at the pinned commits, patches, runs their own tests before and
  after): V8's `new Date()` is itself wrong on 627/3000 long-fraction timestamps; the
  three fixes take dayjs, joi `date()` and toml-node to fully correct on the survey,
  and add passing tests without breaking any (dayjs 449->451, joi 20->21, toml-node
  78->79 of their own cases). Reproduces as README/FIXES state.

## Honest scope of this pass

The other 26 studies were each tested end to end at the time they were written, and
each ships its `run.sh` plus the before/after evidence a maintainer would need; they
were **not** re-executed in this pass (re-running all of them reinstalls many
language toolchains). To re-verify any one, run its `run.sh`: each README lists the
toolchain it needs. The two re-runs above were chosen as the highest-value checks:
the largest single claim (tomlc99) and the newest fix (study 28).
