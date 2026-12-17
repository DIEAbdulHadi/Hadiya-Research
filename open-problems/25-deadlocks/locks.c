/* Open problem 25: predicting deadlocks before they happen, in real C threads.
   Four programs, each run by two or three threads that take locks in some order:
     real2    thread 1 takes A then B, thread 2 takes B then A, rarely at the same time   (a real deadlock)
     gated    the same two orders, but both always inside a gate lock G                 (safe)
     phased   A then B only during start-up; B then A only after a barrier               (safe)
     real3    A then B, B then C, C then A across three threads                          (a real deadlock)
   Usage: locks <program> <iterations> <seed> [log]
   With "log", every lock asked for is written to stdout as: thread lock held-set lived-moment
   (lived moment = a global count of lock requests, the being's own clock). Passing the barrier that every thread
   meets is written as lock -1: a shared moment that splits each thread's life into before and after.
   Without "log", the program just runs; a hang means a real deadlock occurred (we use a timeout). */
#define _GNU_SOURCE
#include <pthread.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdatomic.h>
#include <unistd.h>
enum { A, B, C, G, NL };
static pthread_mutex_t L[NL] = { PTHREAD_MUTEX_INITIALIZER, PTHREAD_MUTEX_INITIALIZER, PTHREAD_MUTEX_INITIALIZER, PTHREAD_MUTEX_INITIALIZER };
static int logging; static atomic_long clock_; static pthread_mutex_t out = PTHREAD_MUTEX_INITIALIZER;
static __thread unsigned held; static __thread int me;
static const char *prog; static long iters; static pthread_barrier_t bar;
static void take(int l) {
    /* like lockdep, the order is written down when a lock is asked for, before waiting, so a run that hangs
       still leaves the order that hung it */
    if (logging) { long t = atomic_fetch_add(&clock_, 1); pthread_mutex_lock(&out); printf("%d %d %u %ld\n", me, l, held, t); fflush(stdout); pthread_mutex_unlock(&out); }
    pthread_mutex_lock(&L[l]);
    held |= 1u << l;
}
static void give(int l) { held &= ~(1u << l); pthread_mutex_unlock(&L[l]); }
static void work(unsigned *rs) { volatile int x = 0; int n = rand_r(rs) % 200; for (int i = 0; i < n; i++) x += i; }
static void *run(void *arg) {
    me = (int)(long)arg; unsigned rs = (unsigned)(me * 7919 + 1) ^ (unsigned)iters;
    for (long i = 0; i < iters; i++) {
        if (!strcmp(prog, "real2")) {
            if (me == 0) { take(A); work(&rs); take(B); give(B); give(A); }
            else if (rand_r(&rs) % 2000 == 0) { take(B); take(A); give(A); give(B); }
            else { take(B); give(B); }
        } else if (!strcmp(prog, "gated")) {
            take(G); if (me == 0) { take(A); work(&rs); take(B); give(B); give(A); } else { take(B); work(&rs); take(A); give(A); give(B); } give(G);
        } else if (!strcmp(prog, "phased")) {
            if (i == iters / 2) { pthread_barrier_wait(&bar);
                if (logging) { long t = atomic_fetch_add(&clock_, 1); pthread_mutex_lock(&out); printf("%d -1 0 %ld\n", me, t); fflush(stdout); pthread_mutex_unlock(&out); } }
            if (i < iters / 2) { if (me == 0) { take(A); work(&rs); take(B); give(B); give(A); } }
            else if (me == 1) { take(B); work(&rs); take(A); give(A); give(B); }
        } else if (!strcmp(prog, "real3")) {
            int a = me, b = (me + 1) % 3;                   /* 0: A->B, 1: B->C, 2: C->A */
            if (me != 2 || rand_r(&rs) % 2000 == 0) { take(a); if (me != 2) work(&rs); take(b); give(b); give(a); }
        }
        work(&rs);
    }
    return NULL;
}
int main(int argc, char **argv) {
    prog = argv[1]; iters = atol(argv[2]); srand(atoi(argv[3])); logging = argc > 4 && !strcmp(argv[4], "log");
    int nt = !strcmp(prog, "real3") ? 3 : 2; pthread_t th[3]; pthread_barrier_init(&bar, NULL, nt);
    for (long i = 0; i < nt; i++) pthread_create(&th[i], NULL, run, (void *)i);
    for (int i = 0; i < nt; i++) pthread_join(th[i], NULL);
    if (!logging) printf("finished\n");
    return 0;
}
