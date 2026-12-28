// AVX2 CPU implementation of hardware/r1_local/pe.sv. Inputs are raw bytes.
#include <immintrin.h>
#include <cstdint>
#include <vector>

namespace {
constexpr int coeff[] = {16384,15024,13777,12634,11585,10624,9742,8933};

// Two 9-bit indices add without a carry from magnitude into sign.
// A zero maps to exponent 127, beyond the last nonzero Q14 term (112).
inline int index_of(uint8_t v) {
    return ((v & 128) << 1) | (((v & 127) - 1) & 127);
}

inline __m256i gather(const int* table, __m128i packed) {
    auto idx = _mm256_cvtepu16_epi32(packed);
    return _mm256_i32gather_epi32(table, idx, 4);
}

template<bool log>
int dot(const int16_t* a, const int16_t* b, int n, const int* table) {
    auto acc = _mm256_setzero_si256();
    int i = 0;
    for (; i+16 <= n; i+=16) {
        auto x = _mm256_loadu_si256(reinterpret_cast<const __m256i*>(a+i));
        auto w = _mm256_loadu_si256(reinterpret_cast<const __m256i*>(b+i));
        if constexpr (log) {
            auto k = _mm256_add_epi16(x, w);
            auto lo = gather(table, _mm256_castsi256_si128(k));
            auto hi = gather(table, _mm256_extracti128_si256(k, 1));
            acc = _mm256_add_epi32(acc, _mm256_add_epi32(lo, hi));
        } else {
            acc = _mm256_add_epi32(acc, _mm256_madd_epi16(x, w));
        }
    }
    alignas(32) int lanes[8];
    _mm256_store_si256(reinterpret_cast<__m256i*>(lanes), acc);
    int sum = 0;
    for (int term : lanes) sum += term;
    for (; i<n; ++i) sum += log ? table[a[i]+b[i]] : a[i]*b[i];
    return sum;
}
}

extern "C" void project_bytes(const uint8_t* x, const uint8_t* w, int* out,
                             int m, int n, int k, int log) {
    int table[768];
    for (int i=0; i<768; ++i) {
        int mag = coeff[i & 7] >> ((i & 255) >> 3);
        table[i] = (i & 256) ? -mag : mag;
    }
    std::vector<int16_t> a(m*k), b(n*k);
    auto expand = [log](uint8_t v) { return log ? index_of(v) : int(v ^ 128)-128; };
    #pragma omp parallel num_threads(2)
    {
        #pragma omp for
        for (int i=0; i<m*k; ++i) a[i] = expand(x[i]);
        #pragma omp for
        for (int i=0; i<n*k; ++i) b[i] = expand(w[i]);
        #pragma omp for schedule(static)
        for (int j=0; j<n; ++j)
            for (int i=0; i<m; ++i)
                out[i*n+j] = log ? dot<true>(&a[i*k], &b[j*k], k, table)
                                 : dot<false>(&a[i*k], &b[j*k], k, table);
    }
}
