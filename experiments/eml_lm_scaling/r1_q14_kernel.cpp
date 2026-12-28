// AVX2 implementation of hardware/r1_local/pe.sv. Matrices are row-major.
#include <immintrin.h>
#include <omp.h>
#include <algorithm>
#include <array>
#include <cstddef>
#include <cstdint>
#include <cstring>

namespace {
using V = __m256i;
constexpr int coeff[] = {16384,15024,13777,12634,11585,10624,9742,8933};

inline V load(const uint8_t* p) {
    return _mm256_loadu_si256(reinterpret_cast<const V*>(p));
}

// Subtract one modulo 128, preserving sign. Zero becomes exponent 127,
// so even with the smallest other exponent it shifts the term to zero.
inline V pack(V v) {
    V dec = _mm256_sub_epi8(v, _mm256_set1_epi8(1));
    return dec ^ ((dec ^ v) & _mm256_set1_epi8(-128));
}

inline V lookup(__m128i table, V indices) {
    return _mm256_shuffle_epi8(_mm256_broadcastsi128_si256(table), indices);
}

template<int shift>
inline __m128i coeff_bytes() {
    alignas(16) static constexpr auto bytes = [] {
        std::array<uint8_t,16> table{};
        for (int i=0; i<8; ++i) table[i] = (2*coeff[i]) >> shift;
        return table;
    }();
    return _mm_load_si128(reinterpret_cast<const __m128i*>(bytes.data()));
}

inline V log_terms(V x, V w) {
    const V mask = _mm256_set1_epi8(127);
    V sum = _mm256_add_epi8(x & mask, w & mask);
    V frac = sum & _mm256_set1_epi8(7);
    V octave = _mm256_srli_epi16(sum, 3) & _mm256_set1_epi8(31);
    octave = _mm256_min_epu8(octave, _mm256_set1_epi8(15));

    // Each byte shuffle serves 32 products. Reassemble twice the coefficient
    // and 2^(15-octave) as unsigned words. The high half of their product
    // is exactly coeff >> octave, including the zero plateau at octave >= 15.
    V cl = lookup(coeff_bytes<0>(), frac);
    V ch = lookup(coeff_bytes<8>(), frac);
    V pl = lookup(_mm_setr_epi8(0,0,0,0,0,0,0,0,-128,64,32,16,8,4,2,1), octave);
    V ph = lookup(_mm_setr_epi8(-128,64,32,16,8,4,2,1,0,0,0,0,0,0,0,0), octave);
    V lo = _mm256_mulhi_epu16(_mm256_unpacklo_epi8(cl,ch), _mm256_unpacklo_epi8(pl,ph));
    V hi = _mm256_mulhi_epu16(_mm256_unpackhi_epi8(cl,ch), _mm256_unpackhi_epi8(pl,ph));
    V sign = (x ^ w) | _mm256_set1_epi8(1);
    lo = _mm256_sign_epi16(lo, _mm256_unpacklo_epi8(sign,sign));
    hi = _mm256_sign_epi16(hi, _mm256_unpackhi_epi8(sign,sign));
    V ones = _mm256_set1_epi16(1);
    return _mm256_add_epi32(_mm256_madd_epi16(lo,ones), _mm256_madd_epi16(hi,ones));
}

template<bool Log, bool Packed, int Rows>
void tile(const uint8_t* x, const uint8_t* w, int* out, size_t n, size_t k) {
    V acc[Rows] = {};
    size_t t = 0;
    constexpr int step = Log ? 32 : 16;
    for (; t+step <= k; t+=step) {
        if constexpr (Log) {
            V b = Packed ? load(w+t) : pack(load(w+t));
            for (int r=0; r<Rows; ++r)
                acc[r] = _mm256_add_epi32(acc[r], log_terms(pack(load(x+r*k+t)), b));
        } else {
            auto extend = [](const uint8_t* p) {
                return _mm256_cvtepi8_epi16(_mm_loadu_si128(reinterpret_cast<const __m128i*>(p)));
            };
            V b = extend(w+t);
            for (int r=0; r<Rows; ++r)
                acc[r] = _mm256_add_epi32(acc[r], _mm256_madd_epi16(extend(x+r*k+t), b));
        }
    }
    for (int r=0; r<Rows; ++r) {
        // Unsigned reduction matches the PE's modulo-2^32 accumulator even
        // for dimensions beyond the model's bounded dot products.
        alignas(32) uint32_t lanes[8];
        _mm256_store_si256(reinterpret_cast<V*>(lanes), acc[r]);
        uint32_t total = 0;
        for (auto lane : lanes) total += lane;
        for (size_t i=t; i<k; ++i) {
            int a = x[r*k+i], b = w[i];
            if constexpr (Log) {
                int s = ((a-1)&127) + ((Packed ? b : b-1)&127);
                int mag = coeff[s&7] >> (s>>3);
                total += ((a^b)&128) ? -mag : mag;
            } else {
                total += ((a^128)-128)*((b^128)-128);
            }
        }
        std::memcpy(out+r*n, &total, sizeof(total));
    }
}

template<bool Log, bool Packed>
void project(const uint8_t* x, const uint8_t* w, int* out, size_t m, size_t n, size_t k) {
    constexpr size_t rows = Log ? 2 : 4;
    // Reuse a panel of weights across row tiles. Keep even 8960-wide
    // panels within the private L2 cache.
    const size_t cols = k <= 4096 ? 32 : 8;
    size_t blocks = (n+cols-1)/cols;
    int threads = std::min<size_t>(omp_get_max_threads(), blocks*((m+rows-1)/rows));
    #pragma omp parallel for collapse(2) schedule(static) num_threads(threads) if(threads>1 && m*n*k>=65536)
    for (size_t j=0; j<n; j+=cols)
        for (size_t i=0; i<m; i+=rows)
            for (size_t h=j; h<std::min(n,j+cols); ++h) {
                if (i+rows<=m)
                    tile<Log,Packed,rows>(x+i*k, w+h*k, out+i*n+h, n, k);
                else
                    for (size_t r=i; r<m; ++r)
                        tile<Log,Packed,1>(x+r*k, w+h*k, out+r*n+h, n, k);
            }
}
}

extern "C" void project_bytes(const uint8_t* x, const uint8_t* w, int* out,
                              int m, int n, int k, int log) {
    if (m<=0 || n<=0 || k<0) return;
    if (!k) { std::fill_n(out, size_t(m)*n, 0); return; }
    if (log) project<true,false>(x,w,out,m,n,k);
    else project<false,false>(x,w,out,m,n,k);
}

extern "C" void project_log_packed(const uint8_t* x, const uint8_t* w, int* out,
                                   int m, int n, int k) {
    if (m<=0 || n<=0 || k<0) return;
    if (!k) { std::fill_n(out, size_t(m)*n, 0); return; }
    project<true,true>(x,w,out,m,n,k);
}
