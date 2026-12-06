p = 'hcode_compiler.py'
src = open(p).read()

if 'par_dot_worker' in src:
    print("already patched"); raise SystemExit

# raw string: \\n here becomes \n in the generated C. Do not change to a normal string.
block = r'''
c_code += """
#include <pthread.h>
#include <time.h>

typedef struct { int* a; int* b; int lo; int hi; long long part; } ParArg;

static void* par_dot_worker(void* v) {
    ParArg* g = (ParArg*)v;
    long long s = 0;
    for (int i = g->lo; i < g->hi; i++) s += (long long)g->a[i] * g->b[i];
    g->part = s;
    return NULL;
}

long long par_dot(int* a, int* b, int n) {
    int T = 8;
    pthread_t th[8];
    ParArg g[8];
    int chunk = n / T;
    if (chunk < 1) chunk = 1;
    for (int t = 0; t < T; t++) {
        g[t].a = a; g[t].b = b;
        g[t].lo = t * chunk;
        g[t].hi = (t == T - 1) ? n : (t + 1) * chunk;
        if (g[t].lo > n) g[t].lo = n;
        g[t].part = 0;
        pthread_create(&th[t], NULL, par_dot_worker, &g[t]);
    }
    long long total = 0;
    for (int t = 0; t < T; t++) { pthread_join(th[t], NULL); total += g[t].part; }
    return total;
}

static double now_ms(void) {
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return ts.tv_sec * 1000.0 + ts.tv_nsec / 1000000.0;
}

int bench_dot(int n) {
    int* a = (int*)malloc((size_t)n * sizeof(int));
    int* b = (int*)malloc((size_t)n * sizeof(int));
    if (!a || !b) { printf("alloc failed\\n"); return 1; }
    for (int i = 0; i < n; i++) { a[i] = i % 100; b[i] = (i % 50) + 1; }

    double t0 = now_ms();
    long long seq = 0;
    for (int i = 0; i < n; i++) seq += (long long)a[i] * b[i];
    double t1 = now_ms();

    long long par = par_dot(a, b, n);
    double t2 = now_ms();

    printf("elements      : %d\\n", n);
    printf("sequential    : %.2f ms\\n", t1 - t0);
    printf("parallel x8   : %.2f ms\\n", t2 - t1);
    printf("speedup       : %.2fx\\n", (t1 - t0) / (t2 - t1));
    printf("results match : %s\\n", seq == par ? "YES" : "NO");

    free(a); free(b);
    return 0;
}
"""

top_level = []'''

src = src.replace('top_level = []', block, 1)
src = src.replace('-o hcode_app -lm', '-o hcode_app -lm -pthread')

open(p, 'w').write(src)
print("runtime added :", 'par_dot_worker' in src)
print("pthread link  :", '-pthread' in src)
