/* foresight.h - small, dependency-free forecasting core in C99.
 * Bayesian belief counters, log-odds updates, a scalar Kalman filter,
 * proper scoring rules (Brier, log), Kelly sizing, and a check for
 * how good the best of N tried strategies should look by luck alone.
 * Dudekula Abdul Hadi, MIT licence. */
#ifndef FORESIGHT_H
#define FORESIGHT_H

/* Beta-binomial belief: "how often is X true?" */
typedef struct { double a, b; } fs_beta;
void   fs_beta_init(fs_beta *x, double a, double b);   /* prior, e.g. 1,1 */
void   fs_beta_observe(fs_beta *x, int happened);       /* 1 or 0 */
double fs_beta_mean(const fs_beta *x);
double fs_beta_sd(const fs_beta *x);

/* Log-odds belief: posterior log-odds = prior log-odds + log(likelihood ratio) */
double fs_logit(double p);
double fs_sigmoid(double l);
double fs_bayes_update(double p_prior, double likelihood_ratio);

/* Scalar Kalman filter: hidden level x, noisy measurement z */
typedef struct { double x, p, q, r; } fs_kalman; /* estimate, variance, process noise, measurement noise */
void   fs_kalman_init(fs_kalman *k, double x0, double p0, double q, double r);
double fs_kalman_step(fs_kalman *k, double z);  /* returns new estimate */

/* Proper scoring rules: lower is better */
double fs_brier(double p, int outcome);
double fs_log_loss(double p, int outcome);

/* Running score book for calibration */
#define FS_BINS 10
typedef struct { double sum_brier; long n; long bin_n[FS_BINS]; long bin_hit[FS_BINS]; } fs_scorebook;
void   fs_score_init(fs_scorebook *s);
void   fs_score_add(fs_scorebook *s, double p, int outcome);
double fs_score_brier(const fs_scorebook *s);

/* Kelly fraction for a yes/no bet with net odds b and win probability p (0 if no edge) */
double fs_kelly(double p, double b);

/* Expected maximum of n independent standard normals (approximation used in the
 * deflated Sharpe ratio). Multiply by the Sharpe ratio's standard error to get
 * how high the best of n useless strategies is expected to score by luck. */
double fs_expected_max_normal(int n);

#endif
