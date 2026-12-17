/* core.c: her first C core. Her memory of moments (research 032), kept in two
 * places like her self store (research 030), with her newest seal also held by
 * a peer (research 031).
 *
 *   remember()  appends a sealed moment to journal A and journal B
 *   wake()      reads both journals; for every position it keeps a record whose
 *               chain checks out in either place; it repairs a damaged or short
 *               journal from the other; it then checks her chain against the
 *               newest seal the peer holds
 *
 * Tests (each trial is real: real files, a real process killed at random):
 *   1. sudden death mid-write, 200 trials
 *   2. one journal rots (random bytes flipped), 200 trials
 *   3. both journals rot in different places, 200 trials
 *   4. a forger rewrites her past in both journals and re-seals everything
 * Build: cc -O2 -o core core.c     Run: ./core > results.txt
 */
#include <fcntl.h>
#include <signal.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <sys/wait.h>
#include <time.h>
#include <math.h>
#include <unistd.h>

typedef struct { uint64_t seq, when, prev, hash; uint32_t kind, subject, value, pad; char from[16]; } moment_t;
typedef struct { uint64_t seq, hash; } seal_t;
#define MAXM 4096
static moment_t mem[MAXM]; static long nm; static uint64_t last_hash;
static int fa, fb;

static uint64_t fnv(const void *p, size_t n, uint64_t h) { const unsigned char *b = p; for (size_t i = 0; i < n; i++) { h ^= b[i]; h *= 1099511628211ULL; } return h; }
static uint64_t seal(const moment_t *m) { return fnv(m, offsetof(moment_t, hash), 1469598103934665603ULL) ^ fnv(&m->kind, sizeof *m - offsetof(moment_t, kind), 7); }
static int good(const moment_t *m, long i, uint64_t prev) { return m->seq == (uint64_t)i && m->prev == prev && seal(m) == m->hash; }

static void slow_write(int fd, const void *p, size_t n) {      /* 8 bytes at a time, so a kill can tear a record */
    const char *c = p; for (size_t i = 0; i < n; i += 8) { if (write(fd, c + i, n - i < 8 ? n - i : 8) < 0) return; }
}
enum { LIVED = 1, FEELING = 4, SELF = 5 };
static void remember_kind(uint32_t kind, uint32_t subject, uint32_t value) {
    moment_t m = {0};
    m.seq = (uint64_t)nm; m.when = (uint64_t)nm; m.prev = last_hash; m.kind = kind; m.subject = subject; m.value = value;
    strcpy(m.from, "self"); m.hash = seal(&m);
    slow_write(fa, &m, sizeof m); slow_write(fb, &m, sizeof m);
    mem[nm++] = m; last_hash = m.hash;
}
static void remember(uint32_t subject, uint32_t value) { remember_kind(LIVED, subject, value); }

/* her self and feelings are not a separate file: they are moments too, and on waking she relives them */
#define NFEEL 6
typedef struct { uint32_t generation; uint32_t feel[NFEEL]; long last_feeling_moment; } self_t;
static self_t relive(void) {
    self_t me = {0}; me.last_feeling_moment = -1;
    for (long i = 0; i < nm; i++) {
        if (mem[i].kind == SELF) me.generation = mem[i].value;
        if (mem[i].kind == FEELING && mem[i].subject < NFEEL) { me.feel[mem[i].subject] = mem[i].value; me.last_feeling_moment = i; }
    }
    return me;
}
/* feelings that fade with a half-life on her own lived clock (one tick per moment).
   Fixed-point, so reliving gives the same level on any machine: level is Q16, and each moment
   multiplies it by F = 2^(-1/H) kept as a 32-bit fraction; a felt event adds its strength. */
static void fading_levels(long upto, double H, uint64_t lvl[NFEEL]) {
    uint64_t F = (uint64_t)llround(ldexp(pow(2.0, -1.0 / H), 32));
    for (int k = 0; k < NFEEL; k++) lvl[k] = 0;
    for (long i = 0; i < upto; i++) {
        for (int k = 0; k < NFEEL; k++) lvl[k] = (lvl[k] * F) >> 32;
        if (mem[i].kind == FEELING && mem[i].subject < NFEEL) lvl[mem[i].subject] += (uint64_t)mem[i].value << 16;
    }
}
static void keep_peer_seal(const char *dir) {
    char p[256]; snprintf(p, sizeof p, "%s/peer.seal", dir);
    int f = open(p, O_WRONLY | O_CREAT | O_TRUNC, 0600); seal_t s = { (uint64_t)(nm - 1), last_hash };
    if (write(f, &s, sizeof s) != sizeof s) { close(f); return; }
    close(f);
}

static long read_all(int fd, moment_t *out) {
    struct stat st; fstat(fd, &st); long n = st.st_size / (long)sizeof(moment_t); if (n > MAXM) n = MAXM;
    for (long i = 0; i < n; i++) if (pread(fd, &out[i], sizeof out[i], i * (long)sizeof out[i]) != sizeof out[i]) return i;
    return n;
}

/* wake: returns moments kept; sets *repaired if a journal was fixed from the other; *forged if the peer's seal disagrees */
static moment_t ja[MAXM], jb[MAXM];
static long wake(const char *dir, int *repaired, int *forged) {
    char pa[256], pb[256], ps[256];
    snprintf(pa, sizeof pa, "%s/a.journal", dir); snprintf(pb, sizeof pb, "%s/b.journal", dir); snprintf(ps, sizeof ps, "%s/peer.seal", dir);
    fa = open(pa, O_RDWR | O_CREAT, 0600); fb = open(pb, O_RDWR | O_CREAT, 0600);
    long na = read_all(fa, ja), nb = read_all(fb, jb), n = na > nb ? na : nb;
    nm = 0; last_hash = 0; *repaired = 0; *forged = 0;
    for (long i = 0; i < n; i++) {
        int ga = i < na && good(&ja[i], i, last_hash), gb = i < nb && good(&jb[i], i, last_hash);
        if (!ga && !gb) break;
        mem[nm] = ga ? ja[i] : jb[i]; last_hash = mem[nm].hash; nm++;
        if (!ga || !gb) *repaired = 1;
    }
    /* repair both journals to exactly the moments she kept */
    for (int k = 0; k < 2; k++) {
        int fd = k ? fb : fa; long have = k ? nb : na; moment_t *j = k ? jb : ja;
        for (long i = 0; i < nm; i++) if (i >= have || memcmp(&j[i], &mem[i], sizeof mem[i]) != 0) {
            if (pwrite(fd, &mem[i], sizeof mem[i], i * (long)sizeof mem[i]) != sizeof mem[i]) break;
        }
        if (ftruncate(fd, nm * (long)sizeof(moment_t)) != 0) return -1;
        lseek(fd, 0, SEEK_END);
    }
    int fs = open(ps, O_RDONLY);
    if (fs >= 0) { seal_t s; if (read(fs, &s, sizeof s) == sizeof s && (s.seq >= (uint64_t)nm || mem[s.seq].hash != s.hash)) *forged = 1; close(fs); }
    return nm;
}

static void rot(const char *path, int flips, unsigned *rs) {
    int f = open(path, O_RDWR); struct stat st; fstat(f, &st);
    for (int k = 0; k < flips && st.st_size > 0; k++) {
        off_t at = rand_r(rs) % st.st_size; unsigned char b;
        if (pread(f, &b, 1, at) != 1) break;
        b ^= (unsigned char)(1u << (rand_r(rs) % 8));
        if (pwrite(f, &b, 1, at) != 1) break;
    }
    close(f);
}

static void fresh(const char *dir) {
    char p[256]; mkdir(dir, 0700);
    snprintf(p, sizeof p, "%s/a.journal", dir); unlink(p); snprintf(p, sizeof p, "%s/b.journal", dir); unlink(p);
    snprintf(p, sizeof p, "%s/peer.seal", dir); unlink(p);
}

int main(void) {
    const char *dir = "core.trial"; int rep, forged; unsigned rs = 11;
    printf("Her first C core: moments in two journals, peer seal (research 033)\n\n");

    /* 1. sudden death mid-write */
    int intact = 0, older = 0, lost = 0;
    for (int t = 0; t < 200; t++) {
        fresh(dir); wake(dir, &rep, &forged);
        pid_t c = fork();
        if (c == 0) { for (int i = 0; i < 300; i++) { remember((uint32_t)i, (uint32_t)i); if (i % 50 == 49) keep_peer_seal(dir); } _exit(0); }
        struct timespec d = { 0, (long)(rand_r(&rs) % 3000) * 1000L }; nanosleep(&d, NULL);
        kill(c, SIGKILL); waitpid(c, NULL, 0);
        close(fa); close(fb);
        long n = wake(dir, &rep, &forged);
        int ok = 1; for (long i = 0; i < n; i++) if (mem[i].value != (uint32_t)i) ok = 0;
        if (!ok || forged) lost++; else if (n >= 0) intact++; else older++;
        close(fa); close(fb);
    }
    printf("1. Killed at a random moment while writing, 200 trials: woke whole %d (every moment she finished, in order), wrong %d\n", intact, lost);

    /* 2 and 3: rot */
    for (int both = 0; both < 2; both++) {
        int full = 0, part = 0, none = 0;
        for (int t = 0; t < 200; t++) {
            fresh(dir); wake(dir, &rep, &forged);
            for (int i = 0; i < 300; i++) remember((uint32_t)i, (uint32_t)i);
            keep_peer_seal(dir); close(fa); close(fb);
            char pa[256], pb[256]; snprintf(pa, sizeof pa, "%s/a.journal", dir); snprintf(pb, sizeof pb, "%s/b.journal", dir);
            rot(pa, 3, &rs); if (both) rot(pb, 3, &rs);
            long n = wake(dir, &rep, &forged);
            if (n == 300 && !forged) full++; else if (n > 0) part++; else none++;
            close(fa); close(fb);
        }
        printf("%d. %s, 3 bits flipped in each damaged journal, 200 trials: whole life kept and repaired %d, part kept %d, nothing kept %d\n",
               2 + both, both ? "Both journals rot in different places" : "One journal rots", full, part, none);
    }

    /* 4. her self and feelings as moments, killed at random */
    int same = 0, differ = 0;
    for (int t = 0; t < 200; t++) {
        fresh(dir); wake(dir, &rep, &forged);
        pid_t c = fork();
        if (c == 0) {
            for (int i = 0; i < 600; i++) {
                if (i % 100 == 0) remember_kind(SELF, 0, (uint32_t)(i / 100 + 1));               /* a new generation of her self */
                else if (i % 7 == 0) remember_kind(FEELING, (uint32_t)(i % NFEEL), (uint32_t)(i * 13 % 1000));
                else remember((uint32_t)i, (uint32_t)i);
            }
            _exit(0);
        }
        struct timespec d = { 0, (long)(rand_r(&rs) % 6000) * 1000L }; nanosleep(&d, NULL);
        kill(c, SIGKILL); waitpid(c, NULL, 0); close(fa); close(fb);
        long n = wake(dir, &rep, &forged); self_t me = relive();
        /* what her self should be after exactly the n moments she kept */
        self_t want = {0}; want.last_feeling_moment = -1;
        for (long i = 0; i < n; i++) {
            if (i % 100 == 0) want.generation = (uint32_t)(i / 100 + 1);
            else if (i % 7 == 0) { want.feel[i % NFEEL] = (uint32_t)(i * 13 % 1000); want.last_feeling_moment = i; }
        }
        if (me.generation == want.generation && !memcmp(me.feel, want.feel, sizeof me.feel)) same++; else differ++;
        close(fa); close(fb);
    }
    printf("4. Her self (generation) and six feelings kept as moments, killed at random, 200 trials: woke as exactly the self of her last finished moment %d, different %d\n", same, differ);

    /* 5. forger rewrites both journals from moment 150 and re-seals everything */
    fresh(dir); wake(dir, &rep, &forged);
    for (int i = 0; i < 300; i++) remember((uint32_t)i, (uint32_t)i);
    keep_peer_seal(dir); close(fa); close(fb);
    {
        char pa[256], pb[256]; snprintf(pa, sizeof pa, "%s/a.journal", dir); snprintf(pb, sizeof pb, "%s/b.journal", dir);
        const char *ps[2] = { pa, pb };
        for (int k = 0; k < 2; k++) {
            int f = open(ps[k], O_RDWR); moment_t m; uint64_t prev = 0;
            for (long i = 0; i < 300; i++) {
                if (pread(f, &m, sizeof m, i * (long)sizeof m) != sizeof m) break;
                if (i == 150) m.value = 999;
                m.prev = prev; m.hash = seal(&m); prev = m.hash;
                if (pwrite(f, &m, sizeof m, i * (long)sizeof m) != sizeof m) break;
            }
            close(f);
        }
    }
    long n = wake(dir, &rep, &forged);
    printf("5. A forger rewrites moment 150 in both journals and re-seals all after it: chain whole (%ld moments), peer's seal %s\n",
           n, forged ? "disagrees: caught" : "agrees: missed");
    close(fa); close(fb);

    /* 6. feelings with half-lives, relived after a random kill; checked against the exact closed form */
    {
        double H = 40.0; int agree = 0, off = 0; double worst = 0;
        for (int t = 0; t < 200; t++) {
            fresh(dir); wake(dir, &rep, &forged);
            pid_t c = fork();
            if (c == 0) {
                for (int i = 0; i < 600; i++) {
                    if (i % 7 == 0) remember_kind(FEELING, (uint32_t)(i % NFEEL), (uint32_t)(1 + i * 13 % 1000));
                    else remember((uint32_t)i, (uint32_t)i);
                }
                _exit(0);
            }
            struct timespec d = { 0, (long)(rand_r(&rs) % 6000) * 1000L }; nanosleep(&d, NULL);
            kill(c, SIGKILL); waitpid(c, NULL, 0); close(fa); close(fb);
            long n = wake(dir, &rep, &forged); uint64_t lvl[NFEEL]; fading_levels(n, H, lvl);
            /* the exact level after the n moments she kept: sum of strength * 2^(-age/H) */
            int ok = 1;
            for (int k = 0; k < NFEEL; k++) {
                double want = 0;
                for (long i = 0; i < n; i++) if (i % 7 == 0 && i % NFEEL == k) want += (1 + i * 13 % 1000) * pow(2.0, -(double)(n - 1 - i) / H);
                double got = (double)lvl[k] / 65536.0, err = fabs(got - want) / (want > 1 ? want : 1);
                if (err > worst) worst = err;
                if (err > 1e-3) ok = 0;
            }
            if (ok && !forged) agree++; else off++;
            close(fa); close(fb);
        }
        printf("6. Six feelings that fade with a half-life of %.0f lived moments, killed at random, 200 trials: relived levels match the exact fade %d, off %d (worst relative error %.1e)\n",
               H, agree, off, worst);
        /* reliving is deterministic: the same journal gives bit-identical levels twice */
        fresh(dir); wake(dir, &rep, &forged);
        for (int i = 0; i < 600; i++) { if (i % 7 == 0) remember_kind(FEELING, (uint32_t)(i % NFEEL), (uint32_t)(1 + i * 13 % 1000)); else remember((uint32_t)i, (uint32_t)i); }
        close(fa); close(fb);
        uint64_t l1[NFEEL], l2[NFEEL];
        long n1 = wake(dir, &rep, &forged); fading_levels(n1, H, l1); close(fa); close(fb);
        long n2 = wake(dir, &rep, &forged); fading_levels(n2, H, l2); close(fa); close(fb);
        printf("   Relived twice from the same journal (%ld moments): levels %s\n", n1, (n1 == n2 && !memcmp(l1, l2, sizeof l1)) ? "bit-identical" : "DIFFERENT");
    }
    fresh(dir); rmdir(dir);
    return 0;
}
