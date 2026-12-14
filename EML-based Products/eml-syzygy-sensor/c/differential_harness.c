/*
 * differential_harness.c -- drives eml_syzygy_sensor.h for the Python differential test.
 *
 * usage: differential_harness <kernel> <in.bin> <out.bin> <timing_reps>
 *   in.bin : int64 n, int64 ncols, then n*ncols binary64 values (row major)
 *   out.bin: n*nout binary64 values (outputs then the flag as a double)
 * kernels: mri64 mri32 ndt64 ndt32 gw64
 * Prints one JSON line with the measured throughput (kernel resolved once, outside the timed loop).
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include "eml_syzygy_sensor.h"

static int kernel_id(const char *k)
{
    static const char *names[] = {"mri64", "mri32", "ndt64", "ndt32", "gw64"};
    int i;
    for (i = 0; i < 5; ++i)
        if (strcmp(k, names[i]) == 0) return i;
    return -1;
}

static int run_one(int k, const double *r, double *o)
{
    if (k == 0) {
        double r2;
        int f = eml_mri_r2_syzygy(r, r + 4, r[8], &r2);
        o[0] = r2; o[1] = (double)f; return 2;
    }
    if (k == 1) {
        float s[4], te[4], r2;
        int i, f;
        for (i = 0; i < 4; ++i) { s[i] = (float)r[i]; te[i] = (float)r[4 + i]; }
        f = eml_mri_r2_syzygy_f32(s, te, (float)r[8], &r2);
        o[0] = (double)r2; o[1] = (double)f; return 2;
    }
    if (k == 2) {
        double b;
        int f = eml_ndt_beta_syzygy(r[0], r[1], r[2], r[3], r[4], &b);
        o[0] = b; o[1] = (double)f; return 2;
    }
    if (k == 3) {
        float b;
        int f = eml_ndt_beta_syzygy_f32((float)r[0], (float)r[1], (float)r[2], (float)r[3], (float)r[4], &b);
        o[0] = (double)b; o[1] = (double)f; return 2;
    }
    if (k == 4) {
        double r1, q, chi, res;
        int f = eml_gw_kerr_syzygy(r[0], r[1], r[2], &r1, &q, &chi, &res);
        o[0] = r1; o[1] = q; o[2] = chi; o[3] = res; o[4] = (double)f; return 5;
    }
    return -1;
}

int main(int argc, char **argv)
{
    FILE *fi, *fo;
    long long hdr[2];
    double *in, *out, sink = 0.0, o[8];
    long long n, nc, i, rep, reps;
    int nout = 0, kid;
    clock_t t0, t1;

    if (argc != 5) { fprintf(stderr, "usage: %s kernel in out reps\n", argv[0]); return 2; }
    kid = kernel_id(argv[1]);
    fi = fopen(argv[2], "rb");
    if (!fi || fread(hdr, sizeof hdr, 1, fi) != 1) { fprintf(stderr, "bad input\n"); return 2; }
    n = hdr[0]; nc = hdr[1];
    in = (double *)malloc((size_t)(n * nc) * sizeof(double));
    out = (double *)malloc((size_t)(n * 8) * sizeof(double));
    if (!in || !out || fread(in, sizeof(double), (size_t)(n * nc), fi) != (size_t)(n * nc)) {
        fprintf(stderr, "short input\n"); return 2;
    }
    fclose(fi);
    for (i = 0; i < n; ++i) {
        nout = run_one(kid, in + i * nc, out + i * 8);
        if (nout < 0) { fprintf(stderr, "unknown kernel %s\n", argv[1]); return 2; }
    }
    reps = atoll(argv[4]);
    t0 = clock();
    for (rep = 0; rep < reps; ++rep)
        for (i = 0; i < n; ++i) { run_one(kid, in + i * nc, o); sink += o[0] == o[0] ? o[0] : 0.0; }
    t1 = clock();
    fo = fopen(argv[3], "wb");
    if (!fo) return 2;
    for (i = 0; i < n; ++i) fwrite(out + i * 8, sizeof(double), (size_t)nout, fo);
    fclose(fo);
    printf("{\"kernel\": \"%s\", \"frames\": %lld, \"reps\": %lld, \"ns_per_frame\": %.3f, \"sink\": %.6e}\n",
           argv[1], n, reps,
           reps > 0 ? 1e9 * (double)(t1 - t0) / CLOCKS_PER_SEC / (double)(n * reps) : 0.0, sink);
    free(in); free(out);
    return 0;
}
