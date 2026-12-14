// Reuse pin driver and retirement scoreboard from bench45.cc.
#include "model45_cxxrtl.cc"
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>
using Design = cxxrtl_design::p_ARCH__CHAMPION__V2__TRAPFREE45;
static const unsigned NCTX = 24, D = 23;
struct Gate { unsigned dst, l, r; };

static uint64_t to45(double x) {          // RNE, used only for directed tests
  if (x == 0) return 0;
  uint64_t s = x < 0; int e; double m = std::frexp(std::fabs(x), &e);
  uint64_t q = (uint64_t)std::nearbyint(std::ldexp(m, 37));
  if (q >> 37) { q >>= 1; e++; }
  int be = e - 1 + 127;
  return (s << 44) | ((uint64_t)be << 36) | (q & ((1ull << 36) - 1));
}
static double from45(uint64_t w) {
  unsigned be = (w >> 36) & 0xFF; if (!be) return 0;
  double v = std::ldexp((double)((1ull << 36) | (w & ((1ull << 36) - 1))), (int)be - 127 - 36);
  return (w >> 44) ? -v : v;
}

struct Bench {
  Design d; unsigned lanes; uint64_t ticks = 0;
  void tick() { d.p_clk.set(false); d.step(); d.p_clk.set(true); d.step(); d.p_clk.set(false); d.step(); ++ticks; }
  explicit Bench(unsigned n) : lanes(n) { d.p_reset.set(true); tick(); d.p_reset.set(false); tick(); }
  void put(unsigned vid, unsigned slot, uint64_t w) {
    d.p_lane.set(vid / NCTX); d.p_hostaddr.set((slot << 5) | (vid % NCTX));
    d.p_hostdata.set(w); d.p_load.set(true); tick(); d.p_load.set(false);
  }
  uint64_t get(unsigned vid, unsigned slot) {
    d.p_lane.set(vid / NCTX); d.p_hostaddr.set((slot << 5) | (vid % NCTX)); tick(); tick();
    return d.p_hostout.get<uint64_t>();
  }
  void install(const std::vector<Gate>& p) {
    d.p_iw.set(true);
    for (unsigned i = 0; i < p.size(); ++i) { d.p_ia.set(i); d.p_ins.set((p[i].dst << 18) | (p[i].l << 9) | p[i].r); tick(); }
    d.p_iw.set(false);
  }
  struct Run { uint64_t cycles = 0, commits = 0, first = 0, last = 0; std::vector<unsigned> g0, ov, un; unsigned sticky = 0; };
  Run run(const std::vector<Gate>& p) {
    Run m; m.g0.assign(lanes * NCTX, 0); m.ov = m.g0; m.un = m.g0;
    d.p_length.set((unsigned)p.size()); d.p_start.set(true); tick(); d.p_start.set(false);
    while (d.p_busy.get<bool>()) {
      ++m.cycles;
      if (d.p_commit.get<bool>()) {
        if (!m.commits) m.first = m.cycles;
        unsigned tag = d.p_completed__addr.get<unsigned>();
        unsigned want = (p.at(m.commits / NCTX).dst << 5) | (m.commits % NCTX);
        if (tag != want) throw std::runtime_error("retirement tag order");
        unsigned ctx = tag & 31;
        unsigned G = d.p_gate0.get<unsigned>(), O = d.p_overflow.get<unsigned>(), U = d.p_underflow.get<unsigned>();
        for (unsigned g = 0; g < lanes; ++g) {
          m.g0[g * NCTX + ctx] += (G >> g) & 1; m.ov[g * NCTX + ctx] += (O >> g) & 1; m.un[g * NCTX + ctx] += (U >> g) & 1;
        }
        ++m.commits; m.last = m.cycles;
      }
      tick();
      if (m.cycles > (uint64_t)NCTX * p.size() + 64) throw std::runtime_error("timeout");
    }
    if (m.commits != (uint64_t)NCTX * p.size()) throw std::runtime_error("commit count " + std::to_string(m.commits) + " cycles " + std::to_string(m.cycles) + " first " + std::to_string(m.first));
    if (m.last - m.first + 1 != m.commits) throw std::runtime_error("commit bubble");
    m.sticky = d.p_sticky.get<unsigned>();
    return m;
  }
};


int main() {
    Bench bench(2);
    std::vector<Gate> program(18346, Gate{3,0,1});
    program.front() = {334,0,335};
    program.back() = {335,0,333};
    bench.install(program);
    for (unsigned t=0; t<48; ++t) {
        bench.put(t,0,0); bench.put(t,1,to45(1));
        bench.put(t,333,to45(1+t/512.)); bench.put(t,335,to45(1));
    }
    double worst = 0;
    for (int pass=0; pass<2; ++pass) {
        auto run=bench.run(program);
        if (run.sticky) throw std::runtime_error("unexpected trap");
        for (unsigned t=0; t<48; ++t) {
            double last=1-std::log1p(t/512.);
            double first=pass ? 1-std::log(last) : 1;
            worst=std::max(worst,std::fabs(from45(bench.get(t,334))-first));
            worst=std::max(worst,std::fabs(from45(bench.get(t,335))-last));
        }
    }
    std::cout << "{\"passes\":2,\"contexts_per_lane\":24,\"lanes\":2,\"gates\":18346,\"max_abs_error\":" << worst << "}\n";
    return worst > 5e-11;
}
