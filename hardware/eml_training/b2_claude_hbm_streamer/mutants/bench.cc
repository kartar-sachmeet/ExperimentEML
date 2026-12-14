// bench_hbm2_cxxrtl.cc -- CXXRTL bench for eml_b2_channel against an adversarial HBM2 AXI slave.
//
// Slave model (one pseudo-channel):
//   - read latency per burst: fixed or uniform [lat_min, lat_max] cycles from the AR handshake
//   - ARREADY / AWREADY / WREADY deasserted at random, RVALID gaps, BVALID delays
//   - R beats from all bursts whose latency has elapsed are picked at random each cycle:
//     out-of-order completion and beat interleaving across RIDs
//   - optional shared bandwidth: at most one R or W beat per cycle in total
//   - optional AXI waiting policies: AWREADY waits for WVALID (or for already-buffered W data),
//     WREADY waits for AWVALID
//   - writes are committed to memory when B is sent
// Checker: VALID held and payload stable until READY; ARSIZE/AWSIZE = 32 B, INCR, 32 B
// alignment; no burst crosses 4 KiB; ARID not reused while outstanding; WLAST on the last beat
// only; RREADY/BREADY high; RAW hazard (AR overlaps a write not yet acknowledged).
// Golden: the program run sequentially on a copy of memory gives the expected observed read
// beats (in order) and the final memory, compared bit for bit.
#include "b2_cxxrtl.cc"
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdio>
#include <deque>
#include <random>
#include <string>
#include <vector>
#include <cstdlib>

using Top = cxxrtl_design::p_eml__b2__channel;
typedef std::array<uint32_t, 8> Beat;
enum { M_READ = 0, M_SPILL = 1, M_STEP = 2 };

struct Desc { uint64_t ra; int rn; uint64_t wa; int wn; int mode; int fence; };
struct Cfg {
  std::string name; int lat_min, lat_max; double p_ar, p_aw, p_w, p_rgap, p_b; int b_min, b_max;
  bool share, aw_wait_w, w_wait_aw; int max_len; int cpb; uint64_t seed;
};

static const uint64_t MEM_BYTES = 40ull << 20;

static uint32_t sra(uint32_t x, int s) { return (uint32_t)((int32_t)x >> s); }
static Beat f_spill(const Beat& b) { Beat o; for (int i = 0; i < 8; ++i) o[i] = (b[i] ^ (b[i] >> 3)) + 0x9E3779B9u; return o; }
static Beat f_step(const Beat& b) {
  Beat o;
  for (int r = 0; r < 2; ++r) {
    uint32_t w = b[4*r], m = b[4*r+1], v = b[4*r+2], g = b[4*r+3];
    uint32_t ag = (g >> 31) ? 0u - g : g;
    uint32_t m1 = m + sra(g - m, 3), v1 = v + sra(ag - v, 4), w1 = w - sra(m1, 6) - sra(w, 12);
    o[4*r] = w1; o[4*r+1] = m1; o[4*r+2] = v1; o[4*r+3] = 0;
  }
  return o;
}
static Beat ld(const std::vector<uint32_t>& m, uint64_t a) { Beat b; for (int i = 0; i < 8; ++i) b[i] = m[a/4 + i]; return b; }
static void st(std::vector<uint32_t>& m, uint64_t a, const Beat& b) { for (int i = 0; i < 8; ++i) m[a/4 + i] = b[i]; }
template <size_t N> static Beat getb(const cxxrtl::value<N>& v) { Beat b; for (int i = 0; i < 8; ++i) b[i] = v.data[i]; return b; }
static cxxrtl::value<256> mkv(const Beat& b) { cxxrtl::value<256> v; for (int i = 0; i < 8; ++i) v.data[i] = b[i]; return v; }

struct Obs { int tile, beat; Beat data; };
struct Result {
  std::string prog, cfg; int mode = -1, cpb = 0; bool pass = false, timeout = false;
  uint64_t ar_tail=0, aw_tail=0, aw_only=0, w_only=0, schedule_errors=0;
  uint64_t cycles = 0, ar = 0, aw = 0, rbeats = 0, wbeats = 0, bresp = 0;
  uint64_t viol_4k = 0, viol_proto = 0, viol_raw = 0, viol_wlast = 0, viol_id = 0;
  uint64_t obs_mismatch = 0, obs_count = 0, obs_expected = 0, mem_mismatch_words = 0;
  uint64_t ooo = 0, interleave = 0, max_out_model = 0, max_out_rtl = 0, err = 0, w_before_aw = 0;
  uint64_t busy = 0, sw = 0, stall_r = 0, stall_w = 0, warm = 0;
  double eff = 0, stall_frac = 0;
};

static Result run(const std::string& pname, const std::vector<Desc>& prog, std::vector<uint32_t> mem, const Cfg& c) {
  Result R; R.prog = pname; R.cfg = c.name; R.cpb = c.cpb;
  std::mt19937_64 rng(c.seed);
  std::uniform_real_distribution<double> U(0, 1);
  auto ri = [&](int a, int b) { return a + (int)(rng() % (uint64_t)(b - a + 1)); };

  // golden
  std::vector<uint32_t> g = mem; std::vector<Obs> exp_obs;
  for (size_t t = 0; t < prog.size(); ++t) {
    const Desc& d = prog[t]; std::vector<Beat> out;
    for (int k = 0; k < d.rn; ++k) {
      Beat b = ld(g, d.ra + 32ull*k); exp_obs.push_back({(int)t, k, b});
      if (d.mode == M_SPILL) out.push_back(f_spill(b)); else if (d.mode == M_STEP) out.push_back(f_step(b));
    }
    for (size_t k = 0; k < out.size(); ++k) st(g, d.wa + 32ull*k, out[k]);
  }
  R.obs_expected = exp_obs.size();

  Top top;
  auto tick = [&]() { top.p_clk.set(false); top.step(); top.p_clk.set(true); top.step(); };
  auto zero_in = [&]() {
    top.p_m__arready.set(false); top.p_m__rvalid.set(false); top.p_m__awready.set(false);
    top.p_m__wready.set(false); top.p_m__bvalid.set(false); top.p_desc__we.set(false); top.p_start.set(false);
  };
  zero_in(); top.p_rst.set(true); tick(); tick(); top.p_rst.set(false);
  top.p_cfg__max__len.set((unsigned)c.max_len); top.p_cfg__cpb.set((unsigned)c.cpb);
  for (size_t t = 0; t < prog.size(); ++t) {
    const Desc& d = prog[t];
    top.p_desc__we.set(true); top.p_desc__idx.set((unsigned)t);
    top.p_desc__rd__addr.set(d.ra); top.p_desc__rd__beats.set((unsigned)d.rn);
    top.p_desc__wr__addr.set(d.wa); top.p_desc__wr__beats.set((unsigned)d.wn);
    top.p_desc__mode.set((unsigned)d.mode); top.p_desc__fence.set((bool)d.fence);
    tick();
  }
  top.p_desc__we.set(false); top.p_n__tiles.set((unsigned)prog.size());
  top.p_start.set(true); tick(); top.p_start.set(false);

  struct RB { uint64_t addr; int len, id, beat; uint64_t ready, seq; };
  struct AWE { uint64_t addr; int len, got; std::vector<Beat> data; };
  struct BE { uint64_t t; AWE w; };
  std::vector<RB> rq; std::deque<AWE> awq; std::deque<std::pair<Beat, bool>> wpre; std::deque<BE> bq;
  uint64_t seq_issue = 0, seq_done = 0; int last_rid = -1; bool last_mid = false;
  // stability tracking
  bool ar_pend = false, aw_pend = false, w_pend = false;
  uint64_t ar_a = 0, aw_a = 0; unsigned ar_l = 0, ar_i = 0, aw_l = 0; Beat w_d{}; bool w_l = false;
  // Independent address/length reference. Build each request from its byte interval.
  std::deque<std::pair<uint64_t,unsigned>> expected_ar, expected_aw;
  auto plan = [&](auto& q, uint64_t a, int n) {
    while (n>0) {
      int take=std::min({n,c.max_len+1,int((4096-(a%4096))/32)});
      if (take<=0) throw std::runtime_error("unaligned scoreboard input");
      q.emplace_back(a,take-1); a+=32ull*take; n-=take;
    }
  };
  for(auto &d:prog) {plan(expected_ar,d.ra,d.rn); plan(expected_aw,d.wa,d.wn);}
  auto check = [&](auto& q, uint64_t addr, unsigned len) {
    if(q.empty() || q.front()!=std::make_pair(addr,len)) ++R.schedule_errors;
    if(!q.empty()) q.pop_front();
  };
  size_t oi = 0;
  const uint64_t LIMIT = getenv("B2LIM") ? strtoull(getenv("B2LIM"),0,10) : 40000000ull;
  uint64_t cyc = 0;
  top.p_clk.set(false); top.step();
  for (; cyc < LIMIT; ++cyc) {
    // ---- observe master outputs
    bool arv = top.p_m__arvalid.get<bool>(), awv = top.p_m__awvalid.get<bool>(), wv = top.p_m__wvalid.get<bool>();
    uint64_t ara = top.p_m__araddr.get<uint64_t>(), awa = top.p_m__awaddr.get<uint64_t>();
    unsigned arl = top.p_m__arlen.get<unsigned>(), ari = top.p_m__arid.get<unsigned>(), awl = top.p_m__awlen.get<unsigned>();
    Beat wd = getb(top.p_m__wdata); bool wl = top.p_m__wlast.get<bool>();
    if (ar_pend && !(arv && ara == ar_a && arl == ar_l && ari == ar_i)) ++R.viol_proto;
    if (aw_pend && !(awv && awa == aw_a && awl == aw_l)) ++R.viol_proto;
    if (w_pend && !(wv && wd == w_d && wl == w_l)) ++R.viol_proto;
    if (!top.p_m__rready.get<bool>() || !top.p_m__bready.get<bool>()) ++R.viol_proto;
    if (top.p_obs__valid.get<bool>()) {
      Obs o{(int)top.p_obs__tile.get<unsigned>(), (int)top.p_obs__beat.get<unsigned>(), getb(top.p_obs__data)};
      if (oi >= exp_obs.size() || exp_obs[oi].tile != o.tile || exp_obs[oi].beat != o.beat || exp_obs[oi].data != o.data) ++R.obs_mismatch;
      ++oi; ++R.obs_count;
    }
    if (top.p_done.get<bool>()) break;
    // ---- slave decisions
    bool arr = U(rng) >= c.p_ar;
    // AWREADY may wait for WVALID (AXI A3.3.1) unless this burst's W data has already been
    // accepted ahead of its AW (then waiting for more WVALID would deadlock a legal master).
    bool awr = U(rng) >= c.p_aw && (!c.aw_wait_w || wv || !wpre.empty());
    bool aw_open = !awq.empty() && awq.back().got <= awq.back().len;
    bool wr = U(rng) >= c.p_w && (!c.w_wait_aw || awv || aw_open || !awq.empty());
    if (c.name=="cross_review") {
      // Give the data channel and address channel long disjoint service windows.
      awr = (cyc%521)>=320;
      wr = (cyc%521)<320 && (cyc%8)==0;
    }
    int pick = -1;
    if (U(rng) >= c.p_rgap) {
      std::vector<int> ready;
      for (size_t i = 0; i < rq.size(); ++i) if (rq[i].ready <= cyc) ready.push_back((int)i);
      if (!ready.empty()) pick = ready[rng() % ready.size()];
    }
    if (c.share && pick >= 0 && wr && wv) { if (U(rng) < 0.5) pick = -1; else wr = false; }
    bool bv = !bq.empty() && bq.front().t <= cyc && U(rng) >= c.p_b;
    top.p_m__arready.set(arr); top.p_m__awready.set(awr); top.p_m__wready.set(wr);
    top.p_m__rvalid.set(pick >= 0); top.p_m__bvalid.set(bv); top.p_m__bid.set(0u); top.p_m__bresp.set(0u);
    top.p_m__rresp.set(0u);
    if (pick >= 0) {
      RB& b = rq[pick];
      top.p_m__rid.set((unsigned)b.id); top.p_m__rlast.set(b.beat == b.len);
      top.p_m__rdata = mkv(ld(mem, b.addr + 32ull*b.beat));
    } else { top.p_m__rlast.set(false); }
    top.step();
    // ---- handshakes (master outputs are registered: unchanged by the inputs just set)
    bool ar_hs = arv && arr, aw_hs = awv && awr, w_hs = wv && wr;
    if (ar_hs) {
      ++R.ar; check(expected_ar,ara,arl); R.ar_tail += arl==0;
      if (top.p_m__arsize.get<unsigned>() != 5 || top.p_m__arburst.get<unsigned>() != 1 || (ara & 31)) ++R.viol_proto;
      if ((ara & 4095) + 32ull*(arl + 1) > 4096) ++R.viol_4k;
      for (auto& b : rq) if ((unsigned)b.id == ari) ++R.viol_id;
      uint64_t lo = ara, hi = ara + 32ull*(arl + 1);
      auto ov = [&](uint64_t a, int len) { return a < hi && lo < a + 32ull*(len + 1); };
      for (auto& w : awq) if (ov(w.addr, w.len)) ++R.viol_raw;
      for (auto& b : bq) if (ov(b.w.addr, b.w.len)) ++R.viol_raw;
      if (hi > MEM_BYTES) ++R.viol_proto;
      rq.push_back({ara, (int)arl, (int)ari, 0, cyc + (uint64_t)ri(c.lat_min, c.lat_max), seq_issue++});
      R.max_out_model = std::max<uint64_t>(R.max_out_model, rq.size());
    }
    if (pick >= 0) {
      ++R.rbeats;
      RB& b = rq[pick];
      if (last_mid && last_rid != b.id) ++R.interleave;
      last_rid = b.id; last_mid = b.beat != b.len;
      if (b.beat == b.len) { if (b.seq != seq_done) ++R.ooo; ++seq_done; rq.erase(rq.begin() + pick); }
      else ++b.beat;
    }
    if (aw_hs) {
      ++R.aw; check(expected_aw,awa,awl); R.aw_tail += awl==0; R.aw_only += !wr;
      if (top.p_m__awsize.get<unsigned>() != 5 || top.p_m__awburst.get<unsigned>() != 1 || (awa & 31)) ++R.viol_proto;
      if ((awa & 4095) + 32ull*(awl + 1) > 4096) ++R.viol_4k;
      if (awa + 32ull*(awl + 1) > MEM_BYTES) ++R.viol_proto;
      awq.push_back({awa, (int)awl, 0, {}});
    }
    if (w_hs) {
      R.w_only += !awr; ++R.wbeats; wpre.push_back({wd, wl});
      if (awq.empty() || awq.back().got > awq.back().len) ++R.w_before_aw;
      if (top.p_m__wstrb.get<uint32_t>() != 0xFFFFFFFFu) ++R.viol_proto;
    }
    while (!awq.empty() && !wpre.empty()) {
      AWE& a = awq.front();
      auto pr = wpre.front(); wpre.pop_front();
      if (pr.second != (a.got == a.len)) ++R.viol_wlast;
      a.data.push_back(pr.first); ++a.got;
      if (a.got == a.len + 1) { bq.push_back({cyc + (uint64_t)ri(c.b_min, c.b_max), a}); awq.pop_front(); }
    }
    if (bv) {  // BREADY is tied high in the master (checked above)
      ++R.bresp;
      BE& b = bq.front();
      for (int k = 0; k <= b.w.len; ++k) st(mem, b.w.addr + 32ull*k, b.w.data[k]);
      bq.pop_front();
    }
    ar_pend = arv && !arr; ar_a = ara; ar_l = arl; ar_i = ari;
    aw_pend = awv && !awr; aw_a = awa; aw_l = awl;
    w_pend = wv && !wr; w_d = wd; w_l = wl;
    // ---- clock edge
    top.p_clk.set(true); top.step(); top.p_clk.set(false); top.step();
  }
  if (cyc >= LIMIT) fprintf(stderr, "HANG rq=%zu awq=%zu wpre=%zu bq=%zu awv=%d wv=%d arv=%d | r_tile=%u r_act=%u w_tile=%u w_act=%u aw=%u b=%u wq=%u wf=%u cl=%u wbs=%x rbs=%x idbusy=%x c_tiles=%u c_act=%u\n",
    rq.size(), awq.size(), wpre.size(), bq.size(), top.p_m__awvalid.get<int>(), top.p_m__wvalid.get<int>(), top.p_m__arvalid.get<int>(),
    top.p_s_2e_r__tile.get<unsigned>(), top.p_s_2e_r__act.get<unsigned>(), top.p_s_2e_w__tile.get<unsigned>(), top.p_s_2e_w__act.get<unsigned>(),
    top.p_s_2e_aw__cnt.get<unsigned>(), top.p_s_2e_b__cnt.get<unsigned>(), top.p_s_2e_wq__n.get<unsigned>(), top.p_s_2e_wf__n.get<unsigned>(),
    top.p_s_2e_cl.get<unsigned>(), top.p_s_2e_wbs.get<unsigned>(), top.p_s_2e_rbs.get<unsigned>(), top.p_s_2e_idbusy.get<unsigned>(),
    top.p_c_2e_tiles__done.get<unsigned>(), top.p_c_2e_act.get<unsigned>());
  R.cycles = cyc; R.timeout = cyc >= LIMIT;
  if (!wpre.empty() || !awq.empty() || !bq.empty() || !rq.empty()) ++R.viol_proto;
  for (size_t i = 0; i < mem.size(); ++i) if (mem[i] != g[i]) ++R.mem_mismatch_words;
  R.max_out_rtl = top.p_max__rd__out.get<unsigned>(); R.err = top.p_err.get<unsigned>();
  R.busy = top.p_n__busy.get<uint32_t>(); R.sw = top.p_n__switch.get<uint32_t>();
  R.stall_r = top.p_n__stall__r.get<uint32_t>(); R.stall_w = top.p_n__stall__w.get<uint32_t>(); R.warm = top.p_n__warmup.get<uint32_t>();
  double tot = (double)(R.busy + R.sw + R.stall_r + R.stall_w);
  R.eff = tot > 0 ? R.busy / tot : 0; R.stall_frac = tot > 0 ? (R.stall_r + R.stall_w) / tot : 0;
  R.pass = expected_ar.empty() && expected_aw.empty() && !R.schedule_errors && !R.timeout && R.viol_4k == 0 && R.viol_proto == 0 && R.viol_raw == 0 && R.viol_wlast == 0 && R.viol_id == 0
           && R.obs_mismatch == 0 && R.obs_count == R.obs_expected && R.mem_mismatch_words == 0 && R.err == 0;
  return R;
}

static void init_mem(std::vector<uint32_t>& m, uint64_t seed) {
  std::mt19937_64 r(seed);
  for (auto& w : m) w = (uint32_t)r();
}

static void json(FILE* f, const Result& r, bool comma) {
  fprintf(f, "  {\"program\":\"%s\",\"cfg\":\"%s\",\"cpb\":%d,\"pass\":%s,\"timeout\":%s,\"cycles\":%llu,"
             "\"ar\":%llu,\"aw\":%llu,\"r_beats\":%llu,\"w_beats\":%llu,\"b\":%llu,"
             "\"viol_4k\":%llu,\"viol_protocol\":%llu,\"viol_raw_hazard\":%llu,\"viol_wlast\":%llu,\"viol_id_reuse\":%llu,"
             "\"obs_beats\":%llu,\"obs_expected\":%llu,\"obs_mismatch\":%llu,\"mem_mismatch_words\":%llu,\"err_flags\":%llu,"
             "\"out_of_order_bursts\":%llu,\"interleaved_beats\":%llu,\"w_before_aw\":%llu,\"max_outstanding_reads\":%llu,"
             "\"busy\":%llu,\"switch\":%llu,\"stall_r\":%llu,\"stall_w\":%llu,\"warmup\":%llu,\"compute_eff\":%.6f,\"stall_frac\":%.6f}%s\n",
          r.prog.c_str(), r.cfg.c_str(), r.cpb, r.pass ? "true" : "false", r.timeout ? "true" : "false",
          (unsigned long long)r.cycles, (unsigned long long)r.ar, (unsigned long long)r.aw, (unsigned long long)r.rbeats,
          (unsigned long long)r.wbeats, (unsigned long long)r.bresp, (unsigned long long)r.viol_4k, (unsigned long long)r.viol_proto,
          (unsigned long long)r.viol_raw, (unsigned long long)r.viol_wlast, (unsigned long long)r.viol_id,
          (unsigned long long)r.obs_count, (unsigned long long)r.obs_expected, (unsigned long long)r.obs_mismatch,
          (unsigned long long)r.mem_mismatch_words, (unsigned long long)r.err, (unsigned long long)r.ooo,
          (unsigned long long)r.interleave, (unsigned long long)r.w_before_aw, (unsigned long long)r.max_out_rtl,
          (unsigned long long)r.busy, (unsigned long long)r.sw, (unsigned long long)r.stall_r, (unsigned long long)r.stall_w,
          (unsigned long long)r.warm, r.eff, r.stall_frac, comma ? "," : "");
}

int main(int argc, char** argv) {
  const char* out = argc > 1 ? argv[1] : "cxxrtl_b2_report.json";
  std::vector<uint32_t> base(MEM_BYTES / 4);
  init_mem(base, 2025);

  if (getenv("B2CROSS")) {
    Cfg c{"cross_review",60,90,0,0,0,0,0,350,650,false,false,false,127,1,44};
    std::vector<Desc> p;
    for(int t=0;t<6;t++) {
      const uint64_t off=t%2?0x1fc0:0xfe0;
      int count=(4096-(off%4096))/32 + 3*128 + 1;
      p.push_back({0x10000ull*t+off,count,0x100000ull+0x10000ull*t+off,count,M_SPILL,0});
    }
    p.push_back({p.back().wa,p.back().wn,0,0,M_READ,1});
    Result r=run("four_page_splits",p,base,c);
    FILE *f=fopen(out,"w");
    fprintf(f,"{\"pass\":%d,\"ar_len_zero\":%llu,\"aw_len_zero\":%llu,\"aw_only\":%llu,\"w_only\":%llu,\"schedule_errors\":%llu,\"ooo\":%llu,\"interleaved\":%llu,\"max_out\":%llu,\"write_stalls\":%llu,\"responses\":%llu,\"aw\":%llu,\"cycles\":%llu,\"bad_words\":%llu}\n",
      r.pass,(unsigned long long)r.ar_tail,(unsigned long long)r.aw_tail,(unsigned long long)r.aw_only,(unsigned long long)r.w_only,(unsigned long long)r.schedule_errors,(unsigned long long)r.ooo,(unsigned long long)r.interleave,(unsigned long long)r.max_out_model,(unsigned long long)r.stall_w,(unsigned long long)r.bresp,(unsigned long long)r.aw,(unsigned long long)r.cycles,(unsigned long long)r.mem_mismatch_words);
    fclose(f);return r.pass?0:1;
  }
  // ---- training-step program: forward (weights -> checkpoint spill), backward (checkpoint
  // restore, reverse order, fenced), optimizer step in place, fenced re-read of updated state.
  std::vector<Desc> train;
  const uint64_t W0 = 0x001007E0, C0 = 0x00800020, S0 = 0x01000FE0;
  const int fw[8] = {2048, 2047, 1500, 2048, 1, 777, 2048, 1024};
  const int sn[8] = {2048, 2048, 1999, 2048, 64, 2048, 513, 2048};
  uint64_t wo[9] = {0}, so[9] = {0};
  for (int t = 0; t < 8; ++t) { wo[t+1] = wo[t] + 32ull*fw[t]; so[t+1] = so[t] + 32ull*sn[t]; }
  for (int t = 0; t < 8; ++t) train.push_back({W0 + wo[t], fw[t], C0 + wo[t], fw[t], M_SPILL, 0});
  for (int t = 7; t >= 0; --t) train.push_back({C0 + wo[t], fw[t], 0, 0, M_READ, t == 7});
  for (int t = 0; t < 8; ++t) train.push_back({S0 + so[t], sn[t], S0 + so[t], sn[t], M_STEP, 0});
  for (int t = 0; t < 4; ++t) train.push_back({S0 + so[t], sn[t], 0, 0, M_READ, t == 0});

  std::vector<Cfg> cfgs = {
    {"ideal_lat80_len16",          80,  80, 0.0, 0.0, 0.0, 0.0, 0.0,  20,  20, false, false, false,  15, 1, 0},
    {"jitter35_120_stall30_len16", 35, 120, 0.3, 0.3, 0.3, 0.3, 0.3,  10,  80, false, false, false,  15, 1, 0},
    {"jitter_stall50_len128_waits",35, 120, 0.5, 0.5, 0.5, 0.5, 0.5,  10, 150, false, true,  true,  127, 1, 0},
    {"jitter_stall30_shared_len128",35,120, 0.3, 0.3, 0.3, 0.3, 0.3,  10,  80, true,  true,  false, 127, 3, 0},
    {"stall70_len8_slowB",         80,  80, 0.7, 0.7, 0.7, 0.7, 0.7, 100, 400, false, false, true,    7, 2, 0},
  };
  std::vector<Result> res;
  for (auto& c0 : cfgs) for (uint64_t s = 1; s <= 3; ++s) {
    Cfg c = c0; c.seed = s;
    if (getenv("B2ONLY") && c.name != getenv("B2ONLY")) continue;
    res.push_back(run("train_step_28_tiles", train, base, c));
    const Result& r = res.back();
    fprintf(stderr, "%-30s seed %llu pass=%d cyc=%llu ooo=%llu il=%llu out=%llu 4k=%llu proto=%llu raw=%llu obs_mm=%llu mem_mm=%llu\n",
            c.name.c_str(), (unsigned long long)s, r.pass, (unsigned long long)r.cycles, (unsigned long long)r.ooo,
            (unsigned long long)r.interleave, (unsigned long long)r.max_out_rtl, (unsigned long long)r.viol_4k,
            (unsigned long long)r.viol_proto, (unsigned long long)r.viol_raw, (unsigned long long)r.obs_mismatch,
            (unsigned long long)r.mem_mismatch_words);
  }

  // ---- overlap sweep: 16 tiles x 2048 beats, one mode, no fences
  std::vector<Cfg> ocfg = {
    {"nominal_jitter35_120_stall30", 35, 120, 0.3, 0.3, 0.3, 0.3, 0.3, 10, 80, false, false, false, 15, 1, 7},
    {"shared_rw_jitter_stall30",     35, 120, 0.3, 0.3, 0.3, 0.3, 0.3, 10, 80, true,  false, false, 15, 1, 7},
  };
  const char* mname[3] = {"read_weights", "spill_checkpoint", "optimizer_step"};
  if (!getenv("B2SKIPSWEEP")) for (auto& c0 : ocfg) for (int mode = 0; mode < 3; ++mode) for (int cpb : {1, 2, 4, 8}) {
    std::vector<Desc> p;
    for (int t = 0; t < 16; ++t) {
      uint64_t ra = 0x00200000 + 65536ull*t;
      if (mode == M_READ) p.push_back({ra, 2048, 0, 0, M_READ, 0});
      else if (mode == M_SPILL) p.push_back({ra, 2048, 0x01400000 + 65536ull*t, 2048, M_SPILL, 0});
      else p.push_back({ra, 2048, ra, 2048, M_STEP, 0});
    }
    Cfg c = c0; c.cpb = cpb;
    res.push_back(run(std::string("overlap_") + mname[mode], p, base, c));
    res.back().mode = mode;
    const Result& r = res.back();
    fprintf(stderr, "%-30s %-24s cpb %d pass=%d eff=%.4f stall=%.4f cyc=%llu\n", c.name.c_str(), mname[mode], cpb, r.pass,
            r.eff, r.stall_frac, (unsigned long long)r.cycles);
  }
  FILE* f = fopen(out, "w");
  bool all = true; for (auto& r : res) all = all && r.pass;
  fprintf(f, "{\"all_pass\":%s,\"runs\":[\n", all ? "true" : "false");
  for (size_t i = 0; i < res.size(); ++i) json(f, res[i], i + 1 < res.size());
  fprintf(f, "]}\n"); fclose(f);
  printf("all_pass=%d runs=%zu\n", all, res.size());
  return all ? 0 : 1;
}
