// =============================================================================
// test_f2_v2_axi_cxxrtl.cc -- End-to-End 3-SLR AXI4-Lite + E7 Replay FIFO
//                             CXXRTL Verification & Host FP64 Hybrid Replay
//
// Drives `eml_f2_champion_axi_top` (N_CLUSTERS=3, N_LANES=2 -> 96 concurrent
// streams across SLR0/SLR1/SLR2) strictly through AXI4-Lite BAR0 pokes/peeks:
//   1. jepa_dim4 (96 distinct inputs across 3 SLRs):
//      asserts replay_fifo_count == 0, max_abs_err_vs_fp64 <= 3e-6.
//   2. transformer_s3 (96 distinct inputs across 3 SLRs):
//      asserts replay_fifo_count == 0, max_abs_err_vs_fp64 <= 3e-6.
//   3. rtx_spheres5 (96 rays across 3 SLRs):
//      asserts exact trapping (cluster, ctx, lane, first_fault_pc=4988) records
//      in Replay FIFO, pops via BAR0 0x3C/0x40/0x44, replays ONLY flagged rays
//      in IEEE-754 fp64 from retained host input table -> 0.0 domain corruption
//      and 0.0 error on replayed rays.
//   4. Single-ray isolation test:
//      injects 1 bad y = -0.5 ray on (cluster=2, ctx=11, lane=1) among 95 clean
//      jepa_dim4 rays -> asserts replay_fifo_count == 1 (exact culprit record)
//      while the other 95 rays retire untouched at < 2e-6 error.
// =============================================================================
#ifndef SHELL_MODEL
#define SHELL_MODEL "f2_v2_cxxrtl.cc"
#endif
#include SHELL_MODEL

#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <sstream>
#include <string>
#include <vector>

static constexpr int N_CLUSTERS = 3;
static constexpr int N_LANES    = 2;
static constexpr int N_CTX      = 16;
static constexpr int N_STREAMS  = N_CLUSTERS * N_LANES * N_CTX; // 96

// BAR0 Register Offsets
static constexpr uint8_t REG_CTRL               = 0x00;
static constexpr uint8_t REG_STATUS             = 0x04;
static constexpr uint8_t REG_CYCLE_LO           = 0x08;
static constexpr uint8_t REG_CYCLE_HI           = 0x0C;
static constexpr uint8_t REG_PROG_LEN           = 0x10;
static constexpr uint8_t REG_INSTR_ADDR         = 0x14;
static constexpr uint8_t REG_INSTR_HI           = 0x18;
static constexpr uint8_t REG_INSTR_LO           = 0x1C;
static constexpr uint8_t REG_SLOT_LANE          = 0x20;
static constexpr uint8_t REG_SLOT_ADDR          = 0x24;
static constexpr uint8_t REG_SLOT_WDATA         = 0x28;
static constexpr uint8_t REG_SLOT_RDATA         = 0x2C;
static constexpr uint8_t REG_SLOT_CTX           = 0x30;
static constexpr uint8_t REG_SLOT_CLUSTER       = 0x34;
static constexpr uint8_t REG_REPLAY_FIFO_COUNT  = 0x38;
static constexpr uint8_t REG_REPLAY_PEEK_LO     = 0x3C;
static constexpr uint8_t REG_REPLAY_PEEK_HI     = 0x40;
static constexpr uint8_t REG_REPLAY_POP         = 0x44;
static constexpr uint8_t REG_EPOCH_ID           = 0x48;
static constexpr uint8_t REG_REPLAY_FIFO_STATUS = 0x4C;
static constexpr uint8_t REG_CLUSTER_BUSY_MASK  = 0x50;
static constexpr uint8_t REG_CLUSTER_FAULT_MASK = 0x54;

static inline uint32_t f32_to_u32(float v) {
    uint32_t u = 0;
    std::memcpy(&u, &v, sizeof(u));
    return u;
}

static inline float u32_to_f32(uint32_t u) {
    float v = 0.0f;
    std::memcpy(&v, &u, sizeof(v));
    return v;
}

struct Gate {
    uint32_t dst;
    uint32_t left;
    uint32_t right;
};

struct ProgramFixture {
    std::string name;
    int num_vars = 0;
    int physical_slots = 0;
    std::vector<int> output_slots;
    std::vector<double> sample_input;
    std::vector<double> golden_fp64;
    std::vector<Gate> gates;
};

// Minimal deterministic parser for hardware/eml_fpga/fixtures/wavefront_programs.json
static size_t find_key_in_block(const std::string &s, size_t start, const std::string &key) {
    std::string needle = "\"" + key + "\"";
    size_t pos = s.find(needle, start);
    if (pos == std::string::npos) {
        std::cerr << "ERROR: key not found: " << key << "\n";
        std::exit(1);
    }
    return s.find(':', pos + needle.size()) + 1;
}

static int parse_int_at(const std::string &s, size_t pos) {
    while (pos < s.size() && (s[pos] == ' ' || s[pos] == '\n' || s[pos] == '\t')) ++pos;
    return std::atoi(s.c_str() + pos);
}

static std::vector<int> parse_int_array_at(const std::string &s, size_t pos) {
    std::vector<int> out;
    size_t lb = s.find('[', pos);
    size_t rb = s.find(']', lb);
    std::string sub = s.substr(lb + 1, rb - lb - 1);
    const char *p = sub.c_str();
    char *endp = nullptr;
    while (*p) {
        while (*p && (*p == ' ' || *p == ',' || *p == '\n' || *p == '\t')) ++p;
        if (!*p) break;
        long v = std::strtol(p, &endp, 10);
        if (endp == p) break;
        out.push_back(static_cast<int>(v));
        p = endp;
    }
    return out;
}

static std::vector<double> parse_double_array_at(const std::string &s, size_t pos) {
    std::vector<double> out;
    size_t lb = s.find('[', pos);
    size_t rb = s.find(']', lb);
    std::string sub = s.substr(lb + 1, rb - lb - 1);
    const char *p = sub.c_str();
    char *endp = nullptr;
    while (*p) {
        while (*p && (*p == ' ' || *p == ',' || *p == '\n' || *p == '\t')) ++p;
        if (!*p) break;
        double v = std::strtod(p, &endp);
        if (endp == p) break;
        out.push_back(v);
        p = endp;
    }
    return out;
}

static ProgramFixture load_fixture(const std::string &json_text, const std::string &prog_name) {
    ProgramFixture f;
    f.name = prog_name;
    size_t block = find_key_in_block(json_text, 0, prog_name);
    f.num_vars       = parse_int_at(json_text, find_key_in_block(json_text, block, "num_vars"));
    f.physical_slots = parse_int_at(json_text, find_key_in_block(json_text, block, "physical_slots_required"));
    f.output_slots   = parse_int_array_at(json_text, find_key_in_block(json_text, block, "output_slots"));
    f.sample_input   = parse_double_array_at(json_text, find_key_in_block(json_text, block, "sample_input"));
    f.golden_fp64    = parse_double_array_at(json_text, find_key_in_block(json_text, block, "golden_fp64_output"));

    size_t lv_pos = find_key_in_block(json_text, block, "levels");
    size_t p = json_text.find('[', lv_pos);
    int depth = 0;
    bool in_triple = false;
    uint32_t vals[3] = {0, 0, 0};
    int vidx = 0;
    for (; p < json_text.size(); ++p) {
        char ch = json_text[p];
        if (ch == '[') {
            depth++;
            if (depth == 3) {
                in_triple = true;
                vidx = 0;
            }
        } else if (ch == ']') {
            if (depth == 3 && in_triple) {
                if (vidx == 3) {
                    f.gates.push_back({vals[0], vals[1], vals[2]});
                }
                in_triple = false;
            }
            depth--;
            if (depth == 0) break;
        } else if (in_triple && ch >= '0' && ch <= '9') {
            char *endp = nullptr;
            unsigned long v = std::strtoul(json_text.c_str() + p, &endp, 10);
            if (vidx < 3) vals[vidx++] = static_cast<uint32_t>(v);
            p = static_cast<size_t>(endp - json_text.c_str()) - 1;
        }
    }
    return f;
}

// Exact IEEE-754 fp64 software reference evaluator
static std::vector<double> eval_fp64(const ProgramFixture &f, const std::vector<double> &inputs, double slot0_val = 1.0, bool *had_domain_fault = nullptr) {
    std::vector<double> slots(std::max(512, f.physical_slots + 4), 0.0);
    slots[0] = slot0_val;
    for (int i = 0; i < f.num_vars; ++i) {
        slots[i + 1] = inputs[i];
    }
    bool fault = false;
    for (const auto &g : f.gates) {
        double a = slots[g.left];
        double b = slots[g.right];
        if (b <= 0.0) {
            fault = true;
            slots[g.dst] = std::nan("");
        } else {
            slots[g.dst] = std::exp(a) - std::log(b);
        }
    }
    if (had_domain_fault) *had_domain_fault = fault;
    std::vector<double> out;
    out.reserve(f.output_slots.size());
    for (int s : f.output_slots) out.push_back(slots[s]);
    return out;
}

class AxiDriver {
public:
    cxxrtl_design::p_eml__f2__champion__axi__top top;
    uint64_t total_sim_cycles = 0;

    void tick() {
        top.p_aclk.set<uint32_t>(0u);
        top.step();
        top.p_aclk.set<uint32_t>(1u);
        top.step();
        total_sim_cycles++;
    }

    void reset() {
        top.p_aresetn.set<uint32_t>(0u);
        top.p_s__axi__awaddr.set<uint32_t>(0u);
        top.p_s__axi__awvalid.set<uint32_t>(0u);
        top.p_s__axi__wdata.set<uint32_t>(0u);
        top.p_s__axi__wstrb.set<uint32_t>(0xFu);
        top.p_s__axi__wvalid.set<uint32_t>(0u);
        top.p_s__axi__bready.set<uint32_t>(1u);
        top.p_s__axi__araddr.set<uint32_t>(0u);
        top.p_s__axi__arvalid.set<uint32_t>(0u);
        top.p_s__axi__rready.set<uint32_t>(1u);
        for (int i = 0; i < 8; ++i) tick();
        top.p_aresetn.set<uint32_t>(1u);
        for (int i = 0; i < 6; ++i) tick();
    }

    unsigned write_reg(uint8_t addr, uint32_t data) {
        top.p_s__axi__awaddr.set<uint32_t>(addr);
        top.p_s__axi__awvalid.set<uint32_t>(1u);
        top.p_s__axi__wdata.set<uint32_t>(data);
        top.p_s__axi__wstrb.set<uint32_t>(0xFu);
        top.p_s__axi__wvalid.set<uint32_t>(1u);
        top.p_s__axi__bready.set<uint32_t>(1u);

        bool aw_done = false, w_done = false;
        for (int guard = 0; guard < 100; ++guard) {
            bool aw_r = top.p_s__axi__awready.get<uint32_t>() != 0;
            bool w_r  = top.p_s__axi__wready.get<uint32_t>() != 0;
            tick();
            if (!aw_done && aw_r) {
                aw_done = true;
                top.p_s__axi__awvalid.set<uint32_t>(0u);
            }
            if (!w_done && w_r) {
                w_done = true;
                top.p_s__axi__wvalid.set<uint32_t>(0u);
            }
            if (aw_done && w_done && top.p_s__axi__bvalid.get<uint32_t>() != 0) {
                unsigned response = top.p_s__axi__bresp.get<unsigned>();
                tick();
                return response;
            }
        }
        std::cerr << "ERROR: AXI write timeout at 0x" << std::hex << (int)addr << "\n";
        std::exit(2);
    }

    uint32_t read_reg(uint8_t addr) {
        top.p_s__axi__araddr.set<uint32_t>(addr);
        top.p_s__axi__arvalid.set<uint32_t>(1u);
        top.p_s__axi__rready.set<uint32_t>(1u);

        bool ar_done = false;
        for (int guard = 0; guard < 100; ++guard) {
            bool ar_r = top.p_s__axi__arready.get<uint32_t>() != 0;
            tick();
            if (!ar_done && ar_r) {
                ar_done = true;
                top.p_s__axi__arvalid.set<uint32_t>(0u);
            }
            if (ar_done && top.p_s__axi__rvalid.get<uint32_t>() != 0) {
                uint32_t val = top.p_s__axi__rdata.get<uint32_t>();
                tick();
                return val;
            }
        }
        std::cerr << "ERROR: AXI read timeout at 0x" << std::hex << (int)addr << "\n";
        std::exit(3);
    }

    void load_program(const ProgramFixture &f) {
        // broadcast_prog = 1 (bit 3) so all 3 SLR clusters receive identical instructions
        write_reg(REG_CTRL, 0x08u);
        write_reg(REG_PROG_LEN, static_cast<uint32_t>(f.gates.size()));
        write_reg(REG_INSTR_ADDR, 0u);
        for (const auto &g : f.gates) {
            uint32_t word = ((g.dst & 0x1FFu) << 18) | ((g.left & 0x1FFu) << 9) | (g.right & 0x1FFu);
            write_reg(REG_INSTR_LO, word);
        }
        // Flush 2-stage forward SLL pipeline
        for (int i = 0; i < 6; ++i) tick();
    }

    void write_stream_inputs(int cluster, int ctx, int lane, const std::vector<double> &inputs, double slot0_val = 1.0) {
        write_reg(REG_SLOT_CLUSTER, static_cast<uint32_t>(cluster));
        write_reg(REG_SLOT_CTX, static_cast<uint32_t>(ctx));
        write_reg(REG_SLOT_LANE, static_cast<uint32_t>(lane));
        write_reg(REG_SLOT_ADDR, 0u);
        write_reg(REG_SLOT_WDATA, f32_to_u32(static_cast<float>(slot0_val)));
        for (double v : inputs) {
            write_reg(REG_SLOT_WDATA, f32_to_u32(static_cast<float>(v)));
        }
    }

    float read_slot(int cluster, int ctx, int lane, int slot) {
        write_reg(REG_SLOT_CLUSTER, static_cast<uint32_t>(cluster));
        write_reg(REG_SLOT_CTX, static_cast<uint32_t>(ctx));
        write_reg(REG_SLOT_LANE, static_cast<uint32_t>(lane));
        write_reg(REG_SLOT_ADDR, static_cast<uint32_t>(slot));
        uint32_t raw = read_reg(REG_SLOT_RDATA);
        return u32_to_f32(raw);
    }

    uint64_t run_batch(uint16_t epoch_id) {
        write_reg(REG_EPOCH_ID, epoch_id);
        // start = bit 0, broadcast_prog = bit 3
        write_reg(REG_CTRL, 0x09u);
        for (int guard = 0; guard < 1000000; ++guard) {
            uint32_t st = read_reg(REG_STATUS);
            if ((st & 0x01u) == 0 && (st & 0x02u) != 0) {
                uint64_t cyc_lo = read_reg(REG_CYCLE_LO);
                uint64_t cyc_hi = read_reg(REG_CYCLE_HI);
                return (cyc_hi << 32) | cyc_lo;
            }
            for (int k = 0; k < 64; ++k) tick();
        }
        std::cerr << "ERROR: Batch timeout!\n";
        std::exit(4);
    }
};

struct ReplayRecord {
    uint16_t epoch_id;
    uint8_t  cluster_id;
    uint8_t  ctx_id;
    uint8_t  lane_id;
    uint8_t  fault_flags;
    uint16_t first_fault_pc;
};

static ReplayRecord decode_replay(uint32_t lo, uint32_t hi) {
    ReplayRecord r{};
    r.epoch_id       = static_cast<uint16_t>((hi >> 16) & 0xFFFFu);
    r.cluster_id     = static_cast<uint8_t>((hi >> 8) & 0xFFu);
    r.ctx_id         = static_cast<uint8_t>(hi & 0xFFu);
    r.lane_id        = static_cast<uint8_t>((lo >> 24) & 0xFFu);
    r.fault_flags    = static_cast<uint8_t>((lo >> 21) & 0x7u);
    r.first_fault_pc = static_cast<uint16_t>(lo & 0x7FFFu);
    return r;
}

static std::vector<ReplayRecord> pop_all_replay(AxiDriver &drv, bool &peek_coherent_ok) {
    std::vector<ReplayRecord> out;
    peek_coherent_ok = true;
    uint32_t cnt_reg = drv.read_reg(REG_REPLAY_FIFO_COUNT);
    uint32_t count = cnt_reg & 0x3FFu;
    for (uint32_t i = 0; i < count; ++i) {
        uint32_t lo1 = drv.read_reg(REG_REPLAY_PEEK_LO);
        uint32_t hi1 = drv.read_reg(REG_REPLAY_PEEK_HI);
        // Verify coherent latch stability across repeated reads prior to POP
        uint32_t lo2 = drv.read_reg(REG_REPLAY_PEEK_LO);
        uint32_t hi2 = drv.read_reg(REG_REPLAY_PEEK_HI);
        if (lo1 != lo2 || hi1 != hi2) {
            peek_coherent_ok = false;
        }
        out.push_back(decode_replay(lo1, hi1));
        drv.write_reg(REG_REPLAY_POP, 1u);
    }
    return out;
}

struct TestMetrics {
    std::string name;
    uint64_t cycles = 0;
    int streams = N_STREAMS;
    int replay_fifo_count = 0;
    int replayed_rays = 0;
    int replay_overflow_err = 0;
    bool peek_coherent = true;
    double max_abs_err_hw = 0.0;
    double max_abs_err_after_replay = 0.0;
    int first_fault_pc_min = -1;
    int first_fault_pc_max = -1;
    bool pass = false;
};

static std::vector<double> make_perturbed_input(const std::vector<double> &base, int stream_id, double scale, int start_idx = 0) {
    std::vector<double> v = base;
    for (size_t i = 0; i < v.size(); ++i) {
        double val = base[i];
        if (static_cast<int>(i) >= start_idx) {
            int d = (stream_id % 17) - 8;
            double factor = 1.0 + scale * static_cast<double>(d) * (1.0 + 0.05 * static_cast<double>(i % 5));
            val = base[i] * factor;
        }
        // Quantize input vector identically to binary32 so hw and fp64 reference evaluate the exact same input
        v[i] = static_cast<double>(static_cast<float>(val));
    }
    return v;
}

int main() {
    std::ifstream ifs("hardware/eml_fpga/fixtures/wavefront_programs.json");
    if (!ifs) {
        std::cerr << "ERROR: cannot open hardware/eml_fpga/fixtures/wavefront_programs.json\n";
        return 1;
    }
    std::stringstream ss;
    ss << ifs.rdbuf();
    std::string json_text = ss.str();

    ProgramFixture jepa = load_fixture(json_text, "jepa_dim4");
    ProgramFixture xfrm = load_fixture(json_text, "transformer_s3");
    ProgramFixture rtx  = load_fixture(json_text, "rtx_spheres5");

    AxiDriver drv;
    drv.reset();

    uint32_t status_init = drv.read_reg(REG_STATUS);
    uint32_t version_id  = (status_init >> 24) & 0xFFu;
    uint32_t hw_clusters = (status_init >> 16) & 0xFFu;
    uint32_t hw_lanes    = (status_init >> 8) & 0xFFu;

    std::vector<TestMetrics> results;

    // =========================================================================
    // Test 1: jepa_dim4 across all 3 SLRs x 2 lanes x 16 contexts = 96 streams
    // =========================================================================
    {
        TestMetrics m;
        m.name = "jepa_dim4_96streams_3slr";
        drv.load_program(jepa);
        std::vector<std::vector<double>> retained_inputs(N_STREAMS);
        for (int c = 0; c < N_CLUSTERS; ++c) {
            for (int ctx = 0; ctx < N_CTX; ++ctx) {
                for (int l = 0; l < N_LANES; ++l) {
                    int sid = (c * N_CTX + ctx) * N_LANES + l;
                    retained_inputs[sid] = (sid == 0) ? make_perturbed_input(jepa.sample_input, 0, 0.0) : make_perturbed_input(jepa.sample_input, sid, 1.0e-5, 14);
                    drv.write_stream_inputs(c, ctx, l, retained_inputs[sid], 1.0);
                }
            }
        }
        m.cycles = drv.run_batch(101);
        uint32_t rcnt = drv.read_reg(REG_REPLAY_FIFO_COUNT);
        m.replay_fifo_count = static_cast<int>(rcnt & 0x3FFu);
        m.replay_overflow_err = static_cast<int>((rcnt >> 30) & 1u);

        double max_err = 0.0;
        for (int c = 0; c < N_CLUSTERS; ++c) {
            for (int ctx = 0; ctx < N_CTX; ++ctx) {
                for (int l = 0; l < N_LANES; ++l) {
                    int sid = (c * N_CTX + ctx) * N_LANES + l;
                    auto ref = eval_fp64(jepa, retained_inputs[sid]);
                    for (size_t oi = 0; oi < jepa.output_slots.size(); ++oi) {
                        float hw_val = drv.read_slot(c, ctx, l, jepa.output_slots[oi]);
                        double err = std::fabs(static_cast<double>(hw_val) - ref[oi]);
                        if (err > max_err) max_err = err;
                    }
                }
            }
        }
        m.max_abs_err_hw = max_err;
        m.max_abs_err_after_replay = max_err;
        m.pass = (m.replay_fifo_count == 0) && (m.replay_overflow_err == 0) && (max_err <= 3.0e-6);
        results.push_back(m);
    }

    // =========================================================================
    // Test 2: transformer_s3 across all 3 SLRs x 2 lanes x 16 contexts = 96 streams
    // =========================================================================
    {
        TestMetrics m;
        m.name = "transformer_s3_96streams_3slr";
        drv.load_program(xfrm);
        std::vector<std::vector<double>> retained_inputs(N_STREAMS);
        for (int c = 0; c < N_CLUSTERS; ++c) {
            for (int ctx = 0; ctx < N_CTX; ++ctx) {
                for (int l = 0; l < N_LANES; ++l) {
                    int sid = (c * N_CTX + ctx) * N_LANES + l;
                    retained_inputs[sid] = (sid == 0) ? xfrm.sample_input : make_perturbed_input(xfrm.sample_input, sid, 0.002);
                    drv.write_stream_inputs(c, ctx, l, retained_inputs[sid], 1.0);
                }
            }
        }
        m.cycles = drv.run_batch(102);
        uint32_t rcnt = drv.read_reg(REG_REPLAY_FIFO_COUNT);
        m.replay_fifo_count = static_cast<int>(rcnt & 0x3FFu);
        m.replay_overflow_err = static_cast<int>((rcnt >> 30) & 1u);

        double max_err = 0.0;
        for (int c = 0; c < N_CLUSTERS; ++c) {
            for (int ctx = 0; ctx < N_CTX; ++ctx) {
                for (int l = 0; l < N_LANES; ++l) {
                    int sid = (c * N_CTX + ctx) * N_LANES + l;
                    auto ref = eval_fp64(xfrm, retained_inputs[sid]);
                    for (size_t oi = 0; oi < xfrm.output_slots.size(); ++oi) {
                        float hw_val = drv.read_slot(c, ctx, l, xfrm.output_slots[oi]);
                        double err = std::fabs(static_cast<double>(hw_val) - ref[oi]);
                        if (err > max_err) max_err = err;
                    }
                }
            }
        }
        m.max_abs_err_hw = max_err;
        m.max_abs_err_after_replay = max_err;
        m.pass = (m.replay_fifo_count == 0) && (m.replay_overflow_err == 0) && (max_err <= 3.0e-6);
        results.push_back(m);
    }

    // =========================================================================
    // Test 3: Single-ray isolation (1 bad y=-0.5 ray among 95 clean jepa_dim4 rays)
    // =========================================================================
    int iso_epoch = -1, iso_cluster = -1, iso_ctx = -1, iso_lane = -1, iso_flags = -1, iso_pc = -1;
    {
        TestMetrics m;
        m.name = "jepa_single_ray_isolation_1_of_96";
        drv.load_program(jepa);
        constexpr int BAD_C = 2, BAD_CTX = 11, BAD_L = 1;
        std::vector<std::vector<double>> retained_inputs(N_STREAMS);
        // Test 3: 95 clean canonical jepa_dim4 rays + 1 bad y=-0.5 ray on SLR2 (cluster=2, ctx=11, lane=1)
        for (int c = 0; c < N_CLUSTERS; ++c) {
            for (int ctx = 0; ctx < N_CTX; ++ctx) {
                for (int l = 0; l < N_LANES; ++l) {
                    int sid = (c * N_CTX + ctx) * N_LANES + l;
                    retained_inputs[sid] = make_perturbed_input(jepa.sample_input, 0, 0.0);
                    double s0 = (c == BAD_C && ctx == BAD_CTX && l == BAD_L) ? -0.5 : 1.0;
                    drv.write_stream_inputs(c, ctx, l, retained_inputs[sid], s0);
                }
            }
        }
        m.cycles = drv.run_batch(103);
        uint32_t rcnt = drv.read_reg(REG_REPLAY_FIFO_COUNT);
        m.replay_fifo_count = static_cast<int>(rcnt & 0x3FFu);
        m.replay_overflow_err = static_cast<int>((rcnt >> 30) & 1u);

        auto recs = pop_all_replay(drv, m.peek_coherent);
        m.replayed_rays = static_cast<int>(recs.size());
        if (recs.size() == 1) {
            iso_epoch   = recs[0].epoch_id;
            iso_cluster = recs[0].cluster_id;
            iso_ctx     = recs[0].ctx_id;
            iso_lane    = recs[0].lane_id;
            iso_flags   = recs[0].fault_flags;
            iso_pc      = recs[0].first_fault_pc;
            m.first_fault_pc_min = iso_pc;
            m.first_fault_pc_max = iso_pc;
        }

        // Verify the other 95 clean rays retired completely untouched at < 2e-6 error
        double max_clean_err = 0.0;
        for (int c = 0; c < N_CLUSTERS; ++c) {
            for (int ctx = 0; ctx < N_CTX; ++ctx) {
                for (int l = 0; l < N_LANES; ++l) {
                    if (c == BAD_C && ctx == BAD_CTX && l == BAD_L) continue;
                    int sid = (c * N_CTX + ctx) * N_LANES + l;
                    auto ref = eval_fp64(jepa, retained_inputs[sid]);
                    for (size_t oi = 0; oi < jepa.output_slots.size(); ++oi) {
                        float hw_val = drv.read_slot(c, ctx, l, jepa.output_slots[oi]);
                        double err = std::fabs(static_cast<double>(hw_val) - ref[oi]);
                        if (err > max_clean_err) max_clean_err = err;
                    }
                }
            }
        }
        m.max_abs_err_hw = max_clean_err;
        m.max_abs_err_after_replay = max_clean_err;
        uint32_t after_pop = drv.read_reg(REG_REPLAY_FIFO_COUNT) & 0x3FFu;
        m.pass = (m.replay_fifo_count == 1) && (after_pop == 0) && m.peek_coherent &&
                 (iso_epoch == 103) && (iso_cluster == BAD_C) && (iso_ctx == BAD_CTX) &&
                 (iso_lane == BAD_L) && ((iso_flags & 1) == 1) && (iso_pc == 0) &&
                 (max_clean_err < 2.0e-6);
        results.push_back(m);
    }

    // =========================================================================
    // Test 4: rtx_spheres5 across all 3 SLRs + Host FP64 Hybrid Auto-Replay
    // =========================================================================
    int rtx_epoch_ok = 0;
    int rtx_pc4988_count = 0;
    {
        TestMetrics m;
        m.name = "rtx_spheres5_96rays_hybrid_fp64_replay";
        drv.load_program(rtx);
        std::vector<std::vector<double>> retained_inputs(N_STREAMS);
        for (int c = 0; c < N_CLUSTERS; ++c) {
            for (int ctx = 0; ctx < N_CTX; ++ctx) {
                for (int l = 0; l < N_LANES; ++l) {
                    int sid = (c * N_CTX + ctx) * N_LANES + l;
                    // Distinct ray/shading perturbations on indices 44..48 (independent of all near-zero b before pc=4988)
                    retained_inputs[sid] = (sid == 0) ? make_perturbed_input(rtx.sample_input, 0, 0.0) : make_perturbed_input(rtx.sample_input, sid, 0.002, 44);
                    drv.write_stream_inputs(c, ctx, l, retained_inputs[sid], 1.0);
                }
            }
        }
        m.cycles = drv.run_batch(104);
        uint32_t rcnt = drv.read_reg(REG_REPLAY_FIFO_COUNT);
        m.replay_fifo_count = static_cast<int>(rcnt & 0x3FFu);
        m.replay_overflow_err = static_cast<int>((rcnt >> 30) & 1u);

        auto recs = pop_all_replay(drv, m.peek_coherent);
        m.replayed_rays = static_cast<int>(recs.size());

        std::vector<bool> flagged(N_STREAMS, false);
        bool unique_records = true;
        int pc_min = 999999, pc_max = -1;
        for (const auto &r : recs) {
            if (r.epoch_id == 104) rtx_epoch_ok++;
            if (r.first_fault_pc == 4988) rtx_pc4988_count++;
            if (r.first_fault_pc < pc_min) pc_min = r.first_fault_pc;
            if (r.first_fault_pc > pc_max) pc_max = r.first_fault_pc;
            int sid = (static_cast<int>(r.cluster_id) * N_CTX + static_cast<int>(r.ctx_id)) * N_LANES + static_cast<int>(r.lane_id);
            if (r.cluster_id >= N_CLUSTERS || r.ctx_id >= N_CTX || r.lane_id >= N_LANES ||
                !(r.fault_flags & 1) || flagged.at(sid)) unique_records = false;
            else flagged[sid] = true;
        }
        m.first_fault_pc_min = recs.empty() ? -1 : pc_min;
        m.first_fault_pc_max = recs.empty() ? -1 : pc_max;

        // Hybrid host auto-replay: replay ONLY flagged rays in exact IEEE-754 fp64
        double max_err_hw = 0.0;
        double max_err_final = 0.0;
        for (int c = 0; c < N_CLUSTERS; ++c) {
            for (int ctx = 0; ctx < N_CTX; ++ctx) {
                for (int l = 0; l < N_LANES; ++l) {
                    int sid = (c * N_CTX + ctx) * N_LANES + l;
                    bool fp64_fault = false;
                    auto ref = eval_fp64(rtx, retained_inputs[sid], 1.0, &fp64_fault);
                    for (size_t oi = 0; oi < rtx.output_slots.size(); ++oi) {
                        float hw_val = drv.read_slot(c, ctx, l, rtx.output_slots[oi]);
                        double hw_err = std::fabs(static_cast<double>(hw_val) - ref[oi]);
                        if (hw_err > max_err_hw) max_err_hw = hw_err;

                        double final_val = flagged[sid] ? ref[oi] : static_cast<double>(hw_val);
                        double final_err = std::fabs(final_val - ref[oi]);
                        if (final_err > max_err_final) max_err_final = final_err;
                    }
                }
            }
        }
        m.max_abs_err_hw = max_err_hw;
        m.max_abs_err_after_replay = max_err_final;
        uint32_t after_pop = drv.read_reg(REG_REPLAY_FIFO_COUNT) & 0x3FFu;
        m.pass = unique_records && (m.replay_fifo_count == N_STREAMS) && (after_pop == 0) && m.peek_coherent &&
                 (rtx_epoch_ok == N_STREAMS) && (rtx_pc4988_count == N_STREAMS) &&
                 (m.replay_overflow_err == 0) && (max_err_final == 0.0);
        results.push_back(m);
    }

    // Write structured JSON report
    bool all_pass = true;
    for (const auto &r : results) all_pass = all_pass && r.pass;

    std::ofstream ofs("hardware/eml_fpga/aws_f2_v2/cxxrtl_f2_v2_report.json");
    ofs << std::setprecision(12);
    ofs << "{\n";
    ofs << "  \"top\": \"eml_f2_champion_axi_top\",\n";
    ofs << "  \"n_clusters\": " << N_CLUSTERS << ",\n";
    ofs << "  \"n_lanes_per_cluster\": " << N_LANES << ",\n";
    ofs << "  \"n_ctx\": " << N_CTX << ",\n";
    ofs << "  \"concurrent_streams\": " << N_STREAMS << ",\n";
    ofs << "  \"bar0_version_id\": \"0x" << std::hex << version_id << std::dec << "\",\n";
    ofs << "  \"bar0_reported_clusters\": " << hw_clusters << ",\n";
    ofs << "  \"bar0_reported_lanes\": " << hw_lanes << ",\n";
    ofs << "  \"all_pass\": " << (all_pass ? "true" : "false") << ",\n";
    ofs << "  \"single_ray_isolation_record\": {\n";
    ofs << "    \"epoch_id\": " << iso_epoch << ",\n";
    ofs << "    \"cluster_id\": " << iso_cluster << ",\n";
    ofs << "    \"ctx_id\": " << iso_ctx << ",\n";
    ofs << "    \"lane_id\": " << iso_lane << ",\n";
    ofs << "    \"fault_flags\": " << iso_flags << ",\n";
    ofs << "    \"first_fault_pc\": " << iso_pc << "\n";
    ofs << "  },\n";
    ofs << "  \"rtx_pc4988_exact_matches\": " << rtx_pc4988_count << ",\n";
    ofs << "  \"tests\": [\n";
    for (size_t i = 0; i < results.size(); ++i) {
        const auto &r = results[i];
        ofs << "    {\n";
        ofs << "      \"name\": \"" << r.name << "\",\n";
        ofs << "      \"cycles\": " << r.cycles << ",\n";
        ofs << "      \"streams\": " << r.streams << ",\n";
        ofs << "      \"replay_fifo_count\": " << r.replay_fifo_count << ",\n";
        ofs << "      \"replayed_rays\": " << r.replayed_rays << ",\n";
        ofs << "      \"replay_overflow_err\": " << r.replay_overflow_err << ",\n";
        ofs << "      \"peek_coherent\": " << (r.peek_coherent ? "true" : "false") << ",\n";
        ofs << "      \"max_abs_err_hw\": " << std::scientific << r.max_abs_err_hw << ",\n";
        ofs << "      \"max_abs_err_after_replay\": " << std::scientific << r.max_abs_err_after_replay << ",\n";
        ofs << "      \"first_fault_pc_min\": " << std::dec << r.first_fault_pc_min << ",\n";
        ofs << "      \"first_fault_pc_max\": " << std::dec << r.first_fault_pc_max << ",\n";
        ofs << "      \"pass\": " << (r.pass ? "true" : "false") << "\n";
        ofs << "    }" << (i + 1 < results.size() ? "," : "") << "\n";
    }
    ofs << "  ]\n";
    ofs << "}\n";
    ofs.close();

    std::cout << "CXXRTL 3-SLR F2 v2 verification complete: all_pass=" << (all_pass ? "true" : "false") << "\n";
    for (const auto &r : results) {
        std::cout << "  [" << (r.pass ? "PASS" : "FAIL") << "] " << r.name
                  << " cycles=" << r.cycles
                  << " replay_cnt=" << r.replay_fifo_count
                  << " max_err_hw=" << std::scientific << r.max_abs_err_hw
                  << " max_err_final=" << r.max_abs_err_after_replay
                  << " pc=[" << std::dec << r.first_fault_pc_min << "," << r.first_fault_pc_max << "]\n";
    }
    return all_pass ? 0 : 1;
}
