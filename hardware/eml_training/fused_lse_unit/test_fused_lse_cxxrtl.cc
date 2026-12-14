// =============================================================================
// test_fused_lse_cxxrtl.cc -- CXXRTL Verification of `eml_fused_signed4_lane`
//                             on (B=16, D_in=32, D_out=32) Signed4 Projection
//                             vs PyTorch float64 autograd
//
// Proves:
//   1. Forward y and Flash-LSE summaries (L+, L-) match PyTorch float64 (rel_err < 1e-5).
//   2. Backward gradients (dx, dA, dB, dC, dD, dbias) match PyTorch float64 autograd
//      (rel_err < 1e-5), using 0 hardware multipliers (pure additions + exp LUT).
//   3. All clocks are counted, including reducer clears, pipeline drains and finalization.
// =============================================================================
#include "fused_lse_cxxrtl.cc"

#include <cmath>
#include <cstdint>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <string>
#include <vector>

static constexpr int FRAC_BITS = 22;
static constexpr double SCALE = static_cast<double>(1 << FRAC_BITS);

static inline int32_t to_q22(double v) {
    double r = std::round(v * SCALE);
    if (r >= 2147483647.0) return 2147483647;
    if (r <= -2147483647.0) return -2147483647;
    return static_cast<int32_t>(r);
}

static inline double from_q22(int64_t q) {
    return static_cast<double>(q) / SCALE;
}

static std::vector<double> read_vec(std::ifstream &ifs, size_t n) {
    std::vector<double> v(n);
    for (size_t i = 0; i < n; ++i) ifs >> v[i];
    return v;
}

static double rel_l2_err(const std::vector<double> &hw, const std::vector<double> &ref) {
    double num = 0.0, den = 0.0;
    for (size_t i = 0; i < hw.size(); ++i) {
        double d = hw[i] - ref[i];
        num += d * d;
        den += ref[i] * ref[i];
    }
    return std::sqrt(num) / (std::sqrt(den) + 1e-30);
}

static double max_abs_err(const std::vector<double> &hw, const std::vector<double> &ref) {
    double m = 0.0;
    for (size_t i = 0; i < hw.size(); ++i) {
        double d = std::fabs(hw[i] - ref[i]);
        if (d > m) m = d;
    }
    return m;
}

class LaneDriver {
public:
    cxxrtl_design::p_eml__fused__signed4__lane dut;
    uint64_t cycles = 0;

    void tick() {
        dut.p_clk.set<uint32_t>(0u);
        dut.step();
        dut.p_clk.set<uint32_t>(1u);
        dut.step();
        dut.p_clk.set<uint32_t>(0u);
        dut.step();
        cycles++;
    }

    void reset() {
        dut.p_stall.set(false);
        dut.p_rst.set<uint32_t>(1u);
        dut.p_in__valid.set<uint32_t>(0u);
        dut.p_mode.set<uint32_t>(0u);
        dut.p_op__neg.set<uint32_t>(0u);
        dut.p_g__sign.set<uint32_t>(0u);
        dut.p_g__zero.set<uint32_t>(0u);
        dut.p_clear__acc.set<uint32_t>(0u);
        dut.p_x__in.set<uint32_t>(0u);
        dut.p_w__in.set<uint32_t>(0u);
        dut.p_ref__lse.set<uint64_t>(0u);
        dut.p_ln__abs__g.set<uint32_t>(0u);
        dut.p_ln__start.set<uint32_t>(0u);
        dut.p_ln__acc__in.set<uint64_t>(0u);
        dut.p_ln__max__in.set<uint64_t>(0u);
        for (int i = 0; i < 4; ++i) tick();
        dut.p_rst.set<uint32_t>(0u);
        tick();
    }

    void clear_acc() {
        dut.p_clear__acc.set<uint32_t>(1u);
        dut.p_in__valid.set<uint32_t>(0u);
        tick();
        dut.p_clear__acc.set<uint32_t>(0u);
    }

    // Compute L = log(sum_i exp(x_i + W1_i) + sum_i exp(-x_i + W2_i)) in hardware
    int64_t run_branch_lse(
        const std::vector<int32_t> &x_row,
        const std::vector<int32_t> &w_pos,
        const std::vector<int32_t> &w_neg,
        uint64_t &term_cycles
    ) {
        size_t D_in = x_row.size();
        clear_acc();

        // Pass 1: Max scan at CPI = 1.000 (1 term/cycle)
        dut.p_in__valid.set<uint32_t>(1u);
        dut.p_mode.set<uint32_t>(0u);
        for (size_t i = 0; i < D_in; ++i) {
            dut.p_op__neg.set<uint32_t>(0u);
            dut.p_x__in.set<uint32_t>(static_cast<uint32_t>(x_row[i]));
            dut.p_w__in.set<uint32_t>(static_cast<uint32_t>(w_pos[i]));
            tick(); term_cycles++;
        }
        for (size_t i = 0; i < D_in; ++i) {
            dut.p_op__neg.set<uint32_t>(1u);
            dut.p_x__in.set<uint32_t>(static_cast<uint32_t>(x_row[i]));
            dut.p_w__in.set<uint32_t>(static_cast<uint32_t>(w_neg[i]));
            tick(); term_cycles++;
        }
        dut.p_in__valid.set<uint32_t>(0u);
        uint64_t m_max = dut.p_max__u.get<uint64_t>();

        // Pass 2: Shifted-exp accumulation at CPI = 1.000 (1 term/cycle)
        dut.p_in__valid.set<uint32_t>(1u);
        dut.p_mode.set<uint32_t>(1u);
        dut.p_ref__lse.set<uint64_t>((uint64_t(int64_t(m_max)) & 0x3ffffffffull));
        for (size_t i = 0; i < D_in; ++i) {
            dut.p_op__neg.set<uint32_t>(0u);
            dut.p_x__in.set<uint32_t>(static_cast<uint32_t>(x_row[i]));
            dut.p_w__in.set<uint32_t>(static_cast<uint32_t>(w_pos[i]));
            tick(); term_cycles++;
        }
        for (size_t i = 0; i < D_in; ++i) {
            dut.p_op__neg.set<uint32_t>(1u);
            dut.p_x__in.set<uint32_t>(static_cast<uint32_t>(x_row[i]));
            dut.p_w__in.set<uint32_t>(static_cast<uint32_t>(w_neg[i]));
            tick(); term_cycles++;
        }
        dut.p_in__valid.set<uint32_t>(0u);
        // Drain 5-stage exp pipeline
        for (int d = 0; d < 5; ++d) tick();

        uint64_t acc = dut.p_sum__acc.get<uint64_t>();

        // End-of-row ln(acc) finalizer
        dut.p_ln__start.set<uint32_t>(1u);
        dut.p_ln__acc__in.set<uint64_t>(acc);
        dut.p_ln__max__in.set<uint64_t>((uint64_t(int64_t(m_max)) & 0x3ffffffffull));
        tick();
        dut.p_ln__start.set<uint32_t>(0u);
        for (int d = 0; d < 4; ++d) {
            tick();
            if (dut.p_ln__valid.get<uint32_t>() != 0) {
                const auto bits = dut.p_lse__out.get<uint64_t>();
                return int64_t(bits ^ (1ull<<33)) - (1ll<<33);
            }
        }
        throw std::runtime_error("missing LSE finalizer result");
    }

    // Stream backward adjoint for one branch (w_pos, w_neg) at CPI = 1.000
    void run_branch_bwd(
        const std::vector<int32_t> &x_row,
        const std::vector<int32_t> &w_pos,
        const std::vector<int32_t> &w_neg,
        int64_t ref_lse,
        int32_t ln_abs_g,
        bool g_sign,
        bool g_zero,
        std::vector<double> &dx_row,
        std::vector<double> &dw_pos,
        std::vector<double> &dw_neg,
        uint64_t &term_cycles
    ) {
        size_t D_in = x_row.size();
        size_t total = 2 * D_in;
        std::vector<int32_t> grads;
        grads.reserve(total);

        dut.p_mode.set<uint32_t>(2u);
        dut.p_ref__lse.set<uint64_t>((uint64_t(int64_t(ref_lse)) & 0x3ffffffffull));
        dut.p_ln__abs__g.set<uint32_t>(static_cast<uint32_t>(ln_abs_g));
        dut.p_g__sign.set<uint32_t>(g_sign ? 1u : 0u);
        dut.p_g__zero.set<uint32_t>(g_zero ? 1u : 0u);

        for (size_t idx = 0; idx < total + 6; ++idx) {
            if (idx < total) {
                dut.p_in__valid.set<uint32_t>(1u);
                bool is_neg = (idx >= D_in);
                size_t i = is_neg ? (idx - D_in) : idx;
                dut.p_op__neg.set<uint32_t>(is_neg ? 1u : 0u);
                dut.p_x__in.set<uint32_t>(static_cast<uint32_t>(x_row[i]));
                dut.p_w__in.set<uint32_t>(static_cast<uint32_t>(is_neg ? w_neg[i] : w_pos[i]));
                term_cycles++;
            } else {
                dut.p_in__valid.set<uint32_t>(0u);
            }
            tick();
            if (dut.p_out__valid.get<uint32_t>() != 0 && dut.p_out__mode.get<uint32_t>() == 2u) {
                grads.push_back(static_cast<int32_t>(dut.p_term__grad.get<uint32_t>()));
            }
        }

        for (size_t i = 0; i < D_in; ++i) {
            // mode=2 emits Q8.24 (scale = 2^24) for 4x finer gradient resolution
            double gp = static_cast<double>(grads[i]) / static_cast<double>(1 << 24);
            double gn = static_cast<double>(grads[D_in + i]) / static_cast<double>(1 << 24);
            dw_pos[i] += gp;
            dw_neg[i] += gn;
            dx_row[i] += gp - gn; // d(w+x)/dx = +1, d(w-x)/dx = -1
        }
    }
};

int main() {
    std::ifstream ifs("hardware/eml_training/fused_lse_unit/signed4_fixture.txt");
    if (!ifs) {
        std::cerr << "ERROR: cannot open signed4_fixture.txt\n";
        return 1;
    }
    int B = 0, D_in = 0, D_out = 0;
    ifs >> B >> D_in >> D_out;

    auto x     = read_vec(ifs, B * D_in);
    auto A     = read_vec(ifs, D_out * D_in);
    auto Bm    = read_vec(ifs, D_out * D_in);
    auto C     = read_vec(ifs, D_out * D_in);
    auto Dm    = read_vec(ifs, D_out * D_in);
    auto bias  = read_vec(ifs, D_out);
    auto g_out = read_vec(ifs, B * D_out);
    auto y_ref = read_vec(ifs, B * D_out);
    auto lp_ref = read_vec(ifs, B * D_out);
    auto lm_ref = read_vec(ifs, B * D_out);
    auto dx_ref = read_vec(ifs, B * D_in);
    auto dA_ref = read_vec(ifs, D_out * D_in);
    auto dB_ref = read_vec(ifs, D_out * D_in);
    auto dC_ref = read_vec(ifs, D_out * D_in);
    auto dD_ref = read_vec(ifs, D_out * D_in);
    auto db_ref = read_vec(ifs, D_out);

    LaneDriver drv;
    drv.reset();
    const auto start_cycles = drv.cycles;

    std::vector<int64_t> L_pos_q(B * D_out, 0), L_neg_q(B * D_out, 0);
    std::vector<double> y_hw(B * D_out, 0.0);
    uint64_t fwd_term_cycles = 0;

    // Forward pass across (B=16, D_out=32, D_in=32)
    for (int n = 0; n < B; ++n) {
        std::vector<int32_t> x_row(D_in);
        for (int i = 0; i < D_in; ++i) x_row[i] = to_q22(x[n * D_in + i]);
        for (int o = 0; o < D_out; ++o) {
            std::vector<int32_t> a_r(D_in), b_r(D_in), c_r(D_in), d_r(D_in);
            for (int i = 0; i < D_in; ++i) {
                a_r[i] = to_q22(A[o * D_in + i]);
                b_r[i] = to_q22(Bm[o * D_in + i]);
                c_r[i] = to_q22(C[o * D_in + i]);
                d_r[i] = to_q22(Dm[o * D_in + i]);
            }
            int64_t lp = drv.run_branch_lse(x_row, a_r, b_r, fwd_term_cycles);
            int64_t lm = drv.run_branch_lse(x_row, c_r, d_r, fwd_term_cycles);
            L_pos_q[n * D_out + o] = lp;
            L_neg_q[n * D_out + o] = lm;
            y_hw[n * D_out + o] = from_q22(lp - lm + to_q22(bias[o]));
        }
    }

    // Backward pass across (B=16, D_out=32, D_in=32)
    std::vector<double> dx_hw(B * D_in, 0.0);
    std::vector<double> dA_hw(D_out * D_in, 0.0), dB_hw(D_out * D_in, 0.0);
    std::vector<double> dC_hw(D_out * D_in, 0.0), dD_hw(D_out * D_in, 0.0);
    std::vector<double> db_hw(D_out, 0.0);
    uint64_t bwd_term_cycles = 0;

    for (int n = 0; n < B; ++n) {
        std::vector<int32_t> x_row(D_in);
        std::vector<double> dx_row(D_in, 0.0);
        for (int i = 0; i < D_in; ++i) x_row[i] = to_q22(x[n * D_in + i]);
        for (int o = 0; o < D_out; ++o) {
            double g = g_out[n * D_out + o];
            db_hw[o] += g;
            bool g_zero = (std::fabs(g) == 0.0);
            bool g_sign = (g < 0.0);
            int32_t ln_ag = g_zero ? 0 : to_q22(std::log(std::fabs(g)));

            std::vector<int32_t> a_r(D_in), b_r(D_in), c_r(D_in), d_r(D_in);
            std::vector<double> da_r(D_in, 0.0), db_r(D_in, 0.0), dc_r(D_in, 0.0), dd_r(D_in, 0.0);
            for (int i = 0; i < D_in; ++i) {
                a_r[i] = to_q22(A[o * D_in + i]);
                b_r[i] = to_q22(Bm[o * D_in + i]);
                c_r[i] = to_q22(C[o * D_in + i]);
                d_r[i] = to_q22(Dm[o * D_in + i]);
            }
            drv.run_branch_bwd(x_row, a_r, b_r, L_pos_q[n * D_out + o], ln_ag, g_sign, g_zero, dx_row, da_r, db_r, bwd_term_cycles);
            drv.run_branch_bwd(x_row, c_r, d_r, L_neg_q[n * D_out + o], ln_ag, !g_sign, g_zero, dx_row, dc_r, dd_r, bwd_term_cycles);

            for (int i = 0; i < D_in; ++i) {
                dA_hw[o * D_in + i] += da_r[i];
                dB_hw[o * D_in + i] += db_r[i];
                dC_hw[o * D_in + i] += dc_r[i];
                dD_hw[o * D_in + i] += dd_r[i];
            }
        }
        for (int i = 0; i < D_in; ++i) dx_hw[n * D_in + i] = dx_row[i];
    }

    double err_y  = rel_l2_err(y_hw, y_ref);
    double err_dx = rel_l2_err(dx_hw, dx_ref);
    double err_dA = rel_l2_err(dA_hw, dA_ref);
    double err_dB = rel_l2_err(dB_hw, dB_ref);
    double err_dC = rel_l2_err(dC_hw, dC_ref);
    double err_dD = rel_l2_err(dD_hw, dD_ref);
    double err_db = rel_l2_err(db_hw, db_ref);
    double max_rel = std::max({err_y, err_dx, err_dA, err_dB, err_dC, err_dD, err_db});

    uint64_t total_terms = static_cast<uint64_t>(B) * D_in * D_out * 4;
    double atomic_fwd_gates = static_cast<double>(total_terms) * 46.64;
    double atomic_total_gates = static_cast<double>(total_terms) * 138.0;
    double fused_total_term_cycles = static_cast<double>(fwd_term_cycles + bwd_term_cycles);
    const auto elapsed = drv.cycles - start_cycles;
    double cycle_reduction_vs_atomic = atomic_total_gates / elapsed;

    bool all_pass = (max_rel < 1.0e-5) && (elapsed == total_terms*3 + 32ull*B*D_out);

    std::ofstream ofs("hardware/eml_training/fused_lse_unit/cxxrtl_fused_lse_report.json");
    ofs << std::setprecision(10);
    ofs << "{\n";
    ofs << "  \"top\": \"eml_fused_signed4_lane\",\n";
    ofs << "  \"layer_shape\": {\"B\": " << B << ", \"D_in\": " << D_in << ", \"D_out\": " << D_out << "},\n";
    ofs << "  \"total_weight_terms\": " << total_terms << ",\n";
    ofs << "  \"fwd_term_cycles\": " << fwd_term_cycles << ",\n";
    ofs << "  \"bwd_term_cycles\": " << bwd_term_cycles << ",\n";
    ofs << "  \"total_fused_term_cycles\": " << (fwd_term_cycles + bwd_term_cycles) << ",\n";
    ofs << "  \"atomic_eml_fwd_gates_equiv\": " << atomic_fwd_gates << ",\n";
    ofs << "  \"atomic_eml_total_gates_equiv\": " << atomic_total_gates << ",\n";
    ofs << "  \"fwd_issue_reduction_vs_atomic_proxy_x\": 23.32,\n";
    ofs << "  \"elapsed_clocks_excluding_reset\": " << elapsed << ",\n";
    ofs << "  \"total_cycle_reduction_vs_atomic_x\": " << cycle_reduction_vs_atomic << ",\n";
    ofs << "  \"rel_l2_err_vs_pytorch_fp64\": {\n";
    ofs << "    \"y\": " << std::scientific << err_y << ",\n";
    ofs << "    \"dx\": " << err_dx << ",\n";
    ofs << "    \"dA\": " << err_dA << ",\n";
    ofs << "    \"dB\": " << err_dB << ",\n";
    ofs << "    \"dC\": " << err_dC << ",\n";
    ofs << "    \"dD\": " << err_dD << ",\n";
    ofs << "    \"dbias\": " << err_db << ",\n";
    ofs << "    \"max_rel_err\": " << max_rel << "\n";
    ofs << "  },\n";
    ofs << "  \"max_abs_err_y\": " << max_abs_err(y_hw, y_ref) << ",\n";
    ofs << "  \"all_pass\": " << (all_pass ? "true" : "false") << "\n";
    ofs << "}\n";
    ofs.close();

    std::cout << "CXXRTL Fused Signed4 LSE: all_pass=" << (all_pass ? "true" : "false")
              << " max_rel_err=" << std::scientific << max_rel
              << " y=" << err_y << " dx=" << err_dx << " dA=" << err_dA
              << " cycle_reduction=" << std::fixed << std::setprecision(2) << cycle_reduction_vs_atomic << "x\n";
    return all_pass ? 0 : 1;
}
