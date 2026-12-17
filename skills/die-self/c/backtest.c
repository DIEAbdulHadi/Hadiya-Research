#include "backtest.h"
#include "foresight.h"
#include <math.h>
#include <stdlib.h>
#include <string.h>

#define WARMUP 210

static const int SMA_F[] = {5, 10, 20, 5, 10, 20, 5, 10, 20, 50, 50};
static const int SMA_S[] = {50, 50, 50, 100, 100, 100, 200, 200, 200, 100, 200};
static const double RSI_LO[] = {25, 25, 25, 30, 30, 30, 35, 35, 35};
static const double RSI_HI[] = {50, 60, 70, 50, 60, 70, 50, 60, 70};
static const int REV_K[] = {1, 1, 1, 2, 2, 2, 5, 5, 5};
static const double REV_T[] = {0.0, 0.5, 1.0, 0.0, 0.5, 1.0, 0.0, 0.5, 1.0};
static const char *FAM_NAME[] = {"SMA crossover", "RSI reversion", "Short-term reversal"};

void fs_bt_default(fs_bt_config *c) {
    c->train = 756; c->test = 252; c->cost = 0.001; c->periods_per_year = 252;
    c->boot_samples = 1000; c->boot_block = 20; c->seed = 12345ULL; c->n_tried = FS_N_FAMILIES;
}

int fs_bt_n_configs(int f) {
    return f == FS_FAM_SMA ? 11 : f == FS_FAM_RSI ? 9 : f == FS_FAM_REVERSAL ? 9 : 0;
}

int fs_bt_positions(const double *p, int n, int f, int c, unsigned char *pos) {
    int i;
    memset(pos, 0, (size_t)n);
    if (f == FS_FAM_SMA) {
        int a = SMA_F[c], b = SMA_S[c];
        double sa = 0, sb = 0;
        for (i = 0; i < n; i++) {
            sa += p[i]; sb += p[i];
            if (i >= a) sa -= p[i - a];
            if (i >= b) sb -= p[i - b];
            if (i >= b - 1) pos[i] = (sa / a > sb / b);
        }
    } else if (f == FS_FAM_RSI) {
        const int per = 14; double g = 0, l = 0; int in = 0;
        for (i = 1; i < n; i++) {
            double d = p[i] - p[i - 1], up = d > 0 ? d : 0, dn = d < 0 ? -d : 0, rsi;
            if (i <= per) { g += up / per; l += dn / per; if (i < per) continue; }
            else { g = (g * (per - 1) + up) / per; l = (l * (per - 1) + dn) / per; }
            rsi = l == 0 ? 100.0 : 100.0 - 100.0 / (1.0 + g / l);
            if (!in && rsi < RSI_LO[c]) in = 1;
            else if (in && rsi > RSI_HI[c]) in = 0;
            pos[i] = (unsigned char)in;
        }
    } else if (f == FS_FAM_REVERSAL) {
        int k = REV_K[c], j;
        for (i = 21; i < n; i++) {
            double m = 0, v = 0, r;
            for (j = i - 20; j < i; j++) m += p[j + 1] / p[j] - 1.0;
            m /= 20;
            for (j = i - 20; j < i; j++) { double x = p[j + 1] / p[j] - 1.0 - m; v += x * x; }
            v = sqrt(v / 19);
            r = p[i] / p[i - k] - 1.0;
            pos[i] = (r < -REV_T[c] * v * sqrt((double)k));
        }
    } else return -1;
    return 0;
}

static double mean_sd(const double *x, int n, double *sd) {
    double m = 0, v = 0; int i;
    for (i = 0; i < n; i++) m += x[i];
    m /= n;
    for (i = 0; i < n; i++) v += (x[i] - m) * (x[i] - m);
    *sd = n > 1 ? sqrt(v / (n - 1)) : 0;
    return m;
}
static double ann_sharpe(const double *x, int n, int ppy) {
    double sd, m;
    if (n < 2) return NAN;
    m = mean_sd(x, n, &sd);
    return sd > 0 ? m / sd * sqrt((double)ppy) : 0.0;
}
static double ann_return(const double *x, int n, int ppy) {
    double lg = 0; int i;
    for (i = 0; i < n; i++) lg += log1p(x[i]);
    return expm1(lg * ppy / n);
}
static double max_drawdown(const double *x, int n) {
    double eq = 1, peak = 1, dd = 0; int i;
    for (i = 0; i < n; i++) { eq *= 1 + x[i]; if (eq > peak) peak = eq; if (eq / peak - 1 < dd) dd = eq / peak - 1; }
    return dd;
}
static double phi(double x) { return 0.5 * erfc(-x / sqrt(2.0)); }
static unsigned long long xs(unsigned long long *s) { *s ^= *s << 13; *s ^= *s >> 7; *s ^= *s << 17; return *s; }
static int cmpd(const void *a, const void *b) { double d = *(const double *)a - *(const double *)b; return (d > 0) - (d < 0); }

/* probabilistic Sharpe ratio (Bailey & Lopez de Prado), per-period, with luck bar sr0 */
static double prob_sharpe(const double *x, int n, double sr0_mult, double *psr_plain) {
    double sd, m = mean_sd(x, n, &sd), s, g3 = 0, g4 = 0, se; int i;
    if (sd <= 0 || n < 3) { *psr_plain = 0.5; return 0.5; }
    s = m / sd;
    for (i = 0; i < n; i++) { double z = (x[i] - m) / sd; g3 += z * z * z; g4 += z * z * z * z; }
    g3 /= n; g4 /= n;
    se = sqrt((1 - g3 * s + (g4 - 1) / 4 * s * s) / (n - 1));
    if (!(se > 0)) se = 1.0 / sqrt((double)n);
    *psr_plain = phi(s / se);
    return phi((s - sr0_mult * se) / se);
}

int fs_bt_run(const double *p, int n, int f, const fs_bt_config *c, fs_bt_result *o) {
    int nc = fs_bt_n_configs(f), m = n - 1, i, k, t0, cnt = 0, changes = 0, prev = 0, ok = -1;
    unsigned char **pos = NULL;
    double *r = NULL, *net = NULL, *bh = NULL, *act = NULL, *boot = NULL, *tmp = NULL;
    int *idx = NULL;
    memset(o, 0, sizeof *o);
    if (nc == 0 || n < WARMUP + c->train + 30) return -1;
    o->family = FAM_NAME[f];
    pos = calloc((size_t)nc, sizeof *pos);
    r = malloc(sizeof(double) * (size_t)m); net = malloc(sizeof(double) * (size_t)m);
    bh = malloc(sizeof(double) * (size_t)m); act = malloc(sizeof(double) * (size_t)m);
    tmp = malloc(sizeof(double) * (size_t)m); idx = malloc(sizeof(int) * (size_t)m);
    boot = malloc(sizeof(double) * (size_t)(c->boot_samples > 0 ? c->boot_samples : 1));
    if (!pos || !r || !net || !bh || !act || !tmp || !idx || !boot) goto done;
    for (k = 0; k < nc; k++) { pos[k] = malloc((size_t)n); if (!pos[k]) goto done; fs_bt_positions(p, n, f, k, pos[k]); }
    for (i = 0; i < m; i++) r[i] = p[i + 1] / p[i] - 1.0;

    /* walk-forward: choose the config on the training window only, use it on the next unseen window */
    for (t0 = WARMUP; t0 + c->train < m; t0 += c->test) {
        int te0 = t0 + c->train, te1 = te0 + c->test < m ? te0 + c->test : m, best = 0;
        double best_s = -1e300;
        for (k = 0; k < nc; k++) {
            int j, q = 0;
            for (j = t0; j < te0; j++) tmp[q++] = pos[k][j] * r[j] - c->cost * fabs((double)pos[k][j] - pos[k][j - 1]) - r[j];
            { double s = ann_sharpe(tmp, q, c->periods_per_year); if (s > best_s) { best_s = s; best = k; } }
        }
        for (i = te0; i < te1; i++) {
            int now = pos[best][i];
            double cost = c->cost * fabs((double)now - prev);
            if (now != prev) changes++;
            net[cnt] = now * r[i] - cost; bh[cnt] = r[i]; act[cnt] = net[cnt] - bh[cnt]; idx[cnt] = i;
            prev = now; cnt++;
        }
    }
    if (cnt < 60) goto done;
    o->oos_n = cnt;
    o->ann_ret = ann_return(net, cnt, c->periods_per_year); o->ann_ret_bh = ann_return(bh, cnt, c->periods_per_year);
    o->sharpe = ann_sharpe(net, cnt, c->periods_per_year); o->sharpe_bh = ann_sharpe(bh, cnt, c->periods_per_year);
    o->max_dd = max_drawdown(net, cnt); o->max_dd_bh = max_drawdown(bh, cnt);
    o->active_ir = ann_sharpe(act, cnt, c->periods_per_year);
    o->trades_per_year = changes * (double)c->periods_per_year / cnt;
    o->dsr = prob_sharpe(act, cnt, fs_expected_max_normal(c->n_tried > 1 ? c->n_tried : 1), &o->psr);
    o->half1_ir = ann_sharpe(act, cnt / 2, c->periods_per_year);
    o->half2_ir = ann_sharpe(act + cnt / 2, cnt - cnt / 2, c->periods_per_year);
    { int nu = 0, nd = 0; double *dn = boot; /* reuse buffers carefully */
      double *up = tmp;
      double *down = malloc(sizeof(double) * (size_t)cnt);
      if (down) {
          for (i = 0; i < cnt; i++) { int j = idx[i]; if (p[j] > p[j - 200]) up[nu++] = act[i]; else down[nd++] = act[i]; }
          o->up_ir = nu >= 30 ? ann_sharpe(up, nu, c->periods_per_year) : NAN;
          o->down_ir = nd >= 30 ? ann_sharpe(down, nd, c->periods_per_year) : NAN;
          free(down);
      } else { o->up_ir = o->down_ir = NAN; }
      (void)dn;
    }
    /* circular block bootstrap of the active returns */
    if (c->boot_samples > 0) {
        unsigned long long s = c->seed ? c->seed : 88172645463325252ULL;
        int b, B = c->boot_block > 0 ? c->boot_block : 1;
        for (b = 0; b < c->boot_samples; b++) {
            int q = 0;
            while (q < cnt) { int st = (int)(xs(&s) % (unsigned long long)cnt), j; for (j = 0; j < B && q < cnt; j++) tmp[q++] = act[(st + j) % cnt]; }
            boot[b] = ann_sharpe(tmp, cnt, c->periods_per_year);
        }
        qsort(boot, (size_t)c->boot_samples, sizeof(double), cmpd);
        o->ci_lo = boot[(int)(0.025 * (c->boot_samples - 1))]; o->ci_hi = boot[(int)(0.975 * (c->boot_samples - 1))];
    } else { o->ci_lo = o->ci_hi = NAN; }

    if (o->dsr >= 0.95 && o->ci_lo > 0 && o->half1_ir > 0 && o->half2_ir > 0) o->verdict = "REAL EDGE";
    else if (o->dsr >= 0.80) o->verdict = "MAYBE";
    else o->verdict = "LUCK / NO EDGE";
    ok = 0;
done:
    if (pos) { for (k = 0; k < nc; k++) free(pos[k]); free(pos); }
    free(r); free(net); free(bh); free(act); free(boot); free(tmp); free(idx);
    return ok;
}
