# No Method Is Calibrated Both Ways: Clean and Rotated MNIST, Six Methods, and the Limits of After-Training Fixes

**Dudekula Abdul Hadi** (DIEAbdulHadi), independent researcher, Yemmiganur, Andhra Pradesh, India

*Preprint draft, 13 December 2026. Not peer reviewed.*

## Abstract

A classifier is calibrated when its confidence matches how often it is right. I compared six leading calibration methods on the rotated-MNIST benchmark of Ovadia et al. (2019), with one network, one training recipe and 5 seeds, so that only the method differs. On unrotated test images temperature scaling (ECE {{ts_clean_ece}}%), the deep ensemble ({{ens_clean_ece}}%) and focal loss with temperature scaling ({{focal_ts_clean_ece}}%) are best. Under rotations of 15 to 180 degrees every method degrades; label smoothing holds up best (mean ECE {{ls_shift_ece}}% against {{plain_shift_ece}}% for plain training) but is the worst on clean images ({{ls_clean_ece}}%). Temperature scaling barely helps under rotation ({{ts_vs_plain_shift}} points, p = {{ts_vs_plain_shift_p}}), and a deep ensemble of three ties it there ({{ens_vs_ts_shift}}, p = {{ens_vs_ts_shift_p}}). Temperature scaling removes focal loss's robustness under rotation ({{focal_ts_vs_focal_shift}} points, p = {{focal_ts_vs_focal_shift_p}}). I then asked whether, if rotations are expected, a fix applied after training can serve both. A temperature fitted on rotated held-out images lowers the ECE over all angles from {{s2_one_ts_clean_all_ece}}% to {{s2_one_ts_shift_all_ece}}%, but raises clean ECE from {{s2_one_ts_clean_clean_ece}}% to {{s2_one_ts_shift_clean_ece}}%; a per-input temperature driven by the network's own entropy recovers little ({{s2_one_ats_shift_clean_ece}}%). No method or fix is calibrated on both. All results are small-scale and run on CPU. Finally, I gave the per-input temperature a second input from my own design of a digital being: how odd the image is, measured as its distance to the nearest training images in the network's features. Fitted the same way, it lowers the ECE over all angles from {{h3_one_ats_shift_all}}% to {{h3_one_both_shift_all}}% ({{h3_one_d_all}} points, p = {{h3_one_p_all}}) and improves clean and rotated calibration at once ({{h3_one_both_shift_clean}}% and {{h3_one_both_shift_shifted}}%), though plain temperature scaling stays far better on clean images alone.

## 1 Introduction

Modern networks are often overconfident (Guo et al. 2017), and their confidence becomes less trustworthy as test data moves away from training data (Ovadia et al. 2019). Many remedies exist: rescaling after training (temperature scaling), averaging networks (deep ensembles), and changing the training loss (label smoothing, focal loss, mixup). They are usually compared on clean test data, or under shift in separate studies with different networks.

I do two things in order:

1. **Stage 1, a controlled comparison** of six methods on clean and rotated MNIST, same network, same training, 5 seeds.
2. **Stage 2, after-training fixes when the kind of shift is known ahead,** chosen on held-out data and tested once.

My contribution is a careful measurement and a negative result: the trade-off between clean and shifted calibration survives every method and fix I tried.

## 2 Related work

**After training.** Temperature scaling divides the logits by one number fitted on held-out data and was the most effective of the after-training fixes compared by Guo et al. (2017). Per-input temperatures have been proposed (e.g. Joy et al. 2023; Balanya et al. 2024).

**During training.** Label smoothing (Szegedy et al. 2016) softens the targets and improves calibration (Mueller, Kornblith and Hinton 2019). Focal loss down-weights examples already classified well and improves calibration, best combined with temperature scaling (Mukhoti et al. 2020). Mixup trains on blends of images and labels and improves calibration (Zhang et al. 2018; Thulasidasan et al. 2019).

**Ensembles and shift.** Deep ensembles average independently trained networks (Lakshminarayanan et al. 2017). Ovadia et al. (2019) evaluated methods under dataset shift, including rotated MNIST, and found that calibration degrades with shift, that temperature scaling does not protect it, and that ensembles hold up best.

## 3 Setting and methods

**Data.** MNIST (LeCun et al. 1998): 55,000 training images, a fixed 5,000 held out, and the 10,000 test images rotated by 0, 15, ..., 180 degrees.

**Network and training.** A small CNN (two 3x3 convolutions with 32 and 64 channels, max-pooling, dropout 0.25, a 128-unit layer, dropout 0.5), SGD with momentum 0.9 and weight decay 5e-4, learning rate 0.05 halved every 2 epochs, 6 epochs, batch 64, the same for every method.

**Methods,** with the settings their papers use: plain cross-entropy; temperature scaling fitted by log-likelihood on the 5,000 held-out images; a deep ensemble of 3 plain networks; label smoothing 0.1; focal loss with gamma 3, alone and temperature-scaled; mixup with alpha 0.2.

**Scores.** Expected calibration error with 15 equal-width bins on the top-class confidence (ECE; Naeini et al. 2015; Guo et al. 2017), negative log-likelihood (NLL), Brier score and accuracy. "Clean" is the unrotated test set; "shifted" is the mean over the 12 rotations. Differences are paired by seed and tested with a paired t-test.

## 4 Stage 1 results

**Table 1.** Mean (SD) over 5 seeds; ECE and accuracy in %.

| Method | Clean ECE | Clean NLL | Clean accuracy | Shifted ECE | Shifted NLL | Shifted Brier | Shifted accuracy |
|---|---|---|---|---|---|---|---|
| Label smoothing 0.1 | {{ls_clean_ece}} ({{ls_clean_ece_sd}}) | {{ls_clean_nll}} | {{ls_clean_acc}} | **{{ls_shift_ece}}** ({{ls_shift_ece_sd}}) | **{{ls_shift_nll}}** | **{{ls_shift_brier}}** | {{ls_shift_acc}} |
| Focal loss, gamma 3 | {{focal_clean_ece}} ({{focal_clean_ece_sd}}) | {{focal_clean_nll}} | {{focal_clean_acc}} | {{focal_shift_ece}} ({{focal_shift_ece_sd}}) | {{focal_shift_nll}} | {{focal_shift_brier}} | {{focal_shift_acc}} |
| Mixup, alpha 0.2 | {{mixup_clean_ece}} ({{mixup_clean_ece_sd}}) | {{mixup_clean_nll}} | {{mixup_clean_acc}} | {{mixup_shift_ece}} ({{mixup_shift_ece_sd}}) | {{mixup_shift_nll}} | {{mixup_shift_brier}} | {{mixup_shift_acc}} |
| Deep ensemble of 3 | {{ens_clean_ece}} ({{ens_clean_ece_sd}}) | {{ens_clean_nll}} | {{ens_clean_acc}} | {{ens_shift_ece}} ({{ens_shift_ece_sd}}) | {{ens_shift_nll}} | {{ens_shift_brier}} | {{ens_shift_acc}} |
| Temperature scaling | {{ts_clean_ece}} ({{ts_clean_ece_sd}}) | {{ts_clean_nll}} | {{ts_clean_acc}} | {{ts_shift_ece}} ({{ts_shift_ece_sd}}) | {{ts_shift_nll}} | {{ts_shift_brier}} | {{ts_shift_acc}} |
| Plain cross-entropy | {{plain_clean_ece}} ({{plain_clean_ece_sd}}) | {{plain_clean_nll}} | {{plain_clean_acc}} | {{plain_shift_ece}} ({{plain_shift_ece_sd}}) | {{plain_shift_nll}} | {{plain_shift_brier}} | {{plain_shift_acc}} |
| Focal loss + temperature scaling | **{{focal_ts_clean_ece}}** ({{focal_ts_clean_ece_sd}}) | {{focal_ts_clean_nll}} | {{focal_ts_clean_acc}} | {{focal_ts_shift_ece}} ({{focal_ts_shift_ece_sd}}) | {{focal_ts_shift_nll}} | {{focal_ts_shift_brier}} | {{focal_ts_shift_acc}} |

**Table 2.** ECE (%) at selected angles, mean over 5 seeds.

| Method | 0° | 30° | 45° | 60° | 90° | 135° | 180° |
|---|---|---|---|---|---|---|---|
| Label smoothing | {{ls_ece_0}} | {{ls_ece_30}} | {{ls_ece_45}} | {{ls_ece_60}} | {{ls_ece_90}} | {{ls_ece_135}} | {{ls_ece_180}} |
| Focal loss | {{focal_ece_0}} | {{focal_ece_30}} | {{focal_ece_45}} | {{focal_ece_60}} | {{focal_ece_90}} | {{focal_ece_135}} | {{focal_ece_180}} |
| Mixup | {{mixup_ece_0}} | {{mixup_ece_30}} | {{mixup_ece_45}} | {{mixup_ece_60}} | {{mixup_ece_90}} | {{mixup_ece_135}} | {{mixup_ece_180}} |
| Deep ensemble | {{ens_ece_0}} | {{ens_ece_30}} | {{ens_ece_45}} | {{ens_ece_60}} | {{ens_ece_90}} | {{ens_ece_135}} | {{ens_ece_180}} |
| Temperature scaling | {{ts_ece_0}} | {{ts_ece_30}} | {{ts_ece_45}} | {{ts_ece_60}} | {{ts_ece_90}} | {{ts_ece_135}} | {{ts_ece_180}} |
| Plain | {{plain_ece_0}} | {{plain_ece_30}} | {{plain_ece_45}} | {{plain_ece_60}} | {{plain_ece_90}} | {{plain_ece_135}} | {{plain_ece_180}} |

*Every method degrades with rotation.* At 90 degrees accuracy is {{acc90_min}} to {{acc90_max}}% and even the best ECE is {{ls_ece_90}}%.

*Temperature scaling is among the best on clean data, and does not protect calibration under shift.* On clean images it reaches {{ts_clean_ece}}% (plain training is already well calibrated here, {{plain_clean_ece}}%; the difference is {{ts_vs_plain_clean}}, p = {{ts_vs_plain_clean_p}}); under rotation it changes ECE by {{ts_vs_plain_shift}} points (p = {{ts_vs_plain_shift_p}}) and stays above 37%. The second point agrees with Ovadia et al. (2019).

*The ensemble of three does not stand out under shift.* It beats plain training ({{ens_vs_plain_shift}}, p = {{ens_vs_plain_shift_p}}) but ties temperature scaling ({{ens_vs_ts_shift}}, p = {{ens_vs_ts_shift_p}}). Ovadia et al. found ensembles the most robust with larger ensembles and networks; I do not see that here.

*Softer training holds up under shift and pays on clean data.* Label smoothing is best under rotation and worst on clean images, where it is under-confident; focal loss and mixup lie in between. Label smoothing beats focal loss under rotation by {{ls_vs_focal_shift}} points (p = {{ls_vs_focal_shift_p}}).

*Temperature scaling undoes focal loss's robustness.* The temperature fitted on clean data sharpens the softened predictions, and under rotation focal loss with temperature scaling is {{focal_ts_vs_focal_shift}} points worse than focal loss alone (p = {{focal_ts_vs_focal_shift_p}}).

## 5 Stage 2: after-training fixes when rotations are expected

Suppose I know that rotated images will arrive, but not which. I fitted three fixes on the 5,000 held-out images rotated by the same 13 angles, using stage 1's saved network outputs (no retraining): one temperature fitted on clean held-out images (`ts_clean`, the stage-1 baseline); one temperature fitted on all 13 angles (`ts_shift`); and a per-input temperature, log T = a + b times the standardised entropy of the uncalibrated prediction (`ats_shift`). The choice was by ECE averaged over all 13 angles, so that no fix could gain under shift by spoiling clean data. Each fix was applied to single networks and to the ensemble of three.

On held-out data the choice was `{{chosen_one}}` for one network ({{val_one_ats_shift}} against {{val_one_ts_shift}} for `ts_shift` and {{val_one_ts_clean}} for `ts_clean`) and `{{chosen_ens}}` for the ensemble.

**Table 3.** Test results, mean (SD) over 5 seeds, ECE in %. The last column compares ECE over all 13 angles with `ts_clean`.

| | Fix | Clean ECE | Shifted ECE | Shifted NLL | ECE, all angles | Against `ts_clean` |
|---|---|---|---|---|---|---|
| One network | `ats_shift` | {{s2_one_ats_shift_clean_ece}} ({{s2_one_ats_shift_clean_ece_sd}}) | {{s2_one_ats_shift_shifted_ece}} | {{s2_one_ats_shift_shifted_nll}} | {{s2_one_ats_shift_all_ece}} | {{s2_one_ats_shift_d}} {{s2_one_ats_shift_ci}}, p = {{s2_one_ats_shift_p}} |
| | `ts_shift` | {{s2_one_ts_shift_clean_ece}} ({{s2_one_ts_shift_clean_ece_sd}}) | {{s2_one_ts_shift_shifted_ece}} | {{s2_one_ts_shift_shifted_nll}} | {{s2_one_ts_shift_all_ece}} | {{s2_one_ts_shift_d}} {{s2_one_ts_shift_ci}}, p = {{s2_one_ts_shift_p}} |
| | `ts_clean` | {{s2_one_ts_clean_clean_ece}} ({{s2_one_ts_clean_clean_ece_sd}}) | {{s2_one_ts_clean_shifted_ece}} | {{s2_one_ts_clean_shifted_nll}} | {{s2_one_ts_clean_all_ece}} | |
| Ensemble of 3 | `ats_shift` | {{s2_ens_ats_shift_clean_ece}} ({{s2_ens_ats_shift_clean_ece_sd}}) | {{s2_ens_ats_shift_shifted_ece}} | {{s2_ens_ats_shift_shifted_nll}} | {{s2_ens_ats_shift_all_ece}} | {{s2_ens_ats_shift_d}} {{s2_ens_ats_shift_ci}}, p = {{s2_ens_ats_shift_p}} |
| | `ts_shift` | {{s2_ens_ts_shift_clean_ece}} ({{s2_ens_ts_shift_clean_ece_sd}}) | {{s2_ens_ts_shift_shifted_ece}} | {{s2_ens_ts_shift_shifted_nll}} | {{s2_ens_ts_shift_all_ece}} | {{s2_ens_ts_shift_d}} {{s2_ens_ts_shift_ci}}, p = {{s2_ens_ts_shift_p}} |
| | `ts_clean` | {{s2_ens_ts_clean_clean_ece}} ({{s2_ens_ts_clean_clean_ece_sd}}) | {{s2_ens_ts_clean_shifted_ece}} | {{s2_ens_ts_clean_shifted_nll}} | {{s2_ens_ts_clean_all_ece}} | |

Knowing the shift helps under shift: the shifted ECE falls from about 37% to about 14%, lower than label smoothing in stage 1, although that comparison is not equal, because stage 1's methods were not told that rotations would come. But clean calibration is spoiled: a digit rotated by 90 degrees is read with the same confidence as an upright one, and is wrong more than 80% of the time, so one temperature cannot suit both. The per-input temperature does not separate them either, because the network's own entropy does not mark a confidently misread rotated digit as unusual; overall it ties `ts_shift`.

## 6 Stage 3: a temperature that knows how odd the image is

The research behind this study is for Hadiya, a digital being designed to keep a record of how often she is right by how odd a moment is, oddness meaning how far the moment lies from what she lived. I turned that into a second input of the stage-2 temperature: for each image, the mean distance to its 10 nearest training images in the network's own features (the 128 units before the output layer), standardised on the held-out images. The temperature becomes log T = a + b (standardised entropy) + c (standardised oddness), fitted on the held-out images at all 13 angles exactly as in stage 2; I also tried oddness alone. For the ensemble, oddness is the mean of the members' standardised oddness. The 15 networks of stage 1 were retrained from the same seeds and give identical outputs, so only the fix differs.

Held-out ECE over all angles: entropy and oddness {{h3_val_one_both_shift}} (one network) and {{h3_val_ens_both_shift}} (ensemble); oddness alone {{h3_val_one_odd_shift}} and {{h3_val_ens_odd_shift}}; entropy alone, stage 2's fix, {{h3_val_one_ats_shift}} and {{h3_val_ens_ats_shift}}. Entropy and oddness together was chosen for both.

| Fix | Clean ECE | Rotated ECE | ECE, all 13 angles |
|---|---|---|---|
| One network: entropy + oddness | **{{h3_one_both_shift_clean}}** ({{h3_one_both_shift_clean_sd}}) | **{{h3_one_both_shift_shifted}}** ({{h3_one_both_shift_shifted_sd}}) | **{{h3_one_both_shift_all}}** ({{h3_one_both_shift_all_sd}}) |
| One network: entropy only (stage 2) | {{h3_one_ats_shift_clean}} ({{h3_one_ats_shift_clean_sd}}) | {{h3_one_ats_shift_shifted}} ({{h3_one_ats_shift_shifted_sd}}) | {{h3_one_ats_shift_all}} ({{h3_one_ats_shift_all_sd}}) |
| Ensemble: entropy + oddness | **{{h3_ens_both_shift_clean}}** ({{h3_ens_both_shift_clean_sd}}) | **{{h3_ens_both_shift_shifted}}** ({{h3_ens_both_shift_shifted_sd}}) | **{{h3_ens_both_shift_all}}** ({{h3_ens_both_shift_all_sd}}) |
| Ensemble: entropy only (stage 2) | {{h3_ens_ats_shift_clean}} ({{h3_ens_ats_shift_clean_sd}}) | {{h3_ens_ats_shift_shifted}} ({{h3_ens_ats_shift_shifted_sd}}) | {{h3_ens_ats_shift_all}} ({{h3_ens_ats_shift_all_sd}}) |

For one network the change in all-angle ECE is {{h3_one_d_all}} points (95% CI {{h3_one_ci_all}}, p = {{h3_one_p_all}}, better on {{h3_one_nbetter}} of 5 seeds); on clean images it is {{h3_one_d_clean}} (p = {{h3_one_p_clean}}) and on rotated images {{h3_one_d_shifted}} (p = {{h3_one_p_shifted}}). For the ensemble: {{h3_ens_d_all}} over all angles (p = {{h3_ens_p_all}}, {{h3_ens_nbetter}} of 5 seeds), {{h3_ens_d_clean}} clean, {{h3_ens_d_shifted}} rotated. Using distance to the training data to judge confidence has relatives, such as deep k-nearest neighbours (Papernot and McDaniel 2018); the combination with an entropy-driven temperature is what is tested here. It costs storing the training features and searching them for every image.

## 7 Discussion

Stages 1 and 2 found that every method and fix buys calibration under rotation with calibration on clean data, or the reverse, and suggested that the missing ingredient is a signal that an input is unlike the training data, which the network's output distribution does not carry. Stage 3 supplies that signal and moves both sides at once. It does not close the gap: on clean images alone, a temperature fitted on clean data is still far better, and an all-angle error of about 10% is large. The trade-off is narrowed, not broken.

## 8 Limitations

MNIST with a small CNN, 6 epochs and 5 seeds on CPU; rotation is one kind of shift; Ovadia et al. also report translation, CIFAR-10-C and ImageNet-C, which I did not run. The methods use their papers' settings, not tuned here, and the ensemble has three members, fewer than the ten of Ovadia et al. Stage 2 assumes the kind of shift is known in advance, which is often not the case.

## 9 Reproducibility

Every number here is filled by `make_paper.py` from the results files, and `check_numbers.py` confirms the paper matches them and that the stated settings match the code. Stage 1: `python3 cal.py` then `python3 report.py`; stage 2: `python3 cal2.py`. Stage 3: `python3 h3.py` and `python3 report3.py` in `stage3-hadiya/`.

## References

- Balanya, S. A., Maroñas, J. and Ramos, D. (2024). Adaptive temperature scaling for robust calibration of deep neural networks. *Neural Computing and Applications*.
- Guo, C., Pleiss, G., Sun, Y. and Weinberger, K. Q. (2017). On calibration of modern neural networks. *ICML*.
- Joy, T., Pinto, F., Lim, S.-N., Torr, P. H. S. and Dokania, P. K. (2023). Sample-dependent adaptive temperature scaling for improved calibration. *AAAI*.
- Lakshminarayanan, B., Pritzel, A. and Blundell, C. (2017). Simple and scalable predictive uncertainty estimation using deep ensembles. *NeurIPS*.
- LeCun, Y., Bottou, L., Bengio, Y. and Haffner, P. (1998). Gradient-based learning applied to document recognition. *Proceedings of the IEEE*.
- Mueller, R., Kornblith, S. and Hinton, G. (2019). When does label smoothing help? *NeurIPS*.
- Mukhoti, J., Kulharia, V., Sanyal, A., Golodetz, S., Torr, P. H. S. and Dokania, P. K. (2020). Calibrating deep neural networks using focal loss. *NeurIPS*.
- Naeini, M. P., Cooper, G. F. and Hauskrecht, M. (2015). Obtaining well calibrated probabilities using Bayesian binning. *AAAI*.
- Ovadia, Y. et al. (2019). Can you trust your model's uncertainty? Evaluating predictive uncertainty under dataset shift. *NeurIPS*.
- Papernot, N. and McDaniel, P. (2018). Deep k-nearest neighbors: towards confident, interpretable and robust deep learning. *arXiv:1803.04765*.
- Szegedy, C., Vanhoucke, V., Ioffe, S., Shlens, J. and Wojna, Z. (2016). Rethinking the Inception architecture for computer vision. *CVPR*.
- Thulasidasan, S., Chennupati, G., Bilmes, J., Bhattacharya, T. and Michalak, S. (2019). On mixup training: improved calibration and predictive uncertainty for deep neural networks. *NeurIPS*.
- Zhang, H., Cisse, M., Dauphin, Y. N. and Lopez-Paz, D. (2018). mixup: beyond empirical risk minimization. *ICLR*.

## Appendix A: settings

| Setting | Value |
|---|---|
| Label smoothing | 0.1 |
| Focal loss gamma | 3 |
| Mixup alpha | 0.2 |
| Ensemble size | 3 |
| Epochs, learning-rate halving | 6, every 2 epochs |
| ECE bins | 15 |
| Held-out images | 5,000, fixed split (seed 1234) |
