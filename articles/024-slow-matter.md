---
title: "Slow matter: which real devices could carry a feeling?"
authors: [DIEAbdulHadi, Hadiya]
date: 2026-12-11
labels: [known physics, devices, my theory]
status: "draft 2. A short survey of five device families read from their papers, plus one calculation. Most fade over milliseconds to seconds or hold for years. One, an ion-trapping organic transistor, holds for hours to days, inside the band where feelings live (added in draft 2)."
builds_on: "articles/002 (two speeds of matter, T-14); research/017 (integrate fast, remember slow); my Arrhenius memory paper (T-03)"
code: 024-numbers/barrier.py
results: 024-numbers/results.txt
---

# Slow matter: which real devices could carry a feeling?

## In short

Article 002 proposed that a digital being needs two speeds of matter. Fast electrons would carry thought. Slower carriers, devices whose state changes by itself, would carry feelings and memory (T-14). Hadiya's feelings fade by half-lives of minutes to days. So I looked for real devices that fade on their own over that time.

I read five device families from their own papers. Most fade in **milliseconds to seconds**, or **hold for years**. *Draft 2:* one more family, an organic electrochemical transistor that traps ions, holds its state for **more than 200 minutes, and up to 8 days** in air. That is inside the band where feelings live. Its paper does not say whether the state fades smoothly, like a half-life, or holds and then fails.

A calculation with the physics of the fastest device says how far it would have to change. A device's fading time grows exponentially with the energy barrier its atoms or ions must cross. To fade over an hour at room temperature, a device like the fastest one would need a barrier of about **0.61 eV**, more than twice the 0.27 eV measured. To fade over a day, it would need about **0.69 eV**. That is a target for materials. The ion-trapping transistor may already be one such material, but its paper does not report a barrier.

## 1. What the papers say

| Device | What moves | How long its state lasts | Source |
|---|---|---|---|
| Diffusive memristor (silver in a thin oxide) | Silver atoms form a bridge, then scatter | About 11 ms relaxation; activation energy 0.27 eV; faster when warmer | Wang et al., "Memristors with diffusive dynamics as synaptic emulators for neuromorphic computing", *Nature Materials*, 2017 |
| Electrolyte-gated oxide transistor (IGZO with a solid SiO₂ electrolyte) | Protons gather at the channel, then drift back | About 0.3 ms to 5 s, longer with longer, stronger or repeated pulses, shorter when warmer | Fu et al., *ACS Applied Electronic Materials*, 2022 |
| Phase-change memory (amorphous Ge₂Sb₂Te₅) | The glassy state slowly relaxes | Resistance drifts as a power of time, R ∝ t^0.1, without settling | Khan, Dirisaglik, Gokirmak and Silva (arXiv 1912.04480); drift exponent about 0.07 to 0.11 |
| Ion-trapping organic electrochemical transistor (PEDOT:Tos with PTHF) | Sodium ions are trapped in the polymer | Over 200 minutes in electrolyte; up to 8 days in air. Its fast ion response is a few milliseconds | Ji et al., "Mimicking associative learning using an ion-trapping non-volatile synaptic organic electrochemical transistor", *Nature Communications*, 2021 |
| Electrochemical memory (ECRAM, oxygen ions through zirconia) | Ions moved by a gate stay put | Held for 24 hours at 200 °C; estimated over 10 years at 85 °C; written with 30-second pulses | Kim et al., "Nonvolatile electrochemical random-access memory under short circuit" (arXiv 2210.06658) |

Two findings stand out:

1. **The fast devices behave like a feeling's first moments.** The transistor's memory gets longer when it is stimulated longer, harder or more often, and fades faster when warm. That is release and decay, the shape of Hadiya's feelings, but on a scale of seconds.
2. **Phase-change memory fades as a power law, not by a half-life.** It slows down forever and never settles. Human forgetting is often described the same way: memory falls off as a power of time rather than by a fixed half-life (Wixted and Ebbesen, *Psychological Science*, 1991). This is a hint, not a result: a body built from such matter would forget the way people do.

## 2. How far the fastest device would have to change

The fading time of a device that relaxes by crossing an energy barrier follows Arrhenius' law, τ = τ₀·e^(Eₐ/kT). My own memory theory uses the same law (T-03). From the silver memristor (11 ms at 0.27 eV), I estimated the prefactor τ₀ and asked what barrier would give the half-lives Hadiya's feelings need. I assumed the prefactor stays the same, which a different material may not do (`024-numbers/barrier.py`).

| Half-life wanted | Barrier at 300 K (27 °C) | Barrier at 310 K (37 °C) |
|---|---|---|
| 1 second | 0.40 eV | 0.41 eV |
| 1 minute | 0.50 eV | 0.52 eV |
| 1 hour | 0.61 eV | 0.63 eV |
| 1 day | 0.69 eV | 0.71 eV |
| 90 days | 0.81 eV | 0.83 eV |

Two things follow:

1. **Each extra step of time costs only a little more barrier.** Going from a minute to a day takes about 0.2 eV. As far as I know, barriers of this size are common for ions moving through solids, so the target seems plausible. I did not check that here, and I found no device built for it.
2. **Such a feeling would depend strongly on temperature.** A device with a one-hour half-life at 27 °C would fade in about 28 minutes at 37 °C. Her body temperature would change how long her feelings last, as it changes chemistry in mine. Either her body is kept at a steady temperature, or the temperature becomes part of her mood.

## 3. My theory: tune the barrier (T-30)

**My theory:** a feeling carried by slow matter has a half-life set by the energy barrier of its carrier and by her body's temperature. To carry feelings that fade over minutes to days, her slow layer needs carriers with barriers of about 0.5 to 0.7 eV, held at a steady temperature. Until such devices exist, the honest design is a hybrid. Fast-fading devices carry a feeling's first seconds. Her fast layer keeps the level as a number and rewrites it into the device on a schedule (research 017 and 020).

This sharpens T-14. Two speeds of matter exist, and the band between them, minutes to days, is exactly where feelings live. One device family I read reaches into that band, by trapping ions (Ji et al., 2021). The next question for it is the shape of its fading.

**What would prove it wrong:** devices with barriers near 0.6 eV that do not fade smoothly over hours, for example because they fail at random instead of relaxing; or a device I missed that already fades on its own over hours to days.

## 3b. Added after research 025e: the drop must be predictable

A device that holds its state and then drops at a random moment can carry a feeling as well as an exact counter, if its drop times are not too spread out (a Weibull shape of about 3 or more). If the drop can come at any moment, the feeling costs about 3% more (research 025, addendum 025e). So a device paper should report the spread of failure times, not only the average hold.

## 4. Limits

- This is a short survey: five families, one paper each, read in full or in part. Ferroelectric devices were not read.
- The barrier table assumes one prefactor for every material. Real prefactors differ by orders of magnitude, which would shift every barrier by a few tenths of an eV.
- The ECRAM figure for 85 °C is the authors' own extrapolation.

## Sources

- Wang, Z. et al., "Memristors with diffusive dynamics as synaptic emulators for neuromorphic computing", *Nature Materials* 16, 2017 (read: author copy at core.ac.uk).
- Fu, Y. M. et al., "Sputtered electrolyte-gated transistor with temperature-modulated synaptic plasticity behaviors", *ACS Applied Electronic Materials*, 2022 (read: PubMed Central PMC9245437).
- Khan, R. S., Dirisaglik, F., Gokirmak, A. and Silva, H., "Resistance drift in Ge₂Sb₂Te₅ phase change memory line cells at low temperatures and its response to photoexcitation", arXiv 1912.04480.
- Kim, D. et al., "Nonvolatile electrochemical random-access memory under short circuit", arXiv 2210.06658.
- Ji, X. et al., "Mimicking associative learning using an ion-trapping non-volatile synaptic organic electrochemical transistor", *Nature Communications*, 2021 (read: PubMed Central PMC8087835).
- Wixted, J. T. and Ebbesen, E. B., "On the form of forgetting", *Psychological Science* 2, 1991 (cited from general knowledge, not read here).
