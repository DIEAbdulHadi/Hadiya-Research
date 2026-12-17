/* Open problem 20: memory leaks in long-running services.
   A toy service handles requests. Each request allocates from seven sites:
     scratch   per-request buffer, freed                                   (not a leak)
     history   appended to a global list, never read again                 (logical leak: reachable, unused)
     lost      malloc'ed and the pointer dropped, now and then             (true leak: unreachable)
     cache     LRU cache bounded at CACHE_MAX entries, often hit           (not a leak: grows, then plateaus)
     sessions  a table that grows all run, every entry read regularly      (not a leak: used growth)
     config    a few objects made at start, never touched again            (not a leak: cold data)
     drip      appended to a list, never read again, rarely                (slow logical leak)
   Built with -DTRACK, every object carries a small header (site, last touch) on a per-site list, and every
   use calls touch(). At each checkpoint the service prints, per site, the live count and how many live
   objects were not touched for at least S checkpoints (S = 2, 5, 10, 20). Detectors are run on that trace
   (detect.py). Built plain with -fsanitize=address, it runs and exits, so LeakSanitizer can report. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <time.h>
enum { SCRATCH, HISTORY, LOST, CACHE, SESSIONS, CONFIG, DRIP, NSITE };
__attribute__((unused)) static const char *NAME[NSITE] = { "scratch", "history", "lost", "cache", "sessions", "config", "drip" };
#define CACHE_MAX 3000
#ifdef TRACK
typedef struct hdr { struct hdr *next, *prev; uint32_t site, last; } hdr_t;
static hdr_t head[NSITE]; static long live[NSITE]; static uint32_t epoch;
static void *xalloc(int site, size_t n) { hdr_t *h = malloc(sizeof(hdr_t) + n); h->site = site; h->last = epoch;
    h->next = head[site].next; h->prev = &head[site]; head[site].next->prev = h; head[site].next = h; live[site]++; return h + 1; }
static void xfree(void *p) { if (!p) return; hdr_t *h = (hdr_t *)p - 1; h->prev->next = h->next; h->next->prev = h->prev; live[h->site]--; free(h); }
static inline void touch(void *p) { ((hdr_t *)p - 1)->last = epoch; }
#else
static void *xalloc(int site, size_t n) { (void)site; return malloc(n); }
static void xfree(void *p) { free(p); }
static inline void touch(void *p) { (void)p; }
#endif
typedef struct node { struct node *next; char data[48]; } node_t;
static node_t *history_list, *drip_list;
static node_t *cache_tab[CACHE_MAX]; static long cache_n;
static node_t **sessions; static long ns, cap_s;
static node_t *config[16];
static unsigned rs;
static unsigned rnd(void) { rs = rs * 1103515245u + 12345u; return (rs >> 8) & 0xffffff; }
__attribute__((noinline)) static void site_history(void) { node_t *n = xalloc(HISTORY, sizeof *n); n->next = history_list; history_list = n; }
__attribute__((noinline)) static void site_lost(void) { node_t *n = xalloc(LOST, sizeof *n); n->data[0] = 1; }
__attribute__((noinline)) static void site_drip(void) { node_t *n = xalloc(DRIP, sizeof *n); n->next = drip_list; drip_list = n; }
static double now(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec + t.tv_nsec * 1e-9; }
int main(int argc, char **argv) {
    long N = argc > 1 ? atol(argv[1]) : 200000; rs = argc > 2 ? (unsigned)atoi(argv[2]) : 1; 
    /* rates differ by seed: how often each leak happens, how fast sessions grow */
    unsigned hist_every = 2 + rnd() % 6, lost_every = 20 + rnd() % 60, drip_every = 150 + rnd() % 250, sess_every = 30 + rnd() % 60;
#ifdef TRACK
    for (int s = 0; s < NSITE; s++) head[s].next = head[s].prev = &head[s];
#endif
    for (int i = 0; i < 16; i++) config[i] = xalloc(CONFIG, sizeof(node_t));
    cap_s = 1024; sessions = malloc(cap_s * sizeof *sessions);
    double t0 = now(); uint64_t sum = 0;
    for (long r = 1; r <= N; r++) {
        char *buf = xalloc(SCRATCH, 256); memset(buf, (int)r, 256); sum += (unsigned char)buf[r % 256]; touch(buf);
        if (r % hist_every == 0) site_history();
        if (r % lost_every == 0) site_lost();
        if (r % drip_every == 0) site_drip();
        /* cache: look up a key; on a miss insert, evicting a random entry when full */
        unsigned key = rnd() % 4000; long slot = key % CACHE_MAX;
        if (cache_tab[slot]) { touch(cache_tab[slot]); sum += (unsigned char)cache_tab[slot]->data[0]; }
        else { node_t *n = xalloc(CACHE, sizeof *n); n->data[0] = (char)key; cache_tab[slot] = n; cache_n++; }
        if (rnd() % 50 == 0 && cache_n > 0) { long v = rnd() % CACHE_MAX; if (cache_tab[v]) { xfree(cache_tab[v]); cache_tab[v] = NULL; cache_n--; } }
        /* sessions: grow, and every entry is read on a regular sweep */
        if (r % sess_every == 0) { if (ns == cap_s) { cap_s *= 2; sessions = realloc(sessions, cap_s * sizeof *sessions); }
            sessions[ns++] = xalloc(SESSIONS, sizeof(node_t)); }
        static long sweep; if (ns) { if (++sweep >= ns) sweep = 0; node_t *s = sessions[sweep]; touch(s); sum += (unsigned char)s->data[1]; }   /* a regular sweep */
        xfree(buf);
#ifdef TRACK
        if (r % 2000 == 0) {
            epoch++;
            printf("cp %ld", r);
            for (int s = 0; s < NSITE; s++) {
                long st[4] = {0}; const uint32_t S[4] = { 2, 5, 10, 20 };
                for (hdr_t *h = head[s].next; h != &head[s]; h = h->next) for (int k = 0; k < 4; k++) if (epoch - h->last >= S[k]) st[k]++;
                printf(" %s %ld %ld %ld %ld %ld", NAME[s], live[s], st[0], st[1], st[2], st[3]);
            }
            printf("\n");
        }
#endif
    }
    for (int i = 0; i < 16; i++) sum += (unsigned char)config[i]->data[0];   /* config is read once more at exit */
    double dt = now() - t0;
    fprintf(stderr, "requests %ld  time %.3f s  (%.0f ns a request)  checksum %llu\n", N, dt, dt / N * 1e9, (unsigned long long)sum);
    return 0;
}
