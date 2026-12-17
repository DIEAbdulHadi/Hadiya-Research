/* analyse: judge simple rule families on a price file, honestly.
 * usage: analyse prices.csv [cost_bps] [bars_per_year] [train_bars] [test_bars]
 * defaults: 10 bps, 252 (daily), 756, 252. Monthly data: 10 12 120 12
 * The file needs one price per line; with commas, the last number on the line is used
 * (so a "date,close" export works). Header lines are skipped. Analysis only: no orders. */
#include "backtest.h"
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static double *load(const char *path, int *n) {
    FILE *fp = fopen(path, "r");
    char line[4096]; int cap = 4096; double *p;
    *n = 0;
    if (!fp) return NULL;
    p = malloc(sizeof(double) * (size_t)cap);
    if (!p) { fclose(fp); return NULL; }
    while (fgets(line, sizeof line, fp)) {
        char *last = strrchr(line, ','), *end; double v;
        v = strtod(last ? last + 1 : line, &end);
        if (end == (last ? last + 1 : line) || !(v > 0) || !isfinite(v)) continue;
        if (*n == cap) { double *q = realloc(p, sizeof(double) * (size_t)(cap *= 2)); if (!q) break; p = q; }
        p[(*n)++] = v;
    }
    fclose(fp);
    return p;
}

int main(int argc, char **argv) {
    fs_bt_config c; fs_bt_result r; int n, f, best = -1; double best_dsr = -1; double *p;
    if (argc < 2) { fprintf(stderr, "usage: %s prices.csv [cost_bps] [bars_per_year] [train_bars] [test_bars]\n", argv[0]); return 2; }
    p = load(argv[1], &n);
    if (!p) { fprintf(stderr, "could not read %s: nothing analysed\n", argv[1]); return 3; }
    fs_bt_default(&c);
    if (argc > 2) c.cost = atof(argv[2]) / 10000.0;
    if (argc > 3 && atoi(argv[3]) > 0) c.periods_per_year = atoi(argv[3]);
    if (argc > 4 && atoi(argv[4]) > 30) c.train = atoi(argv[4]);
    if (argc > 5 && atoi(argv[5]) > 0) c.test = atoi(argv[5]);
    printf("%d prices, cost %.1f bps per position change, walk-forward %d/%d bars, %d families compared\n\n",
           n, c.cost * 10000, c.train, c.test, c.n_tried);
    for (f = 0; f < FS_N_FAMILIES; f++) {
        if (fs_bt_run(p, n, f, &c, &r) != 0) { printf("%-20s not enough data (need about %d prices)\n", "", 210 + c.train + 60); continue; }
        printf("%s\n", r.family);
        printf("  out-of-sample bars %d | trades/yr %.1f\n", r.oos_n, r.trades_per_year);
        printf("  return/yr %+.2f%% (hold %+.2f%%) | Sharpe %.2f (hold %.2f) | max fall %.1f%% (hold %.1f%%)\n",
               100 * r.ann_ret, 100 * r.ann_ret_bh, r.sharpe, r.sharpe_bh, 100 * r.max_dd, 100 * r.max_dd_bh);
        printf("  edge over holding: %.2f, 95%% interval [%.2f, %.2f] | halves %.2f / %.2f | up/down market %.2f / %.2f\n",
               r.active_ir, r.ci_lo, r.ci_hi, r.half1_ir, r.half2_ir, r.up_ir, r.down_ir);
        printf("  chance the edge is real: %.0f%% (%.0f%% after the luck correction)\n", 100 * r.psr, 100 * r.dsr);
        printf("  VERDICT: %s\n\n", r.verdict);
        if (r.dsr > best_dsr) { best_dsr = r.dsr; best = f; }
    }
    if (best < 0) printf("Not enough data for any family.\n");
    free(p);
    return 0;
}
