#include "foresight.h"
#include <math.h>
#include <stdio.h>
static int fails = 0;
static void check(const char *name, double got, double want, double tol) {
    int ok = fabs(got - want) <= tol;
    printf("%s %-44s got %.6f want %.6f\n", ok ? "PASS" : "FAIL", name, got, want);
    if (!ok) fails++;
}
int main(void) {
    fs_beta b; fs_kalman k; fs_scorebook s; int i; double x = 0;
    fs_beta_init(&b, 1, 1);
    for (i = 0; i < 7; i++) fs_beta_observe(&b, 1);
    for (i = 0; i < 3; i++) fs_beta_observe(&b, 0);
    check("beta mean after 7 yes / 3 no from Beta(1,1)", fs_beta_mean(&b), 8.0 / 12.0, 1e-12);
    check("beta sd", fs_beta_sd(&b), sqrt(8.0 * 4.0 / (144.0 * 13.0)), 1e-12);
    /* 1% base rate, test with 90% sensitivity, 9% false positives: LR = 10 -> ~9.2% */
    check("bayes: rare event, positive test", fs_bayes_update(0.01, 0.9 / 0.09), 0.0917431, 1e-6);
    check("bayes: LR 1 changes nothing", fs_bayes_update(0.3, 1.0), 0.3, 1e-12);
    check("brier: 0.7 forecast, event happened", fs_brier(0.7, 1), 0.09, 1e-12);
    check("brier: always 50%", fs_brier(0.5, 0), 0.25, 1e-12);
    check("log loss: 0.9 forecast, event missed", fs_log_loss(0.9, 0), -log(0.1), 1e-12);
    fs_score_init(&s); fs_score_add(&s, 0.8, 1); fs_score_add(&s, 0.8, 0); fs_score_add(&s, 0.2, 0);
    check("scorebook mean brier", fs_score_brier(&s), (0.04 + 0.64 + 0.04) / 3.0, 1e-12);
    check("kelly: 60% at even odds", fs_kelly(0.6, 1.0), 0.2, 1e-12);
    check("kelly: no edge gives 0", fs_kelly(0.4, 1.0), 0.0, 1e-12);
    /* Kalman converges to a constant level through noise-free readings */
    fs_kalman_init(&k, 0.0, 1.0, 1e-4, 0.5);
    for (i = 0; i < 1000; i++) x = fs_kalman_step(&k, 5.0);
    check("kalman converges to true level 5", x, 5.0, 1e-3);
    /* first step gain: p=1.0001, gain=1.0001/1.5001 */
    fs_kalman_init(&k, 0.0, 1.0, 1e-4, 0.5);
    check("kalman first step", fs_kalman_step(&k, 3.0), 3.0 * 1.0001 / 1.5001, 1e-9);
    check("expected max of 1 is 0", fs_expected_max_normal(1), 0.0, 1e-12);
    /* exact values 1.267 and 2.508; the formula is the approximation used in the deflated Sharpe ratio */
    check("expected max of 6 normals (~1.27)", fs_expected_max_normal(6), 1.27, 0.06);
    check("expected max of 100 normals (~2.51)", fs_expected_max_normal(100), 2.51, 0.06);
    printf(fails ? "\n%d test(s) failed\n" : "\nall tests passed\n", fails);
    return fails ? 1 : 0;
}
