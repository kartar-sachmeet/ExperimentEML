// CXXRTL AXI4-Lite Host Poke/Peek Verification Driver for eml_f2_axi_wrapper.v
// Drives the exact BAR0 AXI4-Lite register sequence to load jepa_dim4, execute
// on 4 parallel SIMD lanes, poll STATUS[1]=DONE, read CYCLE_COUNT, and verify
// all 6 outputs against golden_fp64_output.
#include <cmath>
#include <cstdint>
#include <cstring>
#include <fstream>
#include <iostream>
#include <string>
#include <vector>

#include "axi_rtl_sim.cc"

static uint32_t f2u(float f) { uint32_t u = 0; std::memcpy(&u, &f, 4); return u; }
static float u2f(uint32_t u) { float f = 0.0f; std::memcpy(&f, &u, 4); return f; }

static void tick(cxxrtl_design::p_eml__f2__axi__wrapper &top) {
    top.p_aclk.set<bool>(false);
    top.step();
    top.p_aclk.set<bool>(true);
    top.step();
}

static void axi_poke(cxxrtl_design::p_eml__f2__axi__wrapper &top, uint8_t addr, uint32_t data) {
    top.p_s__axi__awaddr.set<uint32_t>(addr);
    top.p_s__axi__awvalid.set<bool>(true);
    top.p_s__axi__wdata.set<uint32_t>(data);
    top.p_s__axi__wstrb.set<uint32_t>(0xF);
    top.p_s__axi__wvalid.set<bool>(true);
    top.p_s__axi__bready.set<bool>(true);
    tick(top);
    top.p_s__axi__awvalid.set<bool>(false);
    top.p_s__axi__wvalid.set<bool>(false);
    while (!top.p_s__axi__bvalid.get<bool>()) tick(top);
    tick(top);
    top.p_s__axi__bready.set<bool>(false);
    tick(top);
}

static uint32_t axi_peek(cxxrtl_design::p_eml__f2__axi__wrapper &top, uint8_t addr) {
    top.p_s__axi__araddr.set<uint32_t>(addr);
    top.p_s__axi__arvalid.set<bool>(true);
    top.p_s__axi__rready.set<bool>(true);
    tick(top);
    top.p_s__axi__arvalid.set<bool>(false);
    while (!top.p_s__axi__rvalid.get<bool>()) tick(top);
    uint32_t val = top.p_s__axi__rdata.get<uint32_t>();
    tick(top);
    top.p_s__axi__rready.set<bool>(false);
    return val;
}

int main(int argc, char **argv) {
    const char *prog_path = (argc > 1) ? argv[1] : "hardware/eml_fpga/arch_neon_array/jepa_dim4.prog.txt";
    std::ifstream in(prog_path);
    if (!in) { std::cerr << "Cannot open " << prog_path << "\n"; return 2; }

    std::string name;
    int num_vars = 0, num_outputs = 0, num_instrs = 0;
    in >> name >> num_vars >> num_outputs >> num_instrs;
    std::vector<double> sample_in(num_vars), golden(num_outputs);
    std::vector<int> out_slots(num_outputs);
    for (int i = 0; i < num_vars; ++i) in >> sample_in[i];
    for (int i = 0; i < num_outputs; ++i) in >> out_slots[i];
    for (int i = 0; i < num_outputs; ++i) in >> golden[i];
    std::vector<uint32_t> instrs(num_instrs);
    for (int i = 0; i < num_instrs; ++i) {
        uint32_t b, d, l, r;
        in >> b >> d >> l >> r;
        instrs[i] = ((b & 1u) << 27) | ((d & 0x1FFu) << 18) | ((l & 0x1FFu) << 9) | (r & 0x1FFu);
    }

    cxxrtl_design::p_eml__f2__axi__wrapper top;
    top.p_aresetn.set<bool>(false);
    for (int i = 0; i < 4; ++i) tick(top);
    top.p_aresetn.set<bool>(true);
    tick(top);

    // 1. Load shared instruction ROM via AXI-Lite 0x14 / 0x1C (auto-incrementing)
    axi_poke(top, 0x10, static_cast<uint32_t>(num_instrs));
    axi_poke(top, 0x14, 0);
    for (int i = 0; i < num_instrs; ++i) {
        axi_poke(top, 0x1C, instrs[i]);
    }

    // 2. Load 4 SIMD lanes via AXI-Lite 0x20 / 0x24 / 0x28
    uint32_t status0 = axi_peek(top, 0x04);
    int n_lanes = static_cast<int>((status0 >> 8) & 0xFFu);
    for (int lane = 0; lane < n_lanes; ++lane) {
        axi_poke(top, 0x20, static_cast<uint32_t>(lane));
        axi_poke(top, 0x24, 0);
        axi_poke(top, 0x28, f2u(1.0f));
        for (int v = 0; v < num_vars; ++v) {
            axi_poke(top, 0x28, f2u(static_cast<float>(sample_in[v])));
        }
    }

    // 3. Start execution via CTRL[0]=1 (0x00) and poll STATUS[1]=done_sticky (0x04)
    axi_poke(top, 0x00, (220u << 8) | 1u);
    uint32_t st = 0;
    int poll = 0;
    while (((st & 2u) == 0u) && poll < 100000) {
        for (int k = 0; k < 16; ++k) tick(top);
        st = axi_peek(top, 0x04);
        ++poll;
    }
    uint32_t cyc_lo = axi_peek(top, 0x08);
    uint32_t cyc_hi = axi_peek(top, 0x0C);

    // 4. Read back all 6 outputs from lane 0 via 0x20 / 0x24 / 0x2C
    axi_poke(top, 0x20, 0);
    double max_err = 0.0;
    std::vector<float> outs(num_outputs);
    for (int o = 0; o < num_outputs; ++o) {
        axi_poke(top, 0x24, static_cast<uint32_t>(out_slots[o]));
        tick(top);
        uint32_t raw = axi_peek(top, 0x2C);
        outs[o] = u2f(raw);
        max_err = std::max(max_err, std::abs(static_cast<double>(outs[o]) - golden[o]));
    }

    std::cout << "{\"program\":\"" << name << "\","
              << "\"n_lanes\":" << n_lanes << ","
              << "\"done\":" << (((st & 2u) != 0u) ? "true" : "false") << ","
              << "\"gate0_trap\":" << (((st & 4u) != 0u) ? "true" : "false") << ","
              << "\"syzygy_fault\":" << (((st & 8u) != 0u) ? "true" : "false") << ","
              << "\"cycles\":" << (static_cast<uint64_t>(cyc_hi) << 32 | cyc_lo) << ","
              << "\"max_abs_err_vs_fp64\":" << max_err << ","
              << "\"outputs\":[";
    for (int o = 0; o < num_outputs; ++o) {
        if (o) std::cout << ",";
        std::cout << outs[o];
    }
    std::cout << "]}\n";
    return (max_err < 1e-3 && (st & 2u)) ? 0 : 1;
}
