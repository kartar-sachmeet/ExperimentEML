// Claude Stage 4B read-only witness harness for Neon's aws_f2_v2 shell.
// Compiles against the unmodified CXXRTL model hardware/eml_fpga/aws_f2_v2/f2_v2_cxxrtl.cc
// (N_CLUSTERS=3, N_LANES=2, 16 contexts) and drives it only through AXI4-Lite.
//   W1: SLOT_IO_RDATA (0x2C) read while STATUS.busy=1 returns OKAY but not the
//       selected slot: the cluster's port-A address is the running program's
//       left operand whenever en=1.
//   W2: exp overflow saturation is non-monotone (inherited from v1 math):
//       eml(88.7256, 1) < eml(88.7159, 1).
#include "f2_v2_cxxrtl.cc"
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <cstdlib>
enum : uint8_t { CTRL = 0x00, STATUS = 0x04, PROG_LEN = 0x10, INSTR_ADDR = 0x14, INSTR_LO = 0x1C,
                 SLOT_LANE = 0x20, SLOT_ADDR = 0x24, SLOT_WDATA = 0x28, SLOT_RDATA = 0x2C,
                 SLOT_CTX = 0x30, SLOT_CLUSTER = 0x34 };
static uint32_t f2u(float x) { uint32_t w; std::memcpy(&w, &x, 4); return w; }
static float u2f(uint32_t w) { float x; std::memcpy(&x, &w, 4); return x; }
struct Drv {
  cxxrtl_design::p_eml__f2__champion__axi__top t;
  void tick() { t.p_aclk.set<uint32_t>(0); t.step(); t.p_aclk.set<uint32_t>(1); t.step(); }
  void reset() {
    t.p_aresetn.set<uint32_t>(0); t.p_s__axi__wstrb.set<uint32_t>(0xF);
    t.p_s__axi__bready.set<uint32_t>(1); t.p_s__axi__rready.set<uint32_t>(1);
    for (int i = 0; i < 8; ++i) tick();
    t.p_aresetn.set<uint32_t>(1);
    for (int i = 0; i < 6; ++i) tick();
  }
  unsigned wr(uint8_t a, uint32_t d) {
    t.p_s__axi__awaddr.set<uint32_t>(a); t.p_s__axi__awvalid.set<uint32_t>(1);
    t.p_s__axi__wdata.set<uint32_t>(d); t.p_s__axi__wvalid.set<uint32_t>(1);
    bool aw = false, w = false;
    for (int g = 0; g < 200; ++g) {
      bool awr = t.p_s__axi__awready.get<uint32_t>(), wrr = t.p_s__axi__wready.get<uint32_t>();
      tick();
      if (!aw && awr) { aw = true; t.p_s__axi__awvalid.set<uint32_t>(0); }
      if (!w && wrr) { w = true; t.p_s__axi__wvalid.set<uint32_t>(0); }
      if (aw && w && t.p_s__axi__bvalid.get<uint32_t>()) { unsigned r = t.p_s__axi__bresp.get<unsigned>(); tick(); return r; }
    }
    std::fprintf(stderr, "write timeout\n"); std::exit(2);
  }
  uint32_t rd(uint8_t a, unsigned* resp = nullptr) {
    t.p_s__axi__araddr.set<uint32_t>(a); t.p_s__axi__arvalid.set<uint32_t>(1);
    bool ar = false;
    for (int g = 0; g < 200; ++g) {
      bool arr = t.p_s__axi__arready.get<uint32_t>();
      tick();
      if (!ar && arr) { ar = true; t.p_s__axi__arvalid.set<uint32_t>(0); }
      if (ar && t.p_s__axi__rvalid.get<uint32_t>()) {
        uint32_t v = t.p_s__axi__rdata.get<uint32_t>();
        if (resp) *resp = t.p_s__axi__rresp.get<unsigned>();
        tick(); return v;
      }
    }
    std::fprintf(stderr, "read timeout\n"); std::exit(3);
  }
  void prog(const unsigned (*g)[3], unsigned n) {
    wr(CTRL, 0x08); wr(PROG_LEN, n); wr(INSTR_ADDR, 0);
    for (unsigned i = 0; i < n; ++i) wr(INSTR_LO, (g[i][0] << 18) | (g[i][1] << 9) | g[i][2]);
    for (int i = 0; i < 6; ++i) tick();
  }
  void put(unsigned c, unsigned ctx, unsigned lane, unsigned slot, float v) {
    wr(SLOT_CLUSTER, c); wr(SLOT_CTX, ctx); wr(SLOT_LANE, lane); wr(SLOT_ADDR, slot); wr(SLOT_WDATA, f2u(v));
  }
  uint32_t get(unsigned c, unsigned ctx, unsigned lane, unsigned slot, unsigned* resp = nullptr) {
    wr(SLOT_CLUSTER, c); wr(SLOT_CTX, ctx); wr(SLOT_LANE, lane); wr(SLOT_ADDR, slot); return rd(SLOT_RDATA, resp);
  }
  void wait_idle() { for (int g = 0; g < 2000000 && (rd(STATUS) & 1); ++g) {} }
};
int main() {
  Drv d; d.reset();
  // W1: 400 gates slot10 = eml(slot1, slot2); slot 5 holds a sentinel.
  static unsigned g1[400][3];
  for (auto& g : g1) { g[0] = 10; g[1] = 1; g[2] = 2; }
  d.prog(g1, 400);
  d.put(0, 0, 0, 1, 0.5f); d.put(0, 0, 0, 2, 2.0f); d.put(0, 0, 0, 5, 123.0f);
  unsigned idle_resp = 0; uint32_t idle_word = d.get(0, 0, 0, 5, &idle_resp);
  unsigned sresp = d.wr(CTRL, 0x09);
  unsigned st0 = d.rd(STATUS);
  unsigned busy_resp = 9; uint32_t busy_word = d.rd(SLOT_RDATA, &busy_resp);
  unsigned st1 = d.rd(STATUS);
  d.wait_idle();
  unsigned after_resp = 0; uint32_t after_word = d.get(0, 0, 0, 5, &after_resp);
  std::printf("{\"W1_read_during_busy\":{\"start_bresp\":%u,\"status_before_read\":\"0x%08x\",\"status_after_read\":\"0x%08x\","
              "\"selected\":\"cluster0 ctx0 lane0 slot5\",\"idle_read\":%g,\"idle_rresp\":%u,\"busy_read\":%g,\"busy_read_hex\":\"%08x\",\"busy_rresp\":%u,"
              "\"after_read\":%g,\"after_rresp\":%u},", sresp, st0, st1, u2f(idle_word), idle_resp, u2f(busy_word), busy_word, busy_resp,
              u2f(after_word), after_resp);
  // W2: one gate slot3 = eml(slot1, slot2), contexts 0 and 1 of cluster 0 lane 0.
  static const unsigned g2[1][3] = {{3, 1, 2}};
  d.prog(g2, 1);
  const float as[4] = {88.0f, 88.7159042f, 88.7255783f, 100.0f};
  for (unsigned i = 0; i < 4; ++i) { d.put(0, i, 0, 1, as[i]); d.put(0, i, 0, 2, 1.0f); }
  d.wr(CTRL, 0x09); d.wait_idle();
  std::printf("\"W2_overflow_saturation\":{\"b\":1.0,\"points\":[");
  for (unsigned i = 0; i < 4; ++i)
    std::printf("%s{\"a\":%.7g,\"out\":%.8g,\"hex\":\"%08x\"}", i ? "," : "", as[i], u2f(d.get(0, i, 0, 3)), d.get(0, i, 0, 3));
  std::printf("],\"status\":\"0x%08x\"}}\n", d.rd(STATUS));
  return 0;
}
