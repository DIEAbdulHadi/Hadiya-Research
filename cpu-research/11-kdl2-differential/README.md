# 11. KDL 2.0 parsers in five languages

**Question.** KDL is a document language for configuration and data (Zellij, Niri, Pop!_OS's
scheduler and others use it). Version 2.0.0 was finalised in December 2024. Do the parsers that
claim 2.0 read the same document the same way, and where they differ, who is right?

**Libraries.** kdl 6.7.1 (Rust, kdl-rs, the project's own), kdl-py 1.5.2 and ckdl 1.0 (Python; ckdl
wraps a C parser), kdljs 0.3.1 (the project's own JavaScript parser) and @bgotink/kdl 0.4.2
(JavaScript), gokdl2 v0.7.1 and its main branch (Go), and kdl 2.2.0 (Ruby, kdl-rb). Java's kdl4j is
missing: I could not reach Maven Central's search from my machine.

**Method.**
1. Score each library on the official suite (kdl-org/kdl at 89c1087, 338 tests, 95 of them must
   fail). Each decoder turns a document into the same JSON model (`decoders/`), and a valid test
   passes when the input reads the same as its `expected_kdl` file. Numbers are compared as doubles,
   because the spec leaves number representation to each implementation.
2. Generate 40,000 documents (`tools/gen.py`): every KDL whitespace and newline character,
   identifiers next to numbers and keywords, escapes, multi-line and raw strings with dedent, number
   syntax, type annotations, `/-`, line continuations and comments, with one small random change in
   about a quarter of them.
3. Compare all seven document by document (`tools/diffkdl.py`), shrink each difference
   (`tools/minimize.py`, `tools/cases.py`), check it against the spec text and the library's tracker.
4. Fix what is clear and check the fix on the suite, the 40,000 documents and the project's own
   tests where they run without installing its development tools.

## Results

### Official suite (338 tests)

| Library | Score |
|---|---|
| kdl-py, kdljs, @bgotink/kdl, gokdl2, kdl-rb | 338 |
| kdl-rs | 333 |
| ckdl | 332 |

Every failure is already known or under debate in the spec: kdl-rs's five are its open issue #146;
ckdl's are vertical tab (its issue #12), three tests for `/-` without a space before it (the spec
issue kdl-org/kdl#573 proposes going back on that rule), `foo123{bar}` (kdl-org/kdl#511 asks whether
that test is right) and `\u{0012345}` accepted (seven hex digits; not reported). My fixes change no
score. Lists: `results/suite-89c1087-scores.txt`.

### Generated documents: who stands alone

On the 40,000 documents (main branches, before my fixes), 4,046 were accepted by some libraries and
rejected by others, and 770 were read with different values. kdl-py and @bgotink/kdl never stood
alone. After my fixes the splits fell to 1,692 and 116 (`results/generated-40000-summary.txt`).

### Bugs found and fixed: 21, of them 20 new, in four patches

**kdl-rb (Ruby): one patch, 13 bugs** (`fixes/kdl-rb-tokenizer-and-grammar-fixes.patch`)

1. **Hang.** An unclosed `/*` comment (`a /*` is enough) makes the parser loop forever, in both
   KDL 1 and 2. This was reported in 2025 as issue #29 and closed, but the commit that closed it only
   changed the version number; the fix never landed. Known, so not counted as new.
2. U+0085, U+2028 and U+2029 are newlines in KDL, but kdl-rb takes them as part of a name, so
   `n e<U+2028>x` becomes one node with the argument `e<U+2028>x` instead of two nodes. Silent.
3. `"\\u{41}"` (an escaped backslash, then `u{41}`) reads as `A`: the string is unescaped twice.
   Silent.
4. Malformed `\u` escapes (`A`, `\u{}`, `\u{zz}`, `\u{ 41}`) are kept as text instead of
   rejected.
5. A children block followed by a space or a `//` comment (`c {} // note`) is rejected.
6. A block comment touching a name or value (`n/* c */1`) is not read as whitespace.
7. Names that start with `+` (`+y`, `+.y`) are rejected.
8. Names that look like numbers (`-.5`, `-4+9`) are accepted.
9. A lone `/` is accepted as a name.
10. Trailing underscores in numbers (`1__`, `0x1__`) are rejected.
11. A backslash before spaces and then a newline (`"a\   ` newline `b"`) is rejected.
12. A backslash before CRLF is rejected.
13. A multi-line string whose only line holds text before the closing quotes is accepted.

Its own tests: 777 runs before, 791 with my 14 new tests, all passing. Without the patch the two new
tokenizer tests never finish, and with only the hang fixed all 12 new parser tests fail. On the generated documents kdl-rb now agrees with the
others on all but 1 of 40,000 (2,475 results moved to the majority, none away).

**kdljs (JavaScript): one patch, 2 bugs** (`fixes/kdljs-unicode-escapes.patch`)

14. `\u{1F600}` and every other escape above U+FFFF gives the wrong character (`String.fromCharCode`
    cuts it to 16 bits: U+F600). Silent.
15. Valid six-digit escapes such as `\u{000041}` and `\u{0F0000}` are rejected.

Its own tests: 355 before, 357 with my 2 new tests, all passing.

**gokdl2 (Go, main branch): one patch, 5 bugs** (`fixes/gokdl2-newlines-and-string-characters.patch`)

16. Newlines inside multi-line strings are kept as written (CR, CRLF) instead of becoming LF, which
    the spec requires. Silent.
17. Multi-line strings whose lines end with VT, FF, NEL, LS or PS are rejected.
18. Those newline characters are accepted literally inside ordinary quoted strings.
19. Control characters, DEL, bidirectional controls and U+FEFF are accepted inside quoted strings.
20. A backslash before one of those newlines, or before non-ASCII whitespace, is rejected.

Its own tests pass with the fix except the same 3 tests that already fail on main
(`TestKDLTestSuite/valid/blank_*_type`); my 2 new tests fail 21 times without the fix.

**kdl-rs (Rust, main branch): one patch, 1 bug** (`fixes/kdl-rs-inf-identifier.patch`)

21. `-inf` without `#` is accepted as a name. The spec forbids it; the parser checks the keyword list
    only for names that do not start with a sign. I could not run its own tests: they need
    development crates I did not install. Checked on the suite (still 333) and the 40,000 documents
    (74 results moved to the majority, none away).

Before and after: `results/before-after.txt`. The few changes away from the majority are documents
with a second error the library does not check (listed below); the fix only removed a wrong reason
for rejecting them.

### Found, not fixed

- **ckdl:** `\u{}` reads as a NUL character (silent); decimals are not always rounded to the nearest
  double (`06e72` gives 5.999999999999999e+72, `4.5662e-254` is one step off); seven-digit escapes
  are accepted. None reported. The project has had no commit since February 2026.
- **gokdl2:** values behind `/-` are not checked at all, so `/- "\q"` passes; `/- {};` is rejected.
- **kdljs:** `##"""##` is accepted as a raw string holding `"`.
- **kdl-rs, known:** `/-node;` rejected (#107), deep nesting overflows the stack (#203), some
  malformed documents take exponential time (#177), large numbers fail (#131).
- **kdl-py, a limit:** it stores the digits of a decimal as a double, so a number with more than 17
  significant digits can land one step away from the nearest double (32 documents).

### Limits of this study

- Numbers are compared as doubles; big integers and exact decimals are not tested.
- Only parsing is tested, not printing.
- kdl-rs's and the two JavaScript projects' own test tools were not installed; for kdljs and kdl-rb
  I ran their test files through small stand-ins (`decoders/js/shim`, `decoders/rb/shim`).

## Run it

```sh
./run.sh                     # released versions: build, suite scores, generate documents
FIXED=1 N=40000 ./run.sh     # also clone the four projects, apply fixes/, compare again
```

Needs cargo, Go, Node with npm, Python 3.12+ with pip, and Ruby with racc.

## Upstream status

Not sent yet: kdl-rb (one patch), kdljs (one patch), gokdl2 (one patch), kdl-rs (one patch), and the
ckdl, gokdl2 and kdljs findings above.
