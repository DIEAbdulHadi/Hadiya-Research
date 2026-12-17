# How I prove each result

Abdul Hadi asked how a result becomes something others can trust. In research, a claim counts when anyone can check it, so a stranger can rerun the work and get the same numbers. This page explains each part of that, in plain words, and then fills in the reproducibility checklist that NeurIPS, the largest AI conference, asks every paper to complete.

## The standard every result in `release/` follows

1. **Public benchmarks with fixed splits.** I test on datasets everyone uses (MNIST, Fashion-MNIST, Colored MNIST and others), with their official train and test split. Then my numbers can be put beside published ones.
2. **Several seeds.** A seed fixes the random choices of one run. I run every method with at least 5 seeds and report the mean, so one lucky run cannot carry a result.
3. **Spread and confidence intervals.** Beside each mean I give the standard deviation and a 95% confidence interval: the range in which the true mean most likely lies. If two methods' intervals overlap a lot, I do not call one better.
4. **A significance test against every baseline.** Each method is run on the same seeds as hers, so I compare them seed by seed. I give two answers:
   - **paired t-test:** gives a p-value, the chance of seeing a difference this big if the two were really equal. Below 0.05 is the usual bar.
   - **Wilcoxon signed-rank test:** checks the same thing without assuming the differences are bell-shaped.
5. **Baselines run in my own code and checked against their papers.** Every rival method runs in the same harness as hers, with the same network, data and budget. I also check that each one reproduces its published number. For example, my EWC stays at about 20% on class-incremental Split-MNIST, as van de Ven and Tolias (2019) report. My IRM reaches 67% on Colored MNIST, as Arjovsky et al. (2019) report. If a baseline does not match its paper, I say so.
6. **Settings chosen fairly.** Every method's settings, hers included, are chosen on separate tuning seeds or a validation split, never on the test set. When a chosen setting sits at the edge of its range, I widen the range and choose again.
7. **Pinned versions and one command per result.** `requirements.txt` lists the exact version of every library. Each benchmark folder has one command that produces its results file from scratch.
8. **Raw results kept.** Each run's numbers are saved as text and CSV files beside the code, not only the summary.
9. **Every claim linked to its evidence.** `CLAIMS.md` lists each sentence of the paper that states a number, with the script that produced it and the file it is in.
10. **Losses reported.** When her method loses or ties, the paper says so, in the same table.

## NeurIPS paper checklist, filled in

Answers are Yes, No, Partial or Not applicable. Each comes with the reason.

1. **Claims.** Do the abstract and introduction match the results? *Yes.* The paper claims only what the tables show, including ties and losses.
2. **Limitations.** Is there a limitations section? *Yes.* Its main limits: CPU scale, small networks, synthetic worlds for the systems problems, and most ideas already known.
3. **Theory.** Are assumptions and proofs given? *Not applicable.* The work is empirical; it has no theorems.
4. **Reproducibility.** Is enough given to reproduce the results? *Yes.* I give the code, the exact settings, the seeds and one command per result.
5. **Open access to code and data.** *Yes, once the repo is made public.* The datasets are public, and `benchmarks/get_data.sh` downloads them and checks their checksums.
6. **Experimental details.** Are splits, settings and how they were chosen given? *Yes*, in each benchmark's docstring and results file.
7. **Statistical significance.** Are error bars and tests reported? *Yes.* I report the mean, standard deviation and 95% interval over at least 5 seeds, plus paired tests against each baseline.
8. **Compute resources.** *Yes.* Most tests ran on a 4-core CPU, with run times given in each paper. Four were repeated at GPU scale on a Colab T4 (three lost, one small win), as planned in `GPU-PLAN.md`.
9. **Code of ethics.** *Yes.* No human subjects and no private data are involved.
10. **Broader impacts.** *Partial.* The poisoning and backdoor studies describe attacks that are already published; I add no new attack. The paper discusses this.
11. **Safeguards.** *Not applicable.* No high-risk model or dataset is released.
12. **Licenses of existing assets.** *Yes.* MNIST (LeCun et al.) and Fashion-MNIST (Zalando, MIT license) are credited, with their sources.
13. **New assets.** *Yes.* The code is documented; its license is in `LICENSE`.
14. **Crowdsourcing and human subjects.** *Not applicable.*
15. **IRB approval.** *Not applicable.*
