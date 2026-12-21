// CXXRTL driver for eml_lane_array.
//
//   tb_eml_array JOB RESULTS LINK_BITS[,LINK_BITS...] [READY_PERIOD]
//
// JOB is the binary job written by run_array.py:
//   "EMLA" u32 in_dim u32 out_rows i64 ref  u64 act[in_dim]  u64 w[out_rows*in_dim]
// with 34-bit operand words {zero, sign, log|v| Q10.22}. For each LINK_BITS
// value (bits per cycle, 0 = unlimited) the driver resets the array, preloads
// the activations, streams the weights as fast as src_ready allows and records
// the RTL counters. RESULTS receives the int64 row sums of the first run; later
// runs are compared with it. READY_PERIOD > 1 asserts res_ready one cycle in
// every READY_PERIOD to exercise output backpressure.
#include "array_cxxrtl.cc"

#include <cstdint>
#include <cstdio>
#include <cstring>
#include <iostream>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>

#ifndef N_LANES
#error "define N_LANES"
#endif
#ifndef FIFO_DEPTH
#define FIFO_DEPTH 8
#endif

using Dut = cxxrtl_design::p_eml__lane__array;
static constexpr size_t BEAT_BITS = size_t(N_LANES) * 34;
static constexpr size_t BEAT_CHUNKS = (BEAT_BITS + 31) / 32;

template <size_t W> static void put(cxxrtl::value<W> &v, uint64_t x) { v.template set<uint64_t>(x); }
template <size_t W> static void put(cxxrtl::wire<W> &v, uint64_t x) { v.next.template set<uint64_t>(x); }
template <size_t W> static uint32_t *chunks(cxxrtl::value<W> &v) { return v.data; }
template <size_t W> static uint32_t *chunks(cxxrtl::wire<W> &v) { return v.next.data; }
template <size_t W> static uint64_t get(const cxxrtl::value<W> &v) { return v.template get<uint64_t>(); }
template <size_t W> static uint64_t get(const cxxrtl::wire<W> &v) { return v.curr.template get<uint64_t>(); }

struct Job {
    uint32_t in_dim = 0, out_rows = 0;
    int64_t ref = 0;
    std::vector<uint64_t> act, w;
};

static Job read_job(const char *path) {
    FILE *f = std::fopen(path, "rb");
    if (!f) throw std::runtime_error("cannot open job");
    char magic[4];
    Job j;
    if (std::fread(magic, 1, 4, f) != 4 || std::memcmp(magic, "EMLA", 4) != 0) throw std::runtime_error("bad magic");
    if (std::fread(&j.in_dim, 4, 1, f) != 1 || std::fread(&j.out_rows, 4, 1, f) != 1 ||
        std::fread(&j.ref, 8, 1, f) != 1) throw std::runtime_error("bad header");
    j.act.resize(j.in_dim);
    j.w.resize(size_t(j.out_rows) * j.in_dim);
    if (std::fread(j.act.data(), 8, j.act.size(), f) != j.act.size() ||
        std::fread(j.w.data(), 8, j.w.size(), f) != j.w.size()) throw std::runtime_error("short job");
    std::fclose(f);
    return j;
}

static void set_field(uint32_t *c, size_t off, uint64_t v, size_t n) {
    for (size_t b = 0; b < n; ++b) {
        size_t p = off + b;
        uint32_t m = 1u << (p % 32);
        if ((v >> b) & 1) c[p / 32] |= m; else c[p / 32] &= ~m;
    }
}

int main(int argc, char **argv) {
    if (argc < 4) { std::cerr << "usage: tb JOB RESULTS LINK_BITS[,..] [READY_PERIOD]\n"; return 2; }
    Job job = read_job(argv[1]);
    std::vector<uint32_t> links;
    { std::stringstream ss(argv[3]); std::string t; while (std::getline(ss, t, ',')) links.push_back(std::stoul(t)); }
    const uint32_t ready_period = argc > 4 ? std::stoul(argv[4]) : 1;
    const uint32_t tiles = (job.out_rows + N_LANES - 1) / N_LANES;
    const size_t nbeats = size_t(tiles) * job.in_dim;

    // Pack every beat once: lane l of tile t at index i carries W[t*N+l][i];
    // padding lanes carry a zero-flagged operand.
    std::vector<uint32_t> beats(nbeats * BEAT_CHUNKS, 0);
    for (uint32_t t = 0; t < tiles; ++t)
        for (uint32_t i = 0; i < job.in_dim; ++i) {
            uint32_t *c = &beats[(size_t(t) * job.in_dim + i) * BEAT_CHUNKS];
            for (uint32_t l = 0; l < N_LANES; ++l) {
                uint32_t row = t * N_LANES + l;
                uint64_t word = row < job.out_rows ? job.w[size_t(row) * job.in_dim + i] : (1ull << 33);
                set_field(c, size_t(l) * 34, word, 34);
            }
        }

    std::vector<int64_t> first;
    bool all_match = true;
    for (size_t run = 0; run < links.size(); ++run) {
        Dut dut;
        auto tick = [&]() {
            dut.p_clk.set<bool>(false); dut.step();
            dut.p_clk.set<bool>(true);  dut.step();
        };
        put(dut.p_rst, 1); put(dut.p_start, 0); put(dut.p_act__we, 0);
        put(dut.p_src__valid, 0); put(dut.p_res__ready, 0);
        put(dut.p_cfg__in__dim, job.in_dim);
        put(dut.p_cfg__out__rows, job.out_rows);
        put(dut.p_cfg__tiles, tiles);
        put(dut.p_cfg__link__bits, links[run]);
        put(dut.p_cfg__ref, uint64_t(job.ref) & 0x3ffffffffull);
        for (int k = 0; k < 4; ++k) tick();
        put(dut.p_rst, 0);
        tick();

        uint64_t load_cycles = 0;
        put(dut.p_act__we, 1);
        for (uint32_t i = 0; i < job.in_dim; ++i) {
            put(dut.p_act__waddr, i);
            put(dut.p_act__wdata, job.act[i]);
            tick(); ++load_cycles;
        }
        put(dut.p_act__we, 0);
        put(dut.p_start, 1); tick(); put(dut.p_start, 0);

        std::vector<int64_t> res(job.out_rows, 0);
        std::vector<uint8_t> seen(job.out_rows, 0);
        size_t beat = 0, set_beat = SIZE_MAX, got = 0;
        bool bad_row = false;
        uint64_t cycles = 0;
        const uint64_t limit = 64 + 40 * (uint64_t(nbeats) * BEAT_BITS / (links[run] ? links[run] : BEAT_BITS) + nbeats + job.out_rows * uint64_t(ready_period));
        while (!get(dut.p_done)) {
            if (++cycles > limit) { std::cerr << "timeout\n"; return 3; }
            bool sv = beat < nbeats;
            put(dut.p_src__valid, sv);
            if (sv && set_beat != beat) {
                std::memcpy(chunks(dut.p_src__data), &beats[beat * BEAT_CHUNKS], BEAT_CHUNKS * 4);
                set_beat = beat;
            }
            bool rr = (cycles % ready_period) == 0;
            put(dut.p_res__ready, rr);
            dut.p_clk.set<bool>(false); dut.step();
            bool push = sv && get(dut.p_src__ready);
            if (rr && get(dut.p_res__valid)) {
                uint64_t row = get(dut.p_res__row);
                uint64_t raw = get(dut.p_res__value) & ((1ull << 48) - 1);
                int64_t val = int64_t(raw << 16) >> 16;
                if (row >= job.out_rows || seen[row]) bad_row = true;
                else { res[row] = val; seen[row] = 1; ++got; }
            }
            dut.p_clk.set<bool>(true); dut.step();
            if (push) ++beat;
        }
        bool match = true;
        if (run == 0) {
            first = res;
            FILE *f = std::fopen(argv[2], "wb");
            std::fwrite(res.data(), 8, res.size(), f);
            std::fclose(f);
        } else {
            match = res == first;
            all_match = all_match && match;
        }
        std::printf("{\"n_lanes\": %d, \"fifo_depth\": %d, \"in_dim\": %u, \"out_rows\": %u, \"tiles\": %u, "
                    "\"link_bits\": %u, \"ready_period\": %u, \"load_cycles\": %llu, \"beats_sent\": %zu, "
                    "\"rows_received\": %zu, \"bad_row\": %s, \"match_first\": %s",
                    N_LANES, FIFO_DEPTH, job.in_dim, job.out_rows, tiles, links[run], ready_period,
                    (unsigned long long)load_cycles, beat, got, bad_row ? "true" : "false", match ? "true" : "false");
#define C(name) std::printf(", \"" #name "\": %llu", (unsigned long long)get(dut.p_##name))
        C(cnt__cycles); C(cnt__beats__in); C(cnt__link__wait); C(cnt__link__full); C(cnt__issued);
        C(cnt__starve); C(cnt__drain); C(cnt__out__stall); C(cnt__useful__terms); C(cnt__zero__terms);
        C(cnt__rail__terms); C(cnt__flush__terms); C(cnt__results); C(cnt__fifo__occ__sum);
        C(fifo__max__occ); C(err__tag__mismatch);
        std::printf("}\n");
        std::fflush(stdout);
        if (bad_row || got != job.out_rows) all_match = false;
    }
    return all_match ? 0 : 1;
}
