/* selfrec: keep the forecast record in SELF.md
 *   selfrec add SELF.md DATE "CLAIM" P RESOLVES [OUTCOME]   (OUTCOME 1, 0 or ?; default ?)
 *   selfrec score SELF.md                                    (prints Brier and rewrites the Calibration section) */
#include "selfrec.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
int main(int argc, char **argv) {
    fs_scorebook sb; int open = 0, n;
    if (argc >= 7 && !strcmp(argv[1], "add")) {
        double p = atof(argv[5]);
        if (p < 0 || p > 1) { fprintf(stderr, "p must be between 0 and 1\n"); return 2; }
        if (fs_self_add(argv[2], argv[3], argv[4], p, argv[6], argc > 7 ? argv[7] : "?")) { fprintf(stderr, "could not open %s: copy templates/SELF.md first\n", argv[2]); return 3; }
        return 0;
    }
    if (argc >= 3 && !strcmp(argv[1], "score")) {
        n = fs_self_score(argv[2], &sb, &open);
        if (n < 0) { fprintf(stderr, "could not open %s: copy templates/SELF.md first\n", argv[2]); return 3; }
        printf("%d resolved, %d open, Brier %.4f\n", n, open, fs_score_brier(&sb));
        return fs_self_write_calibration(argv[2], &sb) ? 3 : 0;
    }
    fprintf(stderr, "usage: selfrec add SELF.md DATE \"CLAIM\" P RESOLVES [1|0|?]\n       selfrec score SELF.md\n");
    return 2;
}
