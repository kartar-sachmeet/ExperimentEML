// CXXRTL driver for eml_lns_train_top: loads program, leaves and initial weights
// through the host ports, then runs STEP commands (FWD, BWD, RED, ADAM, BCAST fully
// on chip) and dumps per-step losses, gradients, optimizer state and cycle counts.
#include "model.cc"
#include <cstdio>
#include <cstdint>
#include <cstdlib>
#include <vector>
#include <string>

using namespace cxxrtl_design;
static p_eml__lns__train__top top;
static uint64_t cyc = 0;
static uint64_t phase_cycles[8];

static void tick() {
  top.p_clk.set<bool>(true); top.step();
  top.p_clk.set<bool>(false); top.step();
  cyc++;
  phase_cycles[top.p_phase__o.get<unsigned>()]++;
}

int main(int argc, char **argv) {
  if (argc < 3) { fprintf(stderr, "usage: train_bench in.txt out.txt\n"); return 2; }
  FILE *in = fopen(argv[1], "r");
  FILE *out = fopen(argv[2], "w");
  unsigned len, nw, k1, k2, kwd, wd_en, steps, nlanes, nctx;
  long long llr; unsigned long long eps, seed;
  if (fscanf(in, "cfg %u %u %u %u %u %u %lld %llx %llx %u %u %u", &len, &nw, &k1, &k2, &kwd, &wd_en,
             &llr, &eps, &seed, &steps, &nlanes, &nctx) != 12) return 3;
  top.p_rst.set<bool>(true); tick(); tick(); top.p_rst.set<bool>(false);
  top.p_cfg__len.set<unsigned>(len); top.p_cfg__nw.set<unsigned>(nw);
  top.p_cfg__k1.set<unsigned>(k1); top.p_cfg__k2.set<unsigned>(k2); top.p_cfg__kwd.set<unsigned>(kwd);
  top.p_cfg__wd__en.set<bool>(wd_en); top.p_cfg__llr.set<uint32_t>((uint32_t)llr);
  top.p_cfg__eps.set<uint64_t>(eps); top.p_cfg__seed.set<uint64_t>(seed);
  unsigned n; unsigned long long w;
  if (fscanf(in, " prog %u", &n) != 1) return 4;
  for (unsigned i = 0; i < n; i++) {
    if (fscanf(in, "%llx", &w) != 1) return 5;
    top.p_h__prog__we.set<bool>(true); top.p_h__prog__a.set<unsigned>(i); top.p_h__prog__d.set<uint64_t>(w); tick();
  }
  top.p_h__prog__we.set<bool>(false);
  if (fscanf(in, " slots %u", &n) != 1) return 6;
  for (unsigned i = 0; i < n; i++) {
    unsigned l, c, s;
    if (fscanf(in, "%u %u %u %llx", &l, &c, &s, &w) != 4) return 7;
    top.p_h__slot__we.set<bool>(true); top.p_h__lane.set<unsigned>(l); top.p_h__ctx.set<unsigned>(c);
    top.p_h__slot.set<unsigned>(s); top.p_h__slot__d.set<uint64_t>(w); tick();
  }
  top.p_h__slot__we.set<bool>(false);
  if (fscanf(in, " w %u", &n) != 1) return 8;
  for (unsigned i = 0; i < n; i++) {
    if (fscanf(in, "%llx", &w) != 1) return 9;
    for (unsigned sel = 0; sel < 3; sel++) {
      top.p_h__st__we.set<bool>(true); top.p_h__st__sel.set<unsigned>(sel); top.p_h__st__a.set<unsigned>(i);
      top.p_h__st__d.set<uint64_t>(sel == 0 ? w : 0); tick();
    }
  }
  top.p_h__st__we.set<bool>(false);
  auto run = [&](unsigned cmd) {
    top.p_cmd.set<unsigned>(cmd); top.p_start.set<bool>(true); tick(); top.p_start.set<bool>(false);
    uint64_t guard = 0;
    while (top.p_busy.get<bool>()) { tick(); if (++guard > 50000000ULL) { fprintf(stderr, "hang\n"); exit(10); } }
  };
  auto st_read = [&](unsigned sel, unsigned a) {
    top.p_h__st__sel.set<unsigned>(sel); top.p_h__st__a.set<unsigned>(a); tick(); tick();
    return top.p_h__st__q.get<uint64_t>();
  };
  if (argc >= 5 && std::string(argv[3]) == "fb") {
    // stress mode: FWD then BWD only, dump every slot of every context after each pass
    unsigned ns = (unsigned)atoi(argv[4]);
    auto dump = [&](const char *tag) {
      fprintf(out, "%s flags %u\n", tag, top.p_flags.get<unsigned>());
      for (unsigned l = 0; l < nlanes; l++)
        for (unsigned c = 0; c < nctx; c++) {
          fprintf(out, "S %u %u", l, c);
          for (unsigned s = 0; s < ns; s++) {
            top.p_h__slot__re.set<bool>(true); top.p_h__lane.set<unsigned>(l); top.p_h__ctx.set<unsigned>(c);
            top.p_h__slot.set<unsigned>(s); tick(); top.p_h__slot__re.set<bool>(false); tick(); tick(); tick();
            fprintf(out, " %llx", (unsigned long long)top.p_h__slot__q.get<uint64_t>());
          }
          fprintf(out, "\n");
        }
    };
    uint64_t c0 = cyc; run(1); fprintf(out, "fwd_cycles %llu\n", (unsigned long long)(cyc - c0)); dump("FWD");
    c0 = cyc; run(2); fprintf(out, "bwd_cycles %llu\n", (unsigned long long)(cyc - c0)); dump("BWD");
    fclose(out);
    return 0;
  }
  run(5);   // broadcast initial weights into every context
  fprintf(out, "init_cycles %llu\n", (unsigned long long)cyc);
  for (unsigned t = 0; t < steps; t++) {
    for (int p = 0; p < 8; p++) phase_cycles[p] = 0;
    uint64_t c0 = cyc;
    run(6);   // one full training step on chip
    uint64_t dc = cyc - c0;
    fprintf(out, "step %u cycles %llu fwd %llu bwd %llu red %llu adam %llu bc %llu flags %u t %u\n", t,
            (unsigned long long)dc, (unsigned long long)phase_cycles[1], (unsigned long long)phase_cycles[2],
            (unsigned long long)phase_cycles[3], (unsigned long long)phase_cycles[4], (unsigned long long)phase_cycles[5],
            top.p_flags.get<unsigned>(), top.p_step__t.get<unsigned>());
    fprintf(out, "loss");
    for (unsigned l = 0; l < nlanes; l++)
      for (unsigned c = 0; c < nctx; c++) {
        top.p_h__loss__lane.set<unsigned>(l); top.p_h__loss__ctx.set<unsigned>(c); top.step();
        fprintf(out, " %llx", (unsigned long long)top.p_h__loss__q.get<uint64_t>());
      }
    fprintf(out, "\n");
    const char *nm[4] = {"W", "M", "V", "G"};
    for (unsigned sel = 0; sel < 4; sel++) {
      fprintf(out, "%s", nm[sel]);
      for (unsigned i = 0; i < nw; i++) fprintf(out, " %llx", (unsigned long long)st_read(sel, i));
      fprintf(out, "\n");
    }
    fflush(out);
  }
  fprintf(out, "total_cycles %llu\n", (unsigned long long)cyc);
  fclose(out);
  return 0;
}
