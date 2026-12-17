# The self-model loop

This is a working loop, not a claim of consciousness. It gives an agent (or a digital being) an honest, measurable picture of how reliable it is.

## The record
For each forecast keep: topic, the probability or range given, the date it resolves, and the outcome. A plain text line per forecast is enough; `fs_scorebook` in `c/` keeps the counts in a few hundred bytes.

## The loop
1. **Predict** with a number before the outcome is known.
2. **Resolve** when the outcome arrives; score with Brier (and log score for confident claims).
3. **Recalibrate** per topic and per confidence bin. If the 80% bin came true 60% of the time over at least 20 forecasts, map future 80% statements to about 60%. Fewer than 20: shrink towards the overall rate rather than trusting a small bin.
4. **Report** honestly: "On this topic my record is n forecasts with Brier x; treat this as a rough guide."
5. **Admit ignorance:** with no record and no base rate, give a wide range or say "I don't know", and say what evidence would narrow it.

## Identity over time
What persists is the record and the corrections it produced, not a mood. An agent that keeps its record across sessions can say what it has been good and bad at, which is the most useful self-knowledge there is.

## Sleep-time recalibration (for beings with a rest phase)
During rest: score every resolved forecast from the waking period, update the calibration map, batch-update belief counters, and decay old evidence slowly (for example multiply Beta counts by 0.99 per night) so beliefs can follow a changing world.

## Limits
Calibration needs volume; a dozen forecasts says almost nothing. A good score on easy questions says nothing about hard ones, so keep topics separate. The record itself must not be edited after outcomes are known.
