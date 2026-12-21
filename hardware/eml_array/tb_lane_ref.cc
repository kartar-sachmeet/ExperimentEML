// Single-lane golden: the unmodified eml_fused_signed4_lane (flattened, alone)
// evaluates every term of a job at CPI 1 in mode 2. Row sums are formed here in
// int64, independently of the array's accumulators.
//
//   tb_lane_ref JOB RESULTS
//
// Writes int64 row sums (Q8.24) to RESULTS, then one JSON line with term
// statistics computed from the lane outputs.
#include "lane_cxxrtl.cc"

#include <cstdint>
#include <cstdio>
#include <cstring>
#include <stdexcept>
#include <vector>

int main(int argc, char **argv) {
    if (argc != 3) { std::fprintf(stderr, "usage: tb_lane_ref JOB RESULTS\n"); return 2; }
    FILE *f = std::fopen(argv[1], "rb");
    if (!f) return 2;
    char magic[4];
    uint32_t in_dim, out_rows;
    int64_t ref;
    if (std::fread(magic, 1, 4, f) != 4 || std::memcmp(magic, "EMLA", 4) != 0) return 2;
    if (std::fread(&in_dim, 4, 1, f) != 1 || std::fread(&out_rows, 4, 1, f) != 1 || std::fread(&ref, 8, 1, f) != 1) return 2;
    std::vector<uint64_t> act(in_dim), w(size_t(out_rows) * in_dim);
    if (std::fread(act.data(), 8, act.size(), f) != act.size() || std::fread(w.data(), 8, w.size(), f) != w.size()) return 2;
    std::fclose(f);

    cxxrtl_design::p_eml__fused__signed4__lane lane;
    auto tick = [&]() {
        lane.p_clk.set<bool>(false); lane.step();
        lane.p_clk.set<bool>(true);  lane.step();
    };
    lane.p_stall.set<bool>(false);
    lane.p_rst.set<bool>(true);
    lane.p_in__valid.set<bool>(false);
    lane.p_mode.set<uint32_t>(2);
    lane.p_op__neg.set<bool>(false);
    lane.p_clear__acc.set<bool>(false);
    lane.p_ln__start.set<bool>(false);
    lane.p_ln__abs__g.set<uint32_t>(0);
    lane.p_ln__acc__in.set<uint64_t>(0);
    lane.p_ln__max__in.set<uint64_t>(0);
    lane.p_ref__lse.set<uint64_t>(uint64_t(ref) & 0x3ffffffffull);
    for (int k = 0; k < 4; ++k) tick();
    lane.p_rst.set<bool>(false);
    tick();

    const size_t total = w.size();
    std::vector<int64_t> sums(out_rows, 0);
    uint64_t rail = 0, flush = 0, zero = 0;
    std::vector<uint8_t> zflag;
    zflag.reserve(total);
    size_t out_idx = 0;
    for (size_t idx = 0; idx < total + 8; ++idx) {
        if (idx < total) {
            uint64_t x = act[idx % in_dim], wv = w[idx];
            bool z = ((x >> 33) & 1) | ((wv >> 33) & 1);
            zflag.push_back(z);
            zero += z;
            lane.p_in__valid.set<bool>(true);
            lane.p_x__in.set<uint32_t>(uint32_t(x));
            lane.p_w__in.set<uint32_t>(uint32_t(wv));
            lane.p_g__sign.set<bool>(((x >> 32) ^ (wv >> 32)) & 1);
            lane.p_g__zero.set<bool>(z);
        } else {
            lane.p_in__valid.set<bool>(false);
        }
        tick();
        if (lane.p_out__valid.get<bool>() && lane.p_out__mode.get<uint32_t>() == 2) {
            uint32_t t = lane.p_term__grad.get<uint32_t>();
            if (t == 0x7fffffffu || t == 0x80000000u) ++rail;
            if (t == 0 && !zflag[out_idx]) ++flush;
            sums[out_idx / in_dim] += int64_t(int32_t(t));
            ++out_idx;
        }
    }
    if (out_idx != total) { std::fprintf(stderr, "lane produced %zu of %zu terms\n", out_idx, total); return 1; }
    FILE *o = std::fopen(argv[2], "wb");
    std::fwrite(sums.data(), 8, sums.size(), o);
    std::fclose(o);
    std::printf("{\"terms\": %zu, \"zero_terms\": %llu, \"rail_terms\": %llu, \"flush_terms\": %llu}\n",
                total, (unsigned long long)zero, (unsigned long long)rail, (unsigned long long)flush);
    return 0;
}
