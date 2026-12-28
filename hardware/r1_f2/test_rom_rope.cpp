// Differential bit-exactness and miss-count test for r1_f2_rom vs R1_ROM_ROPE_CACHE.
// Replays the exact 2-step x 28-layer R1 ROM access trace (EMBED, headers, NORM,
// Q/K/V biases, ROTQ/ROTK alternating cos/sin from vector.sv, POST, FINAL_NORM),
// plus multi-row RoPE eviction and error-path checks.
#include "Vr1_f2_rom.h"
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <stdexcept>
#include <vector>

static void require(bool ok, const char *msg) {
    if (!ok) throw std::runtime_error(msg);
}

// Deterministic non-repeating 64-bit ROM word content for any 31-bit word address.
static uint64_t rom_word(uint32_t word_addr) {
    uint64_t x = uint64_t(word_addr) * 0x9E3779B97F4A7C15ull ^ 0xD1B54A32D192ED03ull;
    x ^= x >> 30; x *= 0xBF58476D1CE4E5B9ull;
    x ^= x >> 27; x *= 0x94D049BB133111EBull;
    return x ^ (x >> 31);
}

struct Stats {
    uint64_t words = 0;
    uint64_t misses = 0;
    uint64_t rope_words = 0;
    uint64_t rope_misses = 0;
    uint64_t wait_cycles = 0;
    uint64_t differing_bits = 0;
};

int main(int argc, char **argv) {
    unsigned ddr_latency = argc >= 2 ? unsigned(std::strtoul(argv[1], nullptr, 10)) : 38u;
    Vr1_f2_rom dut;
    auto tick = [&]() { dut.clk = 1; dut.eval(); dut.clk = 0; dut.eval(); };
    auto reset = [&]() {
        dut.rst = 1; dut.rom_valid = 0; dut.rom_addr = 0;
        dut.arready = 0; dut.rvalid = 0; dut.rlast = 0; dut.rresp = 0;
        for (int i = 0; i < 16; i++) dut.rdata[i] = 0;
        tick(); tick();
        dut.rst = 0;
    };

    Stats st;
    auto lookup = [&](uint32_t word_addr, bool is_rope) {
        dut.rom_valid = 1;
        dut.rom_addr = word_addr;
        dut.arready = 0;
        dut.rvalid = 0;
        dut.rlast = 0;
        dut.rresp = 0;
        dut.eval();
        if (dut.rom_ready) {
            require(!dut.rom_error, "unexpected hit error");
            uint64_t got = dut.rom_data;
            uint64_t exp = rom_word(word_addr);
            st.differing_bits += __builtin_popcountll(got ^ exp);
            st.words++;
            if (is_rope) st.rope_words++;
            tick();
            return;
        }
        // Cache miss -> expect aligned 512-bit DDR read at {2'b01, rom_addr[30:3], 6'b0}.
        require(dut.arvalid, "expected arvalid on miss");
        uint64_t exp_araddr = (1ull << 34) + (uint64_t(word_addr & ~7u) << 3);
        require(dut.araddr == exp_araddr, "araddr mismatch");
        st.misses++;
        if (is_rope) st.rope_misses++;
        dut.arready = 1;
        tick();
        dut.arready = 0;
        st.wait_cycles++;
        // Simulate DDR4 round-trip latency cycles before returning the 512-bit line.
        for (unsigned c = 1; c < ddr_latency; c++) {
            dut.eval();
            require(!dut.rom_ready && dut.rready, "premature ready during DDR wait");
            tick();
            st.wait_cycles++;
        }
        uint32_t base_word = word_addr & ~7u;
        for (unsigned w = 0; w < 8; w++) {
            uint64_t val = rom_word(base_word + w);
            dut.rdata[2 * w] = uint32_t(val & 0xFFFFFFFFu);
            dut.rdata[2 * w + 1] = uint32_t(val >> 32);
        }
        dut.rvalid = 1;
        dut.rlast = 1;
        dut.rresp = 0;
        tick();
        dut.rvalid = 0;
        dut.rlast = 0;
        st.wait_cycles++;
        dut.eval();
        require(dut.rom_ready && !dut.rom_error, "missing ready after fill");
        uint64_t got = dut.rom_data;
        uint64_t exp = rom_word(word_addr);
        st.differing_bits += __builtin_popcountll(got ^ exp);
        st.words++;
        if (is_rope) st.rope_words++;
        tick();
    };

    reset();
    // Exact 2-step x 28-layer R1 ROM access sequence matching r1_exec.sv + vector.sv.
    for (uint32_t step = 0; step < 2; step++) {
        // Prompt ID (step 0 only) + EMBED (1536 words)
        if (step == 0) lookup(0u, false);
        uint32_t tok = step == 0 ? 151646u : 692u;
        uint32_t emb_base = 0x10000000u + (tok << 10) + (tok << 9);
        for (uint32_t i = 0; i < 1536; i++) lookup(emb_base + i, false);

        for (uint32_t layer = 0; layer < 28; layer++) {
            uint32_t layer_rom = 0x30000000u + (layer << 13);
            uint32_t rope_base = 0x20000000u + (step << 8);
            // NORM: 1536 words
            for (uint32_t i = 0; i < 1536; i++) lookup(layer_rom + i, false);
            // Q: header + 1536 bias words
            lookup(0x40000000u + (layer << 5) + 3u, false);
            for (uint32_t i = 0; i < 1536; i++) lookup(layer_rom + 3072u + i, false);
            // K: header + 256 bias words
            lookup(0x40000000u + (layer << 5) + 4u, false);
            for (uint32_t i = 0; i < 256; i++) lookup(layer_rom + 4608u + i, false);
            // V: header + 256 bias words
            lookup(0x40000000u + (layer << 5) + 5u, false);
            for (uint32_t i = 0; i < 256; i++) lookup(layer_rom + 4864u + i, false);
            // ROTQ: count=1536, terms=3072, alternating cos/sin (vector.sv line 33)
            for (uint32_t sent = 0; sent < 3072; sent++) {
                uint32_t idx = sent >> 1;
                uint32_t addr = rope_base + ((sent & 1u) << 7) + (idx & 0x7Fu);
                lookup(addr, true);
            }
            // ROTK: count=256, terms=512, alternating cos/sin (vector.sv line 33)
            for (uint32_t sent = 0; sent < 512; sent++) {
                uint32_t idx = sent >> 1;
                uint32_t addr = rope_base + ((sent & 1u) << 7) + (idx & 0x7Fu);
                lookup(addr, true);
            }
            // O header
            lookup(0x40000000u + (layer << 5) + 11u, false);
            // POST: 1536 words
            for (uint32_t i = 0; i < 1536; i++) lookup(layer_rom + 1536u + i, false);
            // GATE, UP, DOWN headers
            lookup(0x40000000u + (layer << 5) + 14u, false);
            lookup(0x40000000u + (layer << 5) + 15u, false);
            lookup(0x40000000u + (layer << 5) + 17u, false);
        }
        // FINAL_NORM: 1536 words + VOCAB header
        for (uint32_t i = 0; i < 1536; i++) lookup(0x30038000u + i, false);
        lookup(0x40000000u + (27u << 5) + 20u, false);
    }

    Stats trace_st = st;

    // Stress test: multi-position RoPE tag replacement (same rope_idx, different absolute_row)
    // and interleaved non-RoPE lookups to verify zero tag aliasing.
    for (uint32_t pos : {2u, 17u, 1023u, 65535u, 2u, 0u}) {
        uint32_t base = 0x20000000u + (pos << 8);
        for (uint32_t off = 0; off < 256; off += 7) {
            lookup(base + off, true);
            lookup(base + ((off + 128u) & 255u), true);
            lookup(0x30000000u + ((pos * 13u + off) & 0xFFFFu), false);
        }
    }

    require(st.differing_bits == 0, "bit mismatch detected");

    // Fault paths: out-of-range rom_addr[31], !rlast -> DRAIN -> FAIL, rresp != 0 -> FAIL.
    dut.rom_valid = 1; dut.rom_addr = 0x80000000u; dut.eval();
    require(!dut.arvalid && dut.rom_ready && dut.rom_error, "addr[31] error");
    tick();
    dut.rom_addr = 0xA0000005u; dut.eval();
    require(!dut.arvalid && dut.rom_ready && dut.rom_error, "addr[31] rope-bits error");
    tick();

    reset();
    dut.rom_valid = 1; dut.rom_addr = 0x20000040u; dut.arready = 1; tick();
    dut.arready = 0; dut.rvalid = 1; dut.rlast = 0; dut.rresp = 0; tick();
    require(dut.rready && !dut.rom_ready, "DRAIN state");
    dut.rlast = 1; tick();
    dut.rvalid = 0; dut.eval();
    require(dut.rom_ready && dut.rom_error, "DRAIN->FAIL error");

    reset();
    dut.rom_valid = 1; dut.rom_addr = 0x20000080u; dut.arready = 1; tick();
    dut.arready = 0; dut.rvalid = 1; dut.rlast = 1; dut.rresp = 2; tick();
    dut.rvalid = 0; dut.eval();
    require(dut.rom_ready && dut.rom_error, "rresp->FAIL error");

#ifdef R1_ROM_ROPE_CACHE
    const char *variant = "rope_cache_32line";
    require(trace_st.rope_misses == 64, "R1_ROM_ROPE_CACHE must hold RoPE misses to 64");
    require(trace_st.misses == 37011, "R1_ROM_ROPE_CACHE total trace misses mismatch");
#else
    const char *variant = "baseline_1line";
    require(trace_st.rope_misses == 200704, "baseline_1line RoPE misses mismatch");
    require(trace_st.misses == 237651, "baseline_1line total trace misses mismatch");
#endif
    printf("PASS %s ddr_lat=%u trace_words=%lu trace_misses=%lu rope_words=%lu rope_misses=%lu wait_cycles=%lu diff_bits=%lu\n",
           variant, ddr_latency, trace_st.words, trace_st.misses,
           trace_st.rope_words, trace_st.rope_misses, trace_st.wait_cycles, st.differing_bits);
    return 0;
}
