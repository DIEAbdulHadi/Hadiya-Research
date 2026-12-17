# Problem 9, model collapse: where the field stands (16 December 2026)

More and more of the images and text on the internet were made by earlier generative models, and new models are trained on that internet. Model collapse is what happens when models learn, generation after generation, from what earlier models made: they lose the rare parts of the real data and drift away from it.

## The main papers

| Paper | Finding |
|---|---|
| Shumailov et al. (2024, *Nature*), "AI models collapse when trained on recursively generated data" | Training each model only on the previous model's output makes the models forget the tails of the real data and degrade, for language models, VAEs and Gaussian mixtures |
| Alemohammad et al. (2024, ICLR), "Self-Consuming Generative Models Go MAD" | Without enough fresh real data in each generation, quality or diversity falls in self-consuming loops of image models |
| Gerstgrasser et al. (2024), "Is Model Collapse Inevitable? Breaking the Curse of Recursion by Accumulating Real and Synthetic Data" | Keeping the real data and adding each generation's synthetic data, instead of replacing it, keeps the test loss bounded |
| Kazdan et al. (2024), "Collapse or Thrive? Perils and Promises of Synthetic Data in a Self-Generating World" | With a fixed compute budget per model, accumulating slows the damage but the loss can still creep up |
| Gillman et al. (2024, ICML), "Self-Correcting Self-Consuming Loops for Generative Model Training" | Correcting generated samples toward the real distribution before training on them keeps the loop stable |
| Feng et al. (2025, ICLR), "Beyond Model Collapse: Scaling Up with Synthesized Data Requires Verification" | Selecting generated data with a verifier before training on it prevents collapse and can even help |

## What is still open

The papers above mostly assume the trainer knows which data is real and which was generated. On the real internet nobody labels it: real and generated data sit mixed in one pool. Filtering or weighting the pool with a detector of generated data is the natural answer, and it builds on known parts (verifiers as in Feng et al.; detector-based weighting is the classic density-ratio trick). How much a small set of trusted real data can do, when everything else is unlabelled, is the question stages 2 and 3 test.

Sources: [Shumailov et al. 2024](https://www.nature.com/articles/s41586-024-07566-y), [Alemohammad et al. 2024](https://arxiv.org/abs/2307.01850), [Gerstgrasser et al. 2024](https://arxiv.org/abs/2404.01413), [Kazdan et al. 2024](https://arxiv.org/abs/2410.16713), [Gillman et al. 2024](https://arxiv.org/abs/2402.07087), [Feng et al. 2025](https://arxiv.org/abs/2406.07515).
