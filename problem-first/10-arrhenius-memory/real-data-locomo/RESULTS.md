# Proof A on LoCoMo: a long-conversation memory benchmark

16 December 2026. Numbers from `results.txt`, written by `locomo_test.py`.

## Result in one paragraph

**A tie, and a sign that this benchmark does not reward any use-history rule.** On the 1,531 answerable questions of LoCoMo (10 long conversations, up to 35 sessions over months), word matching alone (BM25) puts an evidence turn first 28.77% of the time. Adding my Arrhenius rule as a prior gives 28.63% (tuned) or 28.66% (published settings); ACT-R gives 28.62% to 28.66%; newest-first 28.52%; most-used 28.72%. Tuning mostly chose a weight of 0 or 0.05 for every rule. My rule against ACT-R: +0.01 points (from -0.13 to +0.13 across splits, no split significant).

## The test

- **Data.** LoCoMo (Maharana et al. 2024), `locomo10.json` from the authors' repository: 10 conversations, each turn dated by its session. Questions of categories 1 to 4 (category 5 has no answer in the conversation), each with its evidence turns.
- **Memories** are the turns. **Uses:** as the conversation goes on, each new turn recalls the earlier turn that matches it best by BM25, if that match scores at least half of the new turn's match with itself; that recall is a use of the earlier turn on the new turn's date. A turn's creation is its first use.
- **Question time** is one day after the last session. Each turn gets BM25(question, turn) and a rule prior, both standardised within the conversation; score = BM25 + w × prior, with w from {0, 0.05, 0.1, 0.2, 0.3, 0.5, 1} chosen on the tuning half. Rules: my rule (published; tuned over c and TAU), ACT-R (0.5; tuned over d), newest-first, most-used.
- **Splits.** 10 random halves of the questions, tune on one, test on the other; Wilcoxon signed-rank on per-question hits.

## Results (means over the 10 test halves)

| Prior added to BM25 | Recall@1 | Recall@5 | Mean rank of best evidence turn |
|---|---|---|---|
| None (BM25 alone) | 28.77% | 52.51% | 73.07 |
| Most used | 28.72% | 52.51% | 73.30 |
| My rule, published | 28.66% | 52.38% | 77.39 |
| ACT-R 0.5 | 28.66% | 52.36% | 77.58 |
| My rule, tuned | 28.63% | 52.40% | 76.41 |
| ACT-R, tuned | 28.62% | 52.38% | 78.66 |
| Newest first | 28.52% | 52.11% | 79.07 |

## What this shows

LoCoMo asks about facts said once, often in early sessions; how often a turn was recalled later does not tell which turn a question needs. So no memory rule helps here, mine included. This benchmark cannot separate my rule from ACT-R; the commit-history test (`../real-data-git/`) can, and there ACT-R wins once tuned.

## What I could not run

LongMemEval (Wu et al. 2024), which has a "knowledge update" category closest to my rule's claim (a newer fact should win over an older one), is served from Hugging Face and Google Drive, and neither could be reached from the machine I used. Small embedding models for retrieval come from the same place, so retrieval here is lexical only. Both are open for the next run.
