// Reuse the frozen AVX2 arithmetic. Packed exponent 127 denotes either zero.
#include "../../experiments/eml_lm_scaling/r1_q14_kernel.cpp"

extern "C" uint64_t gated(const uint8_t *x, const uint8_t *w, int *out, int m,
                          int n, int k, int cutoff) {
  uint64_t skipped = 0;
  const V mask = _mm256_set1_epi8(127);
  const V limit = _mm256_set1_epi8(cutoff);
#pragma omp parallel for reduction(+ : skipped) schedule(static)
  for (int j = 0; j < n; ++j) {
    for (int i = 0; i < m; ++i) {
      V acc = _mm256_setzero_si256();
      for (int t = 0; t < k; t += 32) {
        V a = pack(load(x + i * k + t)), b = load(w + j * k + t);
        V s = _mm256_add_epi8(a & mask, b & mask);
        V keep = _mm256_cmpeq_epi8(_mm256_min_epu8(s, limit), s);
        skipped += 32 - __builtin_popcount(_mm256_movemask_epi8(keep));
        // Replace rejected exponents by the zero sentinel before lookup.
        acc = _mm256_add_epi32(
            acc, log_terms(a | _mm256_andnot_si256(keep, mask), b));
      }
      alignas(32) uint32_t lanes[8];
      _mm256_store_si256(reinterpret_cast<V *>(lanes), acc);
      uint32_t total = 0;
      for (auto value : lanes)
        total += value;
      std::memcpy(out + i * n + j, &total, sizeof(total));
    }
  }
  return skipped;
}
