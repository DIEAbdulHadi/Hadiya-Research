# 16. Eight CSV readers and seven CSV writers against RFC 4180

**Question.** CSV is the most common data exchange format, and every language has a parser. On files that follow RFC 4180, do they all read the same records? And does what each writer produces read back as the same table?

**Answer.** On 15,016 valid files, five readers (Python's `csv`, csv-parse, d3-dsv, csv-parser, Rust `csv`) give exactly the records the RFC grammar gives, every time. The other three differ only in ways that are documented or already reported. On the writer side I found **1 new bug and fixed it with tests**: d3-dsv writes a row of one empty field as an empty line, so 1,391 of 20,000 tables (7%) lose their last row when d3-dsv reads its own output back. One smaller papaparse writer bug is recorded without a fix.

## What I tested

| Library | Language | Version | Read | Write |
|---|---|---|---|---|
| csv (standard library) | Python | 3.13.18 | default dialect | `csv.writer` |
| papaparse | JavaScript | 5.7.2 | delimiter `,`, no typing, empty lines kept | `unparse` |
| csv-parse / csv-stringify | JavaScript | 7.0.3 / 6.9.0 | `relax_column_count` | `stringify` |
| d3-dsv | JavaScript | 3.0.2 (repo 485751b) | `csvParseRows` | `csvFormatRows` |
| csv-parser | JavaScript | 3.2.1 | `headers: false` | (no writer) |
| encoding/csv | Go | 1.24.7 | `FieldsPerRecord = -1` | `csv.Writer` |
| csv | Rust | 1.4.0 | no headers, flexible | `csv::Writer` |
| CSV | Ruby | csv gem 3.3.7 (and main 053efdf) | defaults | `CSV.generate` |

Inputs: 20,000 files from `tools/gen.py` (seed 1). 15,016 follow RFC 4180, with CRLF or LF line ends and any Unicode in fields, and quoted fields holding commas, quotes, CR, LF and CRLF; their expected records come from the grammar. 1,018 contain an empty line (which the RFC reads as a record of one empty field). 3,966 are broken on purpose (quote inside an unquoted field, unclosed quote, text after a closing quote, lone CR, and so on); those have no right answer. For the writers, 20,000 random tables from `tools/genrows.py`, written by each library and read back with a strict RFC 4180 reader that I wrote from the grammar (`tools/rfcparse.py`).

## Readers on valid files

| Library | Right | Different |
|---|---|---|
| Python csv, csv-parse, d3-dsv, csv-parser, Rust csv | 15,016 | 0 |
| papaparse | 7,569 | 7,447: every one is an extra `[""]` row after the final line break. KNOWN (issue #447, open since 2018); `skipEmptyLines` removes it |
| Go encoding/csv | 12,720 | 2,296: every one is CRLF inside a quoted field turned into LF. BY DESIGN: Go's documentation says carriage returns before a newline are removed, also inside quoted fields |
| Ruby CSV 3.3.7 | 13,691 | 1,325 (1,134 refused, 191 wrong): every one has its first line break inside a quoted field, which the automatic row separator detection takes as the row separator. KNOWN: issue #389, fixed on main by pull request #410 on 15 Dec 2026, not released yet. Ruby csv main gets all 1,325 right |

Empty lines: d3-dsv, csv-parse and papaparse read them as a record of one empty field, as the RFC grammar does (papaparse's 508 differences in this group are the same extra final row as above); Python, csv-parser and Ruby give a record with no fields; Go and Rust skip them. These are documented choices, not bugs.

Broken files: Python csv, d3-dsv, csv-parser and Rust csv accept all 3,966 (they are lenient by design); csv-parse refuses 3,481, Go 3,432, Ruby 3,627, papaparse 2,367. No reader crashed or hung on any file.

## Writers

| Library | Tables that read back the same with the strict RFC reader (of 20,000) |
|---|---|
| Python csv, csv-stringify, Go, Rust, Ruby | 20,000 |
| d3-dsv | 18,609 before my patch, 20,000 after |
| papaparse | 18,609 |

All seven writers produce valid RFC 4180. The difference is a row of one empty field (`[""]`): Python, csv-stringify, Go, Rust and Ruby write it as `""`; d3-dsv and papaparse write an empty line, which disappears when it is the last line, or the only one.

### d3-dsv: new, fixed (`fixes/d3-dsv-keep-one-empty-field-rows.patch`)

**Sent upstream:** [d3/d3-dsv#119](https://github.com/d3/d3-dsv/pull/119) (17 December 2026).

`csvFormatRows([["a"], [""]])` gives `"a\n"`, and `csvParseRows` of that gives `[["a"]]`: the row is gone. The same happens through `csvFormat` with objects: `csvParse(csvFormat([{a: 1, b: 2, c: 3}], ["d"]))` returns no rows at all, because the one record has no `d`. d3-dsv's own test suite expects exactly that output (`"d\n"`), so the bug is written into three existing tests (CSV, TSV and custom delimiter).

The patch quotes a row whose only field is empty, in all three formatters (`formatRows`/`formatRow`, `format` and `formatBody` share one helper). It changes those three expectations to `"d\n\"\""` and adds 2 tests.

- Own tests (through my vitest stand-in, with csv-spectrum stubbed out): 136 of 136 before, 138 of 138 after.
- Own write-then-read on 20,000 tables: 18,609 before, 20,000 after. The reader is unchanged: its output on the 20,000 files is identical.
- The patch changes existing output: any file d3-dsv writes with a one-column row that is empty now has `""` on that line.

### papaparse: new, recorded without a fix

`Papa.unparse([[""]])` gives `""`, and `Papa.parse("")` gives no rows (356 of 20,000 tables lose data in papaparse's own write-then-read). Other one-empty-field rows survive, because papaparse's reader adds an empty row after a final line break (the known #447 above) and its writer writes no final line break, so the two quirks cancel out. The same code area has open pull requests (#1211 on trailing newlines for empty data, #1220 and #1185 on empty rows in `unparse`), so I did not write a competing patch.

## My mistakes and limits

- csv-spectrum, one of d3-dsv's test dependencies, is replaced by a stub that supplies no files, so d3-dsv's spectrum test passes without checking anything, before and after.
- I did not test streaming (chunk boundaries) in any library; papaparse and Ruby have open streaming issues (#1132, #397).
- Only default options. Most libraries have options (`skipEmptyLines`, `LazyQuotes`, `strict`) that change the results on broken and empty-line files.
- Only Node.js 22, CPython 3.13, Go 1.24, Rust stable and Ruby 3.3 on Linux.

## Reproduce

```
./run.sh                   # readers and writers, released versions
FIXED=1 N=2000 ./run.sh    # also d3-dsv's own tests before and after my patch, and its patched writer
```

Needs Python 3.10+, Node 22.7+ with npm, Go 1.24+, cargo and Ruby 3 with gem. My full results are in `results/`.

## Upstream status

Not sent yet.
