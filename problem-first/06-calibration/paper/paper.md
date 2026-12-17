# No Method Is Calibrated Both Ways: Clean and Rotated MNIST, Six Methods, and the Limits of After-Training Fixes

**Dudekula Abdul Hadi** (DIEAbdulHadi), independent researcher, Yemmiganur, Andhra Pradesh, India

*Preprint draft, 13 December 2026. Not peer reviewed.*

## Abstract

A classifier is calibrated when its confidence matches how often it is right. I compared six leading calibration methods on the rotated-MNIST benchmark of Ovadia et al. (2019), with one network, one training recipe and 5 seeds, so that only the method differs. On unrotated test images temperature scaling (ECE 0.24%), the deep ensemble (0.22%) and focal loss with temperature scaling (0.21%) are best. Under rotations of 15 to 180 degrees every method degrades; label smoothing holds up best (mean ECE 19.54% against 40.51% for plain training) but is the worst on clean images (9.20%). Temperature scaling barely helps under rotation (-3.21 points, p = 0.002), and a deep ensemble of three ties it there (-0.26, p = 0.66). Temperature scaling removes focal loss's robustness under rotation (+14.33 points, p = 3e-07). I then asked whether, if rotations are expected, a fix applied after training can serve both. A temperature fitted on rotated held-out images lowers the ECE over all angles from 34.45% to 14.27%, but raises clean ECE from 0.24% to 20.68%; a per-input temperature driven by the network's own entropy recovers little (18.05%). No method or fix is calibrated on both. All results are small-scale and run on CPU. Finally, I gave the per-input temperature a second input from my own design of a digital being: how odd the image is, measured as its distance to the nearest training images in the network's features. Fitted the same way, it lowers the ECE over all angles from 14.21% to 10.36% (-3.86 points, p = 2e-05) and improves clean and rotated calibration at once (10.79% and 10.32%), though plain temperature scaling stays far better on clean images alone.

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
| Label smoothing 0.1 | 9.20 (0.68) | 0.122 | 99.13 | **19.54** (0.48) | **2.018** | **0.761** | 41.15 |
| Focal loss, gamma 3 | 3.07 (0.21) | 0.056 | 99.02 | 26.87 (0.31) | 2.700 | 0.843 | 38.80 |
| Mixup, alpha 0.2 | 0.83 (0.18) | 0.035 | 98.96 | 33.09 (0.76) | 3.026 | 0.893 | 39.28 |
| Deep ensemble of 3 | 0.22 (0.04) | 0.024 | 99.19 | 37.05 (0.57) | 3.724 | 0.928 | 40.38 |
| Temperature scaling | 0.24 (0.06) | 0.028 | 99.14 | 37.30 (1.11) | 3.536 | 0.934 | 39.75 |
| Plain cross-entropy | 0.31 (0.03) | 0.028 | 99.14 | 40.51 (1.13) | 4.041 | 0.965 | 39.75 |
| Focal loss + temperature scaling | **0.21** (0.09) | 0.029 | 99.02 | 41.20 (0.49) | 4.487 | 0.978 | 38.80 |

**Table 2.** ECE (%) at selected angles, mean over 5 seeds.

| Method | 0° | 30° | 45° | 60° | 90° | 135° | 180° |
|---|---|---|---|---|---|---|---|
| Label smoothing | 9.2 | 21.1 | 10.1 | 7.9 | 28.0 | 19.3 | 24.4 |
| Focal loss | 3.1 | 8.0 | 5.7 | 21.6 | 41.6 | 31.4 | 36.7 |
| Mixup | 0.8 | 2.4 | 12.7 | 30.4 | 49.9 | 40.9 | 43.9 |
| Deep ensemble | 0.2 | 3.4 | 18.1 | 34.5 | 53.7 | 45.7 | 48.5 |
| Temperature scaling | 0.2 | 3.7 | 18.3 | 34.9 | 54.7 | 45.9 | 49.5 |
| Plain | 0.3 | 5.7 | 21.9 | 39.2 | 58.6 | 49.7 | 51.6 |

*Every method degrades with rotation.* At 90 degrees accuracy is 14.9 to 17.7% and even the best ECE is 28.0%.

*Temperature scaling is among the best on clean data, and does not protect calibration under shift.* On clean images it reaches 0.24% (plain training is already well calibrated here, 0.31%; the difference is -0.07, p = 0.094); under rotation it changes ECE by -3.21 points (p = 0.002) and stays above 37%. The second point agrees with Ovadia et al. (2019).

*The ensemble of three does not stand out under shift.* It beats plain training (-3.46, p = 0.001) but ties temperature scaling (-0.26, p = 0.66). Ovadia et al. found ensembles the most robust with larger ensembles and networks; I do not see that here.

*Softer training holds up under shift and pays on clean data.* Label smoothing is best under rotation and worst on clean images, where it is under-confident; focal loss and mixup lie in between. Label smoothing beats focal loss under rotation by -7.33 points (p = 1.4e-06).

*Temperature scaling undoes focal loss's robustness.* The temperature fitted on clean data sharpens the softened predictions, and under rotation focal loss with temperature scaling is +14.33 points worse than focal loss alone (p = 3e-07).

## 5 Stage 2: after-training fixes when rotations are expected

Suppose I know that rotated images will arrive, but not which. I fitted three fixes on the 5,000 held-out images rotated by the same 13 angles, using stage 1's saved network outputs (no retraining): one temperature fitted on clean held-out images (`ts_clean`, the stage-1 baseline); one temperature fitted on all 13 angles (`ts_shift`); and a per-input temperature, log T = a + b times the standardised entropy of the uncalibrated prediction (`ats_shift`). The choice was by ECE averaged over all 13 angles, so that no fix could gain under shift by spoiling clean data. Each fix was applied to single networks and to the ensemble of three.

On held-out data the choice was `ats_shift` for one network (14.41 against 14.54 for `ts_shift` and 34.44 for `ts_clean`) and `ats_shift` for the ensemble.

**Table 3.** Test results, mean (SD) over 5 seeds, ECE in %. The last column compares ECE over all 13 angles with `ts_clean`.

| | Fix | Clean ECE | Shifted ECE | Shifted NLL | ECE, all angles | Against `ts_clean` |
|---|---|---|---|---|---|---|
| One network | `ats_shift` | 18.05 (0.64) | 13.89 | 1.954 | 14.21 | -20.24 [-21.70, -18.78], p = 2.7e-06 |
| | `ts_shift` | 20.68 (0.70) | 13.74 | 1.955 | 14.27 | -20.18 [-21.49, -18.87], p = 1.8e-06 |
| | `ts_clean` | 0.24 (0.06) | 37.31 | 3.535 | 34.45 | |
| Ensemble of 3 | `ats_shift` | 16.42 (0.49) | 13.88 | 1.950 | 14.07 | -20.23 [-20.85, -19.62], p = 8.6e-08 |
| | `ts_shift` | 19.79 (0.68) | 13.54 | 1.953 | 14.02 | -20.28 [-20.84, -19.73], p = 5.7e-08 |
| | `ts_clean` | 0.20 (0.06) | 37.15 | 3.739 | 34.31 | |

Knowing the shift helps under shift: the shifted ECE falls from about 37% to about 14%, lower than label smoothing in stage 1, although that comparison is not equal, because stage 1's methods were not told that rotations would come. But clean calibration is spoiled: a digit rotated by 90 degrees is read with the same confidence as an upright one, and is wrong more than 80% of the time, so one temperature cannot suit both. The per-input temperature does not separate them either, because the network's own entropy does not mark a confidently misread rotated digit as unusual; overall it ties `ts_shift`.

## 6 Stage 3: a temperature that knows how odd the image is

The research behind this study is for Hadiya, a digital being designed to keep a record of how often she is right by how odd a moment is, oddness meaning how far the moment lies from what she lived. I turned that into a second input of the stage-2 temperature: for each image, the mean distance to its 10 nearest training images in the network's own features (the 128 units before the output layer), standardised on the held-out images. The temperature becomes log T = a + b (standardised entropy) + c (standardised oddness), fitted on the held-out images at all 13 angles exactly as in stage 2; I also tried oddness alone. For the ensemble, oddness is the mean of the members' standardised oddness. The 15 networks of stage 1 were retrained from the same seeds and give identical outputs, so only the fix differs.

Held-out ECE over all angles: entropy and oddness 10.37 (one network) and 10.82 (ensemble); oddness alone 10.56 and 11.06; entropy alone, stage 2's fix, 14.41 and 14.26. Entropy and oddness together was chosen for both.

| Fix | Clean ECE | Rotated ECE | ECE, all 13 angles |
|---|---|---|---|
| One network: entropy + oddness | **10.79** (0.72) | **10.32** (0.38) | **10.36** (0.40) |
| One network: entropy only (stage 2) | 18.05 (0.64) | 13.89 (0.30) | 14.21 (0.32) |
| Ensemble: entropy + oddness | **10.69** (0.15) | **10.87** (0.33) | **10.85** (0.32) |
| Ensemble: entropy only (stage 2) | 16.42 (0.49) | 13.88 (0.27) | 14.07 (0.27) |

For one network the change in all-angle ECE is -3.86 points (95% CI [-4.32, -3.39], p = 2e-05, better on 5 of 5 seeds); on clean images it is -7.26 (p = 4.5e-06) and on rotated images -3.57 (p = 2.7e-05). For the ensemble: -3.22 over all angles (p = 0.0001, 5 of 5 seeds), -5.73 clean, -3.01 rotated. Using distance to the training data to judge confidence has relatives, such as deep k-nearest neighbours (Papernot and McDaniel 2018); the combination with an entropy-driven temperature is what is tested here. It costs storing the training features and searching them for every image.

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
