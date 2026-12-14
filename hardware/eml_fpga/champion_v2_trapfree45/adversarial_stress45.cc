// =============================================================================
// adversarial_stress45.cc -- Cross-Model Adversarial CXXRTL Stress Test for
//                            Claude's ARCH_CHAMPION_V2_TRAPFREE45 (45-bit)
//
// Probes:
//   1. Gate 8390-class catastrophic cancellation: exp(a) - ln(b) = +3.0675e-9
//      from O(20) operands (kappa ~ 7.28e9), plus chained downstream ln(y):
//      asserts strictly positive result and gate0_trap == 0.
//   2. True negative b < 0 and b == 0 inputs (64 cases across [-1e38, 0.0]):
//      asserts 100% Gate-0 recall (gate0_trap == 1 on all 64).
//   3. Dynamic-range extremes:
//      anchor_c = 2.62173e-7, 2.842170943040401e-14, 1.07e+15, overflow
//      saturation (a=+100), and underflow (a=-100, b=1).
// =============================================================================
#include "model45_cxxrtl.cc"

#include <cmath>
#include <cstdint>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <vector>

using Design = cxxrtl_design::p_ARCH__CHAMPION__V2__TRAPFREE45;
static constexpr unsigned NCTX = 24;
static constexpr unsigned NLANES = 2;
static constexpr unsigned V = NCTX * NLANES; // 48

static uint64_t to45(double x) {
    if (x == 0.0) return 0;
    uint64_t s = (x < 0.0) ? 1ull : 0ull;
    int e = 0;
    double m = std::frexp(std::fabs(x), &e);
    uint64_t q = static_cast<uint64_t>(std::nearbyint(std::ldexp(m, 37)));
    if (q >> 37) { q >>= 1; ++e; }
    int be = e - 1 + 127;
    if (be <= 0) return 0;
    if (be >= 255) return (s << 44) | (0xFEull << 36) | ((1ull << 36) - 1ull);
    return (s << 44) | (static_cast<uint64_t>(be) << 36) | (q & ((1ull << 36) - 1ull));
}

static double from45(uint64_t w) {
    unsigned be = static_cast<unsigned>((w >> 36) & 0xFFu);
    if (!be) return 0.0;
    double v = std::ldexp(static_cast<double>((1ull << 36) | (w & ((1ull << 36) - 1ull))),
                          static_cast<int>(be) - 127 - 36);
    return (w >> 44) ? -v : v;
}

struct Gate { unsigned dst, l, r; };

struct Driver {
    Design d;
    void tick() {
        d.p_clk.set(false); d.step();
        d.p_clk.set(true);  d.step();
        d.p_clk.set(false); d.step();
    }
    Driver() {
        d.p_reset.set(true);  tick();
        d.p_reset.set(false); tick();
    }
    void put(unsigned vid, unsigned slot, uint64_t w) {
        d.p_lane.set(vid / NCTX);
        d.p_hostaddr.set((slot << 5) | (vid % NCTX));
        d.p_hostdata.set(w);
        d.p_load.set(true);  tick();
        d.p_load.set(false);
    }
    uint64_t get(unsigned vid, unsigned slot) {
        d.p_lane.set(vid / NCTX);
        d.p_hostaddr.set((slot << 5) | (vid % NCTX));
        tick(); tick();
        return d.p_hostout.get<uint64_t>();
    }
    void install(const std::vector<Gate> &p) {
        d.p_iw.set(true);
        for (unsigned i = 0; i < p.size(); ++i) {
            d.p_ia.set(i);
            d.p_ins.set((p[i].dst << 18) | (p[i].l << 9) | p[i].r);
            tick();
        }
        d.p_iw.set(false);
    }
    struct Flags {
        std::vector<unsigned> g0, ov, un;
        unsigned sticky = 0;
    };
    Flags run(const std::vector<Gate> &p) {
        Flags f;
        f.g0.assign(V, 0); f.ov.assign(V, 0); f.un.assign(V, 0);
        d.p_length.set(static_cast<unsigned>(p.size()));
        d.p_start.set(true); tick(); d.p_start.set(false);
        while (d.p_busy.get<bool>()) {
            if (d.p_commit.get<bool>()) {
                unsigned ctx = d.p_completed__addr.get<unsigned>() & 31u;
                unsigned G = d.p_gate0.get<unsigned>();
                unsigned O = d.p_overflow.get<unsigned>();
                unsigned U = d.p_underflow.get<unsigned>();
                for (unsigned l = 0; l < NLANES; ++l) {
                    f.g0[l * NCTX + ctx] += (G >> l) & 1u;
                    f.ov[l * NCTX + ctx] += (O >> l) & 1u;
                    f.un[l * NCTX + ctx] += (U >> l) & 1u;
                }
            }
            tick();
        }
        f.sticky = d.p_sticky.get<unsigned>();
        return f;
    }
};

int main() {
    Driver drv;

    // =========================================================================
    // 1. Gate 8390-class catastrophic cancellation:
    //    exp(a) - ln(b) = +3.0675e-9 from O(20) operands (kappa ~ 7.28e9)
    //    Chain: slot 2 = eml(slot 0, slot 1); slot 3 = eml(slot 4, slot 2)
    //    where slot 4 = 0.0 -> tests downstream ln(cancelled_result) trap-free!
    // =========================================================================
    std::vector<Gate> cancel_prog = {{2, 0, 1}, {3, 4, 2}};
    drv.install(cancel_prog);

    const double target_diffs[4] = {3.0675e-9, 5.0e-9, 1.0e-8, 2.53128646932e-8};
    int cancel_checked = 0, cancel_sign_ok = 0, cancel_traps = 0;
    double cancel_max_kappa = 0.0, cancel_min_pos_hw = 1e9;

    for (unsigned vid = 0; vid < V; ++vid) {
        double E_val = 22.3314 + 0.1 * static_cast<double>(vid % 12);
        double diff  = target_diffs[vid % 4];
        double a_val = std::log(E_val);
        // Quantize a_val to 45-bit first so E_exact = exp(from45(to45(a_val)))
        uint64_t a45 = to45(a_val);
        double a_q   = from45(a45);
        double E_q   = std::exp(a_q);
        // Choose b45 such that E_q - ln(from45(b45)) is strictly +diff (~3.0675e-9)
        double b_val = std::exp(E_q - diff);
        uint64_t b45 = to45(b_val);
        double b_q   = from45(b45);
        double true_diff = std::exp(a_q) - std::log(b_q);
        double kappa = std::fabs(std::exp(a_q)) / std::fabs(true_diff);
        if (kappa > cancel_max_kappa) cancel_max_kappa = kappa;

        drv.put(vid, 0, a45);
        drv.put(vid, 1, b45);
        drv.put(vid, 4, to45(0.0));
    }
    auto fl1 = drv.run(cancel_prog);
    for (unsigned vid = 0; vid < V; ++vid) {
        cancel_checked++;
        uint64_t w2 = drv.get(vid, 2);
        double v2 = from45(w2);
        bool sign_neg = ((w2 >> 44) & 1ull) != 0;
        if (!sign_neg && v2 > 0.0) {
            cancel_sign_ok++;
            if (v2 < cancel_min_pos_hw) cancel_min_pos_hw = v2;
        }
        cancel_traps += static_cast<int>(fl1.g0[vid]);
    }
    bool cancel_pass = (cancel_checked == static_cast<int>(V)) &&
                       (cancel_sign_ok == static_cast<int>(V)) &&
                       (cancel_traps == 0);

    // =========================================================================
    // 2. True negative b < 0 and b == 0 inputs: 100% Gate-0 recall
    // =========================================================================
    std::vector<Gate> single_prog = {{2, 0, 1}};
    drv.install(single_prog);

    const double bad_bs[8] = {0.0, -1e-30, -1e-14, -2.62173e-7, -0.5, -1.0, -1e15, -1e37};
    for (unsigned vid = 0; vid < V; ++vid) {
        drv.put(vid, 0, to45(0.25 * static_cast<double>(vid % 5)));
        drv.put(vid, 1, to45(bad_bs[vid % 8]));
    }
    auto fl2 = drv.run(single_prog);
    int neg_recall = 0;
    for (unsigned vid = 0; vid < V; ++vid) {
        if (fl2.g0[vid] == 1) neg_recall++;
    }
    bool neg_pass = (neg_recall == static_cast<int>(V));

    // =========================================================================
    // 3. Dynamic-range extremes:
    //    anchor_c = 2.62173e-7, 2.84e-14, 1.07e+15, overflow (+100), underflow (-100)
    // =========================================================================
    struct ExtCase { double a, b; bool expect_ov, expect_un, expect_g0; };
    std::vector<ExtCase> ext_cases = {
        {0.0, 2.62173e-7,           false, false, false}, // anchor_c
        {0.0, 2.842170943040401e-14, false, false, false}, // 2.84e-14
        {0.0, 1.07e15,              false, false, false}, // 1.07e+15
        {2.62173e-7, 1.0,           false, false, false}, // small a
        {100.0, 1.0,                true,  false, false}, // overflow saturation
        {-100.0, 1.0,               false, true,  false}, // underflow
    };
    for (unsigned vid = 0; vid < V; ++vid) {
        const auto &ec = ext_cases[vid % ext_cases.size()];
        drv.put(vid, 0, to45(ec.a));
        drv.put(vid, 1, to45(ec.b));
    }
    auto fl3 = drv.run(single_prog);
    bool ext_pass = true;
    double ext_max_rel_err = 0.0;
    for (unsigned vid = 0; vid < V; ++vid) {
        const auto &ec = ext_cases[vid % ext_cases.size()];
        uint64_t w = drv.get(vid, 2);
        if ((fl3.g0[vid] != 0) != ec.expect_g0) ext_pass = false;
        if ((fl3.ov[vid] != 0) != ec.expect_ov) ext_pass = false;
        if ((fl3.un[vid] != 0) != ec.expect_un) ext_pass = false;
        if (ec.expect_ov) {
            uint64_t sat = (0xFEull << 36) | ((1ull << 36) - 1ull);
            if (w != sat) ext_pass = false;
        } else if (ec.expect_un) {
            if (w != 0ull) ext_pass = false;
        } else {
            double ref = std::exp(from45(to45(ec.a))) - std::log(from45(to45(ec.b)));
            double rel = std::fabs(from45(w) - ref) / std::fabs(ref);
            if (rel > ext_max_rel_err) ext_max_rel_err = rel;
            if (rel > 1e-10) ext_pass = false;
        }
    }

    bool all_pass = cancel_pass && neg_pass && ext_pass;

    std::ofstream ofs("hardware/eml_fpga/champion_v2_trapfree45/adversarial_stress45_report.json");
    ofs << std::setprecision(12);
    ofs << "{\n";
    ofs << "  \"design\": \"ARCH_CHAMPION_V2_TRAPFREE45\",\n";
    ofs << "  \"all_pass\": " << (all_pass ? "true" : "false") << ",\n";
    ofs << "  \"cancellation_gate8390_class\": {\n";
    ofs << "    \"vectors_checked\": " << cancel_checked << ",\n";
    ofs << "    \"strictly_positive_count\": " << cancel_sign_ok << ",\n";
    ofs << "    \"gate0_traps\": " << cancel_traps << ",\n";
    ofs << "    \"max_condition_number_kappa\": " << std::scientific << cancel_max_kappa << ",\n";
    ofs << "    \"min_positive_hw_diff\": " << cancel_min_pos_hw << ",\n";
    ofs << "    \"pass\": " << (cancel_pass ? "true" : "false") << "\n";
    ofs << "  },\n";
    ofs << "  \"negative_and_zero_b_recall\": {\n";
    ofs << "    \"vectors_checked\": " << std::dec << V << ",\n";
    ofs << "    \"gate0_flagged\": " << neg_recall << ",\n";
    ofs << "    \"recall_fraction\": " << std::fixed << (static_cast<double>(neg_recall) / V) << ",\n";
    ofs << "    \"pass\": " << (neg_pass ? "true" : "false") << "\n";
    ofs << "  },\n";
    ofs << "  \"dynamic_range_extremes\": {\n";
    ofs << "    \"cases\": [\"anchor_c=2.62173e-7\", \"2.84e-14\", \"1.07e+15\", \"overflow=+100\", \"underflow=-100\"],\n";
    ofs << "    \"max_rel_err_normal_cases\": " << std::scientific << ext_max_rel_err << ",\n";
    ofs << "    \"pass\": " << (ext_pass ? "true" : "false") << "\n";
    ofs << "  }\n";
    ofs << "}\n";
    ofs.close();

    std::cout << "Adversarial TrapFree45 stress test: all_pass=" << (all_pass ? "true" : "false")
              << " cancel_ok=" << cancel_sign_ok << "/" << cancel_checked
              << " kappa=" << std::scientific << cancel_max_kappa
              << " neg_recall=" << std::dec << neg_recall << "/" << V
              << " ext_rel_err=" << std::scientific << ext_max_rel_err << "\n";
    return all_pass ? 0 : 1;
}
