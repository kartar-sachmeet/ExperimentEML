// Cycle-accurate CXXRTL driver for eml_lns_core.
// Usage: ./eml_lns_sim prog_<name>.txt [more programs...]
// For each program: reset, load the slot file (slot 0 = 1.0, slots 1..n = inputs), stream the
// level-ordered gates one per cycle when in_ready, drain, read the output slots, then check
// bit-exactness against lns_model.py and the error against the fp64 golden output.
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <fstream>
#include <sstream>
#include <string>
#include <vector>

#include "rtl_sim.cc"

using top_t = cxxrtl_design::p_eml__lns__core;

static double decode(uint32_t w) {
    if ((w >> 29) & 1) return 0.0;
    int32_t L = (int32_t)(w << 4) >> 4;          // sign-extend 28 bits
    double v = std::exp2((double)L / 1048576.0);
    return ((w >> 28) & 1) ? -v : v;
}

static void tick(top_t &t, uint64_t &cyc) {
    t.p_clk.set<bool>(true);
    t.step();
    t.p_clk.set<bool>(false);
    t.step();
    ++cyc;
}

int main(int argc, char **argv) {
    std::printf("[\n");
    for (int a = 1; a < argc; ++a) {
        std::ifstream in(argv[a]);
        std::string line;
        int nv, ng, no;
        std::getline(in, line);
        std::istringstream(line) >> nv >> ng >> no;
        std::vector<uint32_t> inputs;
        std::getline(in, line);
        { std::istringstream s(line); std::string h; while (s >> h) inputs.push_back(std::stoul(h, nullptr, 16)); }
        std::vector<int> dst(ng), l(ng), r(ng), bar(ng);
        for (int i = 0; i < ng; ++i) { std::getline(in, line); std::istringstream(line) >> dst[i] >> l[i] >> r[i] >> bar[i]; }
        std::vector<int> outs; std::vector<uint32_t> expect; std::vector<double> gold;
        std::getline(in, line); { std::istringstream s(line); int x; while (s >> x) outs.push_back(x); }
        std::getline(in, line); { std::istringstream s(line); std::string h; while (s >> h) expect.push_back(std::stoul(h, nullptr, 16)); }
        std::getline(in, line); { std::istringstream s(line); double x; while (s >> x) gold.push_back(x); }

        top_t t;
        uint64_t cyc = 0;
        t.p_rst.set<bool>(true);
        tick(t, cyc); tick(t, cyc);
        t.p_rst.set<bool>(false);
        // load 512 slots
        for (int s = 0; s < 512; ++s) {
            uint32_t w = (s == 0) ? 0u : (s <= nv ? inputs[s - 1] : (1u << 29));
            t.p_host__we.set<bool>(true);
            t.p_host__waddr.set<uint32_t>(s);
            t.p_host__wdata.set<uint32_t>(w);
            tick(t, cyc);
        }
        t.p_host__we.set<bool>(false);
        // run
        uint64_t c0 = cyc, stalls = 0;
        int i = 0;
        while (i < ng) {
            t.p_in__valid.set<bool>(true);
            t.p_in__dst.set<uint32_t>(dst[i]);
            t.p_in__l.set<uint32_t>(l[i]);
            t.p_in__r.set<uint32_t>(r[i]);
            t.step();                                   // settle combinational in_ready
            bool rdy = t.p_in__ready.get<bool>();
            tick(t, cyc);
            if (rdy) ++i; else ++stalls;
        }
        t.p_in__valid.set<bool>(false);
        t.step();
        while (t.p_pipe__busy.get<bool>()) tick(t, cyc);
        uint64_t run_cycles = cyc - c0;
        // read outputs
        std::vector<uint32_t> got;
        for (int k = 0; k < (int)outs.size(); ++k) {
            t.p_host__raddr.set<uint32_t>(outs[k]);
            tick(t, cyc);
            got.push_back(t.p_host__rdata.get<uint32_t>());
        }
        int bit_exact = 1;
        double mae = 0, maxe = 0;
        for (size_t k = 0; k < got.size(); ++k) {
            if (got[k] != expect[k]) bit_exact = 0;
            double e = std::fabs(decode(got[k]) - gold[k]);
            mae += e; if (e > maxe) maxe = e;
        }
        mae /= got.size();
        std::printf("  {\"program\": \"%s\", \"gates\": %d, \"run_cycles\": %llu, \"issue_stall_cycles\": %llu, "
                    "\"cpi\": %.6f, \"gates_retired\": %u, \"gate0_traps\": %u, \"overflows\": %u, "
                    "\"bit_exact_vs_model\": %s, \"mae_vs_fp64\": %.6e, \"max_abs_err_vs_fp64\": %.6e, \"outputs\": [",
                    argv[a], ng, (unsigned long long)run_cycles, (unsigned long long)stalls,
                    (double)run_cycles / ng, t.p_gate__count.get<uint32_t>(), t.p_trap__count.get<uint32_t>(),
                    t.p_ovf__count.get<uint32_t>(), bit_exact ? "true" : "false", mae, maxe);
        for (size_t k = 0; k < got.size(); ++k)
            std::printf("%s{\"word\": \"%08x\", \"value\": %.12g, \"golden\": %.12g}", k ? ", " : "", got[k], decode(got[k]), gold[k]);
        std::printf("]}%s\n", a + 1 < argc ? "," : "");
    }
    std::printf("]\n");
    return 0;
}
