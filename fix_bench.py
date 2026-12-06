import re

p = 'hcode_compiler.py'
with open(p, 'r') as f:
    src = f.read()

# The new bench_dot function with 5-run median reporting
new_bench = r'''int bench_dot(int n) {
    int* a = (int*)malloc((size_t)n * sizeof(int));
    int* b = (int*)malloc((size_t)n * sizeof(int));
    if (!a || !b) { printf("alloc failed\\n"); return 1; }
    for (int i = 0; i < n; i++) { a[i] = i % 100; b[i] = (i % 50) + 1; }

    long long ref = 0;
    for (int i = 0; i < n; i++) ref += (long long)a[i] * b[i];

    double seq_times[5], par_times[5];
    printf("elements      : %d\\n", n);
    printf("--- warmup ---\\n");
    double t0 = now_ms(); long long s = 0; for(int i=0;i<n;i++) s+= (long long)a[i]*b[i]; double t1 = now_ms();
    long long p = par_dot(a,b,n); double t2 = now_ms();
    printf("warmup seq: %.2f ms, par: %.2f ms (match: %s)\\n", t1-t0, t2-t1, s==ref?"YES":"NO");

    printf("--- 5 runs (median) ---\\n");
    for (int r = 0; r < 5; r++) {
        t0 = now_ms(); s = 0; for(int i=0;i<n;i++) s+= (long long)a[i]*b[i]; t1 = now_ms();
        p = par_dot(a,b,n); t2 = now_ms();
        seq_times[r] = t1 - t0;
        par_times[r] = t2 - t1;
    }
    // simple bubble sort to find median
    for(int i=0;i<5;i++) for(int j=i+1;j<5;j++) {
        if(seq_times[j]<seq_times[i]) { double t=seq_times[i]; seq_times[i]=seq_times[j]; seq_times[j]=t; }
        if(par_times[j]<par_times[i]) { double t=par_times[i]; par_times[i]=par_times[j]; par_times[j]=t; }
    }
    printf("seq median    : %.2f ms\\n", seq_times[2]);
    printf("par median    : %.2f ms\\n", par_times[2]);
    printf("speedup       : %.2fx\\n", seq_times[2] / par_times[2]);
    printf("results match : %s\\n", s == ref ? "YES" : "NO");

    free(a); free(b);
    return 0;
}'''

# Regex to find and replace the old bench_dot function
pattern = r'int bench_dot\(int n\) \{.*?\n\}'
match = re.search(pattern, src, re.DOTALL)
if match:
    src = src[:match.start()] + new_bench + src[match.end():]
    with open(p, 'w') as f:
        f.write(src)
    print("✅ Benchmark harness upgraded to 5-run median")
else:
    print("❌ Could not find bench_dot function")
