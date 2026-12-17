/* Open problem 16: memory-safety bugs in C, caught in a running program.
 *
 * Microsoft's Security Response Center (2019): "~70% of the vulnerabilities
 * Microsoft assigns a CVE each year continue to be memory safety issues".
 *
 * The program: a message handler that, for each of 200,000 messages,
 * allocates a buffer of 16 to 512 bytes, fills it, and frees it a little
 * later (it keeps the last 64 alive). Two hidden bugs, each on about 1 in
 * 10,000 messages:
 *   overflow     the fill writes 1 to 8 bytes past the end of the buffer
 *   use-after-free  a few bytes are written into a buffer already freed
 * Neither crashes a plain program; they silently corrupt memory.
 *
 * Detectors (argv[1]):
 *   plain    the C library's allocator (no check of our own)
 *   guard    GWP-ASan style: 1 in N allocations (argv[2]) is placed at the very
 *            end of its own page, followed by a locked page; freed sampled
 *            buffers are locked too. Touching a locked page is a catch.
 *   immune   Hadiya's checks on all real work: 8 marked bytes after every
 *            buffer, checked when it is freed; freed buffers are filled with
 *            a mark and held back (the last 256), and checked when let go; a
 *            changed mark is a catch.
 * Build AddressSanitizer separately with -fsanitize=address (it reports and
 * stops at the first bug).
 * Output: overflow_caught uaf_caught milliseconds. Exit code 4: a locked page
 * caught a bug at the moment it happened; 3: the program crashed somewhere
 * else (a bug found only by its damage); 134: the C library itself noticed a
 * damaged heap and stopped. argv[4] = "nobug" times the same run with no bugs.
 */
#define _GNU_SOURCE
#include <signal.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <time.h>
#include <unistd.h>

#define MSGS 200000
#define LIVE 64
#define QUAR 256
static int mode, every;
static long page;
static volatile sig_atomic_t caught_fault;
static unsigned rs = 1;
static unsigned rnd(void) { rs = rs * 1103515245u + 12345u; return rs >> 8; }

typedef struct { char *p; size_t n; int sampled; char *base; } buf_t;
static buf_t quar[QUAR]; static int qh;
static int over_caught, uaf_caught;

#define MAXG 100000
static char *g_lo[MAXG], *g_hi[MAXG]; static int ng;
/* a fault inside a page we locked on purpose is a catch (exit 4); anywhere else it is a crash (exit 3) */
static void on_fault(int sig, siginfo_t *si, void *u) {
    (void)sig; (void)u; char *ad = (char *)si->si_addr;
    for (int i = 0; i < ng; i++) if (ad >= g_lo[i] && ad < g_hi[i]) _exit(4);
    _exit(3);
}

static buf_t alloc(size_t n) {
    buf_t b = {0};
    b.n = n;
    if (mode == 1 && (rnd() % every) == 0) {
        size_t pages = (n + page - 1) / page + 1;
        char *m = mmap(NULL, pages * page, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
        mprotect(m + (pages - 1) * page, page, PROT_NONE);
        b.base = m; b.p = m + (pages - 1) * page - n; b.sampled = (int)pages;
        if (ng < MAXG) { g_lo[ng] = m; g_hi[ng] = m + pages * page; ng++; }
        return b;
    }
    if (mode == 2) { b.p = malloc(n + 8); memset(b.p + n, 0xA5, 8); return b; }
    b.p = malloc(n); return b;
}

static void release(buf_t b) {
    if (b.sampled) { mprotect(b.base, b.sampled * page, PROT_NONE); return; }   /* never reused */
    if (mode == 2) {
        for (int i = 0; i < 8; i++) if ((unsigned char)b.p[b.n + i] != 0xA5) { over_caught++; break; }
        memset(b.p, 0xDD, b.n);
        buf_t old = quar[qh];
        if (old.p) {
            for (size_t i = 0; i < old.n; i++) if ((unsigned char)old.p[i] != 0xDD) { uaf_caught++; break; }
            free(old.p);
        }
        quar[qh] = b; qh = (qh + 1) % QUAR;
        return;
    }
    free(b.p);
}

int main(int argc, char **argv) {
    mode = !strcmp(argv[1], "guard") ? 1 : !strcmp(argv[1], "immune") ? 2 : 0;
    every = argc > 2 ? atoi(argv[2]) : 1;
    rs = argc > 3 ? (unsigned)atoi(argv[3]) : 1;
    page = sysconf(_SC_PAGESIZE);
    int nobug = argc > 4 && !strcmp(argv[4], "nobug");
    struct sigaction sa; memset(&sa, 0, sizeof sa); sa.sa_sigaction = on_fault; sa.sa_flags = SA_SIGINFO;
    sigaction(SIGSEGV, &sa, NULL); sigaction(SIGBUS, &sa, NULL);
    buf_t live[LIVE] = {{0}}; int lh = 0;
    char *dangling = NULL; size_t dangling_n = 0;
    struct timespec a, b; clock_gettime(CLOCK_MONOTONIC, &a);
    for (int m = 0; m < MSGS; m++) {
        size_t n = 16 + rnd() % 497;
        buf_t x = alloc(n);
        size_t fill = n;
        if (!nobug && rnd() % 10000 == 0) fill = n + 1 + rnd() % 8;           /* hidden bug 1: overflow */
        for (size_t i = 0; i < fill; i++) x.p[i] = (char)(m + i);
        if (live[lh].p) {
            if (!nobug && rnd() % 10000 == 0) { dangling = live[lh].p; dangling_n = live[lh].n; }   /* keep a stale pointer */
            release(live[lh]);
        }
        live[lh] = x; lh = (lh + 1) % LIVE;
        if (dangling && rnd() % 50 == 0) {                          /* hidden bug 2: use after free */
            dangling[rnd() % dangling_n] = 7; dangling = NULL;
        }
    }
    if (mode == 2) for (int i = 0; i < QUAR; i++) if (quar[i].p) {
        for (size_t k = 0; k < quar[i].n; k++) if ((unsigned char)quar[i].p[k] != 0xDD) { uaf_caught++; break; }
    }
    clock_gettime(CLOCK_MONOTONIC, &b);
    printf("%d %d %.1f\n", over_caught > 0, uaf_caught > 0, ((b.tv_sec - a.tv_sec) * 1e9 + (b.tv_nsec - a.tv_nsec)) / 1e6);
    return 0;
}
