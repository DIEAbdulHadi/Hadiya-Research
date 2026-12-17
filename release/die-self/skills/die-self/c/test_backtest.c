#include "backtest.h"
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static unsigned long long S;
static double unif(void) { S ^= S << 13; S ^= S >> 7; S ^= S << 17; return ((S >> 11) + 0.5) / 9007199254740992.0; }
static double gauss(void) { return sqrt(-2 * log(unif())) * cos(6.283185307179586 * unif()); }
/* price series with daily drift mu, vol sd and return autocorrelation rho (rho < 0 = planted mean reversion) */
static void make(double *p, int n, double mu, double sd, double rho, unsigned long long seed) {
    int i; double prev = 0;
    S = seed * 2654435761ULL + 1;
    p[0] = 100;
    for (i = 1; i < n; i++) { double e = mu + rho * (prev - mu) + sd * sqrt(1 - rho * rho) * gauss(); p[i] = p[i - 1] * (1 + e); prev = e; }
}
static int fails = 0;
static void check(const char *name, int ok) { printf("%s %s\n", ok ? "PASS" : "FAIL", name); if (!ok) fails++; }

int main(void) {
    enum { N = 5040 };
    static double p[N]; fs_bt_config c; fs_bt_result r; int s, f, edge, luck, total;
    char msg[200];
    fs_bt_default(&c); c.boot_samples = 400;

    /* 1. no look-ahead: positions on a cut series equal positions on the full series up to the cut */
    make(p, N, 0, 0.01, 0, 7);
    { static unsigned char a[N], b[N]; int k, ok = 1;
      for (f = 0; f < FS_N_FAMILIES; f++) for (k = 0; k < fs_bt_n_configs(f); k++) {
          fs_bt_positions(p, N, f, k, a); fs_bt_positions(p, 3000, f, k, b);
          if (memcmp(a, b, 3000)) ok = 0; }
      check("no look-ahead: decisions never use later prices", ok); }

    /* 2. pure random walk, 20 seeds x 3 families: never REAL EDGE */
    edge = luck = total = 0;
    for (s = 1; s <= 20; s++) { make(p, N, 0, 0.01, 0, (unsigned long long)s);
        for (f = 0; f < FS_N_FAMILIES; f++) if (fs_bt_run(p, N, f, &c, &r) == 0) { total++; edge += !strcmp(r.verdict, "REAL EDGE"); luck += !strcmp(r.verdict, "LUCK / NO EDGE"); } }
    sprintf(msg, "random walk: %d of %d runs called REAL EDGE (want 0), %d called LUCK", edge, total, luck);
    check(msg, edge == 0 && luck >= total * 8 / 10);

    /* 3. random walk with upward drift (like an index): timing rules should not beat holding */
    edge = total = 0;
    for (s = 1; s <= 20; s++) { make(p, N, 0.0003, 0.01, 0, 100 + (unsigned long long)s);
        for (f = 0; f < FS_N_FAMILIES; f++) if (fs_bt_run(p, N, f, &c, &r) == 0) { total++; edge += !strcmp(r.verdict, "REAL EDGE"); } }
    sprintf(msg, "drifting walk: %d of %d runs called REAL EDGE over holding (want 0)", edge, total);
    check(msg, edge == 0);

    /* 4. planted mean reversion strong enough to pay 10 bps costs: must be found */
    edge = 0;
    for (s = 1; s <= 10; s++) { make(p, N, 0, 0.01, -0.30, 200 + (unsigned long long)s);
        if (fs_bt_run(p, N, FS_FAM_REVERSAL, &c, &r) == 0 && !strcmp(r.verdict, "REAL EDGE")) edge++; }
    sprintf(msg, "planted edge (autocorrelation -0.30, 10 bps costs): found in %d of 10 series (want >= 9)", edge);
    check(msg, edge >= 9);

    /* 4b. a weak edge is real before costs and gone after them: the engine must say both */
    { int pre = 0, post = 0; fs_bt_config z = c; z.cost = 0;
      for (s = 1; s <= 10; s++) { make(p, N, 0, 0.01, -0.10, 300 + (unsigned long long)s);
          if (fs_bt_run(p, N, FS_FAM_REVERSAL, &z, &r) == 0 && !strcmp(r.verdict, "REAL EDGE")) pre++;
          if (fs_bt_run(p, N, FS_FAM_REVERSAL, &c, &r) == 0 && !strcmp(r.verdict, "REAL EDGE")) post++; }
      sprintf(msg, "weak edge (-0.10): found %d/10 with no costs (want >= 5), %d/10 after 10 bps (want <= 1)", pre, post);
      check(msg, pre >= 5 && post <= 1); }

    /* 5. too little data fails safely */
    check("short series is refused, not misjudged", fs_bt_run(p, 500, FS_FAM_SMA, &c, &r) == -1);

    printf(fails ? "\n%d test(s) failed\n" : "\nall tests passed\n", fails);
    return fails ? 1 : 0;
}
