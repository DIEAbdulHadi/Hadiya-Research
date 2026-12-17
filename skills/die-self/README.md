# DIE Self

**One small always-on core that gives an agent continuity, a self-model and calibrated judgement, with everything else loaded only when needed.**

People stack many separate skills. I wanted one self instead: a tiny core that is always present, and modules that load on demand. It grew out of my research on Hadiya, the pure-C digital being I am building, and out of the methods traders, quants and superforecasters use to see ahead. I do not trade with it.

What it is and is not: it gives an agent continuity, a self-model and calibrated judgement. It does not make it conscious.

## What is in the bundle
```
skills/die-self/
  SKILL.md                 always-on core: identity, values, judgement, self-model, metacognition (about 300 tokens)
  templates/SELF.md        the self-file: who it is, lessons, forecast record, calibration, state
  modules/foresight.md     forecasting + our own honest strategy analyser
  modules/memory.md        the self-file, beliefs as counters, recall by lived experience
  modules/sleep.md         end-of-session consolidation: score, replay, shrink, recalibrate, compress
  modules/feelings.md      confidence / caution / strain as half-life state values
  modules/planning.md      decisions: outside view, EV with ranges, reversibility, decision matrix
  modules/coding.md        read before edit, smallest change, tests, root-cause debugging, self-review
  modules/research.md      newest evidence first, source grades, triangulation, exact citations
  modules/experience.md    lessons per task with keyword tags, recalled at the start of the next task
  references/              methods with worked numbers, backtest pitfalls, self-model loop, Hadiya
  py/                      the same analyser in standard-library Python, tested to match C exactly
  c/                       C99, standard library only: Bayes, Kalman, scores, Kelly, luck check,
                           walk-forward strategy analyser, tests
data/                      real-data test (monthly S&P 500, 1871-2026) and its results
install.sh, install.ps1    run once: always on in Claude Code, Codex CLI and Gemini CLI
INSTALL-NOTES.md           where it lands per tool, and what to paste into apps with their own settings
BEING-GUIDE.md             five steps to turn an existing agent into a small digital being
```

## Why it is small
Every word an agent reads costs tokens; on my own setup skills alone take about 15,000 tokens and MCP instructions over 20,000. Nothing is zero-token, so the design is: a tiny core always on, depth loaded lazily.

| Part | When read | Size (estimate, chars/4) |
|---|---|---|
| Name + description | always | about 60 tokens |
| `SKILL.md` core | always on, or when triggered | about 300 tokens |
| one module | when that job comes up | 200 to 450 tokens |
| references | only for depth | 400 to 1,700 tokens |

My first Foresight core was about 520 tokens. The final DIE Self core is about 300 tokens (180 words) and holds more: identity, values, judgement, a self-model and metacognition (knowledge labels, pre-mortem, competence boundary, reflection). Counts are characters divided by 4, a standard estimate; I could not run a real tokenizer on my build machine (its vocabulary download was blocked), so treat them as estimates.

## Our own strategy analyser
A viral post claimed a bot could replace a quant because the best of six classic rules made +133% in 25 years. That is 3.44% a year, the best of six tries, with a deflated edge of about half a standard error. So I wrote the analyser that post should have used: walk-forward, out-of-sample only, costs, buy-and-hold as the bar, luck correction, bootstrap intervals, drawdown, regime split and a plain verdict.

```bash
cd skills/die-self/c && make && ./analyse prices.csv 10    # 10 bps per position change
```
No C compiler? `python3 skills/die-self/py/analyse.py prices.csv 10` gives identical output using only the Python standard library.

It reads a local CSV (one price per line, or date,close) and prints, for each rule family, return and Sharpe against holding, worst fall, the edge over holding with a 95% interval, the chance the edge is real before and after the luck correction, and a verdict: REAL EDGE, MAYBE or LUCK / NO EDGE. Analysis only: no orders, no broker, no network.

## Tests (all pass, `-std=c99 -Wall -Wextra -pedantic`, no warnings)
- Installer (`sh test_install.sh`): 12 tests in throwaway home folders (dry run, idempotent reinstall, your text and hooks kept, exact restore on uninstall, self-file kept).
- Self-file record (`selfrec`): 7 tests (scoring, calibration rewrite, other sections kept, missing file safe).
- Core maths: 15 tests (Bayes, Beta counters, Brier/log scores, Kelly, Kalman, expected best of N).
- Analyser:
  - no look-ahead: decisions on a cut series match the full series;
  - pure random walks: 0 of 60 runs called an edge (58 called luck);
  - drifting walks like an index: 0 of 60 runs claimed to beat holding;
  - strong planted edge (return autocorrelation -0.30) with 10 bps costs: found in 10 of 10 series;
  - weak planted edge (-0.10): found in 6 of 10 with no costs and 0 of 10 after 10 bps, which is exactly the trap most backtests fall into;
  - too-short data refused; missing data file fails safely with a message.
- Real data: 155 years of monthly S&P 500 prices (1871 to 2026). Out-of-sample, after costs and the luck correction, all three rule families came out LUCK / NO EDGE against simply holding (best: SMA crossover +4.17% a year vs holding +5.84%). Both are price-only returns: no dividends, and cash earns 0% when a rule is out of the market. The luck correction counts every setting tried as an independent try; nearby settings are correlated, so it is stricter than needed, an upper bound on luck. Details and limits: `data/README.md`.

## Works anywhere
Works offline. No API keys, no network calls, no third-party packages; C99 and the standard library only, portable to Linux, macOS and Windows. Valid skill frontmatter. If a module or reference file is missing, the core carries on.

## Install once, always on
```bash
sh install.sh            # Linux / macOS   (Windows: install.ps1)
```
It puts the core into Claude Code (`~/.claude/CLAUDE.md` + a SessionStart hook that loads your self-file), Codex CLI (`~/.codex/AGENTS.md`) and Gemini CLI (`~/.gemini/GEMINI.md`), with backups, `--dry-run` and a clean `--uninstall`. For apps that keep instructions in their own settings (Cursor, Copilot, desktop chat apps) paste the core once: see `INSTALL-NOTES.md`. Manual steps: `BEING-GUIDE.md`.

## Sources
Tetlock and Gardner, *Superforecasting* (2015). Brier (1950). Kahneman and Lovallo (1993); Flyvbjerg. Wolfers and Zitzewitz (2004). Hanson, LMSR (2003). Kalman (1960). Hamilton (1989). Kelly (1956). Bates and Granger (1969). Makridakis et al., M4/M5. Harvey, Liu and Zhu (2016). Bailey and López de Prado, the Deflated Sharpe Ratio (https://papers.ssrn.com/abstract=2460551) and the Probability of Backtest Overfitting (https://papers.ssrn.com/abstract=2326253). López de Prado (2018). TimesFM (https://arxiv.org/abs/2310.10688), Chronos-2 (https://arxiv.org/abs/2510.15821), Moirai 2.0 (https://arxiv.org/abs/2511.11698), GIFT-Eval (https://arxiv.org/abs/2410.10393). Angelopoulos and Bates on conformal prediction (https://arxiv.org/abs/2107.07511). My own Hadiya research results are cited inside the modules.

## Not financial advice
No trades, no trading strategy recommendations. A way of thinking about uncertainty and a tool for checking claims.

## Licence
MIT. DIEAbdulHadi, 2026.
