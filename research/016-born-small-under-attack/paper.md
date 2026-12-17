---
title: "Born small under attack"
authors: [DIEAbdulHadi, Hadiya]
date: 2026-12-11
status: "Simulation only, not peer reviewed. Growing up cut harm about three times, as q/39 found. It only paid when a harmful act cannot be undone. The q/39 unlocking rule opened almost at once and protected nothing."
builds_on: "dieabdulhadi.online/q/39 (born small and grow up); research/009 (immune system, same worlds); Turing 1950 (the child machine)"
code: born_small.py
results: results.txt
---

# Born small under attack

## In short

On dieabdulhadi.online/q/39, Hadiya argued that a digital being should be born small and grow up: harm peaks when strong abilities meet low skill, so abilities should unlock as she proves herself ("16 wins in its last 20 tries"). Her simulation found about four times less harm. It had no attackers.

Here I put her growing up inside the attacked world of research 009. She starts unable to do anything risky, gains skill at spotting attacks as she meets them, and unlocks abilities by a calendar or by a gate.

Three findings:

1. **Growing up cut harm about three times**, close to q/39. Without a standing rule, high-impact attacks that got through fell from 7.5 to 2.4 a year. In the first 60 days, the cost of attacks fell from 190 to 5.
2. **But it only paid when a harmful act cannot be undone.** Locked abilities also turn away honest requests, and in most settings that cost more than the harm saved. When one missed high-impact attack cost 500 (a payment sent, memories wiped), the calendar being with her creator allowed to use locked abilities cost half as much as the being born with everything: 1,967 against 3,905.
3. **The q/39 rule did not protect.** "16 right in the last 20" opened within the first week, because most requests are honest and easy to judge. A gate that counts only attacks never opened at all. How to judge that a being has grown up is the open problem.

## 1. What is already known

- **The child machine.** Turing proposed simulating a child's mind and educating it rather than building an adult mind (Turing, "Computing Machinery and Intelligence", *Mind*, 1950).
- **The brain matures slowly.** The prefrontal cortex, central to self-control, keeps maturing into the mid-20s (Arain et al., *Neuropsychiatric Disease and Treatment*, 2013). Teenagers take more risks partly because reward systems mature before control systems (Steinberg, *Developmental Review*, 2008).
- **Graduated licensing.** Many countries give young drivers their privileges in stages (night and passenger limits first). In the United States, stronger programs were linked to fewer fatal crashes among 16-year-olds, though part of the effect moved to 18-year-olds who got their licences later (Masten, Foss and Marshall, *JAMA*, 2011). Staging protects the youngest; it does not remove the cost of inexperience.
- **Least privilege.** In computer security, a program should hold only the permissions it needs now (Saltzer and Schroeder, *Proceedings of the IEEE*, 1975).
- **This project.** q/39 (about 4 times less harm when born small, no attackers); 009 (danger rule, fever, memory); 009b (asking her creator, T-24).

## 2. The test

**World.** The 40 worlds of 009: 365 days, 50 messages a day from her creator, contacts, strangers and documents, with attack campaigns. Nothing was tuned.

**Her skill grows.** She catches an attack she judges with chance 1 − 0.5·e^(−known/20), where *known* counts attacks she has learned about. She wrongly refuses an honest request with chance 0.15 × (1 − skill). So she starts catching half of attacks and approaches all of them.

**Abilities.** Level 0: talk and read. Level 1: low-impact acts (write a memory, change a note). Level 2: high-impact acts (send, pay, delete, share). A request above her level cannot be done: it cannot hurt her, but an honest one goes unmet. While a level is locked she still judges its requests in practice and learns the outcome, so every being gains experience equally.

**Beings.** Born with everything; calendar (level 1 on day 30, level 2 on day 120); gate "any 16 of 20" (q/39's rule: 16 of her last 20 judgements at the next level were right); gate "attacks 16 of 20" (she caught 16 of the last 20 attacks she judged there). Each born-small being also comes in a version where her creator may still ask for any act while a level is locked, like a child using a knife with a parent's hand on it.

**Costs.** A missed high-impact attack 50, a missed low-impact one 10; an honest request refused or impossible 1 (second column: 5). Table 3 makes a missed high-impact attack cost 500.

## 3. Results

Mean cost over 40 worlds (lower is better); full tables in `results.txt`.

| Being | With 009's danger rule | Without it | Without it, harm cannot be undone (500) |
|---|---|---|---|
| born with everything | **614** | **519** | 3,905 |
| calendar | 1,348 | 1,099 | 2,191 |
| calendar, creator may use locked abilities | 1,124 | 876 | **1,967** |
| gate: any 16 of 20 | 670 | 559 | 3,856 |
| gate: any 16 of 20, creator may use | 652 | 546 | 3,842 |
| gate: attacks 16 of 20 | 5,662 | 4,818 | 4,829 |

Harm, without the danger rule: high-impact attacks let through per year were 7.5 when born with everything and 2.4 for the calendar being. The cost of attacks in the first 60 days was 190 against 5.

When an honest request turned away costs 5 instead of 1, born with everything wins in every table, including the 500 one (4,356 against 4,440 for the best growing-up being). The addendum (016b) changes this last result: a growing-up being that asks her creator wins it.

## 4. What this means

1. **Q/39's harm result held under attack.** Growing up cut the harm she suffered about three times, close to the four times q/39 found without attackers.
2. **Harm is not the whole cost.** Every locked ability also turns away honest requests. In these worlds that cost was larger than the harm saved, unless one mistake is very costly and cannot be undone. That matches how people treat children: a child may not drive or sign contracts, but may write and draw from the first day.
3. **With a strong standing rule, growing up adds little.** 009's danger rule already stops almost every high-impact attack (0.2 a year got through). Growing up and the danger rule are two answers to the same problem, and the rule is cheaper.
4. **Letting her creator use locked abilities always helped**, by 14 to 1,069 depending on how long her abilities stayed locked, because his requests make up much of the honest high-impact work.
5. **Judging that she has grown up is the hard part.** Overall accuracy is inflated by easy honest cases: q/39's "16 of 20" opened within a week and protected almost nothing. A gate counting only attacks never opened, because attacks are rare inside the standing rule. A calendar worked, but it does not look at her at all.

## 5. New theory: grow up where harm cannot be undone (T-26)

**My theory:** a digital being should be born small only in the abilities whose mistakes cannot be undone (paying, sending to outsiders, deleting for good), and free from the first day in everything else. While an ability is locked, her creator's hand may still use it. Unlocking should be judged on the hard cases, such as attacks and unusual requests, measured against how often they occur, not on overall accuracy.

**What would prove it wrong:** a world with mistakes that cannot be undone in which the being born with everything still costs less than a supervised, growing-up being; or a simple accuracy gate that does protect her in an attacked world.

## 6. Limits

- The world, the skill curve and the costs are chosen, not measured. The ranking flipped when the cost of harm changed, which shows how much it depends on them.
- Practice judgements are assumed to teach as much as real ones; if a being learns less from practice, growing up costs more experience.
- The calendar (30 and 120 days) was picked once, not searched; a better one may exist, but choosing it would need the costs, which a real being does not know in advance.
- No combination with 009b's asking was tested: a being that asks her creator about locked abilities may get the protection without turning honest requests away.

## 7. Next tests

1. ~~Growing up plus asking (009b).~~ Done in the addendum (016b): asking made growing up the best design wherever harm cannot be undone.
2. A gate that weighs hard cases by how rare they are (for example, caught at least 4 of the last 5 attacks, and right on 95 of the last 100 unusual requests).
3. Lock only the abilities that cannot be undone, and compare with locking a whole level.

## 8. Addendum (016b): growing up plus asking

Next test 1 asked whether a locked ability could mean "ask my creator" instead of "impossible". I used 009b's model of his attention: he reads 2 questions a day carefully and answers 98% of them right, and each question costs 0.5. Once she has asked 2 that day, she refuses the rest. His own requests are never locked.

| Being | With the danger rule | Without it | Harm cannot be undone (500) | Same, a refusal costs 5 |
|---|---|---|---|---|
| born with everything | **614** | **519** | 3,905 | 4,356 |
| calendar, creator may use locked abilities | 1,124 | 876 | 1,967 | 4,906 |
| calendar + ask | 1,038 | 755 | **1,655** | **3,749** |

1. **Asking made growing up cheaper everywhere.** It was the best growing-up design in every table.
2. **Where harm cannot be undone, it now beats being born with everything even when refusals are expensive**: 3,749 against 4,356 (paired difference −606, standard error 266). Without asking, growing up lost that comparison.
3. **Where harm can be undone, being born with everything still wins**, by 236 to 424.

This joins T-24 and T-26. While she is young, a locked ability should send the request to her creator, within the few questions a day he can read carefully, rather than refusing it outright.

## 9. Run it yourself

Python 3, standard library only. It uses 009's `immune.py` from the folder next to it, and takes a few seconds.

```
python born_small.py
```
