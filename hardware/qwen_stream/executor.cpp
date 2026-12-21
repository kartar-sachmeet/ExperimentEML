// Cycle-level host scheduler. All model arithmetic uses Verilated logic.
// Row addressing, control, comparisons, sign flags and format tags live here.
#include "Vstream.h"
#include <algorithm>
#include <cstdint>
#include <limits>
#include <memory>
#include <vector>
using I = int64_t;
using U = uint64_t;
using L = int32_t;
constexpr L ZERO = -100000000;
constexpr int ONE = 1 << 18;
static std::unique_ptr<Vstream> sim;
static I cycles, errors, terms;
static int bits(U x) { return x <= 1 ? 0 : 64 - __builtin_clzll(x - 1); }
static inline bool step(bool valid = true) {
  auto &p = *sim;
  p.valid = valid;
  p.clk = 0;
  p.eval();
  p.clk = 1;
  p.eval();
  ++cycles;
  if (p.ready && p.fault)
    ++errors;
  return p.ready;
}
static inline I issue(int op) {
  sim->op = op;
  if (step())
    ++errors;
  for (int i = 0; i < 7; ++i)
    if (step(false)) {
      if (sim->result_op != op)
        ++errors;
      return I(sim->raw);
    }
  ++errors;
  return 0;
}
static inline I add(I a, I b) {
  sim->a = a;
  sim->b = b;
  return issue(3);
}
static inline I right(I a, int k) {
  sim->a = a;
  sim->shift = -k;
  return issue(4);
}
static inline L combine(L x, L y = 0, L z = 0, bool halve = false) {
  sim->l0 = x;
  sim->l1 = y;
  sim->l2 = z;
  sim->halve = halve;
  sim->eval();
  return L(sim->adjusted);
}
static inline L logmag(I a, int f = 32) {
  sim->a = a;
  issue(0);
  if (sim->zero)
    return ZERO;
  return combine(sim->logcode, (32 - f) * ONE);
}
static inline I expmag(L x, bool neg = false, int f = 32) {
  sim->la = combine(x, (f - 32) * ONE);
  sim->sa = neg;
  sim->za = x <= ZERO / 2;
  return issue(1);
}
static inline L arg(U distance) {
  sim->distance = distance;
  sim->eval();
  return L(sim->argument);
}
static inline int fraction(L a, L b, int n) {
  sim->peak_a = a;
  sim->peak_b = b;
  sim->count_bits = bits(n);
  sim->eval();
  return sim->fraction;
}
extern "C" void finish() { sim.reset(); }
extern "C" void start() {
  if (!sim)
    sim = std::make_unique<Vstream>();
  sim->rst = 1;
  step(false);
  sim->rst = 0;
  cycles = errors = terms = 0;
}
extern "C" void counters(I *dst) {
  dst[0] = cycles;
  dst[1] = errors;
  dst[2] = terms;
}
extern "C" void encode(const I *x, L *y, int n) {
  sim->op = 0;
  int count = 0;
  auto capture = [&]() {
    if (sim->result_op != 0 || count >= n) {
      ++errors;
      return;
    }
    y[count++] = sim->zero ? ZERO : L(sim->logcode);
  };
  for (int i = 0; i < n; ++i) {
    sim->a = x[i];
    if (step())
      capture();
  }
  for (int i = 0; i < 7 && count < n; ++i)
    if (step(false))
      capture();
  if (count != n)
    ++errors;
}
extern "C" void dot(const I *x, const I *w, I *y, int m, int n, int d,
                    I *stats) {
  std::vector<L> ax(m * d), aw(n * d), px(m), pw(n);
  encode(x, ax.data(), m * d);
  encode(w, aw.data(), n * d);
  for (int i = 0; i < m; ++i)
    px[i] = *std::max_element(ax.data() + i * d, ax.data() + (i + 1) * d);
  for (int j = 0; j < n; ++j)
    pw[j] = *std::max_element(aw.data() + j * d, aw.data() + (j + 1) * d);
  int count = 0;
  auto capture = [&]() {
    if (sim->result_op != 2 || count >= m * n) {
      ++errors;
      return;
    }
    y[count++] = I(sim->raw);
  };
  sim->op = 2;
  stats[2] = 63;
  stats[3] = 0;
  for (int i = 0; i < m; ++i)
    for (int j = 0; j < n; ++j) {
      const int f = fraction(px[i], pw[j], d);
      stats[2] = std::min(stats[2], I(f));
      stats[3] = std::max(stats[3], I(f));
      sim->f = f;
      for (int k = 0; k < d; ++k) {
        sim->first = k == 0;
        sim->last = k + 1 == d;
        sim->la = ax[i * d + k];
        sim->sa = x[i * d + k] < 0;
        sim->za = x[i * d + k] == 0;
        sim->lb = aw[j * d + k];
        sim->sb = w[j * d + k] < 0;
        sim->zb = w[j * d + k] == 0;
        if (step())
          capture();
      }
      terms += d;
    }
  for (int i = 0; i < 7 && count < n * m; ++i)
    if (step(false))
      capture();
  if (count != n * m)
    ++errors;
  stats[0] = errors;
}
extern "C" void rms(const I *x, const I *w, I *y, int m, int d, int logn,
                    int logeps, I *stats) {
  std::vector<L> a(d), b(d);
  encode(w, b.data(), d);
  stats[2] = 63;
  stats[3] = 0;
  for (int i = 0; i < m; ++i) {
    encode(x + i * d, a.data(), d);
    L peak = *std::max_element(a.begin(), a.end());
    int f = fraction(std::max(combine(peak, peak), logeps), 0, d);
    stats[2] = std::min(stats[2], I(f));
    stats[3] = std::max(stats[3], I(f));
    I ss = expmag(logeps, false, f);
    for (L l : a)
      ss = add(ss, expmag(combine(l, l), false, f));
    if (!ss)
      ++errors;
    L gain = combine(logn, 0, logmag(ss, f), true);
    for (int j = 0; j < d; ++j)
      y[i * d + j] =
          expmag(combine(a[j], b[j], -gain), (x[i * d + j] ^ w[j]) < 0);
  }
  stats[0] = errors;
}
extern "C" I binary_op(const I *a, const I *b, I *y, int size, int op) {
  for (int j = 0; j < size; ++j) {
    if (op == 0) {
      y[j] = add(a[j], b[j]);
      continue;
    }
    L l = combine(logmag(a[j]), logmag(b[j]));
    if (op == 2) {
      L t = arg(a[j] < 0 ? U(0) - U(a[j]) : U(a[j]));
      I den = add(I(1) << 48, expmag(t, false, 48));
      l = combine(l, a[j] < 0 ? t : 0, logmag(den, 48));
    }
    y[j] = expmag(l, (a[j] ^ b[j]) < 0);
  }
  return errors;
}
extern "C" I softmax(const I *x, const uint8_t *visible, I *y, int m, int n,
                     int shift) {
  for (int i = 0; i < m; ++i) {
    I peak = std::numeric_limits<I>::min();
    for (int j = 0; j < n; ++j)
      if (visible[i * n + j])
        peak = std::max(peak, x[i * n + j]);
    int f = std::min(48, 60 - bits(n));
    I den = 0;
    for (int j = 0; j < n; ++j) {
      int k = i * n + j;
      if (!visible[k]) {
        y[k] = 0;
        continue;
      }
      I distance = right(add(peak, -x[k]), shift);
      y[k] = expmag(arg(distance), false, f);
      den = add(den, y[k]);
    }
    if (!den) {
      ++errors;
      continue;
    }
    L norm = logmag(den, f);
    for (int j = 0; j < n; ++j) {
      int k = i * n + j;
      y[k] = expmag(combine(logmag(y[k], f), 0, norm));
    }
  }
  return errors;
}
