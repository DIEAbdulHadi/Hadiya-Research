# 17. Eight cron libraries against a brute-force reference

**Question.** Cron expressions decide when backups, billing jobs and reports run. Do the popular libraries that compute "the next run time" agree with each other and with classic cron?

**Answer.** On the 12,613 expressions where classic cron's rules leave no room for interpretation, three libraries (Python croniter and cronsim, Go gronx, Rust croner) match the reference every time. The others refuse or mistime some of them, but every difference I traced is either a documented design choice or already reported. **No new bug in this study.**

## What I tested

| Library | Language | Version |
|---|---|---|
| croniter | Python | 8.0.0 |
| cronsim | Python | 2.9 |
| cron-parser | JavaScript | 5.10.7 |
| croner | JavaScript | 11.1.0 |
| cron (kelektiv/node-cron) | JavaScript | 4.4.2 |
| robfig/cron v3 (`ParseStandard`) | Go | 3.0.1 |
| adhocore/gronx | Go | 1.20.17 |
| croner | Rust | 3.0.1 |

The reference (`tools/gen.py`) follows Vixie cron and cronie. It covers the five fields, lists, ranges, steps on `*` and on ranges, month and weekday names, and weekdays 0 to 7 (0 and 7 are Sunday). When both day fields are restricted, a day matches if either one matches. The reference finds the next three run times by walking day by day for up to 30 years. All times are UTC. I generated 20,000 cases with random start times from 2024 to 2030. The cases fall into four groups:

- **plain:** 12,613 expressions with only one possible answer.
- **star-step-day:** 5,824 with a day field like `*/2`. Vixie treats a field that starts with `*` as unrestricted, so for those it requires both day fields to match. Most libraries treat `*/2` as restricted and accept either one.
- **never:** 5 with no run time in 30 years.
- **invalid:** 1,558 that are invalid on purpose (out of range, reversed range, zero step).

## Results (`results/compare-20000.txt`)

| Library | plain right | plain refused or wrong | star-step-day like Vixie | invalid accepted |
|---|---|---|---|---|
| croniter | 12,613 | 0 | 882 of 5,824 | 360 |
| cronsim | 12,613 | 0 | 5,824 | 0 |
| gronx | 12,613 | 0 | 5,824 | 72 |
| croner (Rust) | 12,613 | 0 | 882 | 0 |
| cron (kelektiv) | 12,241 | 370 wrong, 2 refused | 1,376 | 0 |
| robfig/cron | 10,568 | 2,006 refused, 39 wrong | 1,090 | 0 |
| croner (JS) | 11,753 | 860 refused | 744 | 0 |
| cron-parser | 7,520 | 5,093 refused | 376 | 0 |

## Every difference, traced

| Library | What | Status |
|---|---|---|
| cron-parser | refuses any repeated value in a field: `7,7`, and also `4,*/4` or `0,*/15` (the 4 or 0 appears twice). All 5,093 plain refusals are this | BY DESIGN since its fix for issue #423 (pull request #445). Classic cron accepts these |
| croner (JS) | refuses a step larger than the field range (`*/9` in the weekday field). All 860 plain refusals are this | BY DESIGN: croner validates steps (pull request #488). croner for Rust accepts the same expressions |
| robfig/cron | refuses weekday 7 (Sunday). All 2,005 plain refusals of this kind | KNOWN: issue #122 (closed), open pull request #522 |
| robfig/cron | a weekday or day list that contains `*` anywhere (`0,*/1,6`) counts as unrestricted (39 wrong times, plus one refused as having no run) | KNOWN family: its "star bit" rule, open questions #471 and #448 |
| cron (kelektiv) | a day field that covers every value (`0-7`, `1-31`, `*/1` inside a list) counts as unrestricted. 341 of the 370 wrong times confirmed by my check; the other 29 use weekday names, which my check skips | KNOWN: open pull request #1070 |
| croniter, croner (Rust), cron-parser, croner (JS), cron, robfig | star-step-day expressions give the either-day answer instead of Vixie's both-days answer | BY DESIGN in each (croniter documents `day_or`; its issue #309 is closed) |
| croniter | accepts reversed ranges (`59-0`, `7-0`, `31-1`) and reads them as wrapping around | lenient: not traced further |
| gronx | accepts `7-0` in the weekday field | lenient: not traced further |
| all | no crash or hang on any of the 20,000 cases | PASS |

## Limits

- UTC only. Time zones and daylight-saving changes are where most cron bugs are (open issues in cron #1087 and #1103, cron-parser pull request #489), and I did not test them.
- Five-field expressions only. No seconds, years, `L`, `W`, `#` or `?`.
- I did not test the cron crate for Rust, because it numbers weekdays 1 to 7 (Sunday is 1) by design, which would make every weekday expression differ.

## Reproduce

```
./run.sh            # 20,000 cases
N=1000 ./run.sh     # quick run
```

Needs Python 3.10+, Node 22+ with npm, Go 1.24+ and cargo.
