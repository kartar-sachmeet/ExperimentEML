/* Generated for the certified boxes and binary64 contract in README.md.
 * Status: 0 in-box, -1 null/nonfinite/rounding-mode (outputs untouched), 1 out of box.
 * Status 1 leaves outputs untouched unless built with -DSF_STRICT_BOX=0. */
#ifndef SF_STRICT_BOX
#define SF_STRICT_BOX 1
#endif
#include <stdint.h>
#include <string.h>
#ifndef EML_SAFETY_KERNELS_H
#define EML_SAFETY_KERNELS_H
#include <math.h>
#include <float.h>
#include <fenv.h>
#if FLT_RADIX != 2 || DBL_MANT_DIG != 53 || DBL_MAX_EXP != 1024 || FLT_EVAL_METHOD != 0
#error Unsupported floating-point format
#endif
#ifdef __FAST_MATH__
#error Unsafe fast-math mode
#endif
/* Compare IEEE binary64 encodings without consuming subnormals as FP operands.
 * Reverse negative magnitudes and give both signed zeros the same key. */
typedef char sf_binary64_size[sizeof(double)==sizeof(uint64_t) ? 1 : -1];
static inline uint64_t sf_key(const double *p) {
    uint64_t bits;
    memcpy(&bits, p, sizeof bits);
    const uint64_t sign=UINT64_C(1)<<63;
    return bits & sign ? sign-(bits^sign) : sign+bits;
}
static inline double sf_exp(double x) {
    double y=1.0;
    for (int k=20;k>0;--k) y=1.0+(x*y)/(double)k;
    return y;
}
static inline double sf_log(double x) {
    double t=x-1.0, y=0.0;
    for (int k=32;k>0;--k) y=(k%2 ? 1.0 : -1.0)/(double)k+t*y;
    return t*y;
}

static inline int sf_oncology(const double *in, double *out) {
    if (!in || !out || fegetround()!=FE_TONEAREST) return -1;
    int clamped=0;
    if (!isfinite(in[0])) return -1;
    if (!isfinite(in[1])) return -1;
    if (!isfinite(in[2])) return -1;
    double x0=in[0];
    const double lo0=0x1.0000000000000p-3, hi0=0x1.0000000000000p-2;
    const uint64_t k0=sf_key(&in[0]);
    if (k0<sf_key(&lo0) || k0>sf_key(&hi0)) {
#if SF_STRICT_BOX
        return 1;
#else
        x0=k0<sf_key(&lo0) ? lo0 : hi0;
        clamped=1;
#endif
    }
    (void)x0;
    double x1=in[1];
    const double lo1=0x1.0000000000000p-1, hi1=0x1.0000000000000p+0;
    const uint64_t k1=sf_key(&in[1]);
    if (k1<sf_key(&lo1) || k1>sf_key(&hi1)) {
#if SF_STRICT_BOX
        return 1;
#else
        x1=k1<sf_key(&lo1) ? lo1 : hi1;
        clamped=1;
#endif
    }
    (void)x1;
    double x2=in[2];
    const double lo2=0x1.0000000000000p+0, hi2=0x1.0000000000000p+1;
    const uint64_t k2=sf_key(&in[2]);
    if (k2<sf_key(&lo2) || k2>sf_key(&hi2)) {
#if SF_STRICT_BOX
        return 1;
#else
        x2=k2<sf_key(&lo2) ? lo2 : hi2;
        clamped=1;
#endif
    }
    (void)x2;
    const double w0=x1;
    const double w1=1.0;
    const double w2=x0;
    const double w3=-w2;
    const double w4=sf_exp(w3);
    const double w5=w1-w4;
    const double w6=w0*w5;
    const double w7=0x1.0000000000000p+2;
    const double w8=w2/w7;
    const double w9=-w8;
    const double w10=sf_exp(w9);
    const double w11=w6*w10;
    const double w12=x2;
    const double w13=w12*w11;
    const double w14=0x1.0000000000000p+1;
    const double w15=w11/w14;
    const double w16=w1+w15;
    const double w17=w13*w16;
    const double w18=w1-w17;
    const double w19=sf_exp(w18);
    const double w20=w1+w19;
    const double w21=w1/w20;
    out[0]=w11;
    out[1]=w17;
    out[2]=w21;
    return clamped;
}
static inline int sf_vde(const double *in, double *out) {
    if (!in || !out || fegetround()!=FE_TONEAREST) return -1;
    int clamped=0;
    if (!isfinite(in[0])) return -1;
    if (!isfinite(in[1])) return -1;
    double x0=in[0];
    const double lo0=-0x1.0000000000000p-2, hi0=0x1.0000000000000p-2;
    const uint64_t k0=sf_key(&in[0]);
    if (k0<sf_key(&lo0) || k0>sf_key(&hi0)) {
#if SF_STRICT_BOX
        return 1;
#else
        x0=k0<sf_key(&lo0) ? lo0 : hi0;
        clamped=1;
#endif
    }
    (void)x0;
    double x1=in[1];
    const double lo1=-0x1.0000000000000p-2, hi1=0x1.0000000000000p-2;
    const uint64_t k1=sf_key(&in[1]);
    if (k1<sf_key(&lo1) || k1>sf_key(&hi1)) {
#if SF_STRICT_BOX
        return 1;
#else
        x1=k1<sf_key(&lo1) ? lo1 : hi1;
        clamped=1;
#endif
    }
    (void)x1;
    const double w0=x0;
    const double w1=1.0;
    const double w2=w0*w0;
    const double w3=w1+w2;
    const double w4=w0/w3;
    const double w5=x1;
    const double w6=w5*w5;
    const double w7=w1+w6;
    const double w8=w5/w7;
    const double w9=w4+w8;
    const double w10=-w9;
    out[0]=w10;
    return clamped;
}
static inline int sf_descent(const double *in, double *out) {
    if (!in || !out || fegetround()!=FE_TONEAREST) return -1;
    int clamped=0;
    if (!isfinite(in[0])) return -1;
    if (!isfinite(in[1])) return -1;
    if (!isfinite(in[2])) return -1;
    double x0=in[0];
    const double lo0=0x1.0000000000000p-1, hi0=0x1.0000000000000p+0;
    const uint64_t k0=sf_key(&in[0]);
    if (k0<sf_key(&lo0) || k0>sf_key(&hi0)) {
#if SF_STRICT_BOX
        return 1;
#else
        x0=k0<sf_key(&lo0) ? lo0 : hi0;
        clamped=1;
#endif
    }
    (void)x0;
    double x1=in[1];
    const double lo1=-0x1.0000000000000p-2, hi1=0x0.0p+0;
    const uint64_t k1=sf_key(&in[1]);
    if (k1<sf_key(&lo1) || k1>sf_key(&hi1)) {
#if SF_STRICT_BOX
        return 1;
#else
        x1=k1<sf_key(&lo1) ? lo1 : hi1;
        clamped=1;
#endif
    }
    (void)x1;
    double x2=in[2];
    const double lo2=0x1.0000000000000p+0, hi2=0x1.4000000000000p+0;
    const uint64_t k2=sf_key(&in[2]);
    if (k2<sf_key(&lo2) || k2>sf_key(&hi2)) {
#if SF_STRICT_BOX
        return 1;
#else
        x2=k2<sf_key(&lo2) ? lo2 : hi2;
        clamped=1;
#endif
    }
    (void)x2;
    const double w0=x2;
    const double w1=1.0;
    const double w2=0x1.0000000000000p+4;
    const double w3=w1/w2;
    const double w4=w0-w3;
    const double w5=w0/w4;
    const double w6=sf_log(w5);
    const double w7=x1;
    const double w8=w7+w6;
    const double w9=0x1.0000000000000p+5;
    const double w10=w1/w9;
    const double w11=w8-w10;
    const double w12=x0;
    const double w13=0x1.0000000000000p+2;
    const double w14=w11/w13;
    const double w15=w12+w14;
    out[0]=w4;
    out[1]=w6;
    out[2]=w11;
    out[3]=w15;
    return clamped;
}
#endif
