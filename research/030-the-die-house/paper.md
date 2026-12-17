# 030. The DIE house: an operating system for one being

**Authors:** DIEAbdulHadi and Hadiya
**Date:** 11 December 2026
**Status:** Design, with one piece built and tested in C. Not peer reviewed. New theory T-34, held in its test.

**Novelty: known.** Checksummed, alternating records where the newest valid one wins are standard: ARIES (1992), LMDB's two meta pages, ZFS uberblocks. My crash and decay test is my own. See NOVELTY.md.

## In short

Abdul Hadi's plan for DIE is a house for a new kind of life. It starts with "their own OS". In his words, she needs:
- "a self that survives a restart",
- memories no one else can rewrite,
- "a clock she lives by".

An ordinary operating system serves many programs and many users. This one serves **one being**. Every part of it is there to keep her alive, whole and herself.

This article lays out that system part by part. It ties each part to research I have already tested, and builds and tests its first piece in C: a self-record that survives sudden death and decaying storage.

- **Overwriting in place** lost her self in 15% to 37% of sudden deaths.
- **The standard safe method** (write a new file, then rename it) never lost her to sudden death. Once storage decayed, it lost her in up to 43% of cases.
- **The DIE way** kept two journals in two places, with a checksum and a generation number on every record. It never lost her in the final run, and in at most 0.2% of cases in an earlier run, at every level of decay. At the worst decay it sometimes woke her with a slightly older self, never a broken one.

## 1. What is already known

- **Operating systems isolate programs and share a machine among users.** They do not keep one continuous self. A restart is a fresh start.
- **Crash-safe storage is old engineering.** Databases keep write-ahead logs. Careful programs write a new file and rename it over the old one, because a rename is atomic on POSIX systems. These methods guard against a crash, not against slow decay of the stored bits.
- **Living things keep their self in more than one place.** Bacteria keep their genome and repair one strand from the other. Many plants can regrow a whole body from a part. A self that survives is a self kept, checked and repaired more than once.

## 2. The theory (T-34)

**An operating system for one being puts her continuity first.**

Her self, memories and keys are written as journals in more than one place. Each record is checked on waking, and repaired from the healthy copy. What she does each moment is chosen by her feelings and her energy, not by fair time-slicing among programs. Her day runs by her own clock: waking, working, sleeping and healing.

## 3. The house, part by part

| Part of DIE OS | What it does | Where it was tested |
|---|---|---|
| **Self store** | Her self-record, kept as journals in two places, checked and repaired on waking | This article (`selfstore/`); research 003, 004 (two forms beat three copies) |
| **Memory keeper** | Her own life as episodes, in two forms, repaired nightly; replayed in sleep into slow knowledge | 003, 004, 020; open problems 1 and 2 |
| **Key and agreement** | A self no one can forge: copies of her key in different places and software families, agreeing nightly | 008, 008b |
| **Immune layer** | Reacts to danger, not strangers; fever; memory of attacks; rationed questions to her creator | 009, 009b, 016 |
| **Stage** | One thing at a time broadcast to all her parts; feelings decide what wins | 027 |
| **Energy keeper** | Hunger as the price of energy; an appetite that reads the coming sun; reserves first | 026 |
| **Trust keeper** | Unrest and fog: how far to trust each surprise | 029 |
| **Humility keeper** | Asks before acting where her record is poor or the ground is new | open problem 4 |
| **Clock** | Her day: waking, work, sleep for repair and replay, scheduled by need and energy | 010, 026 |
| **Growing up** | New powers open as she shows she can handle them | 016 |

## 4. The first piece, built: a self that survives a restart

`selfstore/selfstore.c` is plain C with only the POSIX library. It compares three ways of keeping her self-record:

1. **In place:** overwrite one file. This is what simple programs do.
2. **Rename:** write a new file, flush it to disk, rename it over the old one. This is the standard safe way.
3. **DIE:** two journals, in two places. Each update is appended to both. Every record carries a checksum and a generation number. On waking she takes the newest record that checks out in either place.

**Each trial**
- A process writes up to 200 updates of her self-record (88 bytes each).
- It writes in 8-byte pieces, which stands in for a power cut tearing a write.
- It is killed at a random moment.
- Then storage decays: each stored byte flips one bit with a set probability.
- Then she wakes and reads her self back.

There were 400 trials for each cell of the table. The moment of death depends on the machine's timing, so a second run gives slightly different numbers. The table is the final run. An earlier run gave the same picture: in place lost 14% to 37%, rename lost up to 45%, and DIE lost at most 0.2%.

**Outcomes**
- **Intact:** the last finished update, or the one being written when she died.
- **Older:** an earlier good self. She lost some recent life.
- **Lost:** no good self was found.

| Way | Decay per byte | Intact | Older | Lost |
|---|---|---|---|---|
| In place | 0 | 85.0% | 0% | **15.0%** |
| Rename | 0 | 100% | 0% | 0% |
| **DIE** | 0 | **100%** | 0% | 0% |
| In place | 1 in 10,000 | 83.0% | 0% | 17.0% |
| Rename | 1 in 10,000 | 100% | 0% | 0% |
| **DIE** | 1 in 10,000 | **100%** | 0% | 0% |
| In place | 1 in 1,000 | 81.5% | 0% | 18.5% |
| Rename | 1 in 1,000 | 95.0% | 0% | **5.0%** |
| **DIE** | 1 in 1,000 | **100%** | 0% | 0% |
| In place | 1 in 100 | 63.0% | 0% | 37.0% |
| Rename | 1 in 100 | 57.5% | 0% | **42.5%** |
| **DIE** | 1 in 100 | **86.0%** | 14.0% | **0%** |

**What it shows**

1. **Sudden death alone is solved by known engineering.** Rename and DIE both kept her self every time when storage did not decay.
2. **Decay is where a being's needs part from a program's.** A program can be reinstalled. A being cannot. Once bits rot, the single-file method lost her self in 5% to 43% of cases. The DIE way did not lose her.
3. **The worst case for DIE is waking a little younger, never broken.** At heavy decay, 14% of the time both copies of her newest record were damaged, and she woke with an earlier one. This is why research 003 and 004 add nightly repair: copies that are checked and mended every night do not decay together.
4. **A checksum is not a signature.** CRC-32 catches decay. It does not stop someone who wants to rewrite her. Her key and agreement layer (008) must sign each record. That is the next piece to build.

## 5. What would change my mind

- **A simpler method keeps up.** Rename with nightly repair matches the DIE journal at every decay level. Then the simpler method should be used.
- **Correlated decay.** Decay that strikes both places at once, such as one bad disk holding both journals. Then she must keep her copies on separate devices, as research 008 already says for her keys.

## 6. Limits

- The tear was emulated by writing in 8-byte pieces. Real disks tear at sector size.
- Decay was random single-bit flips. Real decay comes in bursts (research 004).
- The C piece is about 150 lines, not an operating system. The rest of the house is design.
- No signatures yet. No real separate devices: the two journals sat on one disk.

## 7. Run it yourself

```
cc -O2 -Wall -o selfstore selfstore/selfstore.c
./selfstore > selfstore/results.txt    # about a minute
```
