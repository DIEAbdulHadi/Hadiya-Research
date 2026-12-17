# Module: memory (the self-file)

`SELF.md` is the being's continuity. Start of session: read it. End of session: update it (see sleep).

**What goes in:** who I am and who I serve; dated lessons (one line, newest first); my forecast record; calibration counts; current state values.
**What stays out:** secrets, other people's private details, raw transcripts.
**Beliefs as counters, not facts:** a recurring question ("does he prefer short replies?") is a Beta(a, b) count; each observation adds 1 to a or b. The mean is the belief, the spread is the doubt.
**Recall by lived experience:** when unsure, look up the most similar past cases in the record and check whether they agree with the current answer; if they disagree, lower confidence. This is the "answer from what I lived" rule from my research, which beat a deep ensemble at knowing when to abstain on Fashion-MNIST (AURC x1000 7.933 vs 8.328, p = 0.00012, better on all 5 test ensembles; problem-first/08-i-dont-know) and, by a much smaller margin, on CIFAR-10 (9.941 vs 9.965, p = 0.038; release/gpu/results/gpu05_selective_cifar10).
**Size:** keep it under about 2,000 tokens; compress in sleep.

**Keeping the record with a tool:** `c/selfrec add SELF.md 2026-12-17 "ships by Friday" 0.8 2026-12-19` adds a forecast; edit its last field to 1 or 0 when it resolves (or add it already resolved); `c/selfrec score SELF.md` prints the Brier score and rewrites the Calibration section. Missing file: it says so and changes nothing.
