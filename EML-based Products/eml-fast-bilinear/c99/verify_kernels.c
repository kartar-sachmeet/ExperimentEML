#include <stdio.h>
#include <stdint.h>
#include "fast_bilinear_kernels.h"

static uint64_t rng_state = 0x9E3779B97F4A7C15ULL;
static uint64_t rng(void) {
    uint64_t x = rng_state;
    x ^= x >> 12; x ^= x << 25; x ^= x >> 27;
    rng_state = x;
    return x * 0x2545F4914F6CDD1DULL;
}

int main(void) {
    long long total_checks = 0;

    for (int trial = 0; trial < 2000; trial++) {
        int64_t a[4], b[4], o_fast[4], o_ref[4];
        for (int i = 0; i < 4; i++) a[i] = ((int64_t)(rng() % 2001) - 1000) * (int64_t)2;
        for (int j = 0; j < 4; j++) b[j] = ((int64_t)(rng() % 2001) - 1000) * (int64_t)2;
        cl20_7mult(a, b, o_fast);
        cl20_7mult_ref(a, b, o_ref);
        for (int k = 0; k < 4; k++) {
            if (o_fast[k] != o_ref[k]) {
                fprintf(stderr, "MISMATCH in cl20_7mult trial %d k=%d: %lld != %lld\n",
                        trial, k, (long long)o_fast[k], (long long)o_ref[k]);
                return 1;
            }
        }
        total_checks += 4;
    }
    for (int trial = 0; trial < 2000; trial++) {
        int64_t a[3], b[3], o_fast[4], o_ref[4];
        for (int i = 0; i < 3; i++) a[i] = ((int64_t)(rng() % 2001) - 1000) * (int64_t)2;
        for (int j = 0; j < 3; j++) b[j] = ((int64_t)(rng() % 2001) - 1000) * (int64_t)2;
        sym2_matmul_6mult(a, b, o_fast);
        sym2_matmul_6mult_ref(a, b, o_ref);
        for (int k = 0; k < 4; k++) {
            if (o_fast[k] != o_ref[k]) {
                fprintf(stderr, "MISMATCH in sym2_matmul_6mult trial %d k=%d: %lld != %lld\n",
                        trial, k, (long long)o_fast[k], (long long)o_ref[k]);
                return 1;
            }
        }
        total_checks += 4;
    }
    for (int trial = 0; trial < 2000; trial++) {
        int64_t a[3], b[3], o_fast[3], o_ref[3];
        for (int i = 0; i < 3; i++) a[i] = ((int64_t)(rng() % 2001) - 1000) * (int64_t)1;
        for (int j = 0; j < 3; j++) b[j] = ((int64_t)(rng() % 2001) - 1000) * (int64_t)1;
        so3_cross_5mult(a, b, o_fast);
        so3_cross_5mult_ref(a, b, o_ref);
        for (int k = 0; k < 3; k++) {
            if (o_fast[k] != o_ref[k]) {
                fprintf(stderr, "MISMATCH in so3_cross_5mult trial %d k=%d: %lld != %lld\n",
                        trial, k, (long long)o_fast[k], (long long)o_ref[k]);
                return 1;
            }
        }
        total_checks += 3;
    }
    for (int trial = 0; trial < 2000; trial++) {
        int64_t a[3], b[4], o_fast[2], o_ref[2];
        for (int i = 0; i < 3; i++) a[i] = ((int64_t)(rng() % 2001) - 1000) * (int64_t)2;
        for (int j = 0; j < 4; j++) b[j] = ((int64_t)(rng() % 2001) - 1000) * (int64_t)2;
        winograd_f23_4mult(a, b, o_fast);
        winograd_f23_4mult_ref(a, b, o_ref);
        for (int k = 0; k < 2; k++) {
            if (o_fast[k] != o_ref[k]) {
                fprintf(stderr, "MISMATCH in winograd_f23_4mult trial %d k=%d: %lld != %lld\n",
                        trial, k, (long long)o_fast[k], (long long)o_ref[k]);
                return 1;
            }
        }
        total_checks += 2;
    }
    for (int trial = 0; trial < 2000; trial++) {
        int64_t a[3], b[5], o_fast[3], o_ref[3];
        for (int i = 0; i < 3; i++) a[i] = ((int64_t)(rng() % 2001) - 1000) * (int64_t)6;
        for (int j = 0; j < 5; j++) b[j] = ((int64_t)(rng() % 2001) - 1000) * (int64_t)6;
        winograd_f33_5mult(a, b, o_fast);
        winograd_f33_5mult_ref(a, b, o_ref);
        for (int k = 0; k < 3; k++) {
            if (o_fast[k] != o_ref[k]) {
                fprintf(stderr, "MISMATCH in winograd_f33_5mult trial %d k=%d: %lld != %lld\n",
                        trial, k, (long long)o_fast[k], (long long)o_ref[k]);
                return 1;
            }
        }
        total_checks += 3;
    }
    for (int trial = 0; trial < 2000; trial++) {
        int64_t a[6], b[6], o_fast[4], o_ref[4];
        for (int i = 0; i < 6; i++) a[i] = ((int64_t)(rng() % 2001) - 1000) * (int64_t)1;
        for (int j = 0; j < 6; j++) b[j] = ((int64_t)(rng() % 2001) - 1000) * (int64_t)1;
        rect232_matmul_11mult(a, b, o_fast);
        rect232_matmul_11mult_ref(a, b, o_ref);
        for (int k = 0; k < 4; k++) {
            if (o_fast[k] != o_ref[k]) {
                fprintf(stderr, "MISMATCH in rect232_matmul_11mult trial %d k=%d: %lld != %lld\n",
                        trial, k, (long long)o_fast[k], (long long)o_ref[k]);
                return 1;
            }
        }
        total_checks += 4;
    }
    for (int trial = 0; trial < 2000; trial++) {
        int64_t a[6], b[6], o_fast[9], o_ref[9];
        for (int i = 0; i < 6; i++) a[i] = ((int64_t)(rng() % 2001) - 1000) * (int64_t)1;
        for (int j = 0; j < 6; j++) b[j] = ((int64_t)(rng() % 2001) - 1000) * (int64_t)1;
        sym3_matmul_18mult(a, b, o_fast);
        sym3_matmul_18mult_ref(a, b, o_ref);
        for (int k = 0; k < 9; k++) {
            if (o_fast[k] != o_ref[k]) {
                fprintf(stderr, "MISMATCH in sym3_matmul_18mult trial %d k=%d: %lld != %lld\n",
                        trial, k, (long long)o_fast[k], (long long)o_ref[k]);
                return 1;
            }
        }
        total_checks += 9;
    }
    for (int trial = 0; trial < 2000; trial++) {
        int64_t a[8], b[8], o_fast[8], o_ref[8];
        for (int i = 0; i < 8; i++) a[i] = ((int64_t)(rng() % 2001) - 1000) * (int64_t)2;
        for (int j = 0; j < 8; j++) b[j] = ((int64_t)(rng() % 2001) - 1000) * (int64_t)2;
        cl30_21mult(a, b, o_fast);
        cl30_21mult_ref(a, b, o_ref);
        for (int k = 0; k < 8; k++) {
            if (o_fast[k] != o_ref[k]) {
                fprintf(stderr, "MISMATCH in cl30_21mult trial %d k=%d: %lld != %lld\n",
                        trial, k, (long long)o_fast[k], (long long)o_ref[k]);
                return 1;
            }
        }
        total_checks += 8;
    }
    for (int trial = 0; trial < 2000; trial++) {
        int64_t a[8], b[8], o_fast[8], o_ref[8];
        for (int i = 0; i < 8; i++) a[i] = ((int64_t)(rng() % 2001) - 1000) * (int64_t)2;
        for (int j = 0; j < 8; j++) b[j] = ((int64_t)(rng() % 2001) - 1000) * (int64_t)2;
        dual_quat_24mult(a, b, o_fast);
        dual_quat_24mult_ref(a, b, o_ref);
        for (int k = 0; k < 8; k++) {
            if (o_fast[k] != o_ref[k]) {
                fprintf(stderr, "MISMATCH in dual_quat_24mult trial %d k=%d: %lld != %lld\n",
                        trial, k, (long long)o_fast[k], (long long)o_ref[k]);
                return 1;
            }
        }
        total_checks += 8;
    }
    for (int trial = 0; trial < 2000; trial++) {
        int64_t a[10], b[10], o_fast[16], o_ref[16];
        for (int i = 0; i < 10; i++) a[i] = ((int64_t)(rng() % 2001) - 1000) * (int64_t)1;
        for (int j = 0; j < 10; j++) b[j] = ((int64_t)(rng() % 2001) - 1000) * (int64_t)1;
        sym4_matmul_44mult(a, b, o_fast);
        sym4_matmul_44mult_ref(a, b, o_ref);
        for (int k = 0; k < 16; k++) {
            if (o_fast[k] != o_ref[k]) {
                fprintf(stderr, "MISMATCH in sym4_matmul_44mult trial %d k=%d: %lld != %lld\n",
                        trial, k, (long long)o_fast[k], (long long)o_ref[k]);
                return 1;
            }
        }
        total_checks += 16;
    }
    for (int trial = 0; trial < 2000; trial++) {
        int64_t a[9], b[9], o_fast[9], o_ref[9];
        for (int i = 0; i < 9; i++) a[i] = ((int64_t)(rng() % 2001) - 1000) * (int64_t)1;
        for (int j = 0; j < 9; j++) b[j] = ((int64_t)(rng() % 2001) - 1000) * (int64_t)1;
        mat333_23mult(a, b, o_fast);
        mat333_23mult_ref(a, b, o_ref);
        for (int k = 0; k < 9; k++) {
            if (o_fast[k] != o_ref[k]) {
                fprintf(stderr, "MISMATCH in mat333_23mult trial %d k=%d: %lld != %lld\n",
                        trial, k, (long long)o_fast[k], (long long)o_ref[k]);
                return 1;
            }
        }
        total_checks += 9;
    }
    for (int trial = 0; trial < 2000; trial++) {
        int64_t a[8], b[8], o_fast[8], o_ref[8];
        for (int i = 0; i < 8; i++) a[i] = ((int64_t)(rng() % 2001) - 1000) * (int64_t)1;
        for (int j = 0; j < 8; j++) b[j] = ((int64_t)(rng() % 2001) - 1000) * (int64_t)1;
        cmat2_21mult(a, b, o_fast);
        cmat2_21mult_ref(a, b, o_ref);
        for (int k = 0; k < 8; k++) {
            if (o_fast[k] != o_ref[k]) {
                fprintf(stderr, "MISMATCH in cmat2_21mult trial %d k=%d: %lld != %lld\n",
                        trial, k, (long long)o_fast[k], (long long)o_ref[k]);
                return 1;
            }
        }
        total_checks += 8;
    }
    for (int trial = 0; trial < 2000; trial++) {
        int64_t a[4], b[4], o_fast[4], o_ref[4];
        for (int i = 0; i < 4; i++) a[i] = ((int64_t)(rng() % 2001) - 1000) * (int64_t)2;
        for (int j = 0; j < 4; j++) b[j] = ((int64_t)(rng() % 2001) - 1000) * (int64_t)2;
        quat_8mult(a, b, o_fast);
        quat_8mult_ref(a, b, o_ref);
        for (int k = 0; k < 4; k++) {
            if (o_fast[k] != o_ref[k]) {
                fprintf(stderr, "MISMATCH in quat_8mult trial %d k=%d: %lld != %lld\n",
                        trial, k, (long long)o_fast[k], (long long)o_ref[k]);
                return 1;
            }
        }
        total_checks += 4;
    }
    printf("C99_VERIFY_OK total_scalar_checks=%lld\n", total_checks);
    return 0;
}
