#include <cmath>

// Finite FP32 operands. Zero's sentinel underflows even with the largest log.
extern "C" void encode(int n, const float *x, float *logs) {
    #pragma omp simd
    for (int i = 0; i < n; ++i)
        logs[i] = x[i] == 0 ? -1e20f : log2f(fabsf(x[i]));
}

template<bool eml>
inline float term(float x, float w, const float *lx, const float *lw, int i, int j) {
    if constexpr (eml) {
        float mag = exp2f(lx[i] + lw[j]);
        return copysignf(mag, x) * copysignf(1.f, w);
    } else {
        return x * w;
    }
}

using Input = const float *;

// X[M,K] W[N,K]^T
template<bool eml>
void forward(int m, int n, int k, Input x, Input w, Input lx, Input lw, float *y) {
    for (int t = 0; t < m; ++t)
        for (int r = 0; r < n; ++r) {
            float s = 0;
            #pragma omp simd reduction(+:s)
            for (int p = 0; p < k; ++p) {
                int i = t*k+p, j = r*k+p;
                s += term<eml>(x[i], w[j], lx, lw, i, j);
            }
            y[t*n+r] = s;
        }
}

// Both gradients have a contiguous right operand. Only dW transposes G.
template<bool eml, bool transpose>
void backward(int m, int n, int k, Input g, Input b, Input lg, Input lb, float *out) {
    for (int r = 0; r < m; ++r) {
        float *row = out + r*k;
        for (int p = 0; p < k; ++p) row[p] = 0;
        for (int t = 0; t < n; ++t) {
            int i = transpose ? t*m+r : r*n+t;
            #pragma omp simd
            for (int p = 0; p < k; ++p) {
                int j = t*k+p;
                row[p] += term<eml>(g[i], b[j], lg, lb, i, j);
            }
        }
    }
}

extern "C" void contract(int eml, int op, int m, int n, int k,
                         Input a, Input b, Input la, Input lb, float *out) {
    using Fn = decltype(&forward<false>);
    static constexpr Fn kernels[2][3] = {
        {forward<false>, backward<false,false>, backward<false,true>},
        {forward<true>, backward<true,false>, backward<true,true>}
    };
    kernels[eml][op](m, n, k, a, b, la, lb, out);
}
