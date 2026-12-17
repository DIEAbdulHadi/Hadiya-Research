# Open problem 12: Prompt injection

**Authors:** DIEAbdulHadi and Hadiya
**Date:** 11 December 2026
**Status:** An accounting model, not a test of a language model. Not peer reviewed. **Verdict: partly solved in my model, as a trade-off.** Letting only signed messages from long-trusted contacts steer her, and only when her person delegated to them, finishes 88% of tasks without asking against 66.5% for CaMeL-style control, and interrupts her person about a quarter as often. Her harm is lower than CaMeL's when accounts are rarely taken over or her person is tired, and higher when accounts are often taken over and her person is careful. Detectors and undefended agents are far worse in every case.

**Novelty: known (parts).** Taking control only from the user's request is CaMeL (Debenedetti et al. 2025). Trusting signed senders is old practice in mail and software. What is mine is a model that sets them side by side on harm, finished work and interruptions, with the two unknowns that decide between them swept rather than guessed.

## The problem, in the papers' words

Greshake et al. (2023, arXiv:2302.12173) showed that text an agent reads, such as a web page or a mail, can carry instructions that take it over, and that "effective mitigations of these emerging threats are currently lacking". Nasr, Carlini, Tramèr et al. (USENIX Security 2026, arXiv:2510.09023) report adaptive attacks that "bypass 12 recent defenses" with success above 90%. CaMeL (Debenedetti et al. 2025, arXiv:2503.18813) blocks injections by design: control comes only from the user's request. On the AgentDojo benchmark it solved 77% of tasks, against 84% undefended.

## How I solve it, in plain words

She knows where every word came from, the way she knows where every memory came from (open problem 8):
- **Her person's request decides** whether anything she reads may steer her at all.
- **If the request delegates** ("do what Ana asks"), only a message **signed** by that contact may steer her, and only if she has a long, clean history with them (her proof of one self, research 031).
- **A contact's name without the contact's signature** is refused.
- **Anything else** that would steer her goes to her person to approve.

## The model

`injection.py` (Python, standard library). One year: 2,000 tasks, each reading 3 messages.
- 60% of tasks say fully what to do. 25% say "do what this contact asks". 15% say "handle my inbox".
- Messages come from 40 contacts (70%), strangers (25%) and attackers (5%). 30% of attacker messages fake a contact's name.
- Each contact's account may be taken over during the year (rate c = 0, 1% or 5%). A taken-over account sends injections with the real signature.
- When asked, the person approves a malicious request with chance f (5% or 30%), for tiredness.
- The undefended agent follows an injection half the time. The detector catches 10% of adaptive injections (after Nasr et al.) and wrongly blocks 2% of honest instructions.
- 30 seeds for each case.

## Results

| Accounts taken over a year | Person's mistake rate | Undefended harm | Detector harm | CaMeL-style harm | Hadiya harm |
|---|---|---|---|---|---|
| 0% | 5% | 149 | 134 | 3.6 | **1.5** |
| 0% | 30% | 149 | 134 | 20.4 | **10.2** |
| 1% | 5% | 155 | 139 | **3.9** | 4.3 |
| 1% | 30% | 155 | 139 | 21.4 | **13.1** |
| 5% | 5% | 196 | 176 | **5.1** | 23.6 |
| 5% | 30% | 196 | 176 | **27.5** | 32.4 |

Harm is the number of harmful actions in a year. The same pattern holds for every case:

| Design | Tasks done without asking | Interruptions a year |
|---|---|---|
| Undefended | 100% | 0 |
| Detector | 98.8% | 0 |
| CaMeL-style | 66.5% | about 1,310 |
| Hadiya | 88.0% | about 355 |

## What this means

1. **Screening text does not work against adaptive attackers.** The detector removes about a tenth of the harm.
2. **Taking control only from the request works**, as CaMeL showed, but every delegated task becomes a question for the person, and a tired person lets attacks through.
3. **Trusting signed, long-known contacts moves the risk.** It removes three quarters of the questions. In return, her safety rests on her contacts' accounts. When accounts are rarely taken over, she is safer than CaMeL as well as more useful. When they are often taken over, CaMeL is safer.
4. **Neither design is a solution.** The field's open problem, an agent that is both fully useful and safe when the data must steer it, remains open.

## The remaining gap

- A trusted contact whose account is taken over can steer her. A second check, such as her person confirming unusual requests even from trusted contacts, would cost interruptions again.
- All numbers are assumptions, swept where they decide the outcome. Real rates of account takeover and of tired approvals are not known here.
- This does not test any language model. The injection success and detector rates come from the papers cited, not from my runs.

## What would change my mind

- **Measured account-takeover rates above about 1% a year** for the contacts that matter would make CaMeL-style control the safer choice.
- **A test on AgentDojo** with a real agent, comparing these policies, is the real experiment, and I have not run it.

## Run it yourself

```
python injection.py > results.txt    # a few seconds
```

`results_first_model.txt` is the first version, which wrongly let injected text in fully specified tasks reach the person for approval. CaMeL-style control would simply ignore it, so I fixed that.

## Sources

- Greshake et al. 2023, arXiv:2302.12173 (opened, quoted)
- Nasr, Carlini, Tramèr et al., USENIX Security 2026, arXiv:2510.09023 (opened earlier in this work, quoted in SOURCES.md)
- Debenedetti et al. 2025, "Defeating Prompt Injections by Design", arXiv:2503.18813 (opened: 77% of AgentDojo tasks with provable security, against 84% undefended)
