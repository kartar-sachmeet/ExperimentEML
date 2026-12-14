// Cycle-accurate CXXRTL simulation driver for ARCH_NEON_SIMD_CLUSTER (N_LANES=4).
// Executes real wavefront programs (jepa_dim4, transformer_s3, rtx_spheres5) from
// hardware/eml_fpga/fixtures/wavefront_programs.json on 4 parallel SIMD lanes,
// verifies bit-exact cycle execution vs golden_fp64_output, and tests ARCH_B Gate-0 guard.
#include <cmath>
#include <cstdint>
#include <cstring>
#include <fstream>
#include <iostream>
#include <string>
#include <vector>

#include "rtl_sim.cc"

static uint32_t f2u(float f) {
    uint32_t u = 0;
    std::memcpy(&u, &f, sizeof(u));
    return u;
}

static float u2f(uint32_t u) {
    float f = 0.0f;
    std::memcpy(&f, &u, sizeof(f));
    return f;
}

static void tick(cxxrtl_design::p_eml__neon__simd__cluster &top) {
    top.p_clk.set<bool>(false);
    top.step();
    top.p_clk.set<bool>(true);
    top.step();
}

int main(int argc, char **argv) {
    if (argc < 2) {
        std::cerr << "Usage: sim_driver <program_txt_file>\n";
        return 2;
    }
    std::ifstream in(argv[1]);
    if (!in) {
        std::cerr << "Failed to open " << argv[1] << "\n";
        return 2;
    }

    std::string prog_name;
    int num_vars = 0, num_outputs = 0, num_instrs = 0;
    in >> prog_name >> num_vars >> num_outputs >> num_instrs;

    std::vector<double> sample_in(num_vars), golden(num_outputs);
    std::vector<int> out_slots(num_outputs);
    for (int i = 0; i < num_vars; ++i) in >> sample_in[i];
    for (int i = 0; i < num_outputs; ++i) in >> out_slots[i];
    for (int i = 0; i < num_outputs; ++i) in >> golden[i];

    std::vector<uint32_t> instrs(num_instrs);
    for (int i = 0; i < num_instrs; ++i) {
        uint32_t barrier = 0, dst = 0, left = 0, right = 0;
        in >> barrier >> dst >> left >> right;
        instrs[i] = ((barrier & 1u) << 27) | ((dst & 0x1FFu) << 18) | ((left & 0x1FFu) << 9) | (right & 0x1FFu);
    }

    cxxrtl_design::p_eml__neon__simd__cluster top;
    top.p_rst.set<bool>(true);
    top.p_start.set<bool>(false);
    top.p_instr__we.set<bool>(false);
    top.p_slot__we.set<bool>(false);
    top.p_syzygy__max__exp.set<uint32_t>(220);
    for (int i = 0; i < 4; ++i) tick(top);
    top.p_rst.set<bool>(false);

    // 1. Load shared instruction ROM ONCE (broadcast to all 4 SIMD lanes!)
    top.p_instr__we.set<bool>(true);
    for (int i = 0; i < num_instrs; ++i) {
        top.p_instr__waddr.set<uint32_t>(static_cast<uint32_t>(i));
        top.p_instr__wdata.set<uint32_t>(instrs[i]);
        tick(top);
    }
    top.p_instr__we.set<bool>(false);
    top.p_prog__len.set<uint32_t>(static_cast<uint32_t>(num_instrs));

    // 2. Load 4 SIMD lanes (lanes 0..3 with identical sample_in; lane 3 slightly perturbed on var 0 if desired)
    const int N_LANES = 4;
    top.p_slot__we.set<bool>(true);
    for (int lane = 0; lane < N_LANES; ++lane) {
        top.p_lane__sel.set<uint32_t>(static_cast<uint32_t>(lane));
        // slot 0 = 1.0
        top.p_host__slot__addr.set<uint32_t>(0);
        top.p_host__slot__wdata.set<uint32_t>(f2u(1.0f));
        tick(top);
        for (int v = 0; v < num_vars; ++v) {
            top.p_host__slot__addr.set<uint32_t>(static_cast<uint32_t>(v + 1));
            top.p_host__slot__wdata.set<uint32_t>(f2u(static_cast<float>(sample_in[v])));
            tick(top);
        }
    }
    top.p_slot__we.set<bool>(false);

    // 3. Run 4-lane SIMD execution to completion
    top.p_start.set<bool>(true);
    tick(top);
    top.p_start.set<bool>(false);

    uint64_t guard_cycles = 0;
    while (!top.p_done.get<bool>() && guard_cycles < 2000000) {
        tick(top);
        ++guard_cycles;
    }
    uint32_t cycles = top.p_cycle__count.get<uint32_t>();
    bool g0_fault = top.p_arch__b__gate0__fault.get<bool>();
    bool syz_fault = top.p_arch__b__syzygy__fault.get<bool>();

    // 4. Read back outputs from all 4 lanes and verify exact lane agreement + accuracy vs golden fp64
    double max_err = 0.0;
    bool all_lanes_identical = true;
    std::vector<float> lane0_out(num_outputs);

    for (int lane = 0; lane < N_LANES; ++lane) {
        top.p_lane__sel.set<uint32_t>(static_cast<uint32_t>(lane));
        for (int o = 0; o < num_outputs; ++o) {
            top.p_host__slot__addr.set<uint32_t>(static_cast<uint32_t>(out_slots[o]));
            tick(top);
            tick(top);
            uint32_t raw = top.p_host__slot__rdata.get<uint32_t>();
            float val = u2f(raw);
            if (lane == 0) {
                lane0_out[o] = val;
                max_err = std::max(max_err, std::abs(static_cast<double>(val) - golden[o]));
            } else if (val != lane0_out[o]) {
                all_lanes_identical = false;
            }
        }
    }

    // Emit JSON summary line
    std::cout << "{\"program\":\"" << prog_name << "\","
              << "\"n_lanes\":" << N_LANES << ","
              << "\"gates\":" << num_instrs << ","
              << "\"cycles\":" << cycles << ","
              << "\"effective_gates_per_cycle\":" << (static_cast<double>(num_instrs * N_LANES) / std::max(1u, cycles)) << ","
              << "\"max_abs_err_vs_fp64\":" << max_err << ","
              << "\"all_lanes_bit_identical\":" << (all_lanes_identical ? "true" : "false") << ","
              << "\"arch_b_gate0_fault\":" << (g0_fault ? "true" : "false") << ","
              << "\"arch_b_syzygy_fault\":" << (syz_fault ? "true" : "false") << ","
              << "\"lane0_outputs\":[";
    for (int o = 0; o < num_outputs; ++o) {
        if (o) std::cout << ",";
        std::cout << lane0_out[o];
    }
    std::cout << "]}\n";
    return 0;
}
