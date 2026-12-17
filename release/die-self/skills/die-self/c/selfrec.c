#include "selfrec.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static char *slurp(const char *path, long *len) {
    FILE *f = fopen(path, "rb"); char *b; long n;
    if (!f) return NULL;
    fseek(f, 0, SEEK_END); n = ftell(f); fseek(f, 0, SEEK_SET);
    b = malloc((size_t)n + 1);
    if (!b) { fclose(f); return NULL; }
    n = (long)fread(b, 1, (size_t)n, f); b[n] = 0; fclose(f);
    if (len) *len = n;
    return b;
}

int fs_self_add(const char *path, const char *date, const char *claim, double p, const char *resolves, const char *outcome) {
    long n; char *b = slurp(path, &n), *sec, *end; FILE *f; char line[1024];
    if (!b) return -1;
    snprintf(line, sizeof line, "- %s | %s | %.2f | %s | %s\n", date, claim, p, resolves, outcome);
    sec = strstr(b, "## Track record");
    f = fopen(path, "wb");
    if (!f) { free(b); return -1; }
    if (!sec) { fputs(b, f); fputs("\n## Track record (forecasts: date | claim | p | resolves | outcome)\n", f); fputs(line, f); }
    else {
        end = strstr(sec + 3, "\n## ");               /* insert at the end of the section */
        if (!end) end = b + n; else end += 1;
        fwrite(b, 1, (size_t)(end - b), f);
        if (end > b && end[-1] != '\n') fputc('\n', f);
        fputs(line, f); fputs(end, f);
    }
    fclose(f); free(b);
    return 0;
}

int fs_self_score(const char *path, fs_scorebook *sb, int *open_count) {
    char *b = slurp(path, NULL), *sec, *end, *ln; int scored = 0, open = 0;
    fs_score_init(sb);
    if (!b) return -1;
    sec = strstr(b, "## Track record");
    if (sec) {
        end = strstr(sec + 3, "\n## "); if (end) *end = 0;
        for (ln = strtok(sec, "\n"); ln; ln = strtok(NULL, "\n")) {
            char *field[5]; int k = 0; char *q = ln, *e; double p;
            if (strncmp(ln, "- ", 2) != 0) continue;
            field[k++] = ln + 2;
            while (k < 5 && (q = strchr(q, '|')) != NULL) { *q++ = 0; field[k++] = q; }
            if (k < 5) continue;
            p = strtod(field[2], &e);
            if (e == field[2] || p < 0 || p > 1) continue;
            while (*field[4] == ' ') field[4]++;
            if (*field[4] == '1' || *field[4] == '0') { fs_score_add(sb, p, *field[4] == '1'); scored++; }
            else open++;
        }
    }
    free(b);
    if (open_count) *open_count = open;
    return scored;
}

int fs_self_write_calibration(const char *path, const fs_scorebook *sb) {
    long n; char *b = slurp(path, &n), *sec, *end; FILE *f; int i;
    if (!b) return -1;
    sec = strstr(b, "## Calibration");
    f = fopen(path, "wb");
    if (!f) { free(b); return -1; }
    if (sec) { end = strstr(sec + 3, "\n## "); fwrite(b, 1, (size_t)(sec - b), f); }
    else { end = NULL; fputs(b, f); fputs("\n", f); }
    fputs("## Calibration (updated in sleep)\n- bins (stated p -> how often true): ", f);
    for (i = 0; i < FS_BINS; i++)
        if (sb->bin_n[i]) fprintf(f, "%d-%d%%: %ld/%ld  ", i * 10, i * 10 + 10, sb->bin_hit[i], sb->bin_n[i]);
    fprintf(f, "\n- Brier overall: %.4f over %ld resolved forecasts\n", fs_score_brier(sb), sb->n);
    if (end) fputs(end, f);
    fclose(f); free(b);
    return 0;
}
