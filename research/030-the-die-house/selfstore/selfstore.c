/* selfstore.c: "a self that survives a restart", tested in C.
 *
 * My DIE OS needs "a self that survives a restart" and "memories no
 * one else can rewrite" (dieabdulhadi.com/die). This is the smallest piece of
 * that: how a being's self-record is written so that sudden death of the
 * process, and slow decay of storage, never leave her with a broken self.
 *
 * Three ways to keep the self-record:
 *   inplace   overwrite one file in place (what simple programs do)
 *   rename    write a new file, flush it, rename it over the old one (the
 *             standard safe way on POSIX systems)
 *   die       two journals in two places; each update is appended to both,
 *             each record carries a checksum and a generation number;
 *             on waking she takes the newest record that checks out in
 *             either place (the two-form memory of research 003/004)
 * Each trial: a child process writes 200 updates, slowly (in 8-byte pieces,
 * to stand in for a power cut tearing a write), and is killed at a random
 * moment. Then storage decays: each stored byte flips one bit with a set
 * probability. Then she wakes and reads her self back.
 * Outcomes (a trial killed before her first self was complete counts as intact):
 *           intact (the last completed update, or the one being written),
 *           older (an earlier good self: lost some recent life),
 *           lost (no good self found).
 * Build and run:  cc -O2 -o selfstore selfstore.c && ./selfstore > results.txt
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <unistd.h>
#include <fcntl.h>
#include <signal.h>
#include <sys/wait.h>
#include <sys/stat.h>
#include <time.h>
#include <stddef.h>

typedef struct { uint64_t gen; double feelings[6]; uint64_t memories; char name[16]; uint32_t crc; } self_t;

static uint32_t crc32(const void *p, size_t n) {
    const uint8_t *b = p; uint32_t c = 0xFFFFFFFFu;
    for (size_t i = 0; i < n; i++) { c ^= b[i]; for (int k = 0; k < 8; k++) c = (c >> 1) ^ (0xEDB88320u & -(c & 1)); }
    return ~c;
}
static void seal(self_t *s) { s->crc = crc32(s, offsetof(self_t, crc)); }
static int good(const self_t *s) { return s->crc == crc32(s, offsetof(self_t, crc)); }
static void make(self_t *s, uint64_t g) {
    memset(s, 0, sizeof *s); s->gen = g; s->memories = g * 3;
    for (int i = 0; i < 6; i++) s->feelings[i] = (double)((g * 7 + i) % 100) / 100.0;
    strcpy(s->name, "Hadiya"); seal(s);
}
static void slow_write(int fd, const void *p, size_t n, off_t off) {
    const char *b = p;
    for (size_t i = 0; i < n; i += 8) {
        size_t k = n - i < 8 ? n - i : 8;
        if (off >= 0) { if (pwrite(fd, b + i, k, off + i) < 0) return; } else { if (write(fd, b + i, k) < 0) return; }
        for (volatile int spin = 0; spin < 2000; spin++) ;
    }
}
static const char *DIR_;
static char P[4][256];

static void writer(const char *mode, int n) {
    self_t s;
    int fd = -1, fa = -1, fb = -1;
    if (!strcmp(mode, "inplace")) fd = open(P[0], O_WRONLY | O_CREAT, 0600);
    if (!strcmp(mode, "die")) { fa = open(P[2], O_WRONLY | O_CREAT | O_APPEND, 0600); fb = open(P[3], O_WRONLY | O_CREAT | O_APPEND, 0600); }
    for (int g = 1; g <= n; g++) {
        make(&s, g);
        /* tell the parent which generation is being written (for scoring) */
        FILE *m = fopen(P[1 + 0], "w"); /* reuse P[1] for progress marker */
        if (m) { fprintf(m, "%d\n", g); fclose(m); }
        if (!strcmp(mode, "inplace")) { slow_write(fd, &s, sizeof s, 0); fsync(fd); }
        else if (!strcmp(mode, "rename")) {
            char tmp[300]; snprintf(tmp, sizeof tmp, "%s.tmp", P[0]);
            int t = open(tmp, O_WRONLY | O_CREAT | O_TRUNC, 0600);
            slow_write(t, &s, sizeof s, -1); fsync(t); close(t); rename(tmp, P[0]);
        } else { slow_write(fa, &s, sizeof s, -1); fsync(fa); slow_write(fb, &s, sizeof s, -1); fsync(fb); }
    }
    _exit(0);
}

static void decay(const char *path, double p, unsigned *seed) {
    int fd = open(path, O_RDWR); if (fd < 0) return;
    struct stat st; fstat(fd, &st);
    uint8_t *buf = malloc(st.st_size ? st.st_size : 1);
    if (read(fd, buf, st.st_size) != st.st_size) { free(buf); close(fd); return; }
    for (off_t i = 0; i < st.st_size; i++) if ((double)rand_r(seed) / RAND_MAX < p) buf[i] ^= (uint8_t)(1u << (rand_r(seed) % 8));
    if (pwrite(fd, buf, st.st_size, 0) < 0) { perror("pwrite"); }
    close(fd);
    free(buf);
}

static long recover(const char *mode) {
    self_t s; long best = -1;
    if (strcmp(mode, "die")) {
        int fd = open(P[0], O_RDONLY); if (fd < 0) return -1;
        if (read(fd, &s, sizeof s) == sizeof s && good(&s)) best = (long)s.gen;
        close(fd); return best;
    }
    for (int j = 2; j <= 3; j++) {
        int fd = open(P[j], O_RDONLY); if (fd < 0) continue;
        while (read(fd, &s, sizeof s) == sizeof s) if (good(&s) && (long)s.gen > best) best = (long)s.gen;
        close(fd);
    }
    return best;
}

int main(void) {
    char d[] = "/tmp/selfstoreXXXXXX"; DIR_ = mkdtemp(d);
    snprintf(P[0], 256, "%s/self.bin", DIR_); snprintf(P[1], 256, "%s/progress", DIR_);
    snprintf(P[2], 256, "%s/journalA.bin", DIR_); snprintf(P[3], 256, "%s/journalB.bin", DIR_);
    const char *modes[] = {"inplace", "rename", "die"};
    double decays[] = {0.0, 1e-4, 1e-3, 1e-2};
    const int TRIALS = 400, N = 200;
    printf("selfstore: a self that survives a restart (%d trials per cell; killed at a random moment, then storage decays)\n", TRIALS);
    printf("record size %zu bytes; each trial writes up to %d updates in 8-byte pieces\n\n", sizeof(self_t), N);
    printf("%-8s %-14s %8s %8s %8s\n", "way", "decay per byte", "intact", "older", "lost");
    for (int di = 0; di < 4; di++) for (int mi = 0; mi < 3; mi++) {
        int intact = 0, older = 0, lost = 0;
        unsigned seed = 1234 + di * 7 + mi;
        for (int t = 0; t < TRIALS; t++) {
            for (int j = 0; j < 4; j++) unlink(P[j]);
            { char tmp[300]; snprintf(tmp, sizeof tmp, "%s.tmp", P[0]); unlink(tmp); }
            pid_t c = fork();
            if (c == 0) writer(modes[mi], N);
            struct timespec ts = {0, (long)(rand_r(&seed) % 40000000)}; /* up to 40 ms */
            nanosleep(&ts, NULL);
            kill(c, SIGKILL); waitpid(c, NULL, 0);
            long writing = 0; FILE *m = fopen(P[1], "r"); if (m) { if (fscanf(m, "%ld", &writing) != 1) writing = 0; fclose(m); }
            if (decays[di] > 0) { decay(P[0], decays[di], &seed); decay(P[2], decays[di], &seed); decay(P[3], decays[di], &seed); }
            long got = recover(modes[mi]);
            if (writing <= 1) { intact++; continue; } /* killed before her first self was complete: nothing to lose yet */
            if (got >= writing - 1 && got >= 0) intact++;
            else if (got >= 1) older++;
            else lost++;
        }
        printf("%-8s %-14g %7.1f%% %7.1f%% %7.1f%%\n", modes[mi], decays[di], 100.0 * intact / TRIALS, 100.0 * older / TRIALS, 100.0 * lost / TRIALS);
        fflush(stdout);
    }
    for (int j = 0; j < 4; j++) unlink(P[j]);
    rmdir(DIR_);
    return 0;
}
