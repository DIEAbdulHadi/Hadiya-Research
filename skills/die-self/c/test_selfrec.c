#include "selfrec.h"
#include <math.h>
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
static int fails = 0;
static void check(const char *name, int ok) { printf("%s %s\n", ok ? "PASS" : "FAIL", name); if (!ok) fails++; }
int main(int argc, char **argv) {
    const char *path = argc > 1 ? argv[1] : "selfrec_test_SELF.md";
    FILE *f = fopen(path, "w"); fs_scorebook sb; int open = -1, n; char buf[4096]; size_t got;
    if (!f) { printf("FAIL cannot create test file\n"); return 1; }
    fputs("# SELF\n\n## Track record (forecasts: date | claim | p | resolves | outcome)\n-\n\n## Calibration (updated in sleep)\n- old\n\n## State\n- confidence: 0.5\n", f);
    fclose(f);
    fs_self_add(path, "2026-12-17", "ships by Friday", 0.8, "2026-12-19", "1");
    fs_self_add(path, "2026-12-17", "client replies today", 0.8, "2026-12-17", "0");
    fs_self_add(path, "2026-12-17", "build passes first try", 0.2, "2026-12-17", "0");
    fs_self_add(path, "2026-12-17", "rain tomorrow", 0.6, "2026-12-18", "?");
    n = fs_self_score(path, &sb, &open);
    check("three resolved, one open", n == 3 && open == 1);
    check("Brier = (0.04 + 0.64 + 0.04) / 3 = 0.24", fabs(fs_score_brier(&sb) - 0.24) < 1e-9);
    check("calibration section rewritten", fs_self_write_calibration(path, &sb) == 0);
    f = fopen(path, "r"); got = fread(buf, 1, sizeof buf - 1, f); buf[got] = 0; fclose(f);
    check("calibration shows the 80-90% bin as 1/2", strstr(buf, "80-90%: 1/2") != NULL);
    check("other sections kept (State, old line replaced)", strstr(buf, "## State") && strstr(buf, "confidence: 0.5") && !strstr(buf, "- old"));
    check("record survives a second scoring", fs_self_score(path, &sb, &open) == 3);
    check("missing self-file fails safely", fs_self_score("no-such-SELF.md", &sb, &open) == -1 && fs_self_add("/no/such/dir/SELF.md", "d", "c", 0.5, "r", "?") == -1);
    remove(path);
    printf(fails ? "\n%d test(s) failed\n" : "\nall tests passed\n", fails);
    return fails ? 1 : 0;
}
