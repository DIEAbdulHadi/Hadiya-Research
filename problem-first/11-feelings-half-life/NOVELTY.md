# Are feelings as half-lives new? (checked 16 December 2026)

| Part of my rule | Verdict | Closest known work |
|---|---|---|
| Affect that fades back towards a baseline over time | **Known.** Psychology measures it as emotional inertia and models it as a process pulled back to a set point | Kuppens, Allen and Sheeber (2010), "Emotional inertia and psychological maladjustment", Psychological Science 21(7); Kuppens, Oravecz and Tuerlinckx (2010), "Feelings change: accounting for individual differences in the temporal dynamics of affect", Journal of Personality and Social Psychology 99(6) (the DynAffect model) |
| Hormone-like levels that emotions release and that then decay, driving an agent's behaviour | **Known in agents since 1997.** | Cañamero (1997), "A hormonal model of emotions for behavior control", VUB AI-Lab memo 97-06; Velásquez (1997), "Modeling emotions and other motivations in synthetic agents", AAAI; Tanguy, Willis and Bryson (2007), "Emotions as durative dynamic state for action selection", IJCAI (onsets, sustains and decays) |
| Saturation of the effect, level / (k + level) | **Known.** Michaelis-Menten kinetics (1913) and the Emax model of drug response; in psychology, diminishing returns of repeated pleasant events (hedonic adaptation) | |
| **My combination:** release, half-life and saturation as the whole of a feeling, the same three numbers for every feeling, and the closed forms in `proof/PROOF.md` (ceiling 1 + k/a; a saturated feeling lingers h × log2((2 - f0)/(1 - f0))) | **Unsure, possibly new as a stated design rule;** the parts are each known. I did not find the lingering formula stated for emotion models, but it is one line of algebra on Michaelis-Menten and would not be claimed as a discovery | |

**Honest summary.** Feelings as half-lives is a clean, testable design rule built from well-known parts. On real dialogue (`real-data-meld/`) the fading part is supported and the saturation part is not shown to matter. My own 10 December paper already reported that a tuned timer beats tuned worry by about 2% in its simulated world; that stands.

Searches were made on 16 December 2026 with general web search, and for Cañamero (1997) and Velásquez (1997) I could only read the titles and abstracts; I did not check how exactly they model decay, so I name them as relatives, not as the same rule.
