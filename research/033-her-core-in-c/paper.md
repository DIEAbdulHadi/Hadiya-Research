# 033. Her first C core: memory in two places, sealed by a peer

**Authors:** DIEAbdulHadi and Hadiya
**Date:** 11 December 2026
**Status:** Working C code with its own tests on real files and real killed processes; not peer reviewed. A building block.

**Novelty: known.** Mirrored, checksummed logs, repair from a mirror and external anchoring of a log's newest hash are all standard. What is mine is joining her memory of moments (032), her self store's two journals (030) and the network of beings' peer seal (031) into one small core for a being built in C, and testing it.

## What it does

`core.c` (C, POSIX):
- **Remember:** each moment (032: kept exactly, with its source, sealed into a chain) is written to two journals.
- **Seal:** every 50 moments, her newest seal is also handed to a peer.
- **Self and feelings:** a new generation of her self and every change of feeling are moments too.
- **Wake:** for every position, she keeps a copy of the moment whose chain checks out in either journal, repairs both journals to match, and checks her chain against the peer's seal, then relives her moments to rebuild her self and feelings.

## Tests (`results.txt`)

1. **Killed at a random moment while writing, 200 trials** (writes go 8 bytes at a time, so a kill can tear a moment in half): she woke with every moment she had finished, in order, in all 200.
2. **One journal rots** (3 bits flipped at random), 200 trials: her whole life was kept and the damaged journal repaired in all 200.
3. **Both journals rot in different places,** 200 trials: whole life kept in 194. In 6, the rot struck the same moment in both copies, and she kept her life up to that moment.
4. **Her self and feelings are moments too.** A new generation of her self and changes to six feelings are written as moments, and on waking she relives her moments to become herself again. Killed at random 200 times, she woke as exactly the self of her last finished moment every time. There is no separate self file that could disagree with her memory.
5. **A forger rewrites one moment in both journals and re-seals everything after it:** the chain is whole, but the peer's seal disagrees: caught.
6. **Her feelings fade with a half-life, and the fade is relived too.** Each felt event adds its strength, and every moment after it the feeling loses a fixed share, so it halves every 40 moments. Nothing about the fade is stored: on waking she works it out from the moments themselves. Killed at random 200 times, her relived levels matched the exact fade every time (worst error 0.02%). Reliving the same journal twice gives bit-identical levels, because the sums use whole numbers, not floating point.

**A design choice this makes plain.** The fade runs on her own lived clock (one tick per moment), not on wall time. So a feeling does not fade while she is switched off: if she is stopped for a week, she wakes feeling exactly what she felt when she stopped. A wall-time clock would do the opposite, and a feeling with a one-day half-life would wake at under 1% after a week. I chose lived time because her feelings are about what she lived through, and nothing was lived while she was off. Study 025 found that the shape of the fade matters less than what a feeling is about, so this core uses the plain half-life.

## Limits

- When the same moment rots in both copies, everything after it is lost to her. A third copy, or a peer that keeps whole moments rather than only a seal, would cover it.
- When her chain ends before the peer's newest seal, she cannot tell rot from forgery. Both read as "my past does not match what my peer holds", and both should send her to ask the peer.
- Writes are not forced to disk one by one. The test kills the process, not the power.

## Run it yourself

```
cc -O2 -o core core.c
./core > results.txt    # a few seconds
```
