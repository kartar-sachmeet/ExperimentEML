// bench45.cc -- CXXRTL bench for ARCH_CHAMPION_V2_TRAPFREE45 (generated model45_cxxrtl.cc)
// Usage: bench45 expected.txt   (expected.txt written by model45.py fixtures)
// Prints one JSON object. Exits non-zero on any mismatch.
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

int main(int argc, char** argv) {
  if (argc != 2) { std::cerr << "usage: bench45 expected.txt\n"; return 2; }
  std::ifstream in(argv[1]);
  unsigned lanes, nctx; in >> lanes >> nctx;
  if (nctx != NCTX) throw std::runtime_error("NCTX");
  Bench b(lanes);
  const unsigned V = lanes * NCTX;
  std::ostringstream js; js.precision(17);

  // ---- directed 1: back-to-back dependent gates in every context and lane
  std::vector<Gate> probe = {{2, 1, 0}, {3, 2, 0}};
  b.install(probe);
  for (unsigned t = 0; t < V; ++t) { b.put(t, 0, to45(1.0)); b.put(t, 1, to45(-1.0 - t / 80.0)); }
  auto pr = b.run(probe);
  double alias_err = 0;
  for (unsigned t = 0; t < V; ++t) {
    double x = from45(to45(-1.0 - t / 80.0)), want = std::exp(std::exp(x));
    alias_err = std::max(alias_err, std::fabs(from45(b.get(t, 3)) - want) / want);
  }
  if (alias_err > 1e-10) throw std::runtime_error("context/lane alias or RAW");
  // ---- directed 2: flag injection (b <= 0 everywhere; +100 overflows, -100 with |b| = 1 underflows)
  probe.resize(1); b.install(probe);
  for (unsigned t = 0; t < V; ++t) { b.put(t, 1, to45(t % 2 ? -100.0 : 100.0)); b.put(t, 0, to45(t % 2 ? -1.0 : 0.0)); }
  auto fl = b.run(probe);
  unsigned G = 0, O = 0, U = 0;
  for (unsigned t = 0; t < V; ++t) { G += fl.g0[t]; O += fl.ov[t]; U += fl.un[t]; }
  if (G != V || O != V / 2 || U != V / 2 || fl.sticky != 7) throw std::runtime_error("flag injection");
  js << "{\"design\":\"ARCH_CHAMPION_V2_TRAPFREE45\",\"N_LANES\":" << lanes << ",\"NCTX\":" << NCTX
     << ",\"read_to_writeback_distance\":" << D
     << ",\"directed\":{\"raw_alias_vectors\":" << V << ",\"raw_alias_max_rel_err\":" << alias_err
     << ",\"gate0\":" << G << ",\"overflow\":" << O << ",\"underflow\":" << U << ",\"sticky\":" << fl.sticky << "},\"programs\":{";

  std::string name; unsigned nx, nout, ng, count = 0; bool all_ok = true;
  while (in >> name >> nx >> nout >> ng) {
    std::vector<unsigned> outs(nout); for (auto& o : outs) in >> o;
    std::vector<Gate> p(ng); for (auto& g : p) in >> g.dst >> g.l >> g.r;
    std::vector<std::vector<uint64_t>> X(V, std::vector<uint64_t>(nx)), W(V, std::vector<uint64_t>(nout));
    std::vector<std::vector<double>> R(V, std::vector<double>(nout));
    std::vector<unsigned> eg(V), eo(V), eu(V);
    for (unsigned v = 0; v < V; ++v) {
      for (auto& x : X[v]) in >> std::hex >> x;
      for (auto& w : W[v]) in >> std::hex >> w;
      in >> std::dec >> eg[v] >> eo[v] >> eu[v];
      for (auto& r : R[v]) in >> r;
    }
    b.install(p);
    for (unsigned v = 0; v < V; ++v) for (unsigned i = 0; i < nx; ++i) b.put(v, i, X[v][i]);
    uint64_t t0 = b.ticks;
    auto m = b.run(p);
    uint64_t run_ticks = b.ticks - t0;
    unsigned mism = 0, flagmism = 0, traps = 0, ov = 0, un = 0; double mx = 0;
    std::vector<uint64_t> first(V * nout);
    for (unsigned v = 0; v < V; ++v) {
      traps += m.g0[v]; ov += m.ov[v]; un += m.un[v];
      if (m.g0[v] != eg[v] || m.ov[v] != eo[v] || m.un[v] != eu[v]) ++flagmism;
      for (unsigned i = 0; i < nout; ++i) {
        uint64_t w = b.get(v, outs[i]); first[v * nout + i] = w;
        if (w != W[v][i]) ++mism;
        mx = std::max(mx, std::fabs(from45(w) - R[v][i]));
      }
    }
    // permutation re-run: rotate vector -> (lane, ctx) assignment; readback must follow the vector
    const unsigned rot = 7;
    for (unsigned t = 0; t < V; ++t) for (unsigned i = 0; i < nx; ++i) b.put(t, i, X[(t + rot) % V][i]);
    b.run(p);
    unsigned permism = 0;
    for (unsigned t = 0; t < V; ++t) for (unsigned i = 0; i < nout; ++i)
      if (b.get(t, outs[i]) != first[((t + rot) % V) * nout + i]) ++permism;
    bool ok = !mism && !flagmism && !permism && (name != "rtx_spheres5" || traps == 0);
    all_ok = all_ok && ok;
    if (count++) js << ",";
    js << "\"" << name << "\":{\"gates\":" << ng << ",\"vectors\":" << V << ",\"cycles\":" << m.cycles
       << ",\"first_commit\":" << m.first << ",\"last_commit\":" << m.last << ",\"commits_per_lane\":" << m.commits
       << ",\"steady_state_CPI\":" << (double)(m.last - m.first + 1) / m.commits
       << ",\"effective_gates_per_cycle_all_lanes\":" << (double)lanes * m.commits / m.cycles
       << ",\"gate0_trap_count\":" << traps << ",\"overflows\":" << ov << ",\"underflows\":" << un
       << ",\"max_abs_err_vs_fp64\":" << mx << ",\"bit_mismatches_vs_model45\":" << mism
       << ",\"flag_mismatches_vs_model45\":" << flagmism << ",\"permuted_rerun_mismatches\":" << permism
       << ",\"sticky\":" << m.sticky << ",\"run_ticks\":" << run_ticks << ",\"pass\":" << (ok ? "true" : "false") << "}" << std::flush;
  }
  js << "},\"all_pass\":" << (all_ok && count == 3 ? "true" : "false") << "}";
  std::cout << js.str() << "\n";
  return all_ok && count == 3 ? 0 : 1;
}
