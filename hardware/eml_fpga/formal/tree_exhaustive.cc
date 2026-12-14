// Exhaustive RTL check (CXXRTL of eml_gate0_formal.v) of both multiplier-free CSD trees:
//   e   == floor(x * 1512775 / 2^20)  for every in-range x, |x| <= 93032664
//   lnv == floor(l *  726817 / 2^20)  for every 28-bit signed l
// and monotonicity e(x+1) >= e(x). Prints a JSON line.
#include "tree_sim.cc"
#include <cstdint>
#include <cstdio>
#include <chrono>
static int64_t sx28(uint32_t v) { return (int64_t)((int32_t)(v << 4) >> 4); }
static int64_t floordiv20(int64_t p) { return p >> 20; }  // arithmetic shift = floor
int main() {
    cxxrtl_design::p_eml__tree__ports top;
    auto t0 = std::chrono::steady_clock::now();
    uint64_t checked_e = 0, checked_l = 0, bad_e = 0, bad_l = 0, non_mono = 0;
    int64_t prev = INT64_MIN;
    for (int64_t x = -93032664; x <= 93032664; ++x) {
        top.p_x.set<uint32_t>((uint32_t)x & 0xFFFFFFF);
        top.p_l.set<uint32_t>((uint32_t)x & 0xFFFFFFF);
        top.step();
        int64_t e = sx28(top.p_e.get<uint32_t>());
        if (e != floordiv20(x * 1512775)) ++bad_e;
        if (e < prev) ++non_mono;
        prev = e;
        ++checked_e;
    }
    for (int64_t l = -(1LL << 27); l < (1LL << 27); ++l) {
        top.p_l.set<uint32_t>((uint32_t)l & 0xFFFFFFF);
        top.step();
        int64_t v = sx28(top.p_lnv.get<uint32_t>());
        if (v != floordiv20(l * 726817)) ++bad_l;
        ++checked_l;
    }
    double s = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
    std::printf("{\"exp_tree_inputs_checked\": %llu, \"exp_tree_mismatches\": %llu, \"exp_tree_monotonicity_violations\": %llu, "
                "\"ln_tree_inputs_checked\": %llu, \"ln_tree_mismatches\": %llu, \"seconds\": %.2f}\n",
                (unsigned long long)checked_e, (unsigned long long)bad_e, (unsigned long long)non_mono,
                (unsigned long long)checked_l, (unsigned long long)bad_l, s);
    return (bad_e || bad_l || non_mono) ? 1 : 0;
}
