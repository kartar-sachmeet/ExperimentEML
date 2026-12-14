// bench.cc -- CXXRTL bench: 16 HBM2-resident training steps of eml_hbm2_b1_b2_trainer_top (Claude).
//
// HBM2 slave (same model as b2_claude_hbm_streamer/bench_hbm2_cxxrtl.cc): read latency per burst
// fixed or uniform [lat_min, lat_max] from the AR handshake; random ARREADY/AWREADY/WREADY
// deassertion, RVALID gaps and BVALID delays; R beats of all due bursts picked at random
// (out-of-order completion and interleaving across RIDs); optional one-beat-per-cycle shared R+W;
// optional AWREADY-waits-for-WVALID policy. Writes become visible when B is sent. Read data is
// taken when the R beat is sent, or (snap_ar) when AR is accepted: both are legal, and the second
// exposes reads issued before a write they depend on has been acknowledged.
// Checks: VALID held with stable payload; 32 B INCR beats, aligned; no burst crosses 4 KiB; ARID
// not reused while outstanding; WLAST on the last beat only; WSTRB all ones; RREADY/BREADY high;
// AR never overlaps an unacknowledged write (RAW); burst schedule equals an independent plan.
// Scoreboard: after every step the whole simulated HBM is compared word for word with the
// Python golden (GPT oracle arithmetic), and the loss is evaluated from the predictions the core
// wrote to HBM.
#include "model.cc"
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <deque>
#include <fstream>
#include <map>
#include <random>
#include <stdexcept>
#include <string>
#include <vector>

using Top = cxxrtl_design::p_eml__hbm2__b1__b2__trainer__top;
typedef std::array<uint32_t, 8> Beat;
struct Desc { uint64_t ra; int rn; uint64_t wa; int wn; int mode; int fence; };
struct Cfg { std::string name; int lat_min, lat_max; double p_ar, p_aw, p_w, p_rgap, p_b; int b_min, b_max;
             bool share, aw_wait_w, snap_ar; int max_len; uint64_t seed; };
static const uint64_t MEM_BYTES = 4ull << 20;

static Beat ld(const std::vector<uint32_t>& m, uint64_t a) { Beat b; for (int i = 0; i < 8; ++i) b[i] = m[a/4 + i]; return b; }
static void st(std::vector<uint32_t>& m, uint64_t a, const Beat& b) { for (int i = 0; i < 8; ++i) m[a/4 + i] = b[i]; }
template <size_t N> static Beat getb(const cxxrtl::value<N>& v) { Beat b; for (int i = 0; i < 8; ++i) b[i] = v.data[i]; return b; }
static cxxrtl::value<256> mkv(const Beat& b) { cxxrtl::value<256> v; for (int i = 0; i < 8; ++i) v.data[i] = b[i]; return v; }
static double f32v(uint32_t w) { float f; memcpy(&f, &w, 4); return (double)f; }

struct Step {
  int step; uint64_t cycles = 0, compute = 0, adam = 0, emit = 0, wait = 0, rbeats = 0, wbeats = 0, ar = 0, aw = 0;
  uint64_t ooo = 0, interleave = 0, w_before_aw = 0, max_out = 0;
  uint64_t viol_4k = 0, viol_proto = 0, viol_raw = 0, viol_wlast = 0, viol_id = 0, schedule_errors = 0;
  uint64_t word_mismatches = 0, words_compared = 0; unsigned err = 0, fault = 0; bool timeout = false;
  double loss = 0;
};

int main() {
  // ---- inputs from ref_c.py
  std::ifstream gf("golden.txt"), df("descriptors.txt");
  if (!gf || !df) { fprintf(stderr, "run ref_c.py first\n"); return 2; }
  size_t ninit; int steps, lr, wd; gf >> std::dec >> ninit >> steps >> lr >> wd;
  std::vector<uint32_t> init(MEM_BYTES / 4, 0);
  for (size_t i = 0; i < ninit; ++i) { uint64_t a; uint32_t w; gf >> std::hex >> a >> w; init[a/4] = w; }
  uint64_t yaddr; gf >> std::hex >> yaddr; std::vector<uint32_t> tgt(24); for (auto& t : tgt) gf >> std::hex >> t;
  std::vector<std::map<uint64_t, uint32_t>> golden(steps);
  for (int s = 0; s < steps; ++s) { size_t n; gf >> std::dec >> n; for (size_t i = 0; i < n; ++i) { uint64_t a; uint32_t w; gf >> std::hex >> a >> w; golden[s][a] = w; } }
  int nd; df >> std::dec >> nd; std::vector<Desc> prog(nd);
  for (auto& d : prog) df >> std::hex >> d.ra >> d.rn >> d.wa >> d.wn >> d.mode >> d.fence;
  if (getenv("B1I_NOFENCE")) for (auto& d : prog) d.fence = 0;   // mutant: drop every fence

  std::vector<Cfg> cfgs = {
    {"hbm80_axi3_stalls", 80, 80, 0.25, 0.25, 0.25, 0.20, 0.20, 2, 12, false, false, false, 15, 11},
    {"hbm80_160_ooo_shared_snapAR", 80, 160, 0.30, 0.30, 0.30, 0.25, 0.30, 2, 40, true, true, true, 127, 12},
  };
  const char* only = getenv("B1I_CFG");
  FILE* js = fopen(getenv("B1I_JSON") ? getenv("B1I_JSON") : "cxxrtl_report.json", "w");
  fprintf(js, "{\n \"runs\": [\n");
  bool all_pass = true; bool first_cfg = true;
  for (const Cfg& c : cfgs) {
    if (only && c.name != only) continue;
    std::mt19937_64 rng(c.seed);
    std::uniform_real_distribution<double> U(0, 1);
    auto ri = [&](int a, int b) { return a + (int)(rng() % (uint64_t)(b - a + 1)); };
    std::vector<uint32_t> mem = init, expect = init;
    Top top;
    auto tick = [&]() { top.p_clk.set(false); top.step(); top.p_clk.set(true); top.step(); };
    top.p_m__arready.set(false); top.p_m__rvalid.set(false); top.p_m__awready.set(false);
    top.p_m__wready.set(false); top.p_m__bvalid.set(false); top.p_desc__we.set(false); top.p_start.set(false);
    top.p_rst.set(true); tick(); tick(); top.p_rst.set(false);
    top.p_cfg__max__len.set((unsigned)c.max_len); top.p_lr__shift.set((unsigned)lr); top.p_wd__shift.set((unsigned)wd);
    for (int t = 0; t < nd; ++t) {   // descriptors are written once and reused by every step
      const Desc& d = prog[t];
      top.p_desc__we.set(true); top.p_desc__idx.set((unsigned)t);
      top.p_desc__rd__addr.set(d.ra); top.p_desc__rd__beats.set((unsigned)d.rn);
      top.p_desc__wr__addr.set(d.wa); top.p_desc__wr__beats.set((unsigned)d.wn);
      top.p_desc__mode.set((unsigned)d.mode); top.p_desc__fence.set((bool)d.fence);
      tick();
    }
    top.p_desc__we.set(false); top.p_n__tiles.set((unsigned)nd);

    struct RB { uint64_t addr; int len, id, beat; uint64_t ready, seq; std::vector<Beat> snap; };
    struct AWE { uint64_t addr; int len, got; std::vector<Beat> data; };
    struct BE { uint64_t t; AWE w; };
    std::vector<RB> rq; std::deque<AWE> awq; std::deque<std::pair<Beat, bool>> wpre; std::deque<BE> bq;
    uint64_t seq_issue = 0, seq_done = 0, cyc = 0; int last_rid = -1; bool last_mid = false;
    bool ar_pend = false, aw_pend = false, w_pend = false;
    uint64_t ar_a = 0, aw_a = 0; unsigned ar_l = 0, ar_i = 0, aw_l = 0; Beat w_d{}; bool w_l = false;
    std::vector<Step> res;
    uint32_t p_comp = 0, p_adam = 0, p_emit = 0, p_wait = 0;
    for (int s = 0; s < steps; ++s) {
      Step R; R.step = s + 1;
      std::deque<std::pair<uint64_t, unsigned>> exp_ar, exp_aw;
      auto plan = [&](auto& q, uint64_t a, int n) {
        while (n > 0) { int take = std::min({n, c.max_len + 1, int((4096 - (a % 4096)) / 32)}); q.emplace_back(a, take - 1); a += 32ull*take; n -= take; }
      };
      for (auto& d : prog) { plan(exp_ar, d.ra, d.rn); plan(exp_aw, d.wa, d.wn); }
      auto check = [&](auto& q, uint64_t a, unsigned l) { if (q.empty() || q.front() != std::make_pair(a, l)) ++R.schedule_errors; if (!q.empty()) q.pop_front(); };
      // Between steps the slave drives no VALID or READY: a level left from the last simulated
      // cycle would otherwise be seen again on the start edge (e.g. a duplicate B response).
      top.p_m__arready.set(false); top.p_m__rvalid.set(false); top.p_m__awready.set(false);
      top.p_m__wready.set(false); top.p_m__bvalid.set(false); top.p_m__rlast.set(false);
      ar_pend = aw_pend = w_pend = false;
      top.p_step__index.set((unsigned)(s + 1));
      top.p_start.set(true); tick(); top.p_start.set(false);
      top.p_clk.set(false); top.step();
      uint64_t c0 = cyc, LIMIT = cyc + 2000000;
      for (; cyc < LIMIT; ++cyc) {
        bool arv = top.p_m__arvalid.get<bool>(), awv = top.p_m__awvalid.get<bool>(), wv = top.p_m__wvalid.get<bool>();
        uint64_t ara = top.p_m__araddr.get<uint64_t>(), awa = top.p_m__awaddr.get<uint64_t>();
        unsigned arl = top.p_m__arlen.get<unsigned>(), ari = top.p_m__arid.get<unsigned>(), awl = top.p_m__awlen.get<unsigned>();
        Beat wdat = getb(top.p_m__wdata); bool wl = top.p_m__wlast.get<bool>();
        if (ar_pend && !(arv && ara == ar_a && arl == ar_l && ari == ar_i)) ++R.viol_proto;
        if (aw_pend && !(awv && awa == aw_a && awl == aw_l)) ++R.viol_proto;
        if (w_pend && !(wv && wdat == w_d && wl == w_l)) ++R.viol_proto;
        if (!top.p_m__rready.get<bool>() || !top.p_m__bready.get<bool>()) ++R.viol_proto;
        if (top.p_done.get<bool>()) break;
        bool arr = U(rng) >= c.p_ar;
        bool awr = U(rng) >= c.p_aw && (!c.aw_wait_w || wv || !wpre.empty());
        bool wr = U(rng) >= c.p_w;
        int pick = -1;
        if (U(rng) >= c.p_rgap) {
          std::vector<int> ready;
          for (size_t i = 0; i < rq.size(); ++i) if (rq[i].ready <= cyc) ready.push_back((int)i);
          if (!ready.empty()) pick = ready[rng() % ready.size()];
        }
        if (c.share && pick >= 0 && wr && wv) { if (U(rng) < 0.5) pick = -1; else wr = false; }
        bool bv = !bq.empty() && bq.front().t <= cyc && U(rng) >= c.p_b;
        top.p_m__arready.set(arr); top.p_m__awready.set(awr); top.p_m__wready.set(wr);
        top.p_m__rvalid.set(pick >= 0); top.p_m__bvalid.set(bv); top.p_m__bid.set(0u); top.p_m__bresp.set(0u); top.p_m__rresp.set(0u);
        if (pick >= 0) { RB& b = rq[pick]; top.p_m__rid.set((unsigned)b.id); top.p_m__rlast.set(b.beat == b.len); top.p_m__rdata = mkv(c.snap_ar ? b.snap[b.beat] : ld(mem, b.addr + 32ull*b.beat)); }
        else top.p_m__rlast.set(false);
        top.step();
        bool ar_hs = arv && arr, aw_hs = awv && awr, w_hs = wv && wr;
        if (ar_hs) {
          ++R.ar; check(exp_ar, ara, arl);
          if (top.p_m__arsize.get<unsigned>() != 5 || top.p_m__arburst.get<unsigned>() != 1 || (ara & 31)) ++R.viol_proto;
          if ((ara & 4095) + 32ull*(arl + 1) > 4096) ++R.viol_4k;
          for (auto& b : rq) if ((unsigned)b.id == ari) ++R.viol_id;
          uint64_t lo = ara, hi = ara + 32ull*(arl + 1);
          auto ov = [&](uint64_t a, int len) { return a < hi && lo < a + 32ull*(len + 1); };
          for (auto& w : awq) if (ov(w.addr, w.len)) ++R.viol_raw;
          for (auto& b : bq) if (ov(b.w.addr, b.w.len)) ++R.viol_raw;
          if (hi > MEM_BYTES) ++R.viol_proto;
          rq.push_back({ara, (int)arl, (int)ari, 0, cyc + (uint64_t)ri(c.lat_min, c.lat_max), seq_issue++, {}});
          if (c.snap_ar) for (unsigned k = 0; k <= arl; ++k) rq.back().snap.push_back(ld(mem, ara + 32ull*k));
          R.max_out = std::max<uint64_t>(R.max_out, rq.size());
        }
        if (pick >= 0) {
          ++R.rbeats; RB& b = rq[pick];
          if (last_mid && last_rid != b.id) ++R.interleave;
          last_rid = b.id; last_mid = b.beat != b.len;
          if (b.beat == b.len) { if (b.seq != seq_done) ++R.ooo; ++seq_done; rq.erase(rq.begin() + pick); } else ++b.beat;
        }
        if (aw_hs) {
          ++R.aw; check(exp_aw, awa, awl);
          if (top.p_m__awsize.get<unsigned>() != 5 || top.p_m__awburst.get<unsigned>() != 1 || (awa & 31)) ++R.viol_proto;
          if ((awa & 4095) + 32ull*(awl + 1) > 4096) ++R.viol_4k;
          if (awa + 32ull*(awl + 1) > MEM_BYTES) ++R.viol_proto;
          awq.push_back({awa, (int)awl, 0, {}});
        }
        if (w_hs) {
          ++R.wbeats; wpre.push_back({wdat, wl});
          if (awq.empty() || awq.back().got > awq.back().len) ++R.w_before_aw;
          if (top.p_m__wstrb.get<uint32_t>() != 0xFFFFFFFFu) ++R.viol_proto;
        }
        while (!awq.empty() && !wpre.empty()) {
          AWE& a = awq.front(); auto pr = wpre.front(); wpre.pop_front();
          if (pr.second != (a.got == a.len)) ++R.viol_wlast;
          a.data.push_back(pr.first); ++a.got;
          if (a.got == a.len + 1) { bq.push_back({cyc + (uint64_t)ri(c.b_min, c.b_max), a}); awq.pop_front(); }
        }
        if (bv) { BE& b = bq.front(); for (int k = 0; k <= b.w.len; ++k) st(mem, b.w.addr + 32ull*k, b.w.data[k]); bq.pop_front(); }
        ar_pend = arv && !arr; ar_a = ara; ar_l = arl; ar_i = ari;
        aw_pend = awv && !awr; aw_a = awa; aw_l = awl;
        w_pend = wv && !wr; w_d = wdat; w_l = wl;
        top.p_clk.set(true); top.step(); top.p_clk.set(false); top.step();
      }
      R.timeout = cyc >= LIMIT; R.cycles = cyc - c0;
      if (!exp_ar.empty() || !exp_aw.empty()) R.schedule_errors += exp_ar.size() + exp_aw.size();
      if (!wpre.empty() || !awq.empty() || !bq.empty() || !rq.empty()) ++R.viol_proto;
      uint32_t nc = top.p_n__compute.get<uint32_t>(), na = top.p_n__adam.get<uint32_t>(), ne = top.p_n__emit.get<uint32_t>(), nw = top.p_n__wait.get<uint32_t>();
      R.compute = nc - p_comp; R.adam = na - p_adam; R.emit = ne - p_emit; R.wait = nw - p_wait;
      p_comp = nc; p_adam = na; p_emit = ne; p_wait = nw;
      R.err = top.p_err.get<unsigned>(); R.fault = top.p_fault.get<unsigned>();
      for (auto& kv : golden[s]) expect[kv.first / 4] = kv.second;
      for (size_t i = 0; i < mem.size(); ++i) if (mem[i] != expect[i]) ++R.word_mismatches;
      R.words_compared = mem.size();
      double L = 0; for (int i = 0; i < 24; ++i) { double d = f32v(mem[yaddr/4 + i]) - f32v(tgt[i]); L += d * d; } R.loss = L / 32;
      res.push_back(R);
      fprintf(stderr, "%s step %2d cycles %6llu loss %.9g mism %llu viol %llu/%llu/%llu raw %llu sched %llu fault %u err %u\n", c.name.c_str(), s + 1,
              (unsigned long long)R.cycles, R.loss, (unsigned long long)R.word_mismatches, (unsigned long long)R.viol_4k,
              (unsigned long long)R.viol_proto, (unsigned long long)R.viol_wlast, (unsigned long long)R.viol_raw,
              (unsigned long long)R.schedule_errors, R.fault, R.err);
      if (R.timeout) break;
    }
    bool pass = (int)res.size() == steps;
    for (auto& R : res) pass = pass && !R.timeout && !R.word_mismatches && !R.viol_4k && !R.viol_proto && !R.viol_raw && !R.viol_wlast
                         && !R.viol_id && !R.schedule_errors && !R.err && !R.fault;
    all_pass = all_pass && pass;
    fprintf(js, "%s  {\"cfg\": \"%s\", \"lat_min\": %d, \"lat_max\": %d, \"p_ar\": %g, \"p_aw\": %g, \"p_w\": %g, \"p_rgap\": %g, \"p_b\": %g, \"shared_rw\": %s, \"aw_wait_w\": %s, \"snap_ar\": %s, \"max_len\": %d, \"pass\": %s,\n   \"steps\": [\n",
            first_cfg ? "" : ",\n", c.name.c_str(), c.lat_min, c.lat_max, c.p_ar, c.p_aw, c.p_w, c.p_rgap, c.p_b, c.share ? "true" : "false", c.aw_wait_w ? "true" : "false", c.snap_ar ? "true" : "false", c.max_len, pass ? "true" : "false");
    first_cfg = false;
    for (size_t i = 0; i < res.size(); ++i) {
      const Step& R = res[i];
      fprintf(js, "    {\"step\": %d, \"loss_from_hbm\": %.17g, \"cycles\": %llu, \"compute_cycles\": %llu, \"emit_cycles\": %llu, \"adamw_cycles\": %llu, \"wait_cycles\": %llu, "
                  "\"ar\": %llu, \"aw\": %llu, \"read_beats\": %llu, \"write_beats\": %llu, \"out_of_order\": %llu, \"interleaved\": %llu, \"w_before_aw\": %llu, \"max_outstanding_reads\": %llu, "
                  "\"viol_4k\": %llu, \"viol_protocol\": %llu, \"viol_raw\": %llu, \"viol_wlast\": %llu, \"viol_id\": %llu, \"schedule_errors\": %llu, \"words_compared\": %llu, \"word_mismatches\": %llu, \"err\": %u, \"fault\": %u, \"timeout\": %s}%s\n",
              R.step, R.loss, (unsigned long long)R.cycles, (unsigned long long)R.compute, (unsigned long long)R.emit, (unsigned long long)R.adam, (unsigned long long)R.wait,
              (unsigned long long)R.ar, (unsigned long long)R.aw, (unsigned long long)R.rbeats, (unsigned long long)R.wbeats, (unsigned long long)R.ooo, (unsigned long long)R.interleave,
              (unsigned long long)R.w_before_aw, (unsigned long long)R.max_out, (unsigned long long)R.viol_4k, (unsigned long long)R.viol_proto, (unsigned long long)R.viol_raw,
              (unsigned long long)R.viol_wlast, (unsigned long long)R.viol_id, (unsigned long long)R.schedule_errors, (unsigned long long)R.words_compared,
              (unsigned long long)R.word_mismatches, R.err, R.fault, R.timeout ? "true" : "false", i + 1 < res.size() ? "," : "");
    }
    fprintf(js, "   ]}");
  }
  fprintf(js, "\n ],\n \"all_pass\": %s\n}\n", all_pass ? "true" : "false");
  fclose(js);
  printf("all_pass %d\n", all_pass);
  return all_pass ? 0 : 1;
}
