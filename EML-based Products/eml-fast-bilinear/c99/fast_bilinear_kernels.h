/* Auto-generated exact fast bilinear kernels (ExperimentEML / Monogate Forge inspired) */
#ifndef EML_FAST_BILINEAR_KERNELS_H
#define EML_FAST_BILINEAR_KERNELS_H
#include <stdint.h>

static inline void cl20_7mult(const int64_t a[4], const int64_t b[4], int64_t out[4]) {
    int64_t m0 = ((2LL * a[0])) * ((2LL * b[0]));
    int64_t m1 = (a[0] + a[1] - a[2] + a[3]) * (b[0] + b[2]);
    int64_t m2 = (a[0] + a[2]) * (- b[0] + b[1] + b[2] - b[3]);
    int64_t m3 = (a[0] - a[2]) * (- b[0] + b[1] - b[2] + b[3]);
    int64_t m4 = (a[0] + a[1] + a[2] - a[3]) * (b[0] - b[2]);
    int64_t m5 = (- a[0] + a[1] - a[2] + a[3]) * (b[0] + b[1] + b[2] - b[3]);
    int64_t m6 = (- a[0] + a[1] + a[2] - a[3]) * (b[0] + b[1] - b[2] + b[3]);
    out[0] = ((2LL * m0) - m1 + m2 + m3 - m4 + m5 + m6) / 2LL;
    out[1] = (m1 + m2 + m3 + m4) / 2LL;
    out[2] = (m1 - m2 + m3 - m4 - m5 + m6) / 2LL;
    out[3] = (m1 - m2 + m3 - m4) / 2LL;
}

static inline void cl20_7mult_ref(const int64_t a[4], const int64_t b[4], int64_t out[4]) {
    out[0] = a[0]*b[0] + a[1]*b[1] + a[2]*b[2] - a[3]*b[3];
    out[1] = a[0]*b[1] + a[1]*b[0] - a[2]*b[3] + a[3]*b[2];
    out[2] = a[0]*b[2] + a[1]*b[3] + a[2]*b[0] - a[3]*b[1];
    out[3] = a[0]*b[3] + a[1]*b[2] - a[2]*b[1] + a[3]*b[0];
}

static inline void sym2_matmul_6mult(const int64_t a[3], const int64_t b[3], int64_t out[4]) {
    int64_t m0 = (a[0] - a[1]) * (b[0] - b[1]);
    int64_t m1 = (a[1] + a[2]) * (- b[1] - b[2]);
    int64_t m2 = (- a[1] - a[2]) * (- b[1] + b[2]);
    int64_t m3 = (- a[0] - a[1]) * (b[0] - b[1]);
    int64_t m4 = (a[0] + a[1]) * (b[0] + b[1]);
    int64_t m5 = (a[1] - a[2]) * (b[1] - b[2]);
    out[0] = (m0 + m4) / 2LL;
    out[1] = (- m2 + m3 + m4 - m5) / 2LL;
    out[2] = (- m0 - m1 + m2 - m3) / 2LL;
    out[3] = (- m1 + m5) / 2LL;
}

static inline void sym2_matmul_6mult_ref(const int64_t a[3], const int64_t b[3], int64_t out[4]) {
    out[0] = a[0]*b[0] + a[1]*b[1];
    out[1] = a[0]*b[1] + a[1]*b[2];
    out[2] = a[1]*b[0] + a[2]*b[1];
    out[3] = a[1]*b[1] + a[2]*b[2];
}

static inline void so3_cross_5mult(const int64_t a[3], const int64_t b[3], int64_t out[3]) {
    int64_t m0 = (- a[1] + a[2]) * (b[0] + b[2]);
    int64_t m1 = (a[0] + a[2]) * (- b[1] + b[2]);
    int64_t m2 = (a[0]) * (b[1]);
    int64_t m3 = (a[1]) * (- b[0]);
    int64_t m4 = (a[0] - a[1] + a[2]) * (- b[2]);
    out[0] = m1 + m2 + m4;
    out[1] = m0 - m3 + m4;
    out[2] = m2 + m3;
}

static inline void so3_cross_5mult_ref(const int64_t a[3], const int64_t b[3], int64_t out[3]) {
    out[0] = a[1]*b[2] - a[2]*b[1];
    out[1] = - a[0]*b[2] + a[2]*b[0];
    out[2] = a[0]*b[1] - a[1]*b[0];
}

static inline void winograd_f23_4mult(const int64_t a[3], const int64_t b[4], int64_t out[2]) {
    int64_t m0 = ((2LL * a[2])) * (b[1] - b[3]);
    int64_t m1 = (a[0] + a[1] + a[2]) * (- b[1] - b[2]);
    int64_t m2 = ((-2LL * a[0])) * (b[0] - b[2]);
    int64_t m3 = (- a[0] + a[1] - a[2]) * (- b[1] + b[2]);
    out[0] = (- m1 - m2 - m3) / 2LL;
    out[1] = (- m0 - m1 + m3) / 2LL;
}

static inline void winograd_f23_4mult_ref(const int64_t a[3], const int64_t b[4], int64_t out[2]) {
    out[0] = a[0]*b[0] + a[1]*b[1] + a[2]*b[2];
    out[1] = a[0]*b[1] + a[1]*b[2] + a[2]*b[3];
}

static inline void winograd_f33_5mult(const int64_t a[3], const int64_t b[5], int64_t out[3]) {
    int64_t m0 = (a[0]) * ((6LL * b[0]) + (-3LL * b[1]) + (-6LL * b[2]) + (3LL * b[3]));
    int64_t m1 = (a[0] + a[1] + a[2]) * ((6LL * b[1]) + (3LL * b[2]) + (-3LL * b[3]));
    int64_t m2 = (a[0] - a[1] + a[2]) * ((-2LL * b[1]) + (3LL * b[2]) - b[3]);
    int64_t m3 = (a[0] + (2LL * a[1]) + (4LL * a[2])) * (- b[1] + b[3]);
    int64_t m4 = (a[2]) * ((12LL * b[1]) + (-6LL * b[2]) + (-12LL * b[3]) + (6LL * b[4]));
    out[0] = (m0 + m1 + m2 + m3) / 6LL;
    out[1] = (m1 - m2 + (2LL * m3)) / 6LL;
    out[2] = (m1 + m2 + (4LL * m3) + m4) / 6LL;
}

static inline void winograd_f33_5mult_ref(const int64_t a[3], const int64_t b[5], int64_t out[3]) {
    out[0] = a[0]*b[0] + a[1]*b[1] + a[2]*b[2];
    out[1] = a[0]*b[1] + a[1]*b[2] + a[2]*b[3];
    out[2] = a[0]*b[2] + a[1]*b[3] + a[2]*b[4];
}

static inline void rect232_matmul_11mult(const int64_t a[6], const int64_t b[6], int64_t out[4]) {
    int64_t m0 = (a[1] + (2LL * a[4])) * (b[3]);
    int64_t m1 = (a[4]) * (b[3]);
    int64_t m2 = (a[3]) * (b[1] + b[5]);
    int64_t m3 = ((2LL * a[0]) - a[1] + a[2] + (2LL * a[3]) - a[4] - a[5]) * (b[2] - b[3]);
    int64_t m4 = (a[2]) * (b[0] + (2LL * b[2]) + (-2LL * b[3]) + b[4]);
    int64_t m5 = (a[0] - a[2]) * (b[0] + (2LL * b[2]) + (-2LL * b[3]));
    int64_t m6 = (a[2] - a[5]) * (b[2] - b[3] - b[4] + b[5]);
    int64_t m7 = (a[2] - a[3]) * (b[0] + (2LL * b[2]) + (-2LL * b[3]) + b[5]);
    int64_t m8 = (a[2] + (2LL * a[3]) - a[4] - a[5]) * (b[2] - b[3]);
    int64_t m9 = (a[3] - a[5]) * (b[5]);
    int64_t m10 = (a[0] - a[3]) * (b[0] - b[1] + (2LL * b[2]) + (-2LL * b[3]));
    out[0] = m0 + (-2LL * m1) - m3 + m4 + m5 + m8;
    out[1] = m0 + (-2LL * m1) + m2 + m5 + m7 - m10;
    out[2] = m1 + m4 + m6 - m7 - m8 - m9;
    out[3] = m1 + m2 - m9;
}

static inline void rect232_matmul_11mult_ref(const int64_t a[6], const int64_t b[6], int64_t out[4]) {
    out[0] = a[0]*b[0] + a[1]*b[2] + a[2]*b[4];
    out[1] = a[0]*b[1] + a[1]*b[3] + a[2]*b[5];
    out[2] = a[3]*b[0] + a[4]*b[2] + a[5]*b[4];
    out[3] = a[3]*b[1] + a[4]*b[3] + a[5]*b[5];
}

static inline void sym3_matmul_18mult(const int64_t a[6], const int64_t b[6], int64_t out[9]) {
    int64_t m0 = (a[1] - a[2] - a[3] + a[4]) * (b[1] - b[4]);
    int64_t m1 = (a[4]) * (b[3] + b[4]);
    int64_t m2 = (a[1] - a[2]) * (b[1] - b[4]);
    int64_t m3 = (a[0] + (2LL * a[1]) - a[2] + (2LL * a[4]) + (-2LL * a[5])) * (b[1] + b[2]);
    int64_t m4 = (a[4] - a[5]) * (b[1] - b[2] - b[4] + b[5]);
    int64_t m5 = (a[1] - a[3] + a[4]) * (b[1] + b[3] + b[4]);
    int64_t m6 = (a[2] + (-2LL * a[4]) + a[5]) * (b[1] + b[2] - b[4] - b[5]);
    int64_t m7 = (a[0] + (-2LL * a[1]) + a[2] + a[3] - a[4]) * (b[1]);
    int64_t m8 = (a[0] + a[2]) * (b[0] - b[2]);
    int64_t m9 = (a[1] - a[2] + a[3] - a[5]) * (b[1] - b[4]);
    int64_t m10 = (a[1]) * (b[0] - b[2] - b[3] - b[4]);
    int64_t m11 = (a[2]) * (b[0] + b[1] - b[4] - b[5]);
    int64_t m12 = (a[0] + a[1] + a[4] - a[5]) * (b[1] + b[2]);
    int64_t m13 = ((2LL * a[0]) + a[1] + (2LL * a[2]) + a[4]) * (b[1] + b[2]);
    int64_t m14 = (a[4]) * (b[1] + b[2] - b[3] + (-2LL * b[4]) - b[5]);
    int64_t m15 = (a[0] + (-2LL * a[1]) + (2LL * a[2]) + a[3] + (-2LL * a[4]) + a[5]) * (b[1]);
    int64_t m16 = (a[1] - a[2] - a[3] + (2LL * a[4]) - a[5]) * (b[1] + (-2LL * b[4]));
    int64_t m17 = (a[1]) * (b[3] + b[4]);
    out[0] = (-2LL * m0) + m1 - m3 - m4 + m6 + m8 - m11 + (2LL * m12) + m14 - m15 + m16;
    out[1] = (4LL * m0) + (-3LL * m2) + (2LL * m9) + m15 - m16 + m17;
    out[2] = (-6LL * m0) - m1 + (7LL * m2) - m3 + m4 - m6 + (-4LL * m9) + (2LL * m12) - m14 - m15 + m16;
    out[3] = (-4LL * m0) + (4LL * m2) + (2LL * m3) + m7 + (-2LL * m9) + m10 + (-4LL * m12) + m13 - m15 + m16 + m17;
    out[4] = (7LL * m0) + m1 + (-7LL * m2) - m5 + (-2LL * m7) + (4LL * m9) + (2LL * m15) + (-2LL * m16) + m17;
    out[5] = (-3LL * m0) - m1 + (3LL * m2) + (2LL * m3) + m7 + (-2LL * m9) + (-4LL * m12) + m13 - m14 - m15 + m16;
    out[6] = (-2LL * m0) - m1 + (4LL * m2) + m3 + m4 - m6 + m7 + (-2LL * m9) + m11 + (-3LL * m12) + m13 - m14 - m15;
    out[7] = m0 + m1 + (-2LL * m2) - m7 + m9 + m15;
    out[8] = m0 - m1 + (-2LL * m2) + m3 - m4 + m7 + m9 + (-3LL * m12) + m13 - m14 - m15;
}

static inline void sym3_matmul_18mult_ref(const int64_t a[6], const int64_t b[6], int64_t out[9]) {
    out[0] = a[0]*b[0] + a[1]*b[1] + a[2]*b[2];
    out[1] = a[0]*b[1] + a[1]*b[3] + a[2]*b[4];
    out[2] = a[0]*b[2] + a[1]*b[4] + a[2]*b[5];
    out[3] = a[1]*b[0] + a[3]*b[1] + a[4]*b[2];
    out[4] = a[1]*b[1] + a[3]*b[3] + a[4]*b[4];
    out[5] = a[1]*b[2] + a[3]*b[4] + a[4]*b[5];
    out[6] = a[2]*b[0] + a[4]*b[1] + a[5]*b[2];
    out[7] = a[2]*b[1] + a[4]*b[3] + a[5]*b[4];
    out[8] = a[2]*b[2] + a[4]*b[4] + a[5]*b[5];
}

static inline void cl30_21mult(const int64_t a[8], const int64_t b[8], int64_t out[8]) {
    int64_t m0 = ((2LL * a[0])) * ((2LL * b[0]));
    int64_t m1 = ((2LL * a[7])) * ((2LL * b[7]));
    int64_t m2 = ((2LL * a[0]) + (2LL * a[7])) * ((2LL * b[0]) + (2LL * b[7]));
    int64_t m3 = (a[0] + a[1] - a[4] + a[5]) * (b[0] + b[4]);
    int64_t m4 = (a[2] - a[3] + a[6] + a[7]) * (b[3] + b[7]);
    int64_t m5 = (a[0] + a[1] + a[2] - a[3] - a[4] + a[5] + a[6] + a[7]) * (b[0] + b[3] + b[4] + b[7]);
    int64_t m6 = (a[0] + a[4]) * (- b[0] + b[1] + b[4] - b[5]);
    int64_t m7 = (a[3] + a[7]) * (- b[2] + b[3] + b[6] - b[7]);
    int64_t m8 = (a[0] + a[3] + a[4] + a[7]) * (- b[0] + b[1] - b[2] + b[3] + b[4] - b[5] + b[6] - b[7]);
    int64_t m9 = (a[0] - a[4]) * (- b[0] + b[1] - b[4] + b[5]);
    int64_t m10 = (- a[3] + a[7]) * (b[2] - b[3] + b[6] - b[7]);
    int64_t m11 = (a[0] - a[3] - a[4] + a[7]) * (- b[0] + b[1] + b[2] - b[3] - b[4] + b[5] + b[6] - b[7]);
    int64_t m12 = (a[0] + a[1] + a[4] - a[5]) * (b[0] - b[4]);
    int64_t m13 = (- a[2] + a[3] + a[6] + a[7]) * (- b[3] + b[7]);
    int64_t m14 = (a[0] + a[1] - a[2] + a[3] + a[4] - a[5] + a[6] + a[7]) * (b[0] - b[3] - b[4] + b[7]);
    int64_t m15 = (- a[0] + a[1] - a[4] + a[5]) * (b[0] + b[1] + b[4] - b[5]);
    int64_t m16 = (a[2] - a[3] + a[6] - a[7]) * (- b[2] + b[3] + b[6] + b[7]);
    int64_t m17 = (- a[0] + a[1] + a[2] - a[3] - a[4] + a[5] + a[6] - a[7]) * (b[0] + b[1] - b[2] + b[3] + b[4] - b[5] + b[6] + b[7]);
    int64_t m18 = (- a[0] + a[1] + a[4] - a[5]) * (b[0] + b[1] - b[4] + b[5]);
    int64_t m19 = (- a[2] + a[3] + a[6] - a[7]) * (b[2] - b[3] + b[6] + b[7]);
    int64_t m20 = (- a[0] + a[1] - a[2] + a[3] + a[4] - a[5] + a[6] - a[7]) * (b[0] + b[1] + b[2] - b[3] - b[4] + b[5] + b[6] + b[7]);
    out[0] = ((2LL * m0) + (-2LL * m1) - m3 + m4 + m6 - m7 + m9 - m10 - m12 + m13 + m15 - m16 + m18 - m19) / 2LL;
    out[1] = (m3 - m4 + m6 - m7 + m9 - m10 + m12 - m13) / 2LL;
    out[2] = (- m3 - m4 + m5 + m6 + m7 - m8 - m9 - m10 + m11 + m12 + m13 - m14) / 2LL;
    out[3] = (- m3 - m4 + m5 + m6 + m7 - m8 - m9 - m10 + m11 + m12 + m13 - m14 + m15 + m16 - m17 - m18 - m19 + m20) / 2LL;
    out[4] = (m3 - m4 - m6 + m7 + m9 - m10 - m12 + m13 - m15 + m16 + m18 - m19) / 2LL;
    out[5] = (m3 - m4 - m6 + m7 + m9 - m10 - m12 + m13) / 2LL;
    out[6] = (- m3 - m4 + m5 - m6 - m7 + m8 - m9 - m10 + m11 - m12 - m13 + m14) / 2LL;
    out[7] = ((-2LL * m0) + (-2LL * m1) + (2LL * m2) + m3 + m4 - m5 - m6 - m7 + m8 - m9 - m10 + m11 + m12 + m13 - m14 - m15 - m16 + m17 - m18 - m19 + m20) / 2LL;
}

static inline void cl30_21mult_ref(const int64_t a[8], const int64_t b[8], int64_t out[8]) {
    out[0] = a[0]*b[0] + a[1]*b[1] + a[2]*b[2] - a[3]*b[3] + a[4]*b[4] - a[5]*b[5] - a[6]*b[6] - a[7]*b[7];
    out[1] = a[0]*b[1] + a[1]*b[0] - a[2]*b[3] + a[3]*b[2] - a[4]*b[5] + a[5]*b[4] - a[6]*b[7] - a[7]*b[6];
    out[2] = a[0]*b[2] + a[1]*b[3] + a[2]*b[0] - a[3]*b[1] - a[4]*b[6] + a[5]*b[7] + a[6]*b[4] + a[7]*b[5];
    out[3] = a[0]*b[3] + a[1]*b[2] - a[2]*b[1] + a[3]*b[0] + a[4]*b[7] - a[5]*b[6] + a[6]*b[5] + a[7]*b[4];
    out[4] = a[0]*b[4] + a[1]*b[5] + a[2]*b[6] - a[3]*b[7] + a[4]*b[0] - a[5]*b[1] - a[6]*b[2] - a[7]*b[3];
    out[5] = a[0]*b[5] + a[1]*b[4] - a[2]*b[7] + a[3]*b[6] - a[4]*b[1] + a[5]*b[0] - a[6]*b[3] - a[7]*b[2];
    out[6] = a[0]*b[6] + a[1]*b[7] + a[2]*b[4] - a[3]*b[5] - a[4]*b[2] + a[5]*b[3] + a[6]*b[0] + a[7]*b[1];
    out[7] = a[0]*b[7] + a[1]*b[6] - a[2]*b[5] + a[3]*b[4] + a[4]*b[3] - a[5]*b[2] + a[6]*b[1] + a[7]*b[0];
}

static inline void dual_quat_24mult(const int64_t a[8], const int64_t b[8], int64_t out[8]) {
    int64_t m0 = (- a[0] + a[1]) * (- b[1] + b[2]);
    int64_t m1 = (a[0] + a[1]) * (b[0] - b[3]);
    int64_t m2 = (- a[2] + a[3]) * (b[1] + b[2]);
    int64_t m3 = (- a[1] + a[2]) * (b[0] + b[1]);
    int64_t m4 = (a[2] + a[3]) * (b[0] + b[3]);
    int64_t m5 = (- a[1] - a[2]) * (b[2] - b[3]);
    int64_t m6 = (a[0] - a[3]) * (- b[2] - b[3]);
    int64_t m7 = (a[0] + a[3]) * (- b[0] + b[1]);
    int64_t m8 = (- a[0] + a[1] - a[4] + a[5]) * (- b[1] + b[2] - b[5] + b[6]);
    int64_t m9 = (a[0] + a[1] + a[4] + a[5]) * (b[0] - b[3] + b[4] - b[7]);
    int64_t m10 = (- a[2] + a[3] - a[6] + a[7]) * (b[1] + b[2] + b[5] + b[6]);
    int64_t m11 = (- a[1] + a[2] - a[5] + a[6]) * (b[0] + b[1] + b[4] + b[5]);
    int64_t m12 = (a[2] + a[3] + a[6] + a[7]) * (b[0] + b[3] + b[4] + b[7]);
    int64_t m13 = (- a[1] - a[2] - a[5] - a[6]) * (b[2] - b[3] + b[6] - b[7]);
    int64_t m14 = (a[0] - a[3] + a[4] - a[7]) * (- b[2] - b[3] - b[6] - b[7]);
    int64_t m15 = (a[0] + a[3] + a[4] + a[7]) * (- b[0] + b[1] - b[4] + b[5]);
    int64_t m16 = (- a[4] + a[5]) * (- b[5] + b[6]);
    int64_t m17 = (a[4] + a[5]) * (b[4] - b[7]);
    int64_t m18 = (- a[6] + a[7]) * (b[5] + b[6]);
    int64_t m19 = (- a[5] + a[6]) * (b[4] + b[5]);
    int64_t m20 = (a[6] + a[7]) * (b[4] + b[7]);
    int64_t m21 = (- a[5] - a[6]) * (b[6] - b[7]);
    int64_t m22 = (a[4] - a[7]) * (- b[6] - b[7]);
    int64_t m23 = (a[4] + a[7]) * (- b[4] + b[5]);
    out[0] = (m0 + m1 + m2 + m3 - m4 + m5 - m6 - m7) / 2LL;
    out[1] = (m0 + m1 - m2 - m3 + m4 + m5 - m6 + m7) / 2LL;
    out[2] = (- m0 + m1 + m2 + m3 + m4 - m5 - m6 + m7) / 2LL;
    out[3] = (m0 - m1 + m2 - m3 + m4 - m5 - m6 - m7) / 2LL;
    out[4] = (- m0 - m1 - m2 - m3 + m4 - m5 + m6 + m7 + m8 + m9 + m10 + m11 - m12 + m13 - m14 - m15 - m16 - m17 - m18 - m19 + m20 - m21 + m22 + m23) / 2LL;
    out[5] = (- m0 - m1 + m2 + m3 - m4 - m5 + m6 - m7 + m8 + m9 - m10 - m11 + m12 + m13 - m14 + m15 - m16 - m17 + m18 + m19 - m20 - m21 + m22 - m23) / 2LL;
    out[6] = (m0 - m1 - m2 - m3 - m4 + m5 + m6 - m7 - m8 + m9 + m10 + m11 + m12 - m13 - m14 + m15 + m16 - m17 - m18 - m19 - m20 + m21 + m22 - m23) / 2LL;
    out[7] = (- m0 + m1 - m2 + m3 - m4 + m5 + m6 + m7 + m8 - m9 + m10 - m11 + m12 - m13 - m14 - m15 - m16 + m17 - m18 + m19 - m20 + m21 + m22 + m23) / 2LL;
}

static inline void dual_quat_24mult_ref(const int64_t a[8], const int64_t b[8], int64_t out[8]) {
    out[0] = a[0]*b[0] - a[1]*b[1] - a[2]*b[2] - a[3]*b[3];
    out[1] = a[0]*b[1] + a[1]*b[0] + a[2]*b[3] - a[3]*b[2];
    out[2] = a[0]*b[2] - a[1]*b[3] + a[2]*b[0] + a[3]*b[1];
    out[3] = a[0]*b[3] + a[1]*b[2] - a[2]*b[1] + a[3]*b[0];
    out[4] = a[0]*b[4] - a[1]*b[5] - a[2]*b[6] - a[3]*b[7] + a[4]*b[0] - a[5]*b[1] - a[6]*b[2] - a[7]*b[3];
    out[5] = a[0]*b[5] + a[1]*b[4] + a[2]*b[7] - a[3]*b[6] + a[4]*b[1] + a[5]*b[0] + a[6]*b[3] - a[7]*b[2];
    out[6] = a[0]*b[6] - a[1]*b[7] + a[2]*b[4] + a[3]*b[5] + a[4]*b[2] - a[5]*b[3] + a[6]*b[0] + a[7]*b[1];
    out[7] = a[0]*b[7] + a[1]*b[6] - a[2]*b[5] + a[3]*b[4] + a[4]*b[3] + a[5]*b[2] - a[6]*b[1] + a[7]*b[0];
}


static inline void cmat2_21mult(const int64_t a[8], const int64_t b[8], int64_t out[8]) {
    int64_t m0 = (a[0] + a[6]) * (b[0] + b[6]);
    int64_t m1 = (a[1] + a[7]) * (b[1] + b[7]);
    int64_t m2 = (a[0] + a[1] + a[6] + a[7]) * (b[0] + b[1] + b[6] + b[7]);
    int64_t m3 = (a[4] + a[6]) * (b[0]);
    int64_t m4 = (a[5] + a[7]) * (b[1]);
    int64_t m5 = (a[4] + a[5] + a[6] + a[7]) * (b[0] + b[1]);
    int64_t m6 = (a[0]) * (b[2] - b[6]);
    int64_t m7 = (a[1]) * (b[3] - b[7]);
    int64_t m8 = (a[0] + a[1]) * (b[2] + b[3] - b[6] - b[7]);
    int64_t m9 = (a[6]) * (- b[0] + b[4]);
    int64_t m10 = (a[7]) * (- b[1] + b[5]);
    int64_t m11 = (a[6] + a[7]) * (- b[0] - b[1] + b[4] + b[5]);
    int64_t m12 = (a[0] + a[2]) * (b[6]);
    int64_t m13 = (a[1] + a[3]) * (b[7]);
    int64_t m14 = (a[0] + a[1] + a[2] + a[3]) * (b[6] + b[7]);
    int64_t m15 = (- a[0] + a[4]) * (b[0] + b[2]);
    int64_t m16 = (- a[1] + a[5]) * (b[1] + b[3]);
    int64_t m17 = (- a[0] - a[1] + a[4] + a[5]) * (b[0] + b[1] + b[2] + b[3]);
    int64_t m18 = (a[2] - a[6]) * (b[4] + b[6]);
    int64_t m19 = (a[3] - a[7]) * (b[5] + b[7]);
    int64_t m20 = (a[2] + a[3] - a[6] - a[7]) * (b[4] + b[5] + b[6] + b[7]);
    out[0] = m0 - m1 + m9 - m10 - m12 + m13 + m18 - m19;
    out[1] = - m0 - m1 + m2 - m9 - m10 + m11 + m12 + m13 - m14 - m18 - m19 + m20;
    out[2] = m6 - m7 + m12 - m13;
    out[3] = - m6 - m7 + m8 - m12 - m13 + m14;
    out[4] = m3 - m4 + m9 - m10;
    out[5] = - m3 - m4 + m5 - m9 - m10 + m11;
    out[6] = m0 - m1 - m3 + m4 + m6 - m7 + m15 - m16;
    out[7] = - m0 - m1 + m2 + m3 + m4 - m5 - m6 - m7 + m8 - m15 - m16 + m17;
}

static inline void cmat2_21mult_ref(const int64_t a[8], const int64_t b[8], int64_t out[8]) {
    out[0] = a[0]*b[0] - a[1]*b[1] + a[2]*b[4] - a[3]*b[5];
    out[1] = a[0]*b[1] + a[1]*b[0] + a[2]*b[5] + a[3]*b[4];
    out[2] = a[0]*b[2] - a[1]*b[3] + a[2]*b[6] - a[3]*b[7];
    out[3] = a[0]*b[3] + a[1]*b[2] + a[2]*b[7] + a[3]*b[6];
    out[4] = a[4]*b[0] - a[5]*b[1] + a[6]*b[4] - a[7]*b[5];
    out[5] = a[4]*b[1] + a[5]*b[0] + a[6]*b[5] + a[7]*b[4];
    out[6] = a[4]*b[2] - a[5]*b[3] + a[6]*b[6] - a[7]*b[7];
    out[7] = a[4]*b[3] + a[5]*b[2] + a[6]*b[7] + a[7]*b[6];
}

static inline void quat_8mult(const int64_t a[4], const int64_t b[4], int64_t out[4]) {
    int64_t m0 = (- a[0] + a[1]) * (- b[1] + b[2]);
    int64_t m1 = (a[0] + a[1]) * (b[0] - b[3]);
    int64_t m2 = (- a[2] + a[3]) * (b[1] + b[2]);
    int64_t m3 = (- a[1] + a[2]) * (b[0] + b[1]);
    int64_t m4 = (a[2] + a[3]) * (b[0] + b[3]);
    int64_t m5 = (- a[1] - a[2]) * (b[2] - b[3]);
    int64_t m6 = (a[0] - a[3]) * (- b[2] - b[3]);
    int64_t m7 = (a[0] + a[3]) * (- b[0] + b[1]);
    out[0] = (m0 + m1 + m2 + m3 - m4 + m5 - m6 - m7) / 2LL;
    out[1] = (m0 + m1 - m2 - m3 + m4 + m5 - m6 + m7) / 2LL;
    out[2] = (- m0 + m1 + m2 + m3 + m4 - m5 - m6 + m7) / 2LL;
    out[3] = (m0 - m1 + m2 - m3 + m4 - m5 - m6 - m7) / 2LL;
}

static inline void quat_8mult_ref(const int64_t a[4], const int64_t b[4], int64_t out[4]) {
    out[0] = a[0]*b[0] - a[1]*b[1] - a[2]*b[2] - a[3]*b[3];
    out[1] = a[0]*b[1] + a[1]*b[0] + a[2]*b[3] - a[3]*b[2];
    out[2] = a[0]*b[2] - a[1]*b[3] + a[2]*b[0] + a[3]*b[1];
    out[3] = a[0]*b[3] + a[1]*b[2] - a[2]*b[1] + a[3]*b[0];
}

static inline void sym4_matmul_44mult(const int64_t a[10], const int64_t b[10], int64_t out[16]) {
    int64_t m0 = (a[0] + (-2LL * a[1]) + a[4] + a[7] + (-2LL * a[8]) + a[9]) * (b[1] + b[8]);
    int64_t m1 = (a[1] + a[8]) * (b[0] + (3LL * b[1]) + (2LL * b[4]) + b[7] + (3LL * b[8]) + (2LL * b[9]));
    int64_t m2 = (a[1] - a[4] + a[8] - a[9]) * (b[1] + (2LL * b[4]) + b[8] + (2LL * b[9]));
    int64_t m3 = (a[1] - a[4] + a[8] - a[9]) * (b[4] + b[9]);
    int64_t m4 = (a[1] + a[8]) * (b[1] + b[4] + b[8] + b[9]);
    int64_t m5 = (a[0] + a[7]) * (b[0] + b[1] + b[7] + b[8]);
    int64_t m6 = (a[2] + a[3] + a[7] + a[8]) * (b[0] + b[1]);
    int64_t m7 = (a[2] + a[3] - a[5] - a[6] + a[7] - a[9]) * (b[1]);
    int64_t m8 = (a[5] + (2LL * a[6]) + a[8] + (2LL * a[9])) * (b[1] + b[4]);
    int64_t m9 = (a[2] + a[7]) * (b[0] + b[1]);
    int64_t m10 = (a[5] + a[6] + a[8] + a[9]) * (b[1] + b[4]);
    int64_t m11 = (a[2] - a[5] + a[7] - a[8]) * (b[1]);
    int64_t m12 = (a[0] + a[1]) * (b[3] - b[8]);
    int64_t m13 = (a[1] + a[4]) * (b[6] - b[9]);
    int64_t m14 = (a[1]) * (b[2] - b[3] - b[5] + b[6] - b[7] + (2LL * b[8]) - b[9]);
    int64_t m15 = (a[1] + a[4]) * (b[5] - b[6] - b[8] + b[9]);
    int64_t m16 = (a[0] + a[1]) * (b[2] + b[3] - b[7] - b[8]);
    int64_t m17 = (a[1]) * (b[2] - b[5] - b[7] + b[8]);
    int64_t m18 = (a[7] + a[8]) * (- b[1] + b[5]);
    int64_t m19 = (a[8] + a[9]) * (- b[4] + b[6]);
    int64_t m20 = (a[8]) * (- b[0] + (2LL * b[1]) + b[2] - b[3] - b[4] - b[5] + b[6]);
    int64_t m21 = (a[8] + a[9]) * (- b[1] + b[3] + b[4] - b[6]);
    int64_t m22 = (a[7] + a[8]) * (- b[0] - b[1] + b[2] + b[5]);
    int64_t m23 = (a[8]) * (- b[0] + b[1] + b[2] - b[3]);
    int64_t m24 = (a[0] + a[1] + a[2] + a[5]) * (b[7] + b[8]);
    int64_t m25 = (a[0] + a[2] - a[3] - a[4] + a[5] - a[6]) * (b[8]);
    int64_t m26 = (a[1] + a[3] + (2LL * a[4]) + (2LL * a[6])) * (b[8] + b[9]);
    int64_t m27 = (a[0] + a[2]) * (b[7] + b[8]);
    int64_t m28 = (a[1] + a[3] + a[4] + a[6]) * (b[8] + b[9]);
    int64_t m29 = (a[0] - a[1] + a[2] - a[3]) * (b[8]);
    int64_t m30 = (- a[0] + a[2] - a[4] + a[6]) * (b[0] + b[2] + b[4] + b[6]);
    int64_t m31 = (- a[1] + a[3] - a[4] + a[6]) * (b[0] + b[2]);
    int64_t m32 = (- a[0] + a[2]) * (b[1] + b[3] - b[4] - b[6]);
    int64_t m33 = (- a[4] + a[6]) * (- b[0] + b[1] - b[2] + b[5]);
    int64_t m34 = (- a[0] - a[1] + a[2] + a[5]) * (b[4] + b[6]);
    int64_t m35 = (a[0] - a[1] - a[2] + a[3]) * (b[0] + b[1] + b[2] + b[3]);
    int64_t m36 = (- a[1] + a[4] + a[5] - a[6]) * (b[1] + b[4] + b[5] + b[6]);
    int64_t m37 = (a[2] + a[6] - a[7] - a[9]) * (b[2] + b[6] + b[7] + b[9]);
    int64_t m38 = (a[5] + a[6] - a[8] - a[9]) * (b[2] + b[7]);
    int64_t m39 = (a[2] - a[7]) * (b[5] - b[6] + b[8] - b[9]);
    int64_t m40 = (a[6] - a[9]) * (- b[2] + b[3] - b[7] + b[8]);
    int64_t m41 = (a[2] + a[3] - a[7] - a[8]) * (b[6] + b[9]);
    int64_t m42 = (- a[2] + a[5] + a[7] - a[8]) * (b[2] + b[5] + b[7] + b[8]);
    int64_t m43 = (a[3] - a[6] - a[8] + a[9]) * (b[3] + b[6] + b[8] + b[9]);
    out[0] = - m0 - m2 + (2LL * m3) + m5 - m18 + m22 - m23 - m27 + m29 + m37 + m40 - m41 + m43;
    out[1] = m0 + m2 + (-2LL * m3) + m4 + m18 + m20 - m23 + m26 + (-2LL * m28) - m29 + m39 + m41;
    out[2] = - m12 + m16 - m17 + m27 - m29;
    out[3] = m12 + m14 - m17 - m26 + (2LL * m28) + m29;
    out[4] = m1 - m2 + (2LL * m3) + (-2LL * m4) + m19 + m21 + m23 - m24 + m25 + m27 - m29 + m38 + m40;
    out[5] = - m3 + m4 + m19 - m20 + m23 - m25 - m26 + m28 + m29 + m37 - m38 + m39 + m42;
    out[6] = m13 + m15 + m17 + m24 - m25 - m27 + m29;
    out[7] = m13 - m14 + m17 + m25 + m26 - m28 - m29;
    out[8] = m9 - m11 - m18 + m22 - m23;
    out[9] = - m8 + (2LL * m10) + m11 + m18 + m20 - m23;
    out[10] = - m0 - m2 + (2LL * m3) + m5 - m9 + m11 - m12 + m16 - m17 + m30 + m33 - m34 + m36;
    out[11] = m0 + m2 + (-2LL * m3) + m4 + m8 + (-2LL * m10) - m11 + m12 + m14 - m17 + m32 + m34;
    out[12] = m6 - m7 - m9 + m11 + m19 + m21 + m23;
    out[13] = m7 + m8 - m10 - m11 + m19 - m20 + m23;
    out[14] = m1 - m2 + (2LL * m3) + (-2LL * m4) - m6 + m7 + m9 - m11 + m13 + m15 + m17 + m31 + m33;
    out[15] = - m3 + m4 - m7 - m8 + m10 + m11 + m13 - m14 + m17 + m30 - m31 + m32 + m35;
}

static inline void sym4_matmul_44mult_ref(const int64_t a[10], const int64_t b[10], int64_t out[16]) {
    out[0] = a[0]*b[0] + a[1]*b[1] + a[2]*b[2] + a[3]*b[3];
    out[1] = a[0]*b[1] + a[1]*b[4] + a[2]*b[5] + a[3]*b[6];
    out[2] = a[0]*b[2] + a[1]*b[5] + a[2]*b[7] + a[3]*b[8];
    out[3] = a[0]*b[3] + a[1]*b[6] + a[2]*b[8] + a[3]*b[9];
    out[4] = a[1]*b[0] + a[4]*b[1] + a[5]*b[2] + a[6]*b[3];
    out[5] = a[1]*b[1] + a[4]*b[4] + a[5]*b[5] + a[6]*b[6];
    out[6] = a[1]*b[2] + a[4]*b[5] + a[5]*b[7] + a[6]*b[8];
    out[7] = a[1]*b[3] + a[4]*b[6] + a[5]*b[8] + a[6]*b[9];
    out[8] = a[2]*b[0] + a[5]*b[1] + a[7]*b[2] + a[8]*b[3];
    out[9] = a[2]*b[1] + a[5]*b[4] + a[7]*b[5] + a[8]*b[6];
    out[10] = a[2]*b[2] + a[5]*b[5] + a[7]*b[7] + a[8]*b[8];
    out[11] = a[2]*b[3] + a[5]*b[6] + a[7]*b[8] + a[8]*b[9];
    out[12] = a[3]*b[0] + a[6]*b[1] + a[8]*b[2] + a[9]*b[3];
    out[13] = a[3]*b[1] + a[6]*b[4] + a[8]*b[5] + a[9]*b[6];
    out[14] = a[3]*b[2] + a[6]*b[5] + a[8]*b[7] + a[9]*b[8];
    out[15] = a[3]*b[3] + a[6]*b[6] + a[8]*b[8] + a[9]*b[9];
}

static inline void mat333_23mult(const int64_t a[9], const int64_t b[9], int64_t out[9]) {
    int64_t m0 = (a[0] + a[1] + a[2] - a[3] - a[4] - a[7] - a[8]) * (b[4]);
    int64_t m1 = (a[0] - a[3]) * (- b[1] + b[4]);
    int64_t m2 = (a[4]) * (- b[0] + b[1] + b[3] - b[4] - b[5] - b[6] + b[8]);
    int64_t m3 = (- a[0] + a[3] + a[4]) * (b[0] - b[1] + b[4]);
    int64_t m4 = (a[3] + a[4]) * (- b[0] + b[1]);
    int64_t m5 = (a[0]) * (b[0]);
    int64_t m6 = (- a[0] + a[6] + a[7]) * (b[0] - b[2] + b[5]);
    int64_t m7 = (- a[0] + a[6]) * (b[2] - b[5]);
    int64_t m8 = (a[6] + a[7]) * (- b[0] + b[2]);
    int64_t m9 = (a[0] + a[1] + a[2] - a[4] - a[5] - a[6] - a[7]) * (b[5]);
    int64_t m10 = (a[7]) * (- b[0] + b[2] + b[3] - b[4] - b[5] - b[6] + b[7]);
    int64_t m11 = (- a[2] + a[7] + a[8]) * (b[4] + b[6] - b[7]);
    int64_t m12 = (a[2] - a[8]) * (b[4] - b[7]);
    int64_t m13 = (a[2]) * (b[6]);
    int64_t m14 = (a[7] + a[8]) * (- b[6] + b[7]);
    int64_t m15 = (- a[2] + a[4] + a[5]) * (b[5] + b[6] - b[8]);
    int64_t m16 = (- a[2] + a[5]) * (- b[5] + b[8]);
    int64_t m17 = (a[4] + a[5]) * (- b[6] + b[8]);
    int64_t m18 = (a[1]) * (b[3]);
    int64_t m19 = (a[5]) * (b[7]);
    int64_t m20 = (a[3]) * (b[2]);
    int64_t m21 = (a[6]) * (b[1]);
    int64_t m22 = (a[8]) * (b[8]);
    out[0] = m5 + m13 + m18;
    out[1] = m0 + m3 + m4 + m5 + m11 + m13 + m14;
    out[2] = m5 + m6 + m8 + m9 + m13 + m15 + m17;
    out[3] = m1 + m2 + m3 + m5 + m13 + m15 + m16;
    out[4] = m1 + m3 + m4 + m5 + m19;
    out[5] = m13 + m15 + m16 + m17 + m20;
    out[6] = m5 + m6 + m7 + m10 + m11 + m12 + m13;
    out[7] = m11 + m12 + m13 + m14 + m21;
    out[8] = m5 + m6 + m7 + m8 + m22;
}

static inline void mat333_23mult_ref(const int64_t a[9], const int64_t b[9], int64_t out[9]) {
    out[0] = a[0]*b[0] + a[1]*b[3] + a[2]*b[6];
    out[1] = a[0]*b[1] + a[1]*b[4] + a[2]*b[7];
    out[2] = a[0]*b[2] + a[1]*b[5] + a[2]*b[8];
    out[3] = a[3]*b[0] + a[4]*b[3] + a[5]*b[6];
    out[4] = a[3]*b[1] + a[4]*b[4] + a[5]*b[7];
    out[5] = a[3]*b[2] + a[4]*b[5] + a[5]*b[8];
    out[6] = a[6]*b[0] + a[7]*b[3] + a[8]*b[6];
    out[7] = a[6]*b[1] + a[7]*b[4] + a[8]*b[7];
    out[8] = a[6]*b[2] + a[7]*b[5] + a[8]*b[8];
}

#endif
