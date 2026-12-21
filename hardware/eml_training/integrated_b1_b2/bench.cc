#include "model.cc"
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <deque>
#include <fstream>
#include <iomanip>
#include <random>
#include <stdexcept>
#include <string>
#include <vector>

using Top = cxxrtl_design::p_eml__hbm2__b1__b2__trainer__top;
typedef std::array<uint32_t, 8> Beat;

struct Desc {
  uint64_t ra;
  int rn;
  uint64_t wa;
  int wn;
  int mode;
  int fence;
};
struct Cfg {
  std::string name;
  int lat_min, lat_max;
  double p_ar, p_aw, p_w, p_rgap, p_b;
  int b_min, b_max;
  bool share, aw_wait_w, w_wait_aw;
  int max_len;
  int cpb;
  uint64_t seed;
};

static const uint64_t MEM_BYTES = 1ull << 20;

static Beat ld(const std::vector<uint32_t> &m, uint64_t a) {
  Beat b;
  for (int i = 0; i < 8; ++i)
    b[i] = m[a / 4 + i];
  return b;
}
static void st(std::vector<uint32_t> &m, uint64_t a, const Beat &b) {
  for (int i = 0; i < 8; ++i)
    m[a / 4 + i] = b[i];
}
template <size_t N> static Beat getb(const cxxrtl::value<N> &v) {
  Beat b;
  for (int i = 0; i < 8; ++i)
    b[i] = v.data[i];
  return b;
}
static cxxrtl::value<256> mkv(const Beat &b) {
  cxxrtl::value<256> v;
  for (int i = 0; i < 8; ++i)
    v.data[i] = b[i];
  return v;
}

struct Result {

  uint64_t ar_tail = 0, aw_tail = 0, aw_only = 0, w_only = 0,
           schedule_errors = 0;
  uint64_t cycles = 0, ar = 0, aw = 0, rbeats = 0, wbeats = 0, bresp = 0;
  uint64_t viol_4k = 0, viol_proto = 0, viol_raw = 0, viol_wlast = 0,
           viol_id = 0;
  uint64_t mem_mismatch_words = 0;
  uint64_t ooo = 0, interleave = 0, max_out_model = 0, w_before_aw = 0;
  uint64_t busy = 0, sw = 0, stall_r = 0;
};

static Result run(Top &top, int epoch, const std::vector<Desc> &prog,
                  std::vector<uint32_t> &mem,
                  const std::vector<uint32_t> &golden, const Cfg &c) {
  Result R;
  std::mt19937_64 rng(c.seed + epoch);
  std::uniform_real_distribution<double> U(0, 1);
  auto ri = [&](int a, int b) {
    return a + (int)(rng() % (uint64_t)(b - a + 1));
  };
  auto tick = [&]() {
    top.p_clk.set(false);
    top.step();
    top.p_clk.set(true);
    top.step();
  };
  auto zero_in = [&]() {
    top.p_m__arready.set(false);
    top.p_m__rvalid.set(false);
    top.p_m__awready.set(false);
    top.p_m__wready.set(false);
    top.p_m__bvalid.set(false);
    top.p_desc__we.set(false);
    top.p_start.set(false);
  };
  zero_in();
  if (epoch == 1) {
    top.p_rst.set(true);
    tick();
    tick();
    top.p_rst.set(false);
  }
  top.p_cfg__max__len.set((unsigned)c.max_len);
  top.p_lr__shift.set(10u);
  top.p_wd__shift.set(16u);
  for (size_t t = 0; t < prog.size(); ++t) {
    const Desc &d = prog[t];
    top.p_desc__we.set(true);
    top.p_desc__idx.set((unsigned)t);
    top.p_desc__rd__addr.set(d.ra);
    top.p_desc__rd__beats.set((unsigned)d.rn);
    top.p_desc__wr__addr.set(d.wa);
    top.p_desc__wr__beats.set((unsigned)d.wn);
    top.p_desc__mode.set((unsigned)d.mode);
    top.p_desc__fence.set((bool)d.fence);
    tick();
  }
  top.p_desc__we.set(false);
  top.p_n__tiles.set((unsigned)prog.size());
  top.p_start.set(true);
  tick();
  top.p_start.set(false);

  struct RB {
    uint64_t addr;
    int len, id, beat;
    uint64_t ready, seq;
  };
  struct AWE {
    uint64_t addr;
    int len, got;
    std::vector<Beat> data;
  };
  struct BE {
    uint64_t t;
    AWE w;
  };
  std::vector<RB> rq;
  std::deque<AWE> awq;
  std::deque<std::pair<Beat, bool>> wpre;
  std::deque<BE> bq;
  uint64_t seq_issue = 0, seq_done = 0;
  int last_rid = -1;
  bool last_mid = false;
  // stability tracking
  bool ar_pend = false, aw_pend = false, w_pend = false;
  uint64_t ar_a = 0, aw_a = 0;
  unsigned ar_l = 0, ar_i = 0, aw_l = 0;
  Beat w_d{};
  bool w_l = false;
  // Independent address/length reference. Build each request from its byte
  // interval.
  std::deque<std::pair<uint64_t, unsigned>> expected_ar, expected_aw;
  auto plan = [&](auto &q, uint64_t a, int n) {
    while (n > 0) {
      int take = std::min({n, c.max_len + 1, int((4096 - (a % 4096)) / 32)});
      if (take <= 0)
        throw std::runtime_error("unaligned scoreboard input");
      q.emplace_back(a, take - 1);
      a += 32ull * take;
      n -= take;
    }
  };
  for (auto &d : prog) {
    plan(expected_ar, d.ra, d.rn);
    plan(expected_aw, d.wa, d.wn);
  }
  auto check = [&](auto &q, uint64_t addr, unsigned len) {
    if (q.empty() || q.front() != std::make_pair(addr, len))
      ++R.schedule_errors;
    if (!q.empty())
      q.pop_front();
  };

  const uint64_t LIMIT =
      getenv("B2LIM") ? strtoull(getenv("B2LIM"), 0, 10) : 40000ull;
  uint64_t cyc = 0;
  top.p_clk.set(false);
  top.step();
  for (; cyc < LIMIT; ++cyc) {
    // ---- observe master outputs
    bool arv = top.p_m__arvalid.get<bool>(), awv = top.p_m__awvalid.get<bool>(),
         wv = top.p_m__wvalid.get<bool>();
    uint64_t ara = top.p_m__araddr.get<uint64_t>(),
             awa = top.p_m__awaddr.get<uint64_t>();
    unsigned arl = top.p_m__arlen.get<unsigned>(),
             ari = top.p_m__arid.get<unsigned>(),
             awl = top.p_m__awlen.get<unsigned>();
    Beat wd = getb(top.p_m__wdata);
    bool wl = top.p_m__wlast.get<bool>();
    if (ar_pend && !(arv && ara == ar_a && arl == ar_l && ari == ar_i))
      ++R.viol_proto;
    if (aw_pend && !(awv && awa == aw_a && awl == aw_l))
      ++R.viol_proto;
    if (w_pend && !(wv && wd == w_d && wl == w_l))
      ++R.viol_proto;
    if (!top.p_m__rready.get<bool>() || !top.p_m__bready.get<bool>())
      ++R.viol_proto;
    if (top.p_done.get<bool>())
      break;
    // ---- slave decisions
    bool arr = U(rng) >= c.p_ar;
    // AWREADY may wait for WVALID (AXI A3.3.1) unless this burst's W data has
    // already been accepted ahead of its AW (then waiting for more WVALID would
    // deadlock a legal master).
    bool awr = U(rng) >= c.p_aw && (!c.aw_wait_w || wv || !wpre.empty());
    bool aw_open = !awq.empty() && awq.back().got <= awq.back().len;
    bool wr =
        U(rng) >= c.p_w && (!c.w_wait_aw || awv || aw_open || !awq.empty());

    int pick = -1;
    if (U(rng) >= c.p_rgap) {
      std::vector<int> ready;
      for (size_t i = 0; i < rq.size(); ++i)
        if (rq[i].ready <= cyc)
          ready.push_back((int)i);
      if (!ready.empty())
        pick = ready[rng() % ready.size()];
    }
    if (c.share && pick >= 0 && wr && wv) {
      if (U(rng) < 0.5)
        pick = -1;
      else
        wr = false;
    }
    bool bv = !bq.empty() && bq.front().t <= cyc && U(rng) >= c.p_b;
    top.p_m__arready.set(arr);
    top.p_m__awready.set(awr);
    top.p_m__wready.set(wr);
    top.p_m__rvalid.set(pick >= 0);
    top.p_m__bvalid.set(bv);
    top.p_m__bid.set(0u);
    top.p_m__bresp.set(0u);
    top.p_m__rresp.set(0u);
    if (pick >= 0) {
      RB &b = rq[pick];
      top.p_m__rid.set((unsigned)b.id);
      top.p_m__rlast.set(b.beat == b.len);
      top.p_m__rdata = mkv(ld(mem, b.addr + 32ull * b.beat));
    } else {
      top.p_m__rlast.set(false);
    }
    top.step();
    // ---- handshakes (master outputs are registered: unchanged by the inputs
    // just set)
    bool ar_hs = arv && arr, aw_hs = awv && awr, w_hs = wv && wr;
    if (ar_hs) {
      ++R.ar;
      check(expected_ar, ara, arl);
      R.ar_tail += arl == 0;
      if (top.p_m__arsize.get<unsigned>() != 5 ||
          top.p_m__arburst.get<unsigned>() != 1 || (ara & 31))
        ++R.viol_proto;
      if ((ara & 4095) + 32ull * (arl + 1) > 4096)
        ++R.viol_4k;
      for (auto &b : rq)
        if ((unsigned)b.id == ari)
          ++R.viol_id;
      uint64_t lo = ara, hi = ara + 32ull * (arl + 1);
      auto ov = [&](uint64_t a, int len) {
        return a < hi && lo < a + 32ull * (len + 1);
      };
      for (auto &w : awq)
        if (ov(w.addr, w.len))
          ++R.viol_raw;
      for (auto &b : bq)
        if (ov(b.w.addr, b.w.len))
          ++R.viol_raw;
      if (hi > MEM_BYTES)
        ++R.viol_proto;
      rq.push_back({ara, (int)arl, (int)ari, 0,
                    cyc + (uint64_t)ri(c.lat_min, c.lat_max), seq_issue++});
      R.max_out_model = std::max<uint64_t>(R.max_out_model, rq.size());
    }
    if (pick >= 0) {
      ++R.rbeats;
      RB &b = rq[pick];
      if (last_mid && last_rid != b.id)
        ++R.interleave;
      last_rid = b.id;
      last_mid = b.beat != b.len;
      if (b.beat == b.len) {
        if (b.seq != seq_done)
          ++R.ooo;
        ++seq_done;
        rq.erase(rq.begin() + pick);
      } else
        ++b.beat;
    }
    if (aw_hs) {
      ++R.aw;
      check(expected_aw, awa, awl);
      R.aw_tail += awl == 0;
      R.aw_only += !wr;
      if (top.p_m__awsize.get<unsigned>() != 5 ||
          top.p_m__awburst.get<unsigned>() != 1 || (awa & 31))
        ++R.viol_proto;
      if ((awa & 4095) + 32ull * (awl + 1) > 4096)
        ++R.viol_4k;
      if (awa + 32ull * (awl + 1) > MEM_BYTES)
        ++R.viol_proto;
      awq.push_back({awa, (int)awl, 0, {}});
    }
    if (w_hs) {
      R.w_only += !awr;
      ++R.wbeats;
      wpre.push_back({wd, wl});
      if (awq.empty() || awq.back().got > awq.back().len)
        ++R.w_before_aw;
      if (top.p_m__wstrb.get<uint32_t>() != 0xFFFFFFFFu)
        ++R.viol_proto;
    }
    while (!awq.empty() && !wpre.empty()) {
      AWE &a = awq.front();
      auto pr = wpre.front();
      wpre.pop_front();
      if (pr.second != (a.got == a.len))
        ++R.viol_wlast;
      a.data.push_back(pr.first);
      ++a.got;
      if (a.got == a.len + 1) {
        bq.push_back({cyc + (uint64_t)ri(c.b_min, c.b_max), a});
        awq.pop_front();
      }
    }
    if (bv) { // BREADY is tied high in the master (checked above)
      ++R.bresp;
      BE &b = bq.front();
      for (int k = 0; k <= b.w.len; ++k)
        st(mem, b.w.addr + 32ull * k, b.w.data[k]);
      bq.pop_front();
    }
    ar_pend = arv && !arr;
    ar_a = ara;
    ar_l = arl;
    ar_i = ari;
    aw_pend = awv && !awr;
    aw_a = awa;
    aw_l = awl;
    w_pend = wv && !wr;
    w_d = wd;
    w_l = wl;
    // ---- clock edge
    top.p_clk.set(true);
    top.step();
    top.p_clk.set(false);
    top.step();
  }
  if (top.p_err.get<unsigned>())
    throw std::runtime_error("streamer err=" + std::to_string(top.p_err.get<unsigned>()));
  if (cyc >= LIMIT || !expected_aw.empty() || !expected_ar.empty() ||
      !rq.empty() || !bq.empty() || !awq.empty() || !wpre.empty() ||
      R.schedule_errors || R.viol_4k || R.viol_proto || R.viol_wlast ||
      R.viol_raw || R.viol_id)
    throw std::runtime_error("AXI scoreboard or timeout failure");
  for (size_t i = 0; i < mem.size(); ++i)
    if (mem[i] != golden[i]) {
      if (R.mem_mismatch_words++ < 5)
        fprintf(stderr, "step %d addr %zx got %08x expected %08x\n", epoch,
                4 * i, mem[i], golden[i]);
    }
  R.cycles = cyc;
  R.busy = top.p_compute__cycles.get<unsigned>();
  R.stall_r = top.p_hbm__stall__cycles.get<unsigned>();
  R.sw = top.p_adamw__cycles.get<unsigned>();
  return R;
}
int main() try {
  Top top;
  std::ifstream image("hbm_init.txt"), descriptors("descriptors.txt"),
      expected("expected.txt");
  std::vector<uint32_t> mem(MEM_BYTES / 4, 0xa55aa55a);
  uint32_t a, w;
  while (image >> std::hex >> a >> w)
    mem.at(a / 4) = w;
  std::vector<Desc> prog;
  Desc d;
  while (descriptors >> std::hex >> d.ra >> d.rn >> d.wa >> d.wn >> d.mode >>
         d.fence)
    prog.push_back(d);
  if (prog.size() != 6)
    return 2;
  auto golden = mem;
  Cfg c = {"training", 80, 80,    .35,  .65,   .30, .40, .40,
           10,         80, false, true, false, 3,   0,   193};
  std::ofstream out("cycles.json");
  out.exceptions(std::ios::failbit | std::ios::badbit);
  // Optional DMA-format trace for testing the same readback checker as a board.
  std::ofstream trace;
  if (auto path = std::getenv("B2_TRACE")) {
    trace.exceptions(std::ios::failbit | std::ios::badbit);
    trace.open(path, std::ios::binary);
  }
  out << std::setprecision(17) << "[";
  auto fp32 = [&](uint64_t address) {
    float f;
    auto word = mem.at(address / 4);
    std::memcpy(&f, &word, sizeof(f));
    return double(f);
  };
  for (int epoch = 1; epoch <= 16; ++epoch) {
    unsigned n;
    if (!(expected >> std::dec >> n) || n != 608)
      throw std::runtime_error("bad golden file");
    for (unsigned i = 0; i < n; ++i) {
      if (!(expected >> std::hex >> a >> w))
        return 2;
      golden.at(a / 4) = w;
    }
    auto r = run(top, epoch, prog, mem, golden, c);
    if (r.mem_mismatch_words || !r.w_before_aw || !r.interleave || !r.ooo ||
        r.cycles != r.busy + r.sw + r.stall_r)
      return 1;
    if (trace.is_open()) {
      for (uint32_t word : mem)
        for (int shift = 0; shift < 32; shift += 8)
          trace.put(static_cast<char>((word >> shift) & 255));
      trace.flush();
    }
    double loss = 0;
    for (unsigned ctx = 0; ctx < 24; ++ctx) {
      const double y = fp32(prog[1].wa + 4 * ctx);
      const double target = fp32(prog[1].ra + 24 * 32 + 4 * ctx);
      loss += (y - target) * (y - target) / 32;
    }
    if (epoch > 1)
      out << ",";
    out << "{\"step\":" << epoch << ",\"cycles\":" << r.cycles
        << ",\"loss\":" << loss << ",\"compute_cycles\":" << r.busy
        << ",\"adamw_cycles\":" << r.sw << ",\"hbm_stall_cycles\":" << r.stall_r
        << ",\"read_beats\":" << r.rbeats << ",\"write_beats\":" << r.wbeats
        << ",\"w_before_aw\":" << r.w_before_aw
        << ",\"out_of_order_completions\":" << r.ooo
        << ",\"interleaved_beats\":" << r.interleave
        << ",\"word_mismatches\":" << r.mem_mismatch_words
        << ",\"protocol_violations\":" << r.viol_proto
        << ",\"boundary_crossings\":" << r.viol_4k << "}\n";
  }
  if (trace.is_open())
    trace.close();
  out << "]\n";
  out.close();
  return 0;
} catch (const std::exception &error) {
  std::fprintf(stderr, "trainer bench: %s\n", error.what());
  return 1;
}
