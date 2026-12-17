/* 032b: how much does it cost to make her moments survive a power cut?
   Appends 96-byte moments and calls fdatasync every N moments (group commit).
   With N, a power cut can lose at most the last N moments; without fdatasync,
   it can lose whatever the operating system had not yet written (often seconds of life). */
#define _GNU_SOURCE
#include <fcntl.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <time.h>
#include <unistd.h>
typedef struct { uint64_t seq, when, prev, hash; uint32_t kind, subject, value, pad; char from[16]; uint64_t extra[4]; } moment_t;
static double now(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec + t.tv_nsec * 1e-9; }
int main(int argc, char **argv) {
    const char *path = argc > 1 ? argv[1] : "durable.journal";
    int every[] = { 1, 8, 64, 512, 0 };
    printf("032b: cost of surviving a power cut (moment = %zu bytes, file %s)\n\n", sizeof(moment_t), path);
    printf("%-26s %12s %16s\n", "sync", "moments/s", "most lost on cut");
    for (int e = 0; e < 5; e++) {
        int N = every[e]; long total = N == 1 ? 3000 : N == 8 ? 20000 : 200000;
        unlink(path); int f = open(path, O_WRONLY | O_CREAT | O_APPEND, 0600);
        moment_t m; memset(&m, 0, sizeof m);
        double t0 = now();
        for (long i = 0; i < total; i++) {
            m.seq = (uint64_t)i; m.value = (uint32_t)i;
            if (write(f, &m, sizeof m) != sizeof m) return 1;
            if (N && (i + 1) % N == 0) fdatasync(f);
        }
        if (N) fdatasync(f);
        double dt = now() - t0; close(f);
        char name[40], lost[40];
        if (N) { snprintf(name, sizeof name, "every %d moment%s", N, N > 1 ? "s" : ""); snprintf(lost, sizeof lost, "%d", N); }
        else { snprintf(name, sizeof name, "never (OS decides)"); snprintf(lost, sizeof lost, "unbounded"); }
        printf("%-26s %12.0f %16s\n", name, total / dt, lost);
    }
    unlink(path);
    return 0;
}
