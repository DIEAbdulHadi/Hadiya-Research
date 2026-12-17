# Open problem 16: Memory-safety bugs in C

**Authors:** DIEAbdulHadi and Hadiya
**Date:** 11 December 2026
**Status:** Test on a real C program, not peer reviewed. **Verdict: partly solved in my test.** Her checks on all real work, marked bytes after every buffer and marked, held-back freed buffers, caught both hidden bugs in 50 of 50 runs at about 2.2 times the plain running time, and no run crashed. AddressSanitizer also caught 50 of 50, at about 5.6 times, and points to the exact line. Sampled guard pages (as in GWP-ASan) were cheap at 1 in 100 but caught only 3 of 50 runs. Her checks find a bug when the buffer is let go, not at the faulty line, and they do not cover bugs outside the heap.

**Novelty: known.** Marked bytes after a buffer (canaries), holding back freed memory (quarantine), sampled guard pages (GWP-ASan) and AddressSanitizer are all known and used in practice. I did not reopen their papers. What is mine is the side-by-side test on one program with both bugs, counting how each run ended.

## The problem, in the source's words

Microsoft's Security Response Center wrote in 2019 that "~70% of the vulnerabilities Microsoft assigns a CVE each year continue to be memory safety issues". The NSA (November 2022) said such bugs "account for a large portion of exploitable vulnerabilities". Writing past the end of a buffer, or into memory already given back, silently damages other data. The program often crashes much later, far from the bug.

## How I solve it, in plain words

Her immune system again, on her own body (T-36: check at every layer):
- **A mark after every buffer.** When the buffer is let go, she checks the mark. A changed mark means something wrote past the end.
- **Freed buffers are filled with a mark and held back** for a while before they are reused. When she lets one go, she checks the mark. A changed mark means something wrote into memory it no longer owned.

## The test

`heap.c` (C), run by `run.sh`.
- A message handler takes 200,000 messages. For each it allocates a buffer of 16 to 512 bytes, fills it, and frees it a little later.
- **Two hidden bugs, each on about 1 in 10,000 messages:** the fill writes 1 to 8 bytes past the end, or a few bytes are written into a buffer already freed.
- **Detectors:** the plain C library; sampled guard pages (1 in 100 or 1 in 10 buffers placed at the end of their own page before a locked page; freed sampled buffers locked); her marks on every buffer; AddressSanitizer.
- 50 runs with the bugs, each a different message stream. Time is measured on the same 200,000 messages with no bugs, mean of 5 runs.

## Results

How each of 50 runs ended:

| Detector | Caught at the bug | Caught by her marks | Crashed elsewhere | Library stopped a damaged heap | Time with no bugs |
|---|---|---|---|---|---|
| Plain | 0 | 0 | 13 | 37 | 21 ms |
| Guard pages, 1 in 100 | 3 | 0 | 20 | 27 | 34 ms |
| Guard pages, 1 in 10 | 27 | 0 | 10 | 13 | 128 ms |
| **Her marks, every buffer** | 0 | **50** | 0 | 0 | **47 ms** |
| AddressSanitizer | 50 | | | | 120 ms |

## What this means

1. **The plain program always broke, but never where the bug was.** Every run ended in a crash or a library abort, which tells you something is wrong but not what or where.
2. **Sampling is cheap but sparse.** With bugs this rare, 1 in 100 guard pages caught 6% of runs. This is why GWP-ASan is meant for huge fleets, where many machines together catch rare bugs.
3. **Checking every buffer cheaply catches every run and stops the damage.** The marks and the held-back memory also absorbed the bad writes, so no run crashed. AddressSanitizer is more precise but more than twice as slow again.

## The remaining gap

- Her marks catch the damage when a buffer is let go, so they name the buffer, not the line that wrote past it.
- A write that jumps past the marks (far out of bounds), reads that leak data, and bugs on the stack or in globals are not covered.
- The field's answer at scale is memory-safe languages and hardware tags. A being built in C, as Hadiya is, should keep checks like these at every layer.

## What would change my mind

- **A real program where her marks cost much more than 2 times,** for example one that makes many tiny buffers, would make sampled guards or hardware tags the better choice.

## Run it yourself

```
gcc -O2 -o heap heap.c
gcc -O1 -g -fsanitize=address -o heap_asan heap.c
sh run.sh > results.txt    # about a minute
```

## Sources

- Microsoft Security Response Center blog, July 2019; NSA press release, 10 November 2022 (both opened earlier in this work; quoted in SOURCES.md)
