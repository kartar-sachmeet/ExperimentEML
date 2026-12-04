/* Auto-generated Certified Fast ML, DSP & QSVT Kernels (eml-certify / 256-bit Arb Interval) */
#ifndef EML_CERTIFIED_ACTIVATIONS_H
#define EML_CERTIFIED_ACTIVATIONS_H
#include <math.h>

/* Certified sup_[-6,6] |tanh_gelu - erf_gelu| <= 4.802674e-04 */
static inline double eml_tanh_gelu(double x) {
    const double k = 0.79788456080286535588;
    return 0.5 * x * (1.0 + tanh(k * (x + 0.044715 * x * x * x)));
}

/* Certified sup_[-2,2] |pade33_tanh - tanh| <= 1.035748e-02 */
static inline double eml_pade33_tanh(double x) {
    double x2 = x * x;
    return x * (15.0 + x2) / (15.0 + 6.0 * x2);
}

/* Certified sup_[0,1] |P6 - exp(2.5*(x-1))| <= 1.378520e-02, max_ub=0.986233 <= 1.0 */
static inline double eml_qsvt_softmax_p6(double x) {
    return ((((((23.0/397.0)*x - 33.0/452.0)*x + 58.0/241.0)*x + 0.2)*x + 126.0/445.0)*x + 92.0/463.0)*x + 13.0/165.0;
}

/* Certified sup_[-4,4] |fast_rational_sigmoid - sigmoid| <= 5.180869e-03 */
static inline double eml_fast_rational_sigmoid(double x) {
    double x2 = x * x;
    return 0.5 + 0.5 * (x * (15.0 + 0.25 * x2) / (30.0 + 3.0 * x2));
}

/* Certified sup_[-4,4] |fast_rational_silu - silu| <= 2.074653e-02 */
static inline double eml_fast_rational_silu(double x) {
    return x * eml_fast_rational_sigmoid(x);
}

/* Certified sup_[-1,1] |pade33_exp - exp| <= 2.837165e-05 */
static inline double eml_pade33_exp(double x) {
    double x2 = x * x, x3 = x2 * x;
    return (120.0 + 60.0*x + 12.0*x2 + x3) / (120.0 - 60.0*x + 12.0*x2 - x3);
}

#endif /* EML_CERTIFIED_ACTIVATIONS_H */
