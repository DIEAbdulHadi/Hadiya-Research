/* backtest.h - honest strategy analyser (analysis and paper simulation only).
 * No broker connection, no orders, no network. C99 + standard library.
 * Walk-forward, out-of-sample only, costs, buy-and-hold benchmark,
 * luck correction (deflated Sharpe), bootstrap intervals, drawdown,
 * regime split, and a plain verdict. Dudekula Abdul Hadi, MIT licence. */
#ifndef FS_BACKTEST_H
#define FS_BACKTEST_H

enum { FS_FAM_SMA = 0, FS_FAM_RSI = 1, FS_FAM_REVERSAL = 2, FS_N_FAMILIES = 3 };

typedef struct {
    int train, test;              /* walk-forward window sizes in bars */
    double cost;                  /* cost per unit of position change (0.001 = 10 bps: fees + slippage) */
    int periods_per_year;         /* 252 for daily bars */
    int boot_samples, boot_block; /* block bootstrap */
    unsigned long long seed;
    int n_tried;                  /* how many families/ideas were compared: used for the luck correction */
} fs_bt_config;

typedef struct {
    const char *family;
    int oos_n;                    /* out-of-sample bars */
    double ann_ret, ann_ret_bh;   /* annualised return: strategy after costs, buy-and-hold */
    double sharpe, sharpe_bh;
    double max_dd, max_dd_bh;     /* worst fall from a peak, as a negative fraction */
    double active_ir;             /* annualised Sharpe of (strategy - buy-and-hold) */
    double psr, dsr;              /* P(true active edge > 0): plain, and after the luck correction */
    double ci_lo, ci_hi;          /* bootstrap 95% interval of active_ir */
    double half1_ir, half2_ir;    /* active_ir in first and second half of the test period */
    double up_ir, down_ir;        /* active_ir when the market was above / below its 200-bar level */
    double trades_per_year;
    const char *verdict;          /* "REAL EDGE", "MAYBE", "LUCK / NO EDGE" */
} fs_bt_result;

void fs_bt_default(fs_bt_config *c);
int  fs_bt_n_configs(int family);
/* positions (0 or 1) decided at each bar from data up to and including that bar */
int  fs_bt_positions(const double *price, int n, int family, int cfg, unsigned char *pos);
/* returns 0 on success, -1 if the series is too short or memory fails */
int  fs_bt_run(const double *price, int n, int family, const fs_bt_config *c, fs_bt_result *out);

#endif
