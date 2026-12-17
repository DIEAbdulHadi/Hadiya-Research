/* Open problem 15: concurrency bugs, on real threads.
 *
 * Lu, Park, Seo and Zhou (ASPLOS 2008) studied real concurrency bugs and found
 * that most non-deadlock bugs are atomicity or order violations. Such bugs hide:
 * they need one rare interleaving of threads.
 *
 * The program: 4 threads each make 20,000 transfers between 16 accounts. A
 * transfer checks the balance, then withdraws, without holding the lock across
 * the two (a check-then-act atomicity violation). The bug: an account can go
 * below zero. Every run is real threads on real cores.
 *
 * Detectors (argv[1]):
 *   end     check at the end whether any balance is below zero (stress testing)
 *   immune  in 1 of every N transfers the thread re-checks, right after acting,
 *           that what it checked still held (a sample of real work checked
 *           again, as in open problem 9); a failed re-check is a catch
 * Noise (argv[3]): a random pause (sched_yield) between check and act in 1 of
 * every M transfers (noise injection, as in IBM's ConTest); 0 for none.
 * Variant (argv[6] = "locked"): the check reads the balance under the lock, then
 * releases it before acting. There is then no data race at all, so race
 * detectors such as ThreadSanitizer stay silent, yet the check-then-act is
 * still not atomic: the kind of bug Lu et al. call an atomicity violation.
 * Output: caught (0/1), microseconds taken.
 */
#define _GNU_SOURCE
#include <pthread.h>
#include <sched.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

#define T 4
#define OPS 20000
#define ACC 16
static volatile long bal[ACC];
static pthread_mutex_t lk[ACC];
static int mode, every, noise_every, locked_check;
static volatile int caught;

typedef struct { unsigned seed; } arg_t;

static void *worker(void *p) {
    arg_t *a = p; unsigned s = a->seed;
    for (int i = 0; i < OPS && !caught; i++) {
        int from = rand_r(&s) % ACC, to = rand_r(&s) % ACC; long amt = 1 + rand_r(&s) % 5;
        if (from == to) continue;
        int sample = every > 0 && (rand_r(&s) % every) == 0;
        int pause = noise_every > 0 && (rand_r(&s) % noise_every) == 0;
        long seen;                                     /* check ... */
        if (locked_check) { pthread_mutex_lock(&lk[from]); seen = bal[from]; pthread_mutex_unlock(&lk[from]); }
        else seen = bal[from];
        if (seen < amt) continue;
        if (pause) sched_yield();                     /* noise between check and act */
        pthread_mutex_lock(&lk[from]); bal[from] -= amt; long after = bal[from]; pthread_mutex_unlock(&lk[from]);  /* ... then act */
        pthread_mutex_lock(&lk[to]); bal[to] += amt; pthread_mutex_unlock(&lk[to]);
        if (mode == 1 && sample && after < 0) caught = 1;   /* immune re-check of this piece of real work */
    }
    return NULL;
}

int main(int argc, char **argv) {
    /* usage: race <end|immune> <check every N> <noise every M (0 = none)> <seed> <starting balance> */
    mode = !strcmp(argv[1], "immune") ? 1 : 0;
    every = atoi(argv[2]); noise_every = atoi(argv[3]);
    unsigned seed = (unsigned)atoi(argv[4]); long start = atol(argv[5]);
    locked_check = argc > 6 && !strcmp(argv[6], "locked");   /* the check itself under the lock: no data race, still not atomic */
    for (int i = 0; i < ACC; i++) { bal[i] = start; pthread_mutex_init(&lk[i], NULL); }
    struct timespec a, b; clock_gettime(CLOCK_MONOTONIC, &a);
    pthread_t th[T]; arg_t ar[T];
    for (int i = 0; i < T; i++) { ar[i].seed = seed * 97 + i; pthread_create(&th[i], NULL, worker, &ar[i]); }
    for (int i = 0; i < T; i++) pthread_join(th[i], NULL);
    clock_gettime(CLOCK_MONOTONIC, &b);
    int neg = 0; for (int i = 0; i < ACC; i++) if (bal[i] < 0) neg = 1;
    printf("%d %ld\n", caught || neg, (b.tv_sec - a.tv_sec) * 1000000L + (b.tv_nsec - a.tv_nsec) / 1000);
    return 0;
}
