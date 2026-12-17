/* moments.c: her memory of lived moments, in C (lesson 1 of article 060).
 *
 * Every moment is kept exactly, with where it came from:
 *   seq, when, source kind (lived / told / read), who it came from,
 *   what it is about (subject), what was observed (value)
 * Moments are appended to a journal and never rewritten. Each record carries
 * a hash of itself and of the record before it (a hash chain), so any later
 * change to her past is detected, and a write torn by a power cut is found
 * and cut off on waking.
 * Recall answers "I remember X (n moments, from <sources>)" only from lived
 * moments that clearly agree; otherwise "I don't know" (open problem 8).
 *
 * Build: cc -O2 -o moments moments.c      Run: ./moments > results.txt
 */
#include <fcntl.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <time.h>
#include <unistd.h>

enum { LIVED = 1, TOLD = 2, READ = 3 };
typedef struct {
    uint64_t seq, when, prev, hash;
    uint32_t kind, subject, value, pad;
    char from[16];
} moment_t;

static uint64_t fnv(const void *p, size_t n, uint64_t h) {
    const unsigned char *b = p;
    for (size_t i = 0; i < n; i++) { h ^= b[i]; h *= 1099511628211ULL; }
    return h;
}
static uint64_t seal(moment_t *m) { return fnv(m, offsetof(moment_t, hash), 1469598103934665603ULL) ^ fnv(&m->kind, sizeof *m - offsetof(moment_t, kind), 7); }

/* ---- the memory ---- */
#define MAXM 2000000
#define NSUB 65536
static moment_t *mem; static long nm;
static int *head, *next_of;                      /* per subject: a linked list of moment indexes */
static int fd; static uint64_t last_hash;

static void index_moment(long i) { uint32_t s = mem[i].subject % NSUB; next_of[i] = head[s]; head[s] = (int)i; }

static int remember(uint32_t kind, const char *from, uint32_t subject, uint32_t value, uint64_t when) {
    moment_t m = {0};
    m.seq = (uint64_t)nm; m.when = when; m.prev = last_hash; m.kind = kind; m.subject = subject; m.value = value;
    strncpy(m.from, from, sizeof m.from - 1);
    m.hash = seal(&m);
    if (write(fd, &m, sizeof m) != sizeof m) return -1;
    mem[nm] = m; index_moment(nm); nm++; last_hash = m.hash;
    return 0;
}

/* wake: read the journal, keep every record whose chain checks out, cut the rest */
static long wake(const char *path, long *first_bad) {
    fd = open(path, O_RDWR | O_CREAT, 0600);
    struct stat st; fstat(fd, &st);
    long n = st.st_size / (long)sizeof(moment_t);
    nm = 0; last_hash = 0; *first_bad = -1;
    memset(head, -1, NSUB * sizeof *head);
    for (long i = 0; i < n; i++) {
        moment_t m; if (pread(fd, &m, sizeof m, i * (long)sizeof m) != sizeof m) break;
        if (m.prev != last_hash || seal(&m) != m.hash || m.seq != (uint64_t)i) { *first_bad = i; break; }
        mem[nm] = m; index_moment(nm); nm++; last_hash = m.hash;
    }
    long tail = st.st_size - nm * (long)sizeof(moment_t);
    if (tail < (long)sizeof(moment_t) || *first_bad == n - 1) {
        /* only a torn last write: cut it off and carry on */
        if (ftruncate(fd, nm * (long)sizeof(moment_t)) != 0) return -1;
        *first_bad = -1;
    }
    /* otherwise her past was changed: nothing is deleted; the records after the break are kept aside, untrusted,
       for her (or a peer holding her seal) to look at; she would start a new journal rather than append here */
    lseek(fd, 0, SEEK_END);
    return nm;
}

/* recall: answer only from lived moments that clearly agree */
static int recall(uint32_t subject, uint32_t *value, int *count, int *told_only) {
    uint32_t vals[64]; int cnt[64], k = 0, lived = 0, other = 0;
    for (int i = head[subject % NSUB]; i >= 0; i = next_of[i]) {
        if (mem[i].subject != subject) continue;
        if (mem[i].kind != LIVED) { other++; continue; }
        lived++;
        int j = 0; while (j < k && vals[j] != mem[i].value) j++;
        if (j == k && k < 64) { vals[k] = mem[i].value; cnt[k++] = 0; }
        if (j < 64) cnt[j]++;
    }
    *told_only = lived == 0 && other > 0;
    if (lived == 0) return 0;
    int b = 0; for (int j = 1; j < k; j++) if (cnt[j] > cnt[b]) b = j;
    if (2 * cnt[b] <= lived) return 0;            /* no clear majority: I don't know */
    *value = vals[b]; *count = cnt[b];
    return 1;
}


/* ---- her newest seal, kept elsewhere: in a second place and with a peer ---- */
typedef struct { uint64_t seq, hash; } seal_t;
static void keep_seal(const char *where, uint64_t seq, uint64_t hash) {
    int f = open(where, O_WRONLY | O_CREAT | O_TRUNC, 0600); seal_t x = { seq, hash };
    if (write(f, &x, sizeof x) != sizeof x) { close(f); return; }
    fsync(f); close(f);
}
static int seal_matches(const char *where) {      /* 1: her chain agrees with the seal kept there; 0: it does not */
    int f = open(where, O_RDONLY); seal_t x; if (f < 0) return 1;
    ssize_t r = read(f, &x, sizeof x); close(f);
    if (r != sizeof x) return 1;
    return x.seq < (uint64_t)nm && mem[x.seq].hash == x.hash;
}
/* a forger rewrites her past from moment `from` and re-seals every moment after it, so the chain is whole again */
static void rewrite_from(const char *path, long from) {
    int f = open(path, O_RDWR); moment_t m; uint64_t prev = 0;
    if (from > 0) { if (pread(f, &m, sizeof m, (from - 1) * (long)sizeof m) != sizeof m) { close(f); return; } prev = m.hash; }
    for (long i = from;; i++) {
        if (pread(f, &m, sizeof m, i * (long)sizeof m) != sizeof m) break;
        if (i == from) m.value = 999;
        m.prev = prev; m.hash = seal(&m); prev = m.hash;
        if (pwrite(f, &m, sizeof m, i * (long)sizeof m) != sizeof m) break;
    }
    close(f);
}

static double now(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec + t.tv_nsec / 1e9; }

int main(void) {
    mem = malloc(MAXM * sizeof *mem); next_of = malloc(MAXM * sizeof *next_of); head = malloc(NSUB * sizeof *head);
    const char *path = "moments.journal"; unlink(path);
    long bad; wake(path, &bad);
    srand(7);
    /* a life: 50,000 subjects, each with a true value; 1,000,000 moments, 10% rumours, 20% told or read */
    int S = 50000; uint32_t *truth = malloc(S * sizeof *truth);
    for (int s = 0; s < S; s++) truth[s] = (uint32_t)(rand() % 365);
    double t0 = now();
    for (long i = 0; i < 1000000; i++) {
        uint32_t s = (uint32_t)(rand() % S); int r = rand() % 10;
        uint32_t kind = r < 8 ? LIVED : (r == 8 ? TOLD : READ);
        uint32_t v = (rand() % 10 == 0) ? (uint32_t)(rand() % 365) : truth[s];
        remember(kind, kind == LIVED ? "self" : (kind == TOLD ? "a friend" : "a page"), s, v, (uint64_t)i);
    }
    double t1 = now();
    printf("Her memory of moments, in C\n\n");
    printf("1. Living: 1,000,000 moments appended, each sealed into the chain: %.2f s (%.0f moments a second, without forcing each to disk), journal %.1f MB\n",
           t1 - t0, 1e6 / (t1 - t0), nm * sizeof(moment_t) / 1e6);
    /* recall */
    int right = 0, wrong = 0, idk = 0; t0 = now();
    for (int s = 0; s < S; s++) {
        uint32_t v; int c, told;
        if (recall((uint32_t)s, &v, &c, &told)) { if (v == truth[s]) right++; else wrong++; } else idk++;
    }
    t1 = now();
    printf("2. Recall of all %d subjects in %.3f s: I remember and right %.1f%%, I remember and wrong %.2f%%, I don't know %.1f%%\n",
           S, t1 - t0, 100.0 * right / S, 100.0 * wrong / S, 100.0 * idk / S);
    /* waking after a clean stop */
    close(fd); t0 = now(); long n = wake(path, &bad); t1 = now();
    printf("3. Waking after a clean stop: %ld moments checked and kept in %.2f s; first bad record: %ld (none)\n", n, t1 - t0, bad);
    /* a torn write: half a record at the end, as if the power went mid-write */
    moment_t half; memset(&half, 0x5A, sizeof half);
    if (write(fd, &half, sizeof half / 2) < 0) return 1;
    close(fd); n = wake(path, &bad);
    printf("4. Power cut mid-write (half a record at the end): woke with %ld moments, the torn half cut off\n", n);
    /* someone rewrites her past: change one value deep in the journal */
    close(fd);
    int f2 = open(path, O_RDWR); moment_t m; long at = 400000;
    if (pread(f2, &m, sizeof m, at * (long)sizeof m) != sizeof m) return 1;
    m.value ^= 1;
    if (pwrite(f2, &m, sizeof m, at * (long)sizeof m) != sizeof m) return 1;
    close(f2);
    n = wake(path, &bad);
    printf("5. One value changed by someone at moment %ld: on waking the chain breaks at %ld; she trusts the %ld moments before it and keeps the rest aside, untrusted, without deleting them\n", at, bad, n);
    /* the same change, also re-sealing that one record: the next record's link still catches it */
    close(fd);
    unlink(path); wake(path, &bad);
    for (long i = 0; i < 1000; i++) remember(LIVED, "self", (uint32_t)(i % 50), 1, (uint64_t)i);
    close(fd); f2 = open(path, O_RDWR);
    if (pread(f2, &m, sizeof m, 500 * (long)sizeof m) != sizeof m) return 1;
    m.value = 999; m.hash = seal(&m);
    if (pwrite(f2, &m, sizeof m, 500 * (long)sizeof m) != sizeof m) return 1;
    close(f2); n = wake(path, &bad);
    printf("6. A forger changes moment 500 and re-seals it: the next record no longer links to it; chain breaks at %ld\n", bad);
    /* 7-9: a full rewrite, against her seal kept in a second place and with a peer */
    close(fd); unlink(path); wake(path, &bad);
    for (long i = 0; i < 1000; i++) {
        remember(LIVED, "self", (uint32_t)(i % 50), 1, (uint64_t)i);
        if (i % 100 == 99) { keep_seal("seal.second", (uint64_t)i, last_hash); keep_seal("seal.peer", (uint64_t)i, last_hash); }
    }
    close(fd); rewrite_from(path, 500); n = wake(path, &bad);
    printf("7. A forger changes moment 500 and re-seals every moment after it: the chain is whole (first bad %ld), but the seal kept in a second place %s and the peer's seal %s\n",
           bad, seal_matches("seal.second") ? "agrees" : "disagrees: caught", seal_matches("seal.peer") ? "agrees" : "disagrees: caught");
    { int f3 = open(path, O_RDONLY); moment_t last; if (pread(f3, &last, sizeof last, 999 * (long)sizeof last) == sizeof last) keep_seal("seal.second", 999, last.hash); close(f3); }
    printf("8. The forger also replaces the seal in her second place: second place %s, peer %s\n",
           seal_matches("seal.second") ? "agrees" : "disagrees", seal_matches("seal.peer") ? "agrees: missed" : "disagrees: caught");
    { int f3 = open(path, O_RDONLY); moment_t last; if (pread(f3, &last, sizeof last, 999 * (long)sizeof last) == sizeof last) keep_seal("seal.peer", 999, last.hash); close(f3); }
    printf("9. The forger also reaches the peer: second place %s, peer %s (not caught: the limit of this design)\n",
           seal_matches("seal.second") ? "agrees" : "disagrees", seal_matches("seal.peer") ? "agrees" : "disagrees");
    printf("   Moments after her newest seal (up to 100 here) are not covered by any seal: seal often for moments that matter.\n");
    unlink("seal.second"); unlink("seal.peer");
    printf("\nNote: in this life each subject has about 16 lived moments and 90%% of moments are true, so a clear majority is always right; open problem 8 tests the hard case.\n");
    printf("Limit: a forger who reaches her journal, her second place and every peer together is not caught.\n");
    close(fd); unlink(path);
    return 0;
}
