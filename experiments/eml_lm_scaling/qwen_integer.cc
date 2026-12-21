// CPU execution model of a signed logarithmic datapath. Host indices and
// loop strides are not accelerator arithmetic. Signed linear buffers use
// Q32.32.
#include <algorithm>
#include <cstdint>
#include <limits>
#include <omp.h>
#include <vector>
using I = int64_t;
using U = uint64_t;
using L = int32_t;
constexpr int B = 18, ONE = 1 << B, MASK = ONE - 1;
constexpr L ZERO = -100000000;
constexpr U HIGH = U(1) << 63;
static uint32_t mant[ONE], logs[ONE];
static inline U mag(I x) { return x < 0 ? U(0) - U(x) : U(x); }
static inline I half(U x, int n) {
  return n > 63 ? 0 : n == 0 ? x : (x >> n) + ((x >> (n - 1)) & 1);
}
static inline int ceilbits(U x) {
  return x <= 1 ? 0 : 64 - __builtin_clzll(x - 1);
}
static inline L lg(U x, int f = 32) {
  if (!x)
    return ZERO;
  int e = 63 - __builtin_clzll(x);
  U index = (e >= B ? x >> (e - B) : x << (B - e)) & MASK;
  return (e - f) * ONE + logs[index];
}
static inline I back(L x, int f, I &faults) {
  if (x <= ZERO / 2)
    return 0;
  int sh = (x >> B) + f - 30;
  U a = mant[x & MASK];
  if (sh > 32) {
    ++faults;
    return 0;
  }
  return sh >= 0 ? I(a << sh) : half(a, -sh);
}
static inline I add(I a, I b, I &faults) {
  I value;
  if (__builtin_add_overflow(a, b, &value)) {
    ++faults;
    return 0;
  }
  return value;
}
static inline I rescale(I x, int f, I &faults) {
  if (f < 32) {
    if (mag(x) > ((HIGH - 1) >> (32 - f))) {
      ++faults;
      return 0;
    }
    return x < 0 ? -I(mag(x) << (32 - f)) : I(mag(x) << (32 - f));
  }
  return x < 0 ? -half(mag(x), f - 32) : half(mag(x), f - 32);
}
static inline L natural_exp_arg(I x) {
  // x <= 0. Below -48, exp(x) rounds to zero even at 62 fractional bits.
  if (x <= -(I(48) << 32))
    return ZERO;
  U v = mag(x), acc = 0;
  // log2(e) in Q32. Keep 14 guard bits after the Q18 conversion.
  for (U c = 6196328019ULL; c; c &= c - 1)
    acc += v >> (32 - __builtin_ctzll(c));
  return -L(half(acc, 14));
}
static inline int fraction(L peak, int n) {
  return std::clamp(60 - ceilbits(n) - (peak >> B) - 1, 0, 62);
}
extern "C" void init_rom(const U *er, const U *lr, int threads) {
  omp_set_num_threads(threads);
  for (int i = 0; i < ONE; ++i) {
    auto interp = [&](const U *tab) {
      U row = tab[i >> 9], d = row & 0xffffffffu, v = 256;
      for (int j = 0; j < 9; ++j)
        if ((i >> j) & 1)
          v += d << j;
      return (row >> 32) + (v >> 9);
    };
    mant[i] = interp(er);
    logs[i] = (interp(lr) + 2048) >> 12;
  }
}
static void encode_rows(const I *x, L *ax, L *peaks, int rows, int d) {
#pragma omp parallel for
  for (int i = 0; i < rows; ++i) {
    L peak = ZERO;
    for (int j = i * d; j < (i + 1) * d; ++j) {
      ax[j] = lg(mag(x[j]));
      peak = std::max(peak, ax[j]);
    }
    peaks[i] = peak;
  }
}

// Stats: faults, nonzero terms rounded away, min F, max F, max accumulator magnitude.
// Both paths share the bound, rounding, signed reduction and fault counters.
// Sign may be the original Q32.32 value or a signed byte (-1 or +1).
template <typename Sign>
static void reduce_dot(const I *x, const L *aw, const Sign *w, const L *pw,
                       I *y, int m, int n, int d, I *stats) {
  std::vector<L> ax(m * d), px(m);
  encode_rows(x, ax.data(), px.data(), m, d);
  I faults = 0, tiny = 0, lo = 63, hi = 0, largest = 0;
#pragma omp parallel for reduction(+ : faults, tiny) reduction(min : lo)       \
    reduction(max : hi, largest)
  for (int j = 0; j < n; ++j) {
    const L *b = aw + j * d;
    const Sign *wb = w + j * d;
    for (int i = 0; i < m; ++i) {
      const L *a = ax.data() + i * d;
      const I *xa = x + i * d;
      int f = fraction(px[i] + pw[j], d);
      lo = std::min(lo, I(f));
      hi = std::max(hi, I(f));
      I acc = 0;
      // Bound: each magnitude < 2^(floor(peak)+1+F), and
      // d<=2^ceilbits(d). Check the bound before the reduction.
      if (((px[i] + pw[j]) >> B) + 1 + f + ceilbits(d) > 61) {
        ++faults;
        continue;
      }
      for (int k = 0; k < d; ++k) {
        L sum = a[k] + b[k];
        int r = 30 - f - (sum >> B);
        U v = mant[sum & MASK];
        // Peak guard above ensures no term can require a left shift >31.
        I term = r > 0 ? half(v, r) : I(v << (-r));
        tiny += (term == 0 && sum > ZERO / 2);
        acc += (xa[k] ^ wb[k]) < 0 ? -term : term;
      }
      largest = std::max(largest, I(mag(acc)));
      y[i * n + j] = rescale(acc, f, faults);
    }
  }
  stats[0] = faults;
  stats[1] = tiny;
  stats[2] = lo;
  stats[3] = hi;
  stats[4] = largest;
}
extern "C" void dot(const I *x, const I *w, I *y, int m, int n, int d,
                    I *stats) {
  std::vector<L> aw(n * d), pw(n);
  encode_rows(w, aw.data(), pw.data(), n, d);
  reduce_dot(x, aw.data(), w, pw.data(), y, m, n, d, stats);
}

// Caller supplies validated row maxima over the expanded Q18 logarithms.
extern "C" void dot_preencoded(const I *x, const L *aw, const int8_t *sign,
                               const L *peak, I *y, int m, int n, int d,
                               I *stats) {
  reduce_dot(x, aw, sign, peak, y, m, n, d, stats);
}

static void rms_impl(const I *x, const I *w, const L *encoded, I *y, int m,
                     int d, int logn, int logeps, I *stats) {
  I faults = 0;
  int lo = 63, hi = 0;
  for (int i = 0; i < m; ++i) {
    const I *a = x + i * d;
    L peak = ZERO;
    for (int j = 0; j < d; ++j)
      peak = std::max(peak, lg(mag(a[j])));
    int f = fraction(std::max(peak + peak, logeps), d);
    lo = std::min(lo, f);
    hi = std::max(hi, f);
    I ss = back(logeps, f, faults);
    for (int j = 0; j < d; ++j) {
      L l = lg(mag(a[j]));
      ss = add(ss, back(l + l, f, faults), faults);
    }
    if (!ss) {
      ++faults;
      continue;
    }
    // ss includes d*epsilon on the same binary scale as the squares.
    L gain = (logn - lg(ss, f)) >> 1;
    for (int j = 0; j < d; ++j) {
      L weight = encoded ? encoded[j] : lg(mag(w[j]));
      I t = back(lg(mag(a[j])) + weight + gain, 32, faults);
      y[i * d + j] = (a[j] ^ w[j]) < 0 ? -t : t;
    }
  }
  stats[0] = faults;
  stats[2] = lo;
  stats[3] = hi;
}
extern "C" void rms(const I *x, const I *w, I *y, int m, int d, int logn,
                    int logeps, I *stats) {
  rms_impl(x, w, nullptr, y, m, d, logn, logeps, stats);
}
extern "C" void rms_preencoded(const I *x, const I *w, const L *encoded, I *y,
                               int m, int d, int logn, int logeps, I *stats) {
  rms_impl(x, w, encoded, y, m, d, logn, logeps, stats);
}
extern "C" I binary_op(const I *a, const I *b, I *y, int size, int op) {
  I faults = 0;
  for (int j = 0; j < size; ++j) {
    if (op == 0) {
      y[j] = add(a[j], b[j], faults);
      continue;
    }
    L l = lg(mag(a[j])) + lg(mag(b[j]));
    if (op == 2) {
      L arg = natural_exp_arg(-I(mag(a[j])));
      // sigmoid(g) = exp(min(g,0)) / (1+exp(-abs(g))).
      l += (a[j] < 0 ? arg : 0) - lg((I(1) << 48) + back(arg, 48, faults), 48);
    }
    I term = back(l, 32, faults);
    y[j] = (a[j] ^ b[j]) < 0 ? -term : term;
  }
  return faults;
}
extern "C" I softmax(const I *x, const uint8_t *visible, I *y, int m, int n,
                     int shift) {
  I faults = 0;
  for (int i = 0; i < m; ++i) {
    I peak = std::numeric_limits<I>::min();
    for (int j = 0; j < n; ++j)
      if (visible[i * n + j])
        peak = std::max(peak, x[i * n + j]);
    int f = std::min(48, 60 - ceilbits(n));
    I den = 0;
    for (int j = 0; j < n; ++j) {
      const int k = i * n + j;
      if (!visible[k]) {
        y[k] = 0;
        continue;
      }
      U delta = U(peak) - U(x[k]);
      L arg = natural_exp_arg(-half(delta, shift));
      y[k] = back(arg, f, faults);
      den = add(den, y[k], faults);
    }
    if (!den) {
      ++faults;
      continue;
    }
    for (int j = 0; j < n; ++j) {
      const int k = i * n + j;
      y[k] = back(lg(y[k], f) - lg(den, f), 32, faults);
    }
  }
  return faults;
}
extern "C" void encode(const I *x, L *y, int size) {
  for (int i = 0; i < size; ++i)
    y[i] = lg(mag(x[i]));
}
