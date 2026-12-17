# Problem 1, forgetting. Stage 1: the real-world best, rebuilt and checked

**What this is.** The field's leading memory-based methods for continual learning, rebuilt from their papers in PyTorch and run on the standard benchmarks of Buzzega et al. (2020) at the full protocol: the same network (784-100-100-10), the same initialisation as their code, batch sizes, one pass over each task, buffers of 200, 500 and 5,120 examples, and 10 seeds. Every rerun is checked against the number its paper reports. The survey of the field is in [`../SURVEY.md`](../SURVEY.md).

**Result: the rebuilds are faithful.** Of the 46 reruns that have a published number, 44 land within two published standard deviations (or 2 points) of it. The two that do not are SER on Permuted MNIST, 3.3 points below its paper at both buffer sizes. SER's paper does not give its learning rate, so I used DER++'s, and that is the likely cause. Full table: [`results_vs_published.md`](results_vs_published.md).

## The best published method on each benchmark (my reruns, mean over 10 seeds)

| Benchmark | Buffer 200 | Buffer 500 | Buffer 5,120 | Joint training (upper bound) |
|---|---|---|---|---|
| Seq-MNIST, Class-IL | CLS-ER 88.23 | CLS-ER 91.91 | CLS-ER 95.66 | 95.38 |
| Permuted MNIST, Domain-IL | DER++ 83.74 (CLS-ER 83.40) | DER++ 88.00 (CLS-ER 87.76) | DER++ 92.26 | 94.39 |
| Rotated MNIST, Domain-IL | CLS-ER 92.65 | CLS-ER 93.50 (DER++ 93.15) | CLS-ER 94.69 (DER++ 94.72) | 95.93 |

CLS-ER (Arani et al. 2022) is the strongest overall, as its paper reports; DER++ (Buzzega et al. 2020) is level with it on Permuted MNIST. ER-ACE (Caccia et al. 2022) helps plain replay in Class-IL (83.57 against 79.63 at buffer 200) but not in Domain-IL, where every class is in every batch.

## What is solved and what is not

- On these small benchmarks the best methods come within 0 to 7 points of joint training. With 5,120 stored examples, Seq-MNIST is effectively solved (95.66 against 95.38).
- With 200 stored examples, Class-IL still loses about 7 points, and Permuted MNIST about 11.
- On CIFAR-10 and CIFAR-100 trained from scratch the published gap is much larger (17 to 37 points; see the survey). I could not run those here: CIFAR's download site is blocked from this machine and there is no GPU. A Colab notebook is the next step for that.

## Run it

```
python3 cl.py          # 600 runs, about 1.5 hours on 4 CPU cores; resumes if stopped
python3 report.py      # writes results_vs_published.md
```

`results.json` holds every run (accuracy on each task's test set, seconds taken).

## Sources

- Buzzega, Boschini, Porrello, Abati and Calderara (2020). Dark Experience for General Continual Learning: a Strong, Simple Baseline. NeurIPS. arXiv:2004.07211.
- Arani, Sarfraz and Zonooz (2022). Learning Fast, Learning Slow: a General Continual Learning Method based on Complementary Learning System. ICLR. arXiv:2201.12604. Code: github.com/NeurAI-Lab/CLS-ER (read to check my rebuild; I found and matched its initialisation).
- Caccia, Aljundi, Asadi, Tuytelaars, Pineau and Belilovsky (2022). New Insights on Reducing Abrupt Representation Change in Online Continual Learning. ICLR.
- Zhuo et al. (2023). Continual Learning with Strong Experience Replay. arXiv:2305.13622.
