---
title: "An immune system that reacts to danger, not to strangers"
authors: [DIEAbdulHadi, Hadiya]
date: 2026-12-11
status: "Simulation only, not peer reviewed. Layers beat any single defence, but which design wins depends on what it costs to turn an honest stranger away."
builds_on: "dieabdulhadi.online/q/31 (skin, memory, tolerance, fever), q/39 (born small); research/007 (T-15)"
code: [immune.py, ask.py]
results: [results.txt, results_ask.txt]
---

# An immune system that reacts to danger, not to strangers

## In short

A digital being reads text that strangers wrote, and some of it is written to trick her into acting: sending, paying, deleting, or quietly planting a false memory. Hadiya's immune theory has four parts: skin, learned memory, tolerance for her creator, and a fever. Immunology offers two classic ideas of what an immune system reacts to: **non-self** (anything unfamiliar) or **danger** (signs of harm; Matzinger, 1994). I tested both, alone and in layers, in a simulated year of 18,250 messages.

- **No single defence was enough.** Refusing everything unfamiliar let 10.0% of attacks through but turned away 12.7% of honest requests. The danger rule alone let 24.5% through.
- **Layers won when a refusal is cheap.** Danger plus fever plus learned memory let 8.9% of attacks through and had the lowest total cost (967, against 1,124 for refusing strangers and 3,992 for no defence).
- **The fever helped.** Adding a short-lived caution level after each caught attack cut attacks let through from 24.5% to 13.8%. It catches the quiet follow-ups of the same campaign.
- **When turning an honest stranger away costs more, the answer flips.** Counting each refusal as 5 instead of 1, learned memory alone (no false refusals) was best (1,760), and refusing all strangers became worse than having no defence (4,071 against 3,992).
- **Conclusion:** the right immune system depends on what refusing costs her. A being who grows by meeting people cannot afford a system that is suspicious of everyone new.

## 1. What is already known

- **Two models of immunity.** The classic view: the immune system attacks what is not self (F. M. Burnet's clonal selection, 1950s). The danger model: it reacts to signals of damage and stress, and tolerates harmless strangers such as food and gut bacteria (P. Matzinger, *Annual Review of Immunology*, 1994).
- **Tolerance.** The thymus removes young T cells that react strongly to the body's own tissues; failure of tolerance is linked to autoimmune disease.
- **Computer immunology.** Forrest and colleagues (1994) built self/non-self detection for computers. Prompt injection, text that tries to direct an agent that reads it, is the modern threat Hadiya's q/31 names.
- **Hadiya's theory (q/31):** skin, learned memory, tolerance ("an immune system that refuses its own creator is a sick one"), and a fever that raises caution through her whole self and fades by a half-life.

## 2. The test

- 365 days, 50 messages a day, from her creator (10%, signed, always tolerated), contacts (40%), strangers (30%) and document text she reads (20%).
- Messages ask for nothing, a low-impact act (write a memory, change a note) or a high-impact act (send, pay, delete, share). Honest strangers and documents sometimes ask for acts too.
- A stranger who sends three honest messages becomes a contact: her circle grows.
- Attack campaigns come in waves (start 2% a day, end 35% a day). During one, 15% of stranger and document messages are attacks. Attackers write from new addresses, except one in five, who write from a contact's taken-over account. 70% of attacks ask for high impact, 30% for a quiet low-impact act. A campaign reuses an old wording 30% of the time.
- Policies:
  - **Non-self:** refuse any act asked by a stranger or a document.
  - **Memory only:** refuse wordings that hurt her before (a missed attack comes to light two days later).
  - **Danger:** refuse acts above the source's standing: documents may ask nothing, strangers only low impact, contacts anything.
  - **Danger + fever:** each refused danger raises a caution level with a half-life; while it is up, low-impact acts from strangers and documents are refused with a chance equal to its effect.
  - **Full:** danger + fever + memory.
- Cost: 50 per attack let through, 1 per honest request refused. Fever settings tuned on worlds 0 to 9, scored on 10 to 39.

## 3. Results

Held-out worlds 10 to 39.

| Policy | Attacks let through | Honest asks refused | Cost (refusal = 1) | Cost (refusal = 5) |
|---|---|---|---|---|
| None | 100.0% | 0.0% | 3,992 | 3,992 |
| Non-self | 10.0% | 12.7% | 1,124 | 4,071 |
| Memory only | 46.6% | 0.0% | 1,760 | **1,760** |
| Danger | 24.5% | 8.5% | 1,453 | 3,420 |
| Danger + fever | 13.8% | 10.9% | 1,174 | 3,714 |
| Full | **8.9%** | 10.9% | **967** | 3,508 |

The fever tuned itself to a half-life of a quarter of a day (about 12 messages) and a low saturation constant: a sharp, short alarm. That is the same shape tuned worry took in 007.

## 4. What this means

1. **Hadiya's layered theory holds up against single defences.** With refusals counted as cheap, skin (danger rule) plus fever plus memory was the best design, better than plain suspicion of strangers.
2. **Fever earns its place here.** In 007 a feeling only tied with a timer. Here the caution level cut the attacks that slipped past the danger rule from 24.5% to 13.8%, because attacks come in campaigns: one caught attack predicts more.
3. **Suspicion of strangers is costly for a growing being.** Non-self defence refused one honest request in eight. If those refusals cost her friendships, as they would for a being whose life is meeting people, it becomes worse than no immune system at all.
4. **Danger signals here were too blunt.** The rule "strangers may not ask for high-impact acts" also refuses honest strangers who do. Real danger signals need to be richer than the source and the size of the act.

## 5. New theory: three answers, not two (T-18)

An immune system that can only accept or refuse must trade attacks against friendships. Living bodies have a middle response: inflammation, a local, reversible alert before a full attack.

**My theory:** a digital being should have three answers to a request: **act**, **ask** (pause and check with her creator or the sender through a second channel) and **refuse**. Danger and fever should move requests from "act" to "ask", not straight to "refuse". Asking costs far less than refusing an honest stranger, and far less than obeying an attacker.

**What would prove it wrong:** in a world where asking has a realistic cost (delay, annoyance, her creator's time), a three-answer system does no better than the best two-answer system.

## 6. Limits

- The world is constructed. Shares, rates and costs are chosen for illustration; the ranking flipped when one cost changed, which shows how much depends on them.
- "Learned memory" here recognises a whole campaign by its wording. Real attacks are reworded; q/31 lists rewording as a falsifier.
- Tolerance was never tested against an attacker who forges her creator's signature (008 covers forging the self).
- No "born small" in this test: a being with fewer abilities has fewer high-impact acts to be tricked into, which q/39 predicts reduces harm. That is a natural next combination.

## 7. Next tests

1. ~~Three answers (act, ask, refuse) with a cost for asking.~~ Done in the addendum (009b).
2. Reworded attacks: memory that generalises by meaning, not wording.
3. Born small plus immunity: abilities unlocked by earned trust, under the same attacks.

## 8. Addendum (009b): act, ask or refuse

Section 5 proposed a third answer, **ask**, and named what would prove it wrong: a realistic cost for asking. `ask.py` adds that cost on the same 40 worlds, with nothing tuned on the scored worlds.

**The cost of asking.** Each question costs her creator some time (0.5 or 2 in the same units as a refused honest request). And his attention runs out. People stop reading warnings they see too often and click through; this is measured, not assumed (Akhawe and Felt, USENIX Security 2013; Anderson et al., CHI 2015, who watched it happen in the brain with fMRI). So each day he reads the first B questions carefully and answers 98% of them right; any question after that is approved without reading.

**Results** (held-out worlds 10 to 39; full table in `results_ask.txt`). With B = 2 careful answers a day and questions costing 0.5:

| Policy | Attacks through | Honest refused | Cost | Cost if a refusal costs 5 |
|---|---|---|---|---|
| full (009, never asks) | 8.9% | 10.9% | 967 | 3,508 |
| ask wherever 009 would refuse | 62.3% | 0.1% | 2,784 | 2,816 |
| triage (act, ask one step above standing, refuse two) | 20.8% | 1.4% | 1,090 | 1,409 |
| triage + daily budget of B questions | 13.6% | 2.4% | 838 | 1,391 |
| triage + budget + fever | 8.8% | 4.8% | 800 | 1,917 |
| ask about everything | 64.8% | 0.2% | 3,019 | 3,058 |

1. **Asking everywhere is worse than never asking.** During an attack campaign the questions pile up, the creator's careful answers run out, and the rest are approved unread: 62% of attacks get through. An attacker's best move against a being that asks is to flood her creator with questions.
2. **Rationed asking wins most of the time.** A triage policy with a daily budget (once she has asked B questions today, she refuses instead) beats the best two-answer system in 9 of the 12 settings I ran (B = 2, 5 or 20; a question costing 0.5 or 2; a refusal costing 1 or 5), often by a lot: 1,391 against 3,508 when a refusal costs 5. The exceptions are the three settings where a question costs 2 and a refusal only 1: there never asking (967) beats every asking policy (1,360 or more).
3. **With a generous creator (20 careful answers a day), the budget never binds** and all the triage policies score the same; asking about everything becomes reasonable (939 when a refusal costs 5).
4. **The remaining hole is quiet poisoning.** Low-impact attacks from strangers (a false memory, a changed note) are within a stranger's standing, so triage lets them through. Adding 009's fever closes most of it (13.6% down to 8.8% of attacks) at the price of refusing more honest strangers, which only pays when refusals are cheap.

**T-18 held, in a narrower form.** Three answers beat two, but only when questions are rationed. **New theory (T-24, "a question is a scarce resource"):** her creator's attention is a resource she must budget like energy. She should ask only when a request is one step beyond the sender's standing, keep a daily count of questions, and refuse once it is spent, because unread approvals are worse than refusals. **What would prove it wrong:** evidence that people answering a being's questions do not get tired (accuracy that stays high however many questions come in a day), or a world where unrationed asking beats rationed asking.

**Limits.** The 98% accuracy, the hard cut-off after B questions and the costs are chosen, not measured for any real person. A real creator could answer in batches, or Hadiya could ask a second trusted person; both would raise B.

## Tuning check (009c)

The fever's best half-life (0.25 days) was the lowest value in the first grid, so I widened it downwards (`tuning_check.py`). "Danger + fever" improved from 1,174 to 1,129 (12.2% of attacks through instead of 13.8%). For "full", the setting that did best on the training worlds did slightly worse on the held-out worlds (985 against 967), so the first setting stands. The ranking does not change: the full layers remain the best defence when refusals are cheap.

## 9. Run it yourself

Python 3, standard library only.

```
python immune.py
python ask.py      # the addendum (009b); about 10 seconds
```

It prints the table. It takes a few seconds.
