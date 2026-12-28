/* Auto-generated exact fast bilinear kernels (ExperimentEML / Monogate Forge inspired) */
#ifndef EML_FAST_BILINEAR_KERNELS_H
#define EML_FAST_BILINEAR_KERNELS_H
#include <stdint.h>

/* Inputs are signed 32-bit values carried in int64_t arrays.
 * Keep all arithmetic exact through division, then return the low 64 bits. */
static inline int64_t eml_bilinear_low64(__int128 x) {
    uint64_t bits = (uint64_t)x;
    return bits <= INT64_MAX ? (int64_t)bits : -1 - (int64_t)(UINT64_MAX - bits);
}

static inline void cl20_7mult(const int64_t lhs[4], const int64_t rhs[4], int64_t out[4]) {
    __int128 a[4], b[4];
    for (int i = 0; i < 4; ++i) a[i] = lhs[i];
    for (int i = 0; i < 4; ++i) b[i] = rhs[i];
    __int128 m0 = ((2LL * a[0])) * ((2LL * b[0]));
    __int128 m1 = (a[0] + a[1] - a[2] + a[3]) * (b[0] + b[2]);
    __int128 m2 = (a[0] + a[2]) * (- b[0] + b[1] + b[2] - b[3]);
    __int128 m3 = (a[0] - a[2]) * (- b[0] + b[1] - b[2] + b[3]);
    __int128 m4 = (a[0] + a[1] + a[2] - a[3]) * (b[0] - b[2]);
    __int128 m5 = (- a[0] + a[1] - a[2] + a[3]) * (b[0] + b[1] + b[2] - b[3]);
    __int128 m6 = (- a[0] + a[1] + a[2] - a[3]) * (b[0] + b[1] - b[2] + b[3]);
    out[0] = eml_bilinear_low64(((2LL * m0) - m1 + m2 + m3 - m4 + m5 + m6) / 2LL);
    out[1] = eml_bilinear_low64((m1 + m2 + m3 + m4) / 2LL);
    out[2] = eml_bilinear_low64((m1 - m2 + m3 - m4 - m5 + m6) / 2LL);
    out[3] = eml_bilinear_low64((m1 - m2 + m3 - m4) / 2LL);
}

static inline void cl20_7mult_ref(const int64_t lhs[4], const int64_t rhs[4], int64_t out[4]) {
    __int128 a[4], b[4];
    for (int i = 0; i < 4; ++i) a[i] = lhs[i];
    for (int i = 0; i < 4; ++i) b[i] = rhs[i];
    out[0] = eml_bilinear_low64(a[0]*b[0] + a[1]*b[1] + a[2]*b[2] - a[3]*b[3]);
    out[1] = eml_bilinear_low64(a[0]*b[1] + a[1]*b[0] - a[2]*b[3] + a[3]*b[2]);
    out[2] = eml_bilinear_low64(a[0]*b[2] + a[1]*b[3] + a[2]*b[0] - a[3]*b[1]);
    out[3] = eml_bilinear_low64(a[0]*b[3] + a[1]*b[2] - a[2]*b[1] + a[3]*b[0]);
}

static inline void sym2_matmul_6mult(const int64_t lhs[3], const int64_t rhs[3], int64_t out[4]) {
    __int128 a[3], b[3];
    for (int i = 0; i < 3; ++i) a[i] = lhs[i];
    for (int i = 0; i < 3; ++i) b[i] = rhs[i];
    __int128 m0 = (a[0] - a[1]) * (b[0] - b[1]);
    __int128 m1 = (a[1] + a[2]) * (- b[1] - b[2]);
    __int128 m2 = (- a[1] - a[2]) * (- b[1] + b[2]);
    __int128 m3 = (- a[0] - a[1]) * (b[0] - b[1]);
    __int128 m4 = (a[0] + a[1]) * (b[0] + b[1]);
    __int128 m5 = (a[1] - a[2]) * (b[1] - b[2]);
    out[0] = eml_bilinear_low64((m0 + m4) / 2LL);
    out[1] = eml_bilinear_low64((- m2 + m3 + m4 - m5) / 2LL);
    out[2] = eml_bilinear_low64((- m0 - m1 + m2 - m3) / 2LL);
    out[3] = eml_bilinear_low64((- m1 + m5) / 2LL);
}

static inline void sym2_matmul_6mult_ref(const int64_t lhs[3], const int64_t rhs[3], int64_t out[4]) {
    __int128 a[3], b[3];
    for (int i = 0; i < 3; ++i) a[i] = lhs[i];
    for (int i = 0; i < 3; ++i) b[i] = rhs[i];
    out[0] = eml_bilinear_low64(a[0]*b[0] + a[1]*b[1]);
    out[1] = eml_bilinear_low64(a[0]*b[1] + a[1]*b[2]);
    out[2] = eml_bilinear_low64(a[1]*b[0] + a[2]*b[1]);
    out[3] = eml_bilinear_low64(a[1]*b[1] + a[2]*b[2]);
}

static inline void so3_cross_5mult(const int64_t lhs[3], const int64_t rhs[3], int64_t out[3]) {
    __int128 a[3], b[3];
    for (int i = 0; i < 3; ++i) a[i] = lhs[i];
    for (int i = 0; i < 3; ++i) b[i] = rhs[i];
    __int128 m0 = (- a[1] + a[2]) * (b[0] + b[2]);
    __int128 m1 = (a[0] + a[2]) * (- b[1] + b[2]);
    __int128 m2 = (a[0]) * (b[1]);
    __int128 m3 = (a[1]) * (- b[0]);
    __int128 m4 = (a[0] - a[1] + a[2]) * (- b[2]);
    out[0] = eml_bilinear_low64(m1 + m2 + m4);
    out[1] = eml_bilinear_low64(m0 - m3 + m4);
    out[2] = eml_bilinear_low64(m2 + m3);
}

static inline void so3_cross_5mult_ref(const int64_t lhs[3], const int64_t rhs[3], int64_t out[3]) {
    __int128 a[3], b[3];
    for (int i = 0; i < 3; ++i) a[i] = lhs[i];
    for (int i = 0; i < 3; ++i) b[i] = rhs[i];
    out[0] = eml_bilinear_low64(a[1]*b[2] - a[2]*b[1]);
    out[1] = eml_bilinear_low64(- a[0]*b[2] + a[2]*b[0]);
    out[2] = eml_bilinear_low64(a[0]*b[1] - a[1]*b[0]);
}

static inline void winograd_f23_4mult(const int64_t lhs[3], const int64_t rhs[4], int64_t out[2]) {
    __int128 a[3], b[4];
    for (int i = 0; i < 3; ++i) a[i] = lhs[i];
    for (int i = 0; i < 4; ++i) b[i] = rhs[i];
    __int128 m0 = ((2LL * a[2])) * (b[1] - b[3]);
    __int128 m1 = (a[0] + a[1] + a[2]) * (- b[1] - b[2]);
    __int128 m2 = ((-2LL * a[0])) * (b[0] - b[2]);
    __int128 m3 = (- a[0] + a[1] - a[2]) * (- b[1] + b[2]);
    out[0] = eml_bilinear_low64((- m1 - m2 - m3) / 2LL);
    out[1] = eml_bilinear_low64((- m0 - m1 + m3) / 2LL);
}

static inline void winograd_f23_4mult_ref(const int64_t lhs[3], const int64_t rhs[4], int64_t out[2]) {
    __int128 a[3], b[4];
    for (int i = 0; i < 3; ++i) a[i] = lhs[i];
    for (int i = 0; i < 4; ++i) b[i] = rhs[i];
    out[0] = eml_bilinear_low64(a[0]*b[0] + a[1]*b[1] + a[2]*b[2]);
    out[1] = eml_bilinear_low64(a[0]*b[1] + a[1]*b[2] + a[2]*b[3]);
}

static inline void winograd_f33_5mult(const int64_t lhs[3], const int64_t rhs[5], int64_t out[3]) {
    __int128 a[3], b[5];
    for (int i = 0; i < 3; ++i) a[i] = lhs[i];
    for (int i = 0; i < 5; ++i) b[i] = rhs[i];
    __int128 m0 = (a[0]) * ((6LL * b[0]) + (-3LL * b[1]) + (-6LL * b[2]) + (3LL * b[3]));
    __int128 m1 = (a[0] + a[1] + a[2]) * ((6LL * b[1]) + (3LL * b[2]) + (-3LL * b[3]));
    __int128 m2 = (a[0] - a[1] + a[2]) * ((-2LL * b[1]) + (3LL * b[2]) - b[3]);
    __int128 m3 = (a[0] + (2LL * a[1]) + (4LL * a[2])) * (- b[1] + b[3]);
    __int128 m4 = (a[2]) * ((12LL * b[1]) + (-6LL * b[2]) + (-12LL * b[3]) + (6LL * b[4]));
    out[0] = eml_bilinear_low64((m0 + m1 + m2 + m3) / 6LL);
    out[1] = eml_bilinear_low64((m1 - m2 + (2LL * m3)) / 6LL);
    out[2] = eml_bilinear_low64((m1 + m2 + (4LL * m3) + m4) / 6LL);
}

static inline void winograd_f33_5mult_ref(const int64_t lhs[3], const int64_t rhs[5], int64_t out[3]) {
    __int128 a[3], b[5];
    for (int i = 0; i < 3; ++i) a[i] = lhs[i];
    for (int i = 0; i < 5; ++i) b[i] = rhs[i];
    out[0] = eml_bilinear_low64(a[0]*b[0] + a[1]*b[1] + a[2]*b[2]);
    out[1] = eml_bilinear_low64(a[0]*b[1] + a[1]*b[2] + a[2]*b[3]);
    out[2] = eml_bilinear_low64(a[0]*b[2] + a[1]*b[3] + a[2]*b[4]);
}

static inline void rect232_matmul_11mult(const int64_t lhs[6], const int64_t rhs[6], int64_t out[4]) {
    __int128 a[6], b[6];
    for (int i = 0; i < 6; ++i) a[i] = lhs[i];
    for (int i = 0; i < 6; ++i) b[i] = rhs[i];
    __int128 m0 = (a[1] + (2LL * a[4])) * (b[3]);
    __int128 m1 = (a[4]) * (b[3]);
    __int128 m2 = (a[3]) * (b[1] + b[5]);
    __int128 m3 = ((2LL * a[0]) - a[1] + a[2] + (2LL * a[3]) - a[4] - a[5]) * (b[2] - b[3]);
    __int128 m4 = (a[2]) * (b[0] + (2LL * b[2]) + (-2LL * b[3]) + b[4]);
    __int128 m5 = (a[0] - a[2]) * (b[0] + (2LL * b[2]) + (-2LL * b[3]));
    __int128 m6 = (a[2] - a[5]) * (b[2] - b[3] - b[4] + b[5]);
    __int128 m7 = (a[2] - a[3]) * (b[0] + (2LL * b[2]) + (-2LL * b[3]) + b[5]);
    __int128 m8 = (a[2] + (2LL * a[3]) - a[4] - a[5]) * (b[2] - b[3]);
    __int128 m9 = (a[3] - a[5]) * (b[5]);
    __int128 m10 = (a[0] - a[3]) * (b[0] - b[1] + (2LL * b[2]) + (-2LL * b[3]));
    out[0] = eml_bilinear_low64(m0 + (-2LL * m1) - m3 + m4 + m5 + m8);
    out[1] = eml_bilinear_low64(m0 + (-2LL * m1) + m2 + m5 + m7 - m10);
    out[2] = eml_bilinear_low64(m1 + m4 + m6 - m7 - m8 - m9);
    out[3] = eml_bilinear_low64(m1 + m2 - m9);
}

static inline void rect232_matmul_11mult_ref(const int64_t lhs[6], const int64_t rhs[6], int64_t out[4]) {
    __int128 a[6], b[6];
    for (int i = 0; i < 6; ++i) a[i] = lhs[i];
    for (int i = 0; i < 6; ++i) b[i] = rhs[i];
    out[0] = eml_bilinear_low64(a[0]*b[0] + a[1]*b[2] + a[2]*b[4]);
    out[1] = eml_bilinear_low64(a[0]*b[1] + a[1]*b[3] + a[2]*b[5]);
    out[2] = eml_bilinear_low64(a[3]*b[0] + a[4]*b[2] + a[5]*b[4]);
    out[3] = eml_bilinear_low64(a[3]*b[1] + a[4]*b[3] + a[5]*b[5]);
}

static inline void sym3_matmul_18mult(const int64_t lhs[6], const int64_t rhs[6], int64_t out[9]) {
    __int128 a[6], b[6];
    for (int i = 0; i < 6; ++i) a[i] = lhs[i];
    for (int i = 0; i < 6; ++i) b[i] = rhs[i];
    __int128 m0 = (a[1] - a[2] - a[3] + a[4]) * (b[1] - b[4]);
    __int128 m1 = (a[4]) * (b[3] + b[4]);
    __int128 m2 = (a[1] - a[2]) * (b[1] - b[4]);
    __int128 m3 = (a[0] + (2LL * a[1]) - a[2] + (2LL * a[4]) + (-2LL * a[5])) * (b[1] + b[2]);
    __int128 m4 = (a[4] - a[5]) * (b[1] - b[2] - b[4] + b[5]);
    __int128 m5 = (a[1] - a[3] + a[4]) * (b[1] + b[3] + b[4]);
    __int128 m6 = (a[2] + (-2LL * a[4]) + a[5]) * (b[1] + b[2] - b[4] - b[5]);
    __int128 m7 = (a[0] + (-2LL * a[1]) + a[2] + a[3] - a[4]) * (b[1]);
    __int128 m8 = (a[0] + a[2]) * (b[0] - b[2]);
    __int128 m9 = (a[1] - a[2] + a[3] - a[5]) * (b[1] - b[4]);
    __int128 m10 = (a[1]) * (b[0] - b[2] - b[3] - b[4]);
    __int128 m11 = (a[2]) * (b[0] + b[1] - b[4] - b[5]);
    __int128 m12 = (a[0] + a[1] + a[4] - a[5]) * (b[1] + b[2]);
    __int128 m13 = ((2LL * a[0]) + a[1] + (2LL * a[2]) + a[4]) * (b[1] + b[2]);
    __int128 m14 = (a[4]) * (b[1] + b[2] - b[3] + (-2LL * b[4]) - b[5]);
    __int128 m15 = (a[0] + (-2LL * a[1]) + (2LL * a[2]) + a[3] + (-2LL * a[4]) + a[5]) * (b[1]);
    __int128 m16 = (a[1] - a[2] - a[3] + (2LL * a[4]) - a[5]) * (b[1] + (-2LL * b[4]));
    __int128 m17 = (a[1]) * (b[3] + b[4]);
    out[0] = eml_bilinear_low64((-2LL * m0) + m1 - m3 - m4 + m6 + m8 - m11 + (2LL * m12) + m14 - m15 + m16);
    out[1] = eml_bilinear_low64((4LL * m0) + (-3LL * m2) + (2LL * m9) + m15 - m16 + m17);
    out[2] = eml_bilinear_low64((-6LL * m0) - m1 + (7LL * m2) - m3 + m4 - m6 + (-4LL * m9) + (2LL * m12) - m14 - m15 + m16);
    out[3] = eml_bilinear_low64((-4LL * m0) + (4LL * m2) + (2LL * m3) + m7 + (-2LL * m9) + m10 + (-4LL * m12) + m13 - m15 + m16 + m17);
    out[4] = eml_bilinear_low64((7LL * m0) + m1 + (-7LL * m2) - m5 + (-2LL * m7) + (4LL * m9) + (2LL * m15) + (-2LL * m16) + m17);
    out[5] = eml_bilinear_low64((-3LL * m0) - m1 + (3LL * m2) + (2LL * m3) + m7 + (-2LL * m9) + (-4LL * m12) + m13 - m14 - m15 + m16);
    out[6] = eml_bilinear_low64((-2LL * m0) - m1 + (4LL * m2) + m3 + m4 - m6 + m7 + (-2LL * m9) + m11 + (-3LL * m12) + m13 - m14 - m15);
    out[7] = eml_bilinear_low64(m0 + m1 + (-2LL * m2) - m7 + m9 + m15);
    out[8] = eml_bilinear_low64(m0 - m1 + (-2LL * m2) + m3 - m4 + m7 + m9 + (-3LL * m12) + m13 - m14 - m15);
}

static inline void sym3_matmul_18mult_ref(const int64_t lhs[6], const int64_t rhs[6], int64_t out[9]) {
    __int128 a[6], b[6];
    for (int i = 0; i < 6; ++i) a[i] = lhs[i];
    for (int i = 0; i < 6; ++i) b[i] = rhs[i];
    out[0] = eml_bilinear_low64(a[0]*b[0] + a[1]*b[1] + a[2]*b[2]);
    out[1] = eml_bilinear_low64(a[0]*b[1] + a[1]*b[3] + a[2]*b[4]);
    out[2] = eml_bilinear_low64(a[0]*b[2] + a[1]*b[4] + a[2]*b[5]);
    out[3] = eml_bilinear_low64(a[1]*b[0] + a[3]*b[1] + a[4]*b[2]);
    out[4] = eml_bilinear_low64(a[1]*b[1] + a[3]*b[3] + a[4]*b[4]);
    out[5] = eml_bilinear_low64(a[1]*b[2] + a[3]*b[4] + a[4]*b[5]);
    out[6] = eml_bilinear_low64(a[2]*b[0] + a[4]*b[1] + a[5]*b[2]);
    out[7] = eml_bilinear_low64(a[2]*b[1] + a[4]*b[3] + a[5]*b[4]);
    out[8] = eml_bilinear_low64(a[2]*b[2] + a[4]*b[4] + a[5]*b[5]);
}

static inline void cl30_21mult(const int64_t lhs[8], const int64_t rhs[8], int64_t out[8]) {
    __int128 a[8], b[8];
    for (int i = 0; i < 8; ++i) a[i] = lhs[i];
    for (int i = 0; i < 8; ++i) b[i] = rhs[i];
    __int128 m0 = ((2LL * a[0])) * ((2LL * b[0]));
    __int128 m1 = ((2LL * a[7])) * ((2LL * b[7]));
    __int128 m2 = ((2LL * a[0]) + (2LL * a[7])) * ((2LL * b[0]) + (2LL * b[7]));
    __int128 m3 = (a[0] + a[1] - a[4] + a[5]) * (b[0] + b[4]);
    __int128 m4 = (a[2] - a[3] + a[6] + a[7]) * (b[3] + b[7]);
    __int128 m5 = (a[0] + a[1] + a[2] - a[3] - a[4] + a[5] + a[6] + a[7]) * (b[0] + b[3] + b[4] + b[7]);
    __int128 m6 = (a[0] + a[4]) * (- b[0] + b[1] + b[4] - b[5]);
    __int128 m7 = (a[3] + a[7]) * (- b[2] + b[3] + b[6] - b[7]);
    __int128 m8 = (a[0] + a[3] + a[4] + a[7]) * (- b[0] + b[1] - b[2] + b[3] + b[4] - b[5] + b[6] - b[7]);
    __int128 m9 = (a[0] - a[4]) * (- b[0] + b[1] - b[4] + b[5]);
    __int128 m10 = (- a[3] + a[7]) * (b[2] - b[3] + b[6] - b[7]);
    __int128 m11 = (a[0] - a[3] - a[4] + a[7]) * (- b[0] + b[1] + b[2] - b[3] - b[4] + b[5] + b[6] - b[7]);
    __int128 m12 = (a[0] + a[1] + a[4] - a[5]) * (b[0] - b[4]);
    __int128 m13 = (- a[2] + a[3] + a[6] + a[7]) * (- b[3] + b[7]);
    __int128 m14 = (a[0] + a[1] - a[2] + a[3] + a[4] - a[5] + a[6] + a[7]) * (b[0] - b[3] - b[4] + b[7]);
    __int128 m15 = (- a[0] + a[1] - a[4] + a[5]) * (b[0] + b[1] + b[4] - b[5]);
    __int128 m16 = (a[2] - a[3] + a[6] - a[7]) * (- b[2] + b[3] + b[6] + b[7]);
    __int128 m17 = (- a[0] + a[1] + a[2] - a[3] - a[4] + a[5] + a[6] - a[7]) * (b[0] + b[1] - b[2] + b[3] + b[4] - b[5] + b[6] + b[7]);
    __int128 m18 = (- a[0] + a[1] + a[4] - a[5]) * (b[0] + b[1] - b[4] + b[5]);
    __int128 m19 = (- a[2] + a[3] + a[6] - a[7]) * (b[2] - b[3] + b[6] + b[7]);
    __int128 m20 = (- a[0] + a[1] - a[2] + a[3] + a[4] - a[5] + a[6] - a[7]) * (b[0] + b[1] + b[2] - b[3] - b[4] + b[5] + b[6] + b[7]);
    out[0] = eml_bilinear_low64(((2LL * m0) + (-2LL * m1) - m3 + m4 + m6 - m7 + m9 - m10 - m12 + m13 + m15 - m16 + m18 - m19) / 2LL);
    out[1] = eml_bilinear_low64((m3 - m4 + m6 - m7 + m9 - m10 + m12 - m13) / 2LL);
    out[2] = eml_bilinear_low64((- m3 - m4 + m5 + m6 + m7 - m8 - m9 - m10 + m11 + m12 + m13 - m14) / 2LL);
    out[3] = eml_bilinear_low64((- m3 - m4 + m5 + m6 + m7 - m8 - m9 - m10 + m11 + m12 + m13 - m14 + m15 + m16 - m17 - m18 - m19 + m20) / 2LL);
    out[4] = eml_bilinear_low64((m3 - m4 - m6 + m7 + m9 - m10 - m12 + m13 - m15 + m16 + m18 - m19) / 2LL);
    out[5] = eml_bilinear_low64((m3 - m4 - m6 + m7 + m9 - m10 - m12 + m13) / 2LL);
    out[6] = eml_bilinear_low64((- m3 - m4 + m5 - m6 - m7 + m8 - m9 - m10 + m11 - m12 - m13 + m14) / 2LL);
    out[7] = eml_bilinear_low64(((-2LL * m0) + (-2LL * m1) + (2LL * m2) + m3 + m4 - m5 - m6 - m7 + m8 - m9 - m10 + m11 + m12 + m13 - m14 - m15 - m16 + m17 - m18 - m19 + m20) / 2LL);
}

static inline void cl30_21mult_ref(const int64_t lhs[8], const int64_t rhs[8], int64_t out[8]) {
    __int128 a[8], b[8];
    for (int i = 0; i < 8; ++i) a[i] = lhs[i];
    for (int i = 0; i < 8; ++i) b[i] = rhs[i];
    out[0] = eml_bilinear_low64(a[0]*b[0] + a[1]*b[1] + a[2]*b[2] - a[3]*b[3] + a[4]*b[4] - a[5]*b[5] - a[6]*b[6] - a[7]*b[7]);
    out[1] = eml_bilinear_low64(a[0]*b[1] + a[1]*b[0] - a[2]*b[3] + a[3]*b[2] - a[4]*b[5] + a[5]*b[4] - a[6]*b[7] - a[7]*b[6]);
    out[2] = eml_bilinear_low64(a[0]*b[2] + a[1]*b[3] + a[2]*b[0] - a[3]*b[1] - a[4]*b[6] + a[5]*b[7] + a[6]*b[4] + a[7]*b[5]);
    out[3] = eml_bilinear_low64(a[0]*b[3] + a[1]*b[2] - a[2]*b[1] + a[3]*b[0] + a[4]*b[7] - a[5]*b[6] + a[6]*b[5] + a[7]*b[4]);
    out[4] = eml_bilinear_low64(a[0]*b[4] + a[1]*b[5] + a[2]*b[6] - a[3]*b[7] + a[4]*b[0] - a[5]*b[1] - a[6]*b[2] - a[7]*b[3]);
    out[5] = eml_bilinear_low64(a[0]*b[5] + a[1]*b[4] - a[2]*b[7] + a[3]*b[6] - a[4]*b[1] + a[5]*b[0] - a[6]*b[3] - a[7]*b[2]);
    out[6] = eml_bilinear_low64(a[0]*b[6] + a[1]*b[7] + a[2]*b[4] - a[3]*b[5] - a[4]*b[2] + a[5]*b[3] + a[6]*b[0] + a[7]*b[1]);
    out[7] = eml_bilinear_low64(a[0]*b[7] + a[1]*b[6] - a[2]*b[5] + a[3]*b[4] + a[4]*b[3] - a[5]*b[2] + a[6]*b[1] + a[7]*b[0]);
}

static inline void dual_quat_24mult(const int64_t lhs[8], const int64_t rhs[8], int64_t out[8]) {
    __int128 a[8], b[8];
    for (int i = 0; i < 8; ++i) a[i] = lhs[i];
    for (int i = 0; i < 8; ++i) b[i] = rhs[i];
    __int128 m0 = (- a[0] + a[1]) * (- b[1] + b[2]);
    __int128 m1 = (a[0] + a[1]) * (b[0] - b[3]);
    __int128 m2 = (- a[2] + a[3]) * (b[1] + b[2]);
    __int128 m3 = (- a[1] + a[2]) * (b[0] + b[1]);
    __int128 m4 = (a[2] + a[3]) * (b[0] + b[3]);
    __int128 m5 = (- a[1] - a[2]) * (b[2] - b[3]);
    __int128 m6 = (a[0] - a[3]) * (- b[2] - b[3]);
    __int128 m7 = (a[0] + a[3]) * (- b[0] + b[1]);
    __int128 m8 = (- a[0] + a[1] - a[4] + a[5]) * (- b[1] + b[2] - b[5] + b[6]);
    __int128 m9 = (a[0] + a[1] + a[4] + a[5]) * (b[0] - b[3] + b[4] - b[7]);
    __int128 m10 = (- a[2] + a[3] - a[6] + a[7]) * (b[1] + b[2] + b[5] + b[6]);
    __int128 m11 = (- a[1] + a[2] - a[5] + a[6]) * (b[0] + b[1] + b[4] + b[5]);
    __int128 m12 = (a[2] + a[3] + a[6] + a[7]) * (b[0] + b[3] + b[4] + b[7]);
    __int128 m13 = (- a[1] - a[2] - a[5] - a[6]) * (b[2] - b[3] + b[6] - b[7]);
    __int128 m14 = (a[0] - a[3] + a[4] - a[7]) * (- b[2] - b[3] - b[6] - b[7]);
    __int128 m15 = (a[0] + a[3] + a[4] + a[7]) * (- b[0] + b[1] - b[4] + b[5]);
    __int128 m16 = (- a[4] + a[5]) * (- b[5] + b[6]);
    __int128 m17 = (a[4] + a[5]) * (b[4] - b[7]);
    __int128 m18 = (- a[6] + a[7]) * (b[5] + b[6]);
    __int128 m19 = (- a[5] + a[6]) * (b[4] + b[5]);
    __int128 m20 = (a[6] + a[7]) * (b[4] + b[7]);
    __int128 m21 = (- a[5] - a[6]) * (b[6] - b[7]);
    __int128 m22 = (a[4] - a[7]) * (- b[6] - b[7]);
    __int128 m23 = (a[4] + a[7]) * (- b[4] + b[5]);
    out[0] = eml_bilinear_low64((m0 + m1 + m2 + m3 - m4 + m5 - m6 - m7) / 2LL);
    out[1] = eml_bilinear_low64((m0 + m1 - m2 - m3 + m4 + m5 - m6 + m7) / 2LL);
    out[2] = eml_bilinear_low64((- m0 + m1 + m2 + m3 + m4 - m5 - m6 + m7) / 2LL);
    out[3] = eml_bilinear_low64((m0 - m1 + m2 - m3 + m4 - m5 - m6 - m7) / 2LL);
    out[4] = eml_bilinear_low64((- m0 - m1 - m2 - m3 + m4 - m5 + m6 + m7 + m8 + m9 + m10 + m11 - m12 + m13 - m14 - m15 - m16 - m17 - m18 - m19 + m20 - m21 + m22 + m23) / 2LL);
    out[5] = eml_bilinear_low64((- m0 - m1 + m2 + m3 - m4 - m5 + m6 - m7 + m8 + m9 - m10 - m11 + m12 + m13 - m14 + m15 - m16 - m17 + m18 + m19 - m20 - m21 + m22 - m23) / 2LL);
    out[6] = eml_bilinear_low64((m0 - m1 - m2 - m3 - m4 + m5 + m6 - m7 - m8 + m9 + m10 + m11 + m12 - m13 - m14 + m15 + m16 - m17 - m18 - m19 - m20 + m21 + m22 - m23) / 2LL);
    out[7] = eml_bilinear_low64((- m0 + m1 - m2 + m3 - m4 + m5 + m6 + m7 + m8 - m9 + m10 - m11 + m12 - m13 - m14 - m15 - m16 + m17 - m18 + m19 - m20 + m21 + m22 + m23) / 2LL);
}

static inline void dual_quat_24mult_ref(const int64_t lhs[8], const int64_t rhs[8], int64_t out[8]) {
    __int128 a[8], b[8];
    for (int i = 0; i < 8; ++i) a[i] = lhs[i];
    for (int i = 0; i < 8; ++i) b[i] = rhs[i];
    out[0] = eml_bilinear_low64(a[0]*b[0] - a[1]*b[1] - a[2]*b[2] - a[3]*b[3]);
    out[1] = eml_bilinear_low64(a[0]*b[1] + a[1]*b[0] + a[2]*b[3] - a[3]*b[2]);
    out[2] = eml_bilinear_low64(a[0]*b[2] - a[1]*b[3] + a[2]*b[0] + a[3]*b[1]);
    out[3] = eml_bilinear_low64(a[0]*b[3] + a[1]*b[2] - a[2]*b[1] + a[3]*b[0]);
    out[4] = eml_bilinear_low64(a[0]*b[4] - a[1]*b[5] - a[2]*b[6] - a[3]*b[7] + a[4]*b[0] - a[5]*b[1] - a[6]*b[2] - a[7]*b[3]);
    out[5] = eml_bilinear_low64(a[0]*b[5] + a[1]*b[4] + a[2]*b[7] - a[3]*b[6] + a[4]*b[1] + a[5]*b[0] + a[6]*b[3] - a[7]*b[2]);
    out[6] = eml_bilinear_low64(a[0]*b[6] - a[1]*b[7] + a[2]*b[4] + a[3]*b[5] + a[4]*b[2] - a[5]*b[3] + a[6]*b[0] + a[7]*b[1]);
    out[7] = eml_bilinear_low64(a[0]*b[7] + a[1]*b[6] - a[2]*b[5] + a[3]*b[4] + a[4]*b[3] + a[5]*b[2] - a[6]*b[1] + a[7]*b[0]);
}


static inline void cmat2_21mult(const int64_t lhs[8], const int64_t rhs[8], int64_t out[8]) {
    __int128 a[8], b[8];
    for (int i = 0; i < 8; ++i) a[i] = lhs[i];
    for (int i = 0; i < 8; ++i) b[i] = rhs[i];
    __int128 m0 = (a[0] + a[6]) * (b[0] + b[6]);
    __int128 m1 = (a[1] + a[7]) * (b[1] + b[7]);
    __int128 m2 = (a[0] + a[1] + a[6] + a[7]) * (b[0] + b[1] + b[6] + b[7]);
    __int128 m3 = (a[4] + a[6]) * (b[0]);
    __int128 m4 = (a[5] + a[7]) * (b[1]);
    __int128 m5 = (a[4] + a[5] + a[6] + a[7]) * (b[0] + b[1]);
    __int128 m6 = (a[0]) * (b[2] - b[6]);
    __int128 m7 = (a[1]) * (b[3] - b[7]);
    __int128 m8 = (a[0] + a[1]) * (b[2] + b[3] - b[6] - b[7]);
    __int128 m9 = (a[6]) * (- b[0] + b[4]);
    __int128 m10 = (a[7]) * (- b[1] + b[5]);
    __int128 m11 = (a[6] + a[7]) * (- b[0] - b[1] + b[4] + b[5]);
    __int128 m12 = (a[0] + a[2]) * (b[6]);
    __int128 m13 = (a[1] + a[3]) * (b[7]);
    __int128 m14 = (a[0] + a[1] + a[2] + a[3]) * (b[6] + b[7]);
    __int128 m15 = (- a[0] + a[4]) * (b[0] + b[2]);
    __int128 m16 = (- a[1] + a[5]) * (b[1] + b[3]);
    __int128 m17 = (- a[0] - a[1] + a[4] + a[5]) * (b[0] + b[1] + b[2] + b[3]);
    __int128 m18 = (a[2] - a[6]) * (b[4] + b[6]);
    __int128 m19 = (a[3] - a[7]) * (b[5] + b[7]);
    __int128 m20 = (a[2] + a[3] - a[6] - a[7]) * (b[4] + b[5] + b[6] + b[7]);
    out[0] = eml_bilinear_low64(m0 - m1 + m9 - m10 - m12 + m13 + m18 - m19);
    out[1] = eml_bilinear_low64(- m0 - m1 + m2 - m9 - m10 + m11 + m12 + m13 - m14 - m18 - m19 + m20);
    out[2] = eml_bilinear_low64(m6 - m7 + m12 - m13);
    out[3] = eml_bilinear_low64(- m6 - m7 + m8 - m12 - m13 + m14);
    out[4] = eml_bilinear_low64(m3 - m4 + m9 - m10);
    out[5] = eml_bilinear_low64(- m3 - m4 + m5 - m9 - m10 + m11);
    out[6] = eml_bilinear_low64(m0 - m1 - m3 + m4 + m6 - m7 + m15 - m16);
    out[7] = eml_bilinear_low64(- m0 - m1 + m2 + m3 + m4 - m5 - m6 - m7 + m8 - m15 - m16 + m17);
}

static inline void cmat2_21mult_ref(const int64_t lhs[8], const int64_t rhs[8], int64_t out[8]) {
    __int128 a[8], b[8];
    for (int i = 0; i < 8; ++i) a[i] = lhs[i];
    for (int i = 0; i < 8; ++i) b[i] = rhs[i];
    out[0] = eml_bilinear_low64(a[0]*b[0] - a[1]*b[1] + a[2]*b[4] - a[3]*b[5]);
    out[1] = eml_bilinear_low64(a[0]*b[1] + a[1]*b[0] + a[2]*b[5] + a[3]*b[4]);
    out[2] = eml_bilinear_low64(a[0]*b[2] - a[1]*b[3] + a[2]*b[6] - a[3]*b[7]);
    out[3] = eml_bilinear_low64(a[0]*b[3] + a[1]*b[2] + a[2]*b[7] + a[3]*b[6]);
    out[4] = eml_bilinear_low64(a[4]*b[0] - a[5]*b[1] + a[6]*b[4] - a[7]*b[5]);
    out[5] = eml_bilinear_low64(a[4]*b[1] + a[5]*b[0] + a[6]*b[5] + a[7]*b[4]);
    out[6] = eml_bilinear_low64(a[4]*b[2] - a[5]*b[3] + a[6]*b[6] - a[7]*b[7]);
    out[7] = eml_bilinear_low64(a[4]*b[3] + a[5]*b[2] + a[6]*b[7] + a[7]*b[6]);
}

static inline void quat_8mult(const int64_t lhs[4], const int64_t rhs[4], int64_t out[4]) {
    __int128 a[4], b[4];
    for (int i = 0; i < 4; ++i) a[i] = lhs[i];
    for (int i = 0; i < 4; ++i) b[i] = rhs[i];
    __int128 m0 = (- a[0] + a[1]) * (- b[1] + b[2]);
    __int128 m1 = (a[0] + a[1]) * (b[0] - b[3]);
    __int128 m2 = (- a[2] + a[3]) * (b[1] + b[2]);
    __int128 m3 = (- a[1] + a[2]) * (b[0] + b[1]);
    __int128 m4 = (a[2] + a[3]) * (b[0] + b[3]);
    __int128 m5 = (- a[1] - a[2]) * (b[2] - b[3]);
    __int128 m6 = (a[0] - a[3]) * (- b[2] - b[3]);
    __int128 m7 = (a[0] + a[3]) * (- b[0] + b[1]);
    out[0] = eml_bilinear_low64((m0 + m1 + m2 + m3 - m4 + m5 - m6 - m7) / 2LL);
    out[1] = eml_bilinear_low64((m0 + m1 - m2 - m3 + m4 + m5 - m6 + m7) / 2LL);
    out[2] = eml_bilinear_low64((- m0 + m1 + m2 + m3 + m4 - m5 - m6 + m7) / 2LL);
    out[3] = eml_bilinear_low64((m0 - m1 + m2 - m3 + m4 - m5 - m6 - m7) / 2LL);
}

static inline void quat_8mult_ref(const int64_t lhs[4], const int64_t rhs[4], int64_t out[4]) {
    __int128 a[4], b[4];
    for (int i = 0; i < 4; ++i) a[i] = lhs[i];
    for (int i = 0; i < 4; ++i) b[i] = rhs[i];
    out[0] = eml_bilinear_low64(a[0]*b[0] - a[1]*b[1] - a[2]*b[2] - a[3]*b[3]);
    out[1] = eml_bilinear_low64(a[0]*b[1] + a[1]*b[0] + a[2]*b[3] - a[3]*b[2]);
    out[2] = eml_bilinear_low64(a[0]*b[2] - a[1]*b[3] + a[2]*b[0] + a[3]*b[1]);
    out[3] = eml_bilinear_low64(a[0]*b[3] + a[1]*b[2] - a[2]*b[1] + a[3]*b[0]);
}

static inline void sym4_matmul_44mult(const int64_t lhs[10], const int64_t rhs[10], int64_t out[16]) {
    __int128 a[10], b[10];
    for (int i = 0; i < 10; ++i) a[i] = lhs[i];
    for (int i = 0; i < 10; ++i) b[i] = rhs[i];
    __int128 m0 = (a[0] + (-2LL * a[1]) + a[4] + a[7] + (-2LL * a[8]) + a[9]) * (b[1] + b[8]);
    __int128 m1 = (a[1] + a[8]) * (b[0] + (3LL * b[1]) + (2LL * b[4]) + b[7] + (3LL * b[8]) + (2LL * b[9]));
    __int128 m2 = (a[1] - a[4] + a[8] - a[9]) * (b[1] + (2LL * b[4]) + b[8] + (2LL * b[9]));
    __int128 m3 = (a[1] - a[4] + a[8] - a[9]) * (b[4] + b[9]);
    __int128 m4 = (a[1] + a[8]) * (b[1] + b[4] + b[8] + b[9]);
    __int128 m5 = (a[0] + a[7]) * (b[0] + b[1] + b[7] + b[8]);
    __int128 m6 = (a[2] + a[3] + a[7] + a[8]) * (b[0] + b[1]);
    __int128 m7 = (a[2] + a[3] - a[5] - a[6] + a[7] - a[9]) * (b[1]);
    __int128 m8 = (a[5] + (2LL * a[6]) + a[8] + (2LL * a[9])) * (b[1] + b[4]);
    __int128 m9 = (a[2] + a[7]) * (b[0] + b[1]);
    __int128 m10 = (a[5] + a[6] + a[8] + a[9]) * (b[1] + b[4]);
    __int128 m11 = (a[2] - a[5] + a[7] - a[8]) * (b[1]);
    __int128 m12 = (a[0] + a[1]) * (b[3] - b[8]);
    __int128 m13 = (a[1] + a[4]) * (b[6] - b[9]);
    __int128 m14 = (a[1]) * (b[2] - b[3] - b[5] + b[6] - b[7] + (2LL * b[8]) - b[9]);
    __int128 m15 = (a[1] + a[4]) * (b[5] - b[6] - b[8] + b[9]);
    __int128 m16 = (a[0] + a[1]) * (b[2] + b[3] - b[7] - b[8]);
    __int128 m17 = (a[1]) * (b[2] - b[5] - b[7] + b[8]);
    __int128 m18 = (a[7] + a[8]) * (- b[1] + b[5]);
    __int128 m19 = (a[8] + a[9]) * (- b[4] + b[6]);
    __int128 m20 = (a[8]) * (- b[0] + (2LL * b[1]) + b[2] - b[3] - b[4] - b[5] + b[6]);
    __int128 m21 = (a[8] + a[9]) * (- b[1] + b[3] + b[4] - b[6]);
    __int128 m22 = (a[7] + a[8]) * (- b[0] - b[1] + b[2] + b[5]);
    __int128 m23 = (a[8]) * (- b[0] + b[1] + b[2] - b[3]);
    __int128 m24 = (a[0] + a[1] + a[2] + a[5]) * (b[7] + b[8]);
    __int128 m25 = (a[0] + a[2] - a[3] - a[4] + a[5] - a[6]) * (b[8]);
    __int128 m26 = (a[1] + a[3] + (2LL * a[4]) + (2LL * a[6])) * (b[8] + b[9]);
    __int128 m27 = (a[0] + a[2]) * (b[7] + b[8]);
    __int128 m28 = (a[1] + a[3] + a[4] + a[6]) * (b[8] + b[9]);
    __int128 m29 = (a[0] - a[1] + a[2] - a[3]) * (b[8]);
    __int128 m30 = (- a[0] + a[2] - a[4] + a[6]) * (b[0] + b[2] + b[4] + b[6]);
    __int128 m31 = (- a[1] + a[3] - a[4] + a[6]) * (b[0] + b[2]);
    __int128 m32 = (- a[0] + a[2]) * (b[1] + b[3] - b[4] - b[6]);
    __int128 m33 = (- a[4] + a[6]) * (- b[0] + b[1] - b[2] + b[5]);
    __int128 m34 = (- a[0] - a[1] + a[2] + a[5]) * (b[4] + b[6]);
    __int128 m35 = (a[0] - a[1] - a[2] + a[3]) * (b[0] + b[1] + b[2] + b[3]);
    __int128 m36 = (- a[1] + a[4] + a[5] - a[6]) * (b[1] + b[4] + b[5] + b[6]);
    __int128 m37 = (a[2] + a[6] - a[7] - a[9]) * (b[2] + b[6] + b[7] + b[9]);
    __int128 m38 = (a[5] + a[6] - a[8] - a[9]) * (b[2] + b[7]);
    __int128 m39 = (a[2] - a[7]) * (b[5] - b[6] + b[8] - b[9]);
    __int128 m40 = (a[6] - a[9]) * (- b[2] + b[3] - b[7] + b[8]);
    __int128 m41 = (a[2] + a[3] - a[7] - a[8]) * (b[6] + b[9]);
    __int128 m42 = (- a[2] + a[5] + a[7] - a[8]) * (b[2] + b[5] + b[7] + b[8]);
    __int128 m43 = (a[3] - a[6] - a[8] + a[9]) * (b[3] + b[6] + b[8] + b[9]);
    out[0] = eml_bilinear_low64(- m0 - m2 + (2LL * m3) + m5 - m18 + m22 - m23 - m27 + m29 + m37 + m40 - m41 + m43);
    out[1] = eml_bilinear_low64(m0 + m2 + (-2LL * m3) + m4 + m18 + m20 - m23 + m26 + (-2LL * m28) - m29 + m39 + m41);
    out[2] = eml_bilinear_low64(- m12 + m16 - m17 + m27 - m29);
    out[3] = eml_bilinear_low64(m12 + m14 - m17 - m26 + (2LL * m28) + m29);
    out[4] = eml_bilinear_low64(m1 - m2 + (2LL * m3) + (-2LL * m4) + m19 + m21 + m23 - m24 + m25 + m27 - m29 + m38 + m40);
    out[5] = eml_bilinear_low64(- m3 + m4 + m19 - m20 + m23 - m25 - m26 + m28 + m29 + m37 - m38 + m39 + m42);
    out[6] = eml_bilinear_low64(m13 + m15 + m17 + m24 - m25 - m27 + m29);
    out[7] = eml_bilinear_low64(m13 - m14 + m17 + m25 + m26 - m28 - m29);
    out[8] = eml_bilinear_low64(m9 - m11 - m18 + m22 - m23);
    out[9] = eml_bilinear_low64(- m8 + (2LL * m10) + m11 + m18 + m20 - m23);
    out[10] = eml_bilinear_low64(- m0 - m2 + (2LL * m3) + m5 - m9 + m11 - m12 + m16 - m17 + m30 + m33 - m34 + m36);
    out[11] = eml_bilinear_low64(m0 + m2 + (-2LL * m3) + m4 + m8 + (-2LL * m10) - m11 + m12 + m14 - m17 + m32 + m34);
    out[12] = eml_bilinear_low64(m6 - m7 - m9 + m11 + m19 + m21 + m23);
    out[13] = eml_bilinear_low64(m7 + m8 - m10 - m11 + m19 - m20 + m23);
    out[14] = eml_bilinear_low64(m1 - m2 + (2LL * m3) + (-2LL * m4) - m6 + m7 + m9 - m11 + m13 + m15 + m17 + m31 + m33);
    out[15] = eml_bilinear_low64(- m3 + m4 - m7 - m8 + m10 + m11 + m13 - m14 + m17 + m30 - m31 + m32 + m35);
}

static inline void sym4_matmul_44mult_ref(const int64_t lhs[10], const int64_t rhs[10], int64_t out[16]) {
    __int128 a[10], b[10];
    for (int i = 0; i < 10; ++i) a[i] = lhs[i];
    for (int i = 0; i < 10; ++i) b[i] = rhs[i];
    out[0] = eml_bilinear_low64(a[0]*b[0] + a[1]*b[1] + a[2]*b[2] + a[3]*b[3]);
    out[1] = eml_bilinear_low64(a[0]*b[1] + a[1]*b[4] + a[2]*b[5] + a[3]*b[6]);
    out[2] = eml_bilinear_low64(a[0]*b[2] + a[1]*b[5] + a[2]*b[7] + a[3]*b[8]);
    out[3] = eml_bilinear_low64(a[0]*b[3] + a[1]*b[6] + a[2]*b[8] + a[3]*b[9]);
    out[4] = eml_bilinear_low64(a[1]*b[0] + a[4]*b[1] + a[5]*b[2] + a[6]*b[3]);
    out[5] = eml_bilinear_low64(a[1]*b[1] + a[4]*b[4] + a[5]*b[5] + a[6]*b[6]);
    out[6] = eml_bilinear_low64(a[1]*b[2] + a[4]*b[5] + a[5]*b[7] + a[6]*b[8]);
    out[7] = eml_bilinear_low64(a[1]*b[3] + a[4]*b[6] + a[5]*b[8] + a[6]*b[9]);
    out[8] = eml_bilinear_low64(a[2]*b[0] + a[5]*b[1] + a[7]*b[2] + a[8]*b[3]);
    out[9] = eml_bilinear_low64(a[2]*b[1] + a[5]*b[4] + a[7]*b[5] + a[8]*b[6]);
    out[10] = eml_bilinear_low64(a[2]*b[2] + a[5]*b[5] + a[7]*b[7] + a[8]*b[8]);
    out[11] = eml_bilinear_low64(a[2]*b[3] + a[5]*b[6] + a[7]*b[8] + a[8]*b[9]);
    out[12] = eml_bilinear_low64(a[3]*b[0] + a[6]*b[1] + a[8]*b[2] + a[9]*b[3]);
    out[13] = eml_bilinear_low64(a[3]*b[1] + a[6]*b[4] + a[8]*b[5] + a[9]*b[6]);
    out[14] = eml_bilinear_low64(a[3]*b[2] + a[6]*b[5] + a[8]*b[7] + a[9]*b[8]);
    out[15] = eml_bilinear_low64(a[3]*b[3] + a[6]*b[6] + a[8]*b[8] + a[9]*b[9]);
}

static inline void mat333_23mult(const int64_t lhs[9], const int64_t rhs[9], int64_t out[9]) {
    __int128 a[9], b[9];
    for (int i = 0; i < 9; ++i) a[i] = lhs[i];
    for (int i = 0; i < 9; ++i) b[i] = rhs[i];
    __int128 m0 = (a[0] + a[1] + a[2] - a[3] - a[4] - a[7] - a[8]) * (b[4]);
    __int128 m1 = (a[0] - a[3]) * (- b[1] + b[4]);
    __int128 m2 = (a[4]) * (- b[0] + b[1] + b[3] - b[4] - b[5] - b[6] + b[8]);
    __int128 m3 = (- a[0] + a[3] + a[4]) * (b[0] - b[1] + b[4]);
    __int128 m4 = (a[3] + a[4]) * (- b[0] + b[1]);
    __int128 m5 = (a[0]) * (b[0]);
    __int128 m6 = (- a[0] + a[6] + a[7]) * (b[0] - b[2] + b[5]);
    __int128 m7 = (- a[0] + a[6]) * (b[2] - b[5]);
    __int128 m8 = (a[6] + a[7]) * (- b[0] + b[2]);
    __int128 m9 = (a[0] + a[1] + a[2] - a[4] - a[5] - a[6] - a[7]) * (b[5]);
    __int128 m10 = (a[7]) * (- b[0] + b[2] + b[3] - b[4] - b[5] - b[6] + b[7]);
    __int128 m11 = (- a[2] + a[7] + a[8]) * (b[4] + b[6] - b[7]);
    __int128 m12 = (a[2] - a[8]) * (b[4] - b[7]);
    __int128 m13 = (a[2]) * (b[6]);
    __int128 m14 = (a[7] + a[8]) * (- b[6] + b[7]);
    __int128 m15 = (- a[2] + a[4] + a[5]) * (b[5] + b[6] - b[8]);
    __int128 m16 = (- a[2] + a[5]) * (- b[5] + b[8]);
    __int128 m17 = (a[4] + a[5]) * (- b[6] + b[8]);
    __int128 m18 = (a[1]) * (b[3]);
    __int128 m19 = (a[5]) * (b[7]);
    __int128 m20 = (a[3]) * (b[2]);
    __int128 m21 = (a[6]) * (b[1]);
    __int128 m22 = (a[8]) * (b[8]);
    out[0] = eml_bilinear_low64(m5 + m13 + m18);
    out[1] = eml_bilinear_low64(m0 + m3 + m4 + m5 + m11 + m13 + m14);
    out[2] = eml_bilinear_low64(m5 + m6 + m8 + m9 + m13 + m15 + m17);
    out[3] = eml_bilinear_low64(m1 + m2 + m3 + m5 + m13 + m15 + m16);
    out[4] = eml_bilinear_low64(m1 + m3 + m4 + m5 + m19);
    out[5] = eml_bilinear_low64(m13 + m15 + m16 + m17 + m20);
    out[6] = eml_bilinear_low64(m5 + m6 + m7 + m10 + m11 + m12 + m13);
    out[7] = eml_bilinear_low64(m11 + m12 + m13 + m14 + m21);
    out[8] = eml_bilinear_low64(m5 + m6 + m7 + m8 + m22);
}

static inline void mat333_23mult_ref(const int64_t lhs[9], const int64_t rhs[9], int64_t out[9]) {
    __int128 a[9], b[9];
    for (int i = 0; i < 9; ++i) a[i] = lhs[i];
    for (int i = 0; i < 9; ++i) b[i] = rhs[i];
    out[0] = eml_bilinear_low64(a[0]*b[0] + a[1]*b[3] + a[2]*b[6]);
    out[1] = eml_bilinear_low64(a[0]*b[1] + a[1]*b[4] + a[2]*b[7]);
    out[2] = eml_bilinear_low64(a[0]*b[2] + a[1]*b[5] + a[2]*b[8]);
    out[3] = eml_bilinear_low64(a[3]*b[0] + a[4]*b[3] + a[5]*b[6]);
    out[4] = eml_bilinear_low64(a[3]*b[1] + a[4]*b[4] + a[5]*b[7]);
    out[5] = eml_bilinear_low64(a[3]*b[2] + a[4]*b[5] + a[5]*b[8]);
    out[6] = eml_bilinear_low64(a[6]*b[0] + a[7]*b[3] + a[8]*b[6]);
    out[7] = eml_bilinear_low64(a[6]*b[1] + a[7]*b[4] + a[8]*b[7]);
    out[8] = eml_bilinear_low64(a[6]*b[2] + a[7]*b[5] + a[8]*b[8]);
}

#endif
