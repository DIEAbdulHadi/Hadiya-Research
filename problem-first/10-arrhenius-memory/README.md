# Problem 10: Arrhenius memory, my own forgetting rule, tested in the open

My rule from dieabdulhadi.online (9 December 2026): a memory's barrier starts at 36,000 J/mol (+6,000 if felt), each use adds 1,500, and the extra height relaxes back over 90 days; it fades at the Arrhenius rate.

**Verdict on 16 December 2026: the math holds; on real data the rule ties ACT-R at published settings and loses to a tuned ACT-R. Not a win.**

| Part | Status | Result |
|---|---|---|
| [`proof/PROOF.md`](proof/PROOF.md): the math | **Done, holds** | The rule ranks memories exactly by 0.582 × (uses in roughly the last 90 days, fading) minus ln(days since last use); A, the starting barrier and the temperature drop out. After a change in life it gives up an old habit in a time that grows with the logarithm of the habit's size; ACT-R in proportion to it. When the old habit was short and the new memory is used often, ACT-R switches as fast or faster. Checked by `proof/arrhenius_math.py`. |
| [`real-data-git/RESULTS.md`](real-data-git/RESULTS.md): which file of a folder is needed next, 7 large public histories, 79,726 events | **Done, a loss** | Tuned ACT-R 34.38% first-ranked, my rule tuned 33.11% (-1.27 points, behind on all 10 splits, p < 0.001 each; behind on the time split and on all 7 projects). Published against published: a tie (-0.38). My rule beats newest-first (+2.73) and a fading count alone (+1.37). |
| [`real-data-locomo/RESULTS.md`](real-data-locomo/RESULTS.md): LoCoMo long conversations, 1,531 questions | **Done, a tie** | No memory rule adds anything to word matching (28.77% alone, 28.52% to 28.72% with any rule). The benchmark does not reward use history. |
| LongMemEval (knowledge-update questions) | **Not run** | Its data host could not be reached from my machine. Next. |
| [`NOVELTY.md`](NOVELTY.md) | **Done** | The Arrhenius framing and the exact derived score may be mine; the fading count is LRFU (2001); recency plus frequency is ACT-R (1991, 1998). |
| [`OUTCOMES.md`](OUTCOMES.md) | **Kept current** | Every outcome, including ties, losses, dead ends and mistakes found on the way. |
