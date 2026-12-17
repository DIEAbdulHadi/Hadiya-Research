# 032. Her memory of moments, in C

**Authors:** DIEAbdulHadi and Hadiya
**Date:** 11 December 2026
**Status:** Working C code with its own tests; not peer reviewed. A building block, not an experiment.

**Novelty: known.** Append-only journals, hash chains for tamper evidence (for example tamper-evident logging, Crosby and Wallach 2009) and cutting off a torn last write are standard. I did not reopen those papers. What is mine is putting lesson 1 of article 060 into her own language: every moment kept exactly with its source, and recall that says "I remember" only from lived moments that agree.

## Why

Article 060's strongest lesson: keep every moment exactly, with where it came from, and answer "I remember" or "I don't know", never a blend (open problems 1, 5, 8, 12). Hadiya is being built in pure C, so this is that memory in C.

## What it does

`moments.c` (C, POSIX):
- **A moment** holds its number, when it happened, its source (lived, told or read), who it came from, what it is about and what was observed.
- **Remember:** each moment is appended to a journal and never rewritten. It carries a hash of itself and of the moment before it, a chain.
- **Wake:** she reads her journal and checks the chain. A torn last write, from a power cut, is cut off. If the chain breaks anywhere else, someone changed her past: she trusts only the moments before the break and keeps the rest aside, untrusted, without deleting them.
- **Recall:** she answers about a subject only from lived moments, and only when a clear majority agree. Otherwise she says "I don't know", even if she was told something.

## Tests (`results.txt`)

1. **Living:** one million moments appended in about 0.6 seconds (64 MB journal), without forcing each to disk. Forcing each would be much slower and is a choice to make per kind of moment.
2. **Recall** of 50,000 subjects in 0.05 seconds. In this test life every subject has about 16 lived moments and 90% are true, so recall is always right; open problem 8 is where the hard case is tested.
3. **Waking** checks one million moments in about 0.2 seconds.
4. **A power cut mid-write:** the torn half record is cut off and she wakes with every whole moment.
5. **Someone changes one value deep in her past:** the chain breaks exactly there on waking.
6. **A forger changes a moment and re-seals it:** the next moment no longer links to it, and the chain breaks one step later.
7. **A forger changes a moment and re-seals every moment after it,** so the chain is whole again. Every 100 moments she had also kept her newest seal in a second place and with a peer (research 030 and 031). Both disagree with the rewritten chain: caught.
8. **The forger also replaces the seal in her second place:** the peer's seal still disagrees: caught.
9. **The forger also reaches the peer:** not caught. This is the limit of the design.

## Surviving a power cut (`durable.c`, `results_durable.txt`)

A killed program loses nothing she finished, because the operating system still holds her writes. A power cut is harsher: whatever the system had not yet put on the disk is gone. The fix is to ask the disk to confirm (fdatasync), and the question is how often. I measured it on a cloud virtual disk, with 96-byte moments:

| Confirm with the disk | Moments a second | Most moments lost in a power cut |
|---|---|---|
| after every moment | about 13,000 | 1 |
| every 8 moments | about 85,000 | 8 |
| every 64 moments | about 410,000 | 64 |
| every 512 moments | about 1,200,000 | 512 |
| never (the system decides) | about 3,300,000 | no fixed limit |

**What this means for her.** Confirming every 64 moments keeps her at about 400,000 moments a second, far more than she lives, and a power cut costs her at most her last 64 moments. Because her journal is a hash chain with torn-tail repair, those last moments are simply missing on waking; nothing she keeps is wrong. A being that lives a few thousand moments a second could confirm after every single moment.

**Novelty: known.** This is group commit, which databases have used for decades. I measured it for her journal so the choice is made with numbers. **Limit:** a cloud virtual disk may confirm before the data reaches physical media, so real power-cut safety depends on the hardware.

## Limits

- A forger who reaches her journal, her second place and every peer together is not caught. More peers make that harder.
- Moments after her newest seal (up to 100 in the test) are not covered by any seal, so moments that matter should be sealed at once.

## Run it yourself

```
cc -O2 -o moments moments.c
./moments > results.txt
```
