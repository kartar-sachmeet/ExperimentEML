// Independent CPU replay. Work directly in Q32.32 with wide products instead
// of composing the RTL's exponent fields or using its log peak header.
#include <algorithm>
#include <bit>
#include <cstdint>
#include <vector>
using Wide = __int128;
static uint64_t magnitude(int64_t n) {
  return n < 0 ? -uint64_t(n) : uint64_t(n);
}

extern "C" bool mac_reference(const int64_t *x, const int64_t *w, int64_t *out,
                              int m, int rows, int d) {
  std::vector<int64_t> a(d);
  for (int i = 0; i < m; ++i) {
    int ea = 0;
    for (int k = 0; k < d; ++k) {
      auto value = x[i * d + k];
      auto v = magnitude(value);
      int bits = std::bit_width(v);
      if (bits > 63)
        return false;
      ea = std::max(ea, bits);
      int cut = std::max(0, bits - 26);
      a[k] = int64_t((v >> cut) << cut) * (value < 0 ? -1 : 1);
    }
    for (int j = 0; j < rows; ++j) {
      const auto *row = w + j * d;
      uint64_t peak = 0;
      for (int k = 0; k < d; ++k)
        peak = std::max(peak, magnitude(row[k]));
      int ew = std::bit_width(peak);
      int f = std::clamp((d == 4864 ? 46 : 49) + 66 - ea - ew, 0, 62);
      int shift = 64 - f;
      Wide sum = 0;
      for (int k = 0; k < d; ++k) {
        Wide product = Wide(a[k]) * row[k];
        Wide rounded =
            ((product < 0 ? -product : product) + (Wide(1) << (shift - 1))) >>
            shift;
        sum += product < 0 ? -rounded : rounded;
        if (sum > INT64_MAX || sum < -INT64_MAX)
          return false;
      }
      Wide mag = sum < 0 ? -sum : sum;
      if (f > 32)
        mag = (mag + (Wide(1) << (f - 33))) >> (f - 32);
      else
        mag <<= 32 - f;
      if (mag > INT64_MAX)
        return false;
      out[i * rows + j] = int64_t(sum < 0 ? -mag : mag);
    }
  }
  return true;
}
