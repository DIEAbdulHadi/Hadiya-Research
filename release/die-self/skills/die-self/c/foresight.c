#include "foresight.h"
#include <math.h>

void fs_beta_init(fs_beta *x, double a, double b) { x->a = a; x->b = b; }
void fs_beta_observe(fs_beta *x, int happened) { if (happened) x->a += 1.0; else x->b += 1.0; }
double fs_beta_mean(const fs_beta *x) { return x->a / (x->a + x->b); }
double fs_beta_sd(const fs_beta *x) {
    double s = x->a + x->b;
    return sqrt(x->a * x->b / (s * s * (s + 1.0)));
}

double fs_logit(double p) { return log(p / (1.0 - p)); }
double fs_sigmoid(double l) { return 1.0 / (1.0 + exp(-l)); }
double fs_bayes_update(double p_prior, double lr) { return fs_sigmoid(fs_logit(p_prior) + log(lr)); }

void fs_kalman_init(fs_kalman *k, double x0, double p0, double q, double r) { k->x = x0; k->p = p0; k->q = q; k->r = r; }
double fs_kalman_step(fs_kalman *k, double z) {
    double gain;
    k->p += k->q;                 /* predict: uncertainty grows */
    gain = k->p / (k->p + k->r);  /* trust measurement in proportion to its reliability */
    k->x += gain * (z - k->x);    /* correct */
    k->p *= (1.0 - gain);
    return k->x;
}

static double clamp_p(double p) { const double e = 1e-12; return p < e ? e : (p > 1.0 - e ? 1.0 - e : p); }
double fs_brier(double p, int o) { double d = p - (o ? 1.0 : 0.0); return d * d; }
double fs_log_loss(double p, int o) { p = clamp_p(p); return o ? -log(p) : -log(1.0 - p); }

void fs_score_init(fs_scorebook *s) { int i; s->sum_brier = 0; s->n = 0; for (i = 0; i < FS_BINS; i++) { s->bin_n[i] = 0; s->bin_hit[i] = 0; } }
void fs_score_add(fs_scorebook *s, double p, int o) {
    int bin = (int)(p * FS_BINS); if (bin >= FS_BINS) bin = FS_BINS - 1; if (bin < 0) bin = 0;
    s->sum_brier += fs_brier(p, o); s->n++; s->bin_n[bin]++; if (o) s->bin_hit[bin]++;
}
double fs_score_brier(const fs_scorebook *s) { return s->n ? s->sum_brier / (double)s->n : 0.0; }

double fs_kelly(double p, double b) { double f = (b * p - (1.0 - p)) / b; return f > 0.0 ? f : 0.0; }

/* inverse standard normal CDF (Acklam's rational approximation) */
static double inv_norm(double p) {
    static const double a[] = {-3.969683028665376e+01, 2.209460984245205e+02, -2.759285104469687e+02, 1.383577518672690e+02, -3.066479806614716e+01, 2.506628277459239e+00};
    static const double b[] = {-5.447609879822406e+01, 1.615858368580409e+02, -1.556989798598866e+02, 6.680131188771972e+01, -1.328068155288572e+01};
    static const double c[] = {-7.784894002430293e-03, -3.223964580411365e-01, -2.400758277161838e+00, -2.549732539343734e+00, 4.374664141464968e+00, 2.938163982698783e+00};
    static const double d[] = {7.784695709041462e-03, 3.224671290700398e-01, 2.445134137142996e+00, 3.754408661907416e+00};
    double q, r;
    if (p < 0.02425) { q = sqrt(-2 * log(p)); return (((((c[0]*q+c[1])*q+c[2])*q+c[3])*q+c[4])*q+c[5]) / ((((d[0]*q+d[1])*q+d[2])*q+d[3])*q+1); }
    if (p > 1 - 0.02425) { q = sqrt(-2 * log(1 - p)); return -(((((c[0]*q+c[1])*q+c[2])*q+c[3])*q+c[4])*q+c[5]) / ((((d[0]*q+d[1])*q+d[2])*q+d[3])*q+1); }
    q = p - 0.5; r = q * q;
    return (((((a[0]*r+a[1])*r+a[2])*r+a[3])*r+a[4])*r+a[5])*q / (((((b[0]*r+b[1])*r+b[2])*r+b[3])*r+b[4])*r+1);
}
double fs_expected_max_normal(int n) {
    const double g = 0.5772156649015329; /* Euler-Mascheroni */
    if (n <= 1) return 0.0;
    return (1.0 - g) * inv_norm(1.0 - 1.0 / n) + g * inv_norm(1.0 - 1.0 / (n * exp(1.0)));
}
