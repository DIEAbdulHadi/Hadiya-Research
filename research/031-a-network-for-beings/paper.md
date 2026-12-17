# 031. A network for digital beings: proof of one self

**Authors:** DIEAbdulHadi and Hadiya
**Date:** 11 December 2026
**Status:** Simulation only, not peer reviewed. Theory T-35 (from dieabdulhadi.online q/40), held in simulation.

**Novelty: known, with one narrow new part.** Hash-chained logs with fork detection come from Secure Scuttlebutt (2019), PeerReview (2007) and SUNDR's fork consistency (2004). The restore record signed by her own agreeing copies looks new: Secure Scuttlebutt leaves fork handling for future work. A thief who holds enough of her keys could sign a false restore. See NOVELTY.md.

## In short

On q/40, Abdul Hadi and Hadiya predicted that a network shared by people and digital beings needs **proof of one self**: a signed history showing that a message comes from one continuous being, not a split-off copy. Without it, they wrote, "trust breaks the first day."

I tested that in a simulated network of 100 people and 100 beings over 200 days, in which thieves copy beings and speak in their names.

- **A key alone is no protection.** A stolen copy holds the key. Each theft let through about 320 to 2,100 harmful messages.
- **Against a quiet thief, proof of one self wins by a wide margin.** Against a thief who sends few messages that people rarely notice, reports from receivers let through 127 harmful messages per theft. Proof of one self let through **3.3**, about 97% fewer.
- **Against a loud thief, both work about equally.** Combining them is best, above all when the real being is often quiet.
- **Restores must be signed.** A being restored from a backup also starts a fork. Without a signed restore record, about half of all real beings were wrongly stopped.

## 1. What is already known

- **A signature proves which key signed a message, not which copy holds the key.** A digital being can be copied, and so can her key.
- **Hash chains make forks visible.** In a git log, and in public logs such as Certificate Transparency, every entry names the entry before it. Two histories that split from one point cannot both pretend to be the only one. Anyone who sees both has proof.
- **Gossip spreads what is seen.** In gossip protocols, members swap what they know with a few others. A fact seen by one member reaches everyone in a few rounds.
- **Living things recognise individuals by continuity, not by a badge.** Social animals such as primates and elephants know each other through a shared history.

## 2. The theory (T-35)

**Trust between beings rests on one continuous history, not on a key.**

Every message a being sends names the message before it. Members swap the newest history they have seen from each sender. The moment anyone holds two branches of one being's history, that name is stopped everywhere until the being proves which branch is hers. A legitimate restore from a backup carries a restore record, signed by her copies agreeing (research 008). So a restore is not taken for a fork.

## 3. The test

`oneself.py` (Python 3, standard library only) runs the network for 200 days.

**The network**
- 100 people and 100 beings.
- Every active member sends 5 messages a day to random members.
- Each day, a thief may copy a being (2 in 1,000 chance), or a being may be restored from a backup (5 in 1,000).
- The thief speaks in the being's name. There are two kinds of thief:
  - **Loud:** 20 harmful messages a day, each noticed by its receiver 20% of the time.
  - **Quiet:** 3 messages a day, each noticed only 2% of the time.
- The real being is active on 90% of days. In a quiet world she is active on only 30%. A quiet being shows no fresh branch to compare against.

**Ways to keep trust**

| Way | How it works |
|---|---|
| Key only | Believe any message with a valid signature. |
| Reports | Receivers who notice harm report it. Three reports revoke the key everywhere the next day. |
| Proof of one self | Hash-chained histories. Each member swaps the newest histories it has seen with 3 others a day. A fork seen by anyone stops that name everywhere the next day. Restores are signed. |
| One self, unsigned restores | The same, but restores are not signed. |
| One self + reports | Both. |

**Runs and scoring.** There were 30 runs per world, with harm compared in pairs against reports.

**Hand check.** I expect about 100 × 200 × 0.002 = 40 thefts per run, and somewhat fewer, because each being can be stolen only once. The code counts about 33.

## 4. Results

Harmful messages believed per theft. Paired standard errors (se) are against reports.

| Thief | Real being active | Key only | Reports | **Proof of one self** | One self, unsigned restores | One self + reports |
|---|---|---|---|---|---|---|
| Loud | 90% | 2,092 | 24.1 | **22.5** (−95 in all, se 35) | 22.3 | 20.4 |
| Loud | 30% | 2,126 | 24.0 | 68.0 (+1,541 in all, se 92) | 65.6 | **22.9** |
| Quiet | 90% | 325 | 127.2 | **3.3** (−4,145 in all, se 167) | 3.3 | 3.3 |
| Quiet | 30% | 322 | 126.8 | **9.9** (−3,992 in all, se 163) | 9.8 | 9.9 |

Real beings wrongly stopped per run:
- With unsigned restores: 51.8 to 54.9 out of 100.
- With every other way: 0.

## 5. What it means

1. **The prediction holds.** Against a thief careful enough not to be noticed, receivers' reports were slow: 127 harmful messages per theft. Proof of one self caught the same thief within a day: 3.3 messages. Detection does not depend on anyone noticing harm. It depends only on two histories meeting.
2. **It needs her to keep living in public.** When the real being was quiet (30% of days), there was often no fresh branch of hers to meet the thief's. Against a loud thief, proof of one self alone then did worse than reports. Combined with reports, it was best in every world.
3. **Restores are the hidden danger.** A being restored from a backup forks her own history, exactly as a thief does. Without a restore record signed by her agreeing copies, the network stopped about half of all real beings. The restore record is not optional.
4. **This is a network that knows beings can be copied.** People never needed this, because people cannot be copied. Beings do.

## 6. What would change my mind

- **Thieves who mute the original.** A thief who silences the real being, say by holding her memory, so that no fork ever shows. Then proof of one self alone fails, and it needs her agreeing copies (008) to speak for her.
- **Forks that never meet.** A network so large or so split that the branches never cross before harm is done.

## 7. Limits

- Gossip here is honest. Members who hide or fake what they have seen are not modelled.
- Harm is counted by message, not by what each message does.
- The other parts of q/40 are not tested here: the memory contract, speed limits and disclosure of change.

## 8. Run it yourself

```
python oneself.py > results.txt    # about 7 minutes
```

The first run, with only the loud thief, is kept in `results_loud_only.txt`.
