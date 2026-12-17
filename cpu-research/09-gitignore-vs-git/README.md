# 09. .gitignore libraries against git itself

**Question.** Many tools decide what to skip by reading `.gitignore` with a library rather than
asking git: linters and formatters (eslint and prettier use the JavaScript `ignore` package),
ripgrep and fd (Rust `ignore` crate), Go tools built on go-git, Python tools on `pathspec`. When the
library and git disagree, a tool silently includes a file git would skip, or skips one git would
include. How often does that happen, and why?

**Libraries.** pathspec 1.1.1 and its main branch (74b1b13) (Python, GitIgnoreSpec); `ignore`
7.0.18 (JavaScript, with `ignorecase: false` because git on Linux is case-sensitive); go-git
v5.19.4 and its main branch (f86815a, v6) (Go); sabhiram/go-gitignore (Go, last commit 2021);
`ignore` 0.4.35 (Rust).

**Reference.** git itself: each case is written to disk as a real tree with its own `.gitignore`,
and `git check-ignore --no-index -v -n` answers for every path. I built git 2.56.1 from source for
this, because the distribution's git 2.43 still has a matching bug that 2.52 fixed (below).

**Method.** `tools/gen.py` writes random `.gitignore` files from the pattern rules (stars, `**`,
`?`, brackets, `!`, escapes, leading and trailing slashes and spaces, tabs, comments) and small
trees whose names include the same awkward characters. Every harness uses the same rule: a path
is ignored if a parent directory is ignored, otherwise if the path itself matches (last matching
pattern wins).
1. 20,000 cases with one pattern each (137,461 paths), so every disagreement points at one pattern.
2. 10,000 cases with up to 7 patterns (70,095 paths), to test how patterns combine.
3. For each multi-pattern case a library gets wrong: does one of its lines alone already go wrong?
   (`tools/explain.py`). Everything else is shrunk by hand.
4. Every cause is checked against the library's issue tracker and main branch.

## Results

### Wrong paths against git 2.56.1

| Library | One pattern (137,461 paths) | Several patterns (70,095 paths) |
|---|---|---|
| pathspec main (unreleased) | 91 | 212 |
| `ignore` (JS) 7.0.18 | 91 | 212 |
| `ignore` (Rust) 0.4.35 | 193 | 222 |
| go-git main (v6, unreleased) | 96 | 318 |
| pathspec 1.1.1 (released) | 466, and 483 whole files refused | 1,002, and 950 whole files refused |
| go-git v5.19.4 (released) | 2,789 | 4,314 |
| sabhiram/go-gitignore | 2,382 | 3,540 |

Full tables and the patterns behind each count: `results/one-pattern-20000.txt`,
`results/multi-pattern-10000.txt`. Hand-written examples across all versions:
`results/targeted-cases.txt`.

### Where git does not do what its documentation says

Most remaining differences are not library bugs. They are places where git's behaviour and git's
documentation (`Documentation/gitignore.adoc` in 2.56.1) part ways, and a library has to pick one:

1. **Bytes, not characters.** The documentation says "`?` matches any one character". Git compares
   bytes, so `?`, `[!a]` and `[^a]` never match a single non-ASCII character such as `é` (two bytes
   in UTF-8). All the libraries match characters. This is all of the 91 for pathspec main and the
   JS library.
2. **Three or more asterisks.** The documentation says "Other consecutive asterisks are considered
   regular asterisks". Git's wildmatch reads a whole segment of `***` as `**` (it skips every extra
   star). go-git main follows git (commit e8c1b34); the Rust crate follows the documentation. This
   is 186 of the Rust crate's 193.
3. **A directory under `X/**`.** `git check-ignore x` says the directory itself is not ignored,
   `git check-ignore x/` says it is, and `git status --ignored` lists the files inside but not the
   directory. go-git and sabhiram answer "ignored" for the directory. I take the `status` answer.

### git 2.43 is not a safe reference

git 2.43 and 2.56.1 disagree on 43 of the 137,461 paths, all for patterns like `a**/**`. Git 2.52.0
fixed it ("The wildmatch code had a corner case bug that mistakenly makes "foo**/bar" match with
"foobar", which has been corrected"). With git 2.43 as the judge, pathspec, the JS library and the
Rust crate each looked wrong on 37 of these paths where they are right. `results/git-2.43-vs-2.56.txt`.

### Library bugs: all already known or already fixed

- **pathspec 1.1.1** refuses a whole `.gitignore` with one trailing backslash in it (`a\`), strips
  tabs and other whitespace from the end of a pattern (git strips only spaces), and reads `***`
  differently. All of it is fixed on main in December 2026 and not released yet.
- **go-git v5.19.4:** `/**` matches nothing, `[!a]` is not a negated class, and much more; most of
  it is fixed on main (v6, not released). Still on main:
  - a later `!dir` re-includes everything inside `dir` (`*.log` then `!logs` keeps `logs/x.log`;
    git ignores it): KNOWN, go-git/go-git#2112;
  - an escaped space followed by more spaces (`a\  `) loses its escape: an open pull request
    already fixes it (go-git/go-git#2656);
  - `a\/b` does not match `a/b`.
- **Rust `ignore`:** `a\/` matches directories named `a`; git matches nothing. This is on purpose
  in the crate (comment pointing to BurntSushi/ripgrep#2236). The `***` difference is item 2 above.
- **JS `ignore`:** nothing beyond the bytes difference. Note that it is case-insensitive by
  default; with the default it is wrong on many more paths on Linux.
- **sabhiram/go-gitignore:** it turns patterns into regular expressions by text substitution, and
  it is wrong in many ways. `?` (issue #20) and unquoted regex characters such as `+` (pull
  request #26) are reported. Not in its tracker: `/**` does not match top-level files, `[!a]`
  matches `a` instead of everything else, and leading spaces are trimmed (` a` matches `a`). It
  has had no commit since 2021, and pull requests from 2024 are unmerged, so I wrote no fix.

**New bugs: none that are not already reported or fixed.** The useful outcome here is the map:
which library to trust for which pattern, and that the reference git must be 2.52 or newer.

### Multi-pattern cases

Almost every multi-pattern mistake comes from one of the single-pattern causes above: 73 of 74
for pathspec main and the JS library, 86 of 94 for the Rust crate (the rest involve `***` with
`!`), 127 of 169 for go-git main. All of the other 42 go-git cases contain a `!` line, and in 40 of them
go-git keeps files that git ignores, which is the #2112 pattern (a negated pattern that names a
parent directory re-includes the files inside it). I did not shrink the last 2.

## What went wrong along the way

- My first JS run used the library's default (case-insensitive) and looked far worse than it is.
- My first reference was the system git 2.43. Its `a**/**` bug made three correct libraries look
  wrong, until a note in go-git's history pointed at the 2.52 fix. I rebuilt everything on 2.56.1.
- My first go-git analysis called the `x/**` directory answer a bug. `git check-ignore` gives two
  answers depending on the trailing slash, so I recorded it as a difference instead.

## Rerun

```sh
./run.sh                        # builds git 2.56.1, then 20,000 + 10,000 cases
N1=2000 N2=1000 ./run.sh
GIT=/usr/local/bin/git ./run.sh # use an existing git, 2.52 or newer
```

## Upstream status

No fixes, so nothing to send. The three sabhiram differences are not reported yet.
