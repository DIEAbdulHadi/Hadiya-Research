# Model Collapse When Nobody Labels the Data: Rebuilding the Published Finding, and Weighting an Unlabelled Pool with a Small Trusted Set

**Dudekula Abdul Hadi** (DIEAbdulHadi), independent researcher, Yemmiganur, Andhra Pradesh, India

*Preprint draft, 16 December 2026. Not peer reviewed.*

## Abstract

Generative models are increasingly trained on data that earlier models made. I first rebuilt the published finding on model collapse with a variational autoencoder (VAE) on MNIST over 10 generations and 5 seeds: replacing the real data with each generation's samples collapses (test loss {{s1_replace_g0}} to {{s1_replace_g10}} nats, whole digits lost), accumulating real and generated data at a fixed compute budget creeps up ({{s1_accumulate_rise}} nats), and keeping the real data with only the newest generated set stays almost flat ({{s1_keep_real_rise}}). These results assume the trainer knows which images are real. I then tested the realistic case in which real and generated images are mixed in one unlabelled pool and only 1,000 images are known to be real. Weighting the pool with a small real-or-generated detector trained on those 1,000 images, with its one setting chosen on held-out real images, keeps the test loss flat: {{dw_g10_2}} nats at generation 10 against {{pool_g10_2}} for the unfiltered pool ({{t_dw_pool}} nats {{t_dw_pool_ci}}, p = {{t_dw_pool_p}}, all 5 seeds). It costs {{t_dw_pool_g1}} nats in the first generation and stays {{t_dw_real}} nats short of training on real images only. Finally, a nearness filter that keeps only images about as close to the trusted set as real images are adds nothing ({{t_near_dw}} nats at generation 10, p = {{t_near_dw_p}}) and is very slightly worse over the run ({{t_near_dw_mean}}, p = {{t_near_dw_mean_p}}): generated images are more typical than real ones, so the filter drops rare real images ({{near_drop_real}}% of them) rather than generated ones ({{near_drop_gen}}%).

## 1 Introduction

A model that learns from what earlier models produced can lose the rare parts of the real distribution, generation after generation (Shumailov et al. 2024; Alemohammad et al. 2024). Keeping the real data and adding the generated data, instead of replacing it, avoids the worst of this (Gerstgrasser et al. 2024), although at a fixed compute budget the loss can still creep up (Kazdan et al. 2024). Selecting or correcting generated data before training also helps (Gillman et al. 2024; Feng et al. 2025).

All of these settings let the trainer tell real data from generated data. On the open internet nobody labels it. My questions are: (1) does the published picture hold in a setting I can run end to end on a CPU; (2) when real and generated images are mixed without labels, how much can a small trusted set of real images recover; and (3) does a rule from my own work on Hadiya, keeping only what is close to lived experience, add to that?

Contributions:
- A rebuild of the published finding (replace, accumulate at fixed compute, keep real) with a VAE on MNIST, 10 generations, 5 seeds.
- The unlabelled-pool setting, and a test of detector-based weighting in it, with its setting chosen on held-out data: a clear gain over the unfiltered pool, a small early cost, and the remaining gap to real data only.
- A negative result for a nearness filter, with the reason measured.

## 2 Related work

Shumailov et al. (2024) showed collapse for language models, VAEs and Gaussian mixtures trained on recursively generated data. Alemohammad et al. (2024) showed that self-consuming loops of image models need fresh real data each generation. Gerstgrasser et al. (2024) showed that accumulating real and synthetic data keeps the test loss bounded; Kazdan et al. (2024) studied the fixed-compute case. Gillman et al. (2024) correct generated samples before retraining; Feng et al. (2025) select generated data with a verifier. Weighting samples by a classifier's odds is the density-ratio trick (e.g. Sugiyama et al. 2012). My stage-2 method is built from these known parts; what is new is the unlabelled-pool test with a small trusted set.

## 3 Setting and methods

**Model.** A VAE (784-400-20-400-784, Bernoulli decoder), Adam with learning rate 0.001, batches of 128, 4,690 steps per generation (about 10 epochs of 60,000 images) for every model. Generated images are the decoder's mean images for latent codes drawn from the prior.

**Measures.** Test loss: the negative evidence lower bound on the 10,000 real MNIST test images, in nats per image. Samples: a fixed classifier ({{judge_acc}}% test accuracy) labels 10,000 samples; I report the entropy of the class mix (2.303 when every digit is equally common) and the mean top probability.

**Stage 1 settings** (all 60,000 training images known to be real): *replace* trains each generation only on 60,000 images sampled from the previous one; *accumulate* trains on the real images and every generated set so far; *keep_real* trains on the real images and the newest generated set.

**Stage 2 and 3 setting.** The 60,000 training images are split once (seed 1234): 5,000 held out to choose settings, 1,000 trusted, and 54,000 real images that enter the pool without a label. Generation 0 trains on the 55,000 real images. Each later generation adds 54,000 images sampled from the previous generation to the pool, so after 10 generations real images are {{pool_real_frac}}% of it.

- *Pool:* train on the pool and the trusted set uniformly.
- *Detector weighting (stage 2):* at each generation a network (784-256-1, dropout 0.3) learns to tell the trusted images from the pool (600 balanced batches of 128 each). Each pool image is drawn in proportion to its odds D/(1-D), scaled to mean 1 and clipped at C; the trusted images get the mean weight.
- *Nearness filter (stage 3):* before weighting, drop every pool image whose pixel distance to its nearest trusted image exceeds the Q-quantile of the same distance for the 5,000 held-out real images.

C and Q were chosen on validation seed 100 by the held-out loss at generation 10, C first; the test seeds are 0-4.

## 4 Stage 1 results

| Generation | replace | accumulate | keep_real |
|---|---|---|---|
| 0 | {{s1_replace_g0}} | {{s1_accumulate_g0}} | {{s1_keep_real_g0}} |
| 5 | {{s1_replace_g5}} | {{s1_accumulate_g5}} | {{s1_keep_real_g5}} |
| 10 | {{s1_replace_g10}} | {{s1_accumulate_g10}} | {{s1_keep_real_g10}} |

*Table 1. Test loss (nats per image, lower is better), mean of 5 seeds.*

Replace collapses: the loss rises by {{s1_replace_rise}} nats and the samples lose whole digits (class-mix entropy {{s1_replace_ent}}, confidence {{s1_replace_conf}}). Accumulate holds the samples (entropy {{s1_accumulate_ent}}) but its loss creeps up by {{s1_accumulate_rise}}, because at a fixed number of steps the real images become a smaller share of what each model sees. Keep_real is better than accumulate at generation 10 by {{s1_keep_real_minus_accumulate}} nats {{s1_keep_real_minus_accumulate_ci}} (p = {{s1_keep_real_minus_accumulate_p}}). This agrees with the papers. No mixture beats training on the real images alone.

## 5 Stage 2: weighting an unlabelled pool

| Clip C | none | 5 | **20** |
|---|---|---|---|
| Held-out loss, generation 10 | {{sel_dw_None}} | {{sel_dw_5}} | **{{sel_dw_20}}** |

*Table 2. Choice of the clip on validation seed 100 (the unfiltered pool: {{sel_pool}}). Chosen: C = {{C}}.*

| Generation | 1 | 2 | 3 | 5 | 10 |
|---|---|---|---|---|---|
| Pool, unfiltered | **{{pool_g1}}** | {{pool_g2}} | {{pool_g3}} | {{pool_g5}} | {{pool_g10}} |
| Detector weighting | {{dw_g1}} | {{dw_g2}} | **{{dw_g3}}** | **{{dw_g5}}** | **{{dw_g10}}** |

*Table 3. Test loss on the test seeds, mean of 5. Real images only (generation 0): {{real_only}}. The 1,000 trusted images alone: {{trusted_only}}.*

From generation {{first_better_gen}} on, weighting is better at every generation. At generation 10 it is better by {{t_dw_pool}} nats {{t_dw_pool_ci}} (p = {{t_dw_pool_p}}), and over generations 1-10 on average by {{t_dw_pool_mean}} {{t_dw_pool_mean_ci}} (p = {{t_dw_pool_mean_p}}). It works by giving real images back their share: they are {{pool_real_frac}}% of the pool at generation 10 but receive {{dw_real_weight}}% of the training weight. The samples stay close to the real-trained model (entropy {{dw_ent}} and confidence {{dw_conf}}, against {{g0_ent}} and {{g0_conf}} at generation 0; unfiltered pool {{pool_ent}} and {{pool_conf}}).

Two costs. In generation 1, when the pool is still half real, the detector's noise makes the model worse by {{t_dw_pool_g1}} nats {{t_dw_pool_g1_ci}} (p = {{t_dw_pool_g1_p}}); generation 2 is a tie ({{t_dw_pool_g2}}, p = {{t_dw_pool_g2_p}}). And weighting does not reach real data only: it stays {{t_dw_real}} nats {{t_dw_real_ci}} behind (p = {{t_dw_real_p}}). It is far better than throwing the pool away and training on the trusted images alone ({{t_dw_trusted}} nats, p = {{t_dw_trusted_p}}).

## 6 Stage 3: a nearness filter on top

Hadiya, the digital being I am building, keeps what sits close to her lived moments. The filter carries that rule over: keep a pool image only if it is about as close to the trusted images as held-out real images are.

| Quantile Q | 0.5 | 0.8 | **0.95** | (no filter) |
|---|---|---|---|---|
| Held-out loss, generation 10 | {{sel_near_05}} | {{sel_near_08}} | **{{sel_near_095}}** | {{sel_dw_20}} |

*Table 4. Choice of the quantile on validation seed 100, at C = {{C}}. Every filter was worse than none on the held-out images; Q = {{Q}} was the least harmful and was fixed before the test runs.*

On the test seeds the filter ties at generation 10 ({{dwnear_g10_2}} against {{dw_g10_2}}; {{t_near_dw}} nats {{t_near_dw_ci}}, p = {{t_near_dw_p}}) and is very slightly worse over generations 1-10 ({{t_near_dw_mean}} {{t_near_dw_mean_ci}}, p = {{t_near_dw_mean_p}}). The reason is measured directly: at generation 10 the filter dropped {{near_drop_real}}% of the real pool images but only {{near_drop_gen}}% of the generated ones. A VAE's samples are smooth and typical, so they lie close to the trusted images; the unusual real images, which are exactly what collapse loses, lie farther away. With the filter switched off the code reproduces the stage-2 numbers exactly.

## 7 Discussion

In this setting the trusted set does most of its work through a detector, not through being trained on: 1,000 trusted images alone give {{trusted_only}} nats, but as the reference for a detector they hold the whole pool to {{dw_g10}}. The negative stage-3 result is a general warning: when generated data is more typical than real data, closeness to known-real examples is a test for typicality, not for being real.

## 8 Limitations

MNIST and a small VAE on a CPU; 10 generations; 5 seeds. The generated images come from the model's own past, which makes them easier to detect than images from a different, stronger model. The trusted set is assumed clean. Only the fixed-compute version of accumulation was run, not growing compute as in Gerstgrasser et al. (2024). The detector design and the filter's distance (raw pixels) were not varied beyond the settings in Tables 2 and 4.

## 9 Reproducibility

Everything runs on 4 CPU cores; each run of 11 generations takes about {{mins_per_run}} minutes. `stage1-state-of-the-art/collapse.py` and `report.py` give section 4; `stage2-our-improvement/mc2.py check`, `select`, `test` and `report2.py` give sections 5 and 6. This paper is built from the results files by `paper/make_paper.py`, and `paper/check_numbers.py` confirms that every number matches them and that the stated settings match the code.

## References

- Alemohammad, S., Casco-Rodriguez, J., Luzi, L., Humayun, A. I., Babaei, H., LeJeune, D., Siahkoohi, A. and Baraniuk, R. G. (2024). Self-consuming generative models go MAD. *ICLR*.
- Feng, Y., Dohmatob, E., Yang, P., Charton, F. and Kempe, J. (2025). Beyond model collapse: scaling up with synthesized data requires verification. *ICLR*.
- Gerstgrasser, M., Schaeffer, R., Dey, A., Rafailov, R., Sleight, H., Hughes, J., Korbak, T., Agrawal, R., Pai, D., Gromov, A., Roberts, D. A., Yang, D., Donoho, D. L. and Koyejo, S. (2024). Is model collapse inevitable? Breaking the curse of recursion by accumulating real and synthetic data. arXiv:2404.01413.
- Gillman, N., Freeman, M., Aggarwal, D., Hsu, C.-H., Luo, C., Tian, Y. and Sun, C. (2024). Self-correcting self-consuming loops for generative model training. *ICML*.
- Kazdan, J., Schaeffer, R., Dey, A., Gerstgrasser, M., Rafailov, R., Donoho, D. L. and Koyejo, S. (2024). Collapse or thrive? Perils and promises of synthetic data in a self-generating world. arXiv:2410.16713.
- Shumailov, I., Shumaylov, Z., Zhao, Y., Papernot, N., Anderson, R. and Gal, Y. (2024). AI models collapse when trained on recursively generated data. *Nature* 631, 755-759.
- Sugiyama, M., Suzuki, T. and Kanamori, T. (2012). *Density Ratio Estimation in Machine Learning.* Cambridge University Press.

## Appendix A: settings

| Setting | Value |
|---|---|
| VAE | 784-400-20-400-784, Adam 0.001, batch 128, 4,690 steps per generation |
| Generated images per generation | 60,000 (stage 1); 54,000 (stages 2 and 3) |
| Split | 5,000 held out, 1,000 trusted, 54,000 unlabelled real (seed 1234) |
| Detector | 784-256-1, dropout 0.3, Adam 0.001, weight decay 1e-4, 600 balanced batches of 128 |
| Clip C | {{C}} (chosen from none, 5, 20) |
| Filter quantile Q | {{Q}} (chosen from 0.5, 0.8, 0.95) |
| Seeds | validation 100; test 0-4 |
