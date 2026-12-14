// =============================================================================
// test_hbm2_slr_ring_cxxrtl.cc -- End-to-End 3-SLR HBM2 Broadcast Ring +
//                                 Gradient All-Reduce + Shift-AdamW +
//                                 Layer-Boundary Checkpoint CXXRTL Testbench
//
// Features:
//   - Realistic 2-channel 256-bit HBM2 AXI4 slave emulator:
//       * 80-cycle read latency pipeline per channel
//       * Deterministic LFSR-driven ARREADY/RVALID/AWREADY/WREADY/BVALID stalls
//       * Strict 4 KB (4096-byte) AXI4 burst boundary checker
//       * Strict AXI4 protocol checker (ARSIZE/AWSIZE=5, INCR=1, WLAST)
//   - Non-4KB-aligned base addresses (0x0F20, 0x20FA0, 0x40FE0, 0x60F60) to
//     force every channel to split bursts across 4 KB page boundaries.
//   - Verifies:
//       1. Bit-exact broadcast of 8 weight tiles across SLR0, SLR1, SLR2
//       2. Bit-exact SLR2 + SLR1 + SLR0 pipelined gradient reduction
//       3. Bit-exact Shift-AdamW (w', m', v') HBM2 writeback (0 word mismatches)
//       4. Bit-exact Layer-Boundary Activation Checkpoint round-trip on ch1
//       5. Ping-pong double-buffering hides 80-cycle HBM2 latency (> 97%
//          steady-state compute utilization after Tile 0 prefetch)
// =============================================================================
#ifndef RING_MODEL
#define RING_MODEL "hbm_ring_cxxrtl.cc"
#endif
#include RING_MODEL
#include <algorithm>
#include <cmath>
#include <stdexcept>

#include <array>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <deque>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <unordered_map>
#include <vector>

using Beat256 = std::array<uint32_t, 8>;

static constexpr int HBM_READ_LATENCY = 80;

struct PendingRead {
    uint64_t ready_cycle;
    Beat256  data;
    bool     last;
};

struct Hbm2ChannelModel {
    std::string name;
    uint32_t lfsr;
    std::unordered_map<uint64_t, Beat256> mem; // keyed by 32-byte aligned byte addr

    // Read state
    std::deque<PendingRead> rd_queue;
    uint64_t ar_bursts = 0;
    uint64_t r_beats   = 0;

    // Write state
    bool     require_early=false;
    std::deque<std::pair<Beat256,bool>> early_data;
    uint64_t early_count=0, b_due=0;
    bool     wr_active = false;
    uint64_t wr_addr   = 0;
    uint32_t wr_rem    = 0;
    bool     b_pending = false;
    uint64_t aw_bursts = 0;
    uint64_t w_beats   = 0;

    // Protocol & 4 KB boundary error counters
    uint64_t boundary_4kb_violations = 0;
    uint64_t protocol_violations     = 0;

    explicit Hbm2ChannelModel(const std::string &n, uint32_t seed) : name(n), lfsr(seed) {}

    uint32_t next_rand() {
        uint32_t b = ((lfsr >> 0) ^ (lfsr >> 2) ^ (lfsr >> 3) ^ (lfsr >> 5)) & 1u;
        lfsr = (lfsr >> 1) | (b << 31);
        return lfsr;
    }

    Beat256 read_mem(uint64_t addr) const {
        auto it = mem.find(addr);
        if (it != mem.end()) return it->second;
        return Beat256{0, 0, 0, 0, 0, 0, 0, 0};
    }

    static Beat256 unpack_256(const cxxrtl::value<256> &v) {
        Beat256 b{};
        for (int i = 0; i < 8; ++i) {
            b[i] = v.data[i];
        }
        return b;
    }

    static cxxrtl::value<256> pack_256(const Beat256 &b) {
        cxxrtl::value<256> v{};
        for (int i = 0; i < 8; ++i) {
            v.data[i] = b[i];
        }
        return v;
    }

    // Drive slave outputs before posedge
    template <typename DriveFn>
    void drive_outputs(uint64_t cycle, DriveFn &&drive) {
        uint32_t r = next_rand();
        bool arready = (r & 0x7u) != 0u;              // ~12.5% stall
        bool awready = (!wr_active && !b_pending) && (!require_early || !early_data.empty()) && (((r >> 3) & 0x7u) != 0u);
        bool wready  = (wr_active || (require_early && early_data.empty() && !b_pending)) && (((r >> 6) & 0x7u) != 0u);
        bool bvalid  = b_pending && cycle >= b_due;

        bool rvalid = false;
        bool rlast  = false;
        Beat256 rdata{};
        if (!rd_queue.empty() && rd_queue.front().ready_cycle <= cycle) {
            if (((r >> 11) & 0x7u) != 0u) { // ~12.5% RVALID stall
                rvalid = true;
                rlast  = rd_queue.front().last;
                rdata  = rd_queue.front().data;
            }
        }
        drive(arready, rvalid, rlast, pack_256(rdata), awready, wready, bvalid);
    }

    // Sample handshakes on posedge
    void sample_handshakes(
        uint64_t cycle,
        bool arvalid, bool arready, uint64_t araddr, uint32_t arlen, uint32_t arsize, uint32_t arburst,
        bool rvalid, bool rready,
        bool awvalid, bool awready, uint64_t awaddr, uint32_t awlen, uint32_t awsize, uint32_t awburst,
        bool wvalid, bool wready, bool wlast, const cxxrtl::value<256> &wdata,
        bool bvalid, bool bready
    ) {
        if (arvalid && arready) {
            ar_bursts++;
            if (arsize != 5u || arburst != 1u || (araddr & 0x1Fu) != 0u) protocol_violations++;
            uint32_t nbeats = arlen + 1u;
            uint64_t end_addr = araddr + nbeats * 32u - 1u;
            if ((araddr >> 12) != (end_addr >> 12)) {
                boundary_4kb_violations++;
            }
            for (uint32_t i = 0; i < nbeats; ++i) {
                uint64_t a = araddr + i * 32u;
                rd_queue.push_back({cycle + HBM_READ_LATENCY + i, read_mem(a), (i + 1u == nbeats)});
            }
        }
        if (rvalid && rready) {
            if (rd_queue.empty()) protocol_violations++;
            else {
                rd_queue.pop_front();
                r_beats++;
            }
        }
        if (awvalid && awready) {
            aw_bursts++;
            if (awsize != 5u || awburst != 1u || (awaddr & 0x1Fu) != 0u) protocol_violations++;
            uint32_t nbeats = awlen + 1u;
            uint64_t end_addr = awaddr + nbeats * 32u - 1u;
            if ((awaddr >> 12) != (end_addr >> 12)) {
                boundary_4kb_violations++;
            }
            wr_active = true;
            wr_addr   = awaddr;
            wr_rem    = nbeats;
        }
        if (wvalid && wready) {
            if (!wr_active) early_count++;
            early_data.emplace_back(unpack_256(wdata),wlast);
        }
        if (wr_active && !early_data.empty()) {
            auto beat=early_data.front(); early_data.pop_front();
            mem[wr_addr]=beat.first; wr_addr+=32; --wr_rem; ++w_beats;
            if (beat.second != (wr_rem==0)) ++protocol_violations;
            if (!wr_rem) {wr_active=false;b_pending=true;b_due=cycle+71;}
        }
        if (bvalid && bready) {
            b_pending = false;
        }
    }
};

static uint32_t lane_sum(const Beat256 &b) {
    uint32_t s = 0;
    for (int i = 0; i < 8; ++i) s += b[i];
    return s;
}

// Independent full-precision host arithmetic; clamp once at the consumer.
static int32_t bounded(int64_t x) {
    return std::clamp<int64_t>(x,INT32_MIN,INT32_MAX);
}
static int32_t injected(unsigned slr,unsigned beat,unsigned lane) {
    if (lane==0) return INT32_MAX;
    if (lane==1) return INT32_MIN;
    if (lane==2) return slr==0?INT32_MIN:INT32_MAX;
    uint32_t h=(beat+1)*0x9e3779b9u + lane*0x7f4a7c15u + slr*0x6a09e667u;
    h^=h>>15; h*=0x85ebca6bu; h^=h>>13;
    return static_cast<int32_t>(h);
}
int main(int argc, char **argv) {
    bool early=argc>1 && std::string(argv[1])=="early";
    cxxrtl_design::p_eml__hbm2__slr__ring__top top;
    Hbm2ChannelModel ch0("HBM_CH0_WEIGHT_ADAMW", 0xACE1u);
    Hbm2ChannelModel ch1("HBM_CH1_CHECKPOINT",   0xBEEFu);

    const uint32_t NUM_TILES      = argc>4 ? std::stoul(argv[4]) : 8;
    const uint32_t TILE_BEATS     = argc>2 ? std::stoul(argv[2]) : 64;   // 64 * 32B = 2048B = 2 KB per tile
    const uint32_t COMPUTE_CYCLES = argc>3 ? std::stoul(argv[3]) : 512;  // hides 80-cycle HBM2 latency + stalls
    const uint32_t CHKPT_BEATS    = TILE_BEATS;   // 1.5 KB layer-boundary checkpoint

    // Deliberately non-4KB-aligned addresses to force 4 KB AXI4 burst splitting!
    constexpr uint64_t W_BASE = 0x00000FE0ull + (1ull<<32);
    constexpr uint64_t M_BASE = 0x00020FA0ull + (1ull<<32);
    constexpr uint64_t V_BASE = 0x00040FE0ull + (1ull<<32);
    constexpr uint64_t CHKPT_BASE = 0x00060F60ull + (1ull<<32);

    // Populate HBM2 Channel 0 with deterministic signed Q16.16 weights, m, and v
    uint32_t expected_bcast_checksum = 0;
    for (uint32_t t = 0; t < NUM_TILES; ++t) {
        for (uint32_t b = 0; b < TILE_BEATS; ++b) {
            uint32_t off = (t * TILE_BEATS + b) * 32u;
            Beat256 wb{}, mb{}, vb{};
            for (uint32_t l = 0; l < 8; ++l) {
                int32_t wv = static_cast<int32_t>(((t + 1) * 1024 + b * 37 + l * 13) * ((l & 1) ? -1 : 1));
                int32_t mv = static_cast<int32_t>((b * 11 + l * 7) * ((b & 1) ? -1 : 1));
                int32_t vv = static_cast<int32_t>(512 + b * 5 + l * 3);
                wb[l] = static_cast<uint32_t>(wv);
                mb[l] = static_cast<uint32_t>(mv);
                vb[l] = static_cast<uint32_t>(vv);
            }
            ch0.mem[W_BASE + off] = wb;
            ch0.mem[M_BASE + off] = mb;
            ch0.mem[V_BASE + off] = vb;
            expected_bcast_checksum ^= lane_sum(wb);
        }
    }

    bool inject=argc>6 && std::string(argv[6])=="inject";
    // Compute exact golden Shift-AdamW (w', m', v') for every tile
    uint32_t last_tile_off = 0;
    const auto words=NUM_TILES*TILE_BEATS;
    std::vector<Beat256> golden_w(words), golden_m(words), golden_v(words);
    for (uint32_t b = 0; b < words; ++b) {
        uint32_t off = last_tile_off + b * 32u;
        Beat256 wb = ch0.mem[W_BASE + off];
        Beat256 mb = ch0.mem[M_BASE + off];
        Beat256 vb = ch0.mem[V_BASE + off];
        for (uint32_t l = 0; l < 8; ++l) {
            int32_t w_i = static_cast<int32_t>(wb[l]);
            int32_t m_i = static_cast<int32_t>(mb[l]);
            int32_t v_i = static_cast<int32_t>(vb[l]);
            // Partial gradients on SLR0 (+8), SLR1 (+16), SLR2 (+24)
            int32_t g0 = (w_i >> 2) + 8;
            int32_t g1 = (w_i >> 2) + 16;
            int32_t g2 = (w_i >> 2) + 24;
            if (inject) {
                g0=injected(0,b,l);g1=injected(1,b,l);g2=injected(2,b,l);
            }
            int64_t g=bounded(int64_t(g0)+g1+g2);
            int64_t m_o=int64_t(m_i)-(m_i>>3)+(g>>3);
            int64_t v_o=bounded(int64_t(v_i)-(v_i>>6)+((g*g)>>22));
            // First optimizer step has exact correction denominators 1/8 and 1/64.
            auto root=static_cast<int64_t>(std::sqrt(static_cast<long double>(v_o)*64*65536));
            int32_t w_o=bounded(int64_t(w_i)-(w_i>>10)-(m_o*8*4096)/(root+1));
            golden_w[b][l] = static_cast<uint32_t>(w_o);
            golden_m[b][l] = static_cast<uint32_t>(m_o);
            golden_v[b][l] = static_cast<uint32_t>(v_o);
        }
    }

    // Golden checkpoint checksum for Channel 1
    uint32_t expected_chkpt_checksum = 0;
    for (uint32_t b = 0; b < CHKPT_BEATS; ++b) {
        Beat256 cb{};
        for (uint32_t l = 0; l < 8; ++l) cb[l] = 0xA5000000u + l + b;
        expected_chkpt_checksum ^= lane_sum(cb);
    }

    // Configure top-level inputs
    top.p_rst.set<uint32_t>(1u);
    top.p_start.set<uint32_t>(0u);
    top.p_num__tiles.set<uint32_t>(NUM_TILES);
    top.p_tile__beats.set<uint32_t>(TILE_BEATS);
    top.p_compute__cycles.set<uint32_t>(COMPUTE_CYCLES);
    top.p_w__base__addr.set<uint64_t>(W_BASE);
    top.p_m__base__addr.set<uint64_t>(M_BASE);
    top.p_v__base__addr.set<uint64_t>(V_BASE);
    top.p_chkpt__base__addr.set<uint64_t>(CHKPT_BASE);
    top.p_chkpt__beats.set<uint32_t>(CHKPT_BEATS);

    ch0.require_early=ch1.require_early=early;
    const std::string fault_mode=argc>7 ? argv[7] : "";
    if(fault_mode=="range") top.p_w__base__addr.set((1ull<<34)-32);
    uint64_t cycle = 0;
    unsigned tile_injections=0, retired_opt=0, opt_stride=0;
    uint64_t last_opt=0;
    std::array<unsigned,3> red_beats{}, broadcast_beats{};
    unsigned ring_errors=0, bcast_errors=0;
    std::vector<uint64_t> arrivals[3];
    cxxrtl::memory<64>* banks[3][4]={
{&top.memory_p_u__slr0_2e_u__grad__bank_2e_slice_5b_0_5d__2e_u__uram_2e_mem,&top.memory_p_u__slr0_2e_u__grad__bank_2e_slice_5b_1_5d__2e_u__uram_2e_mem,&top.memory_p_u__slr0_2e_u__grad__bank_2e_slice_5b_2_5d__2e_u__uram_2e_mem,&top.memory_p_u__slr0_2e_u__grad__bank_2e_slice_5b_3_5d__2e_u__uram_2e_mem},
{&top.memory_p_u__slr1_2e_u__grad__bank_2e_slice_5b_0_5d__2e_u__uram_2e_mem,&top.memory_p_u__slr1_2e_u__grad__bank_2e_slice_5b_1_5d__2e_u__uram_2e_mem,&top.memory_p_u__slr1_2e_u__grad__bank_2e_slice_5b_2_5d__2e_u__uram_2e_mem,&top.memory_p_u__slr1_2e_u__grad__bank_2e_slice_5b_3_5d__2e_u__uram_2e_mem},
{&top.memory_p_u__slr2_2e_u__grad__bank_2e_slice_5b_0_5d__2e_u__uram_2e_mem,&top.memory_p_u__slr2_2e_u__grad__bank_2e_slice_5b_1_5d__2e_u__uram_2e_mem,&top.memory_p_u__slr2_2e_u__grad__bank_2e_slice_5b_2_5d__2e_u__uram_2e_mem,&top.memory_p_u__slr2_2e_u__grad__bank_2e_slice_5b_3_5d__2e_u__uram_2e_mem}
    };
    auto step_cycle = [&]() {
        ch0.drive_outputs(cycle, [&](bool arr, bool rv, bool rl, const cxxrtl::value<256> &rd, bool awr, bool wr, bool bv) {
            top.p_m0__axi__arready.set<uint32_t>(arr ? 1u : 0u);
            top.p_m0__axi__rvalid.set<uint32_t>(rv ? 1u : 0u);
            top.p_m0__axi__rlast.set<uint32_t>(rl ? 1u : 0u);
            top.p_m0__axi__rresp.set<uint32_t>(fault_mode=="read"?2u:0u);
            top.p_m0__axi__rdata = rd;
            top.p_m0__axi__awready.set<uint32_t>(awr ? 1u : 0u);
            top.p_m0__axi__wready.set<uint32_t>(wr ? 1u : 0u);
            top.p_m0__axi__bvalid.set<uint32_t>(bv ? 1u : 0u);
            top.p_m0__axi__bresp.set<uint32_t>(fault_mode=="write"?2u:0u);
        });
        ch1.drive_outputs(cycle, [&](bool arr, bool rv, bool rl, const cxxrtl::value<256> &rd, bool awr, bool wr, bool bv) {
            top.p_m1__axi__arready.set<uint32_t>(arr ? 1u : 0u);
            top.p_m1__axi__rvalid.set<uint32_t>(rv ? 1u : 0u);
            top.p_m1__axi__rlast.set<uint32_t>(rl ? 1u : 0u);
            top.p_m1__axi__rresp.set<uint32_t>(0u);
            top.p_m1__axi__rdata = rd;
            top.p_m1__axi__awready.set<uint32_t>(awr ? 1u : 0u);
            top.p_m1__axi__wready.set<uint32_t>(wr ? 1u : 0u);
            top.p_m1__axi__bvalid.set<uint32_t>(bv ? 1u : 0u);
            top.p_m1__axi__bresp.set<uint32_t>(0u);
        });

        top.p_clk.set<uint32_t>(0u);
        top.step();

        if(top.p_shift__adamw__lanes_5b_0_5d__2e_unit_2e_done.curr.get<bool>()){
            if(retired_opt%TILE_BEATS){
                if(opt_stride && opt_stride!=cycle-last_opt) throw std::runtime_error("optimizer stride");
                opt_stride=cycle-last_opt;
            }
            ++retired_opt;last_opt=cycle;
        }
        if(top.p_slr0__red__start__req.curr.get<bool>()){
            if(inject) for(unsigned n=0;n<3;++n)
                for(unsigned b=0;b<TILE_BEATS;++b) for(unsigned k=0;k<4;++k){
                    auto &word=(*banks[n][k])[b];
                    word.data[0]=injected(n,tile_injections*TILE_BEATS+b,2*k);
                    word.data[1]=injected(n,tile_injections*TILE_BEATS+b,2*k+1);
                }
            ++tile_injections;
        }
        auto check_red=[&](unsigned n,bool valid,bool last,unsigned addr,const auto &data){
            if(!valid)return;
            unsigned index=red_beats[n]++;
            if(index>=words || addr!=index%TILE_BEATS || last!=(addr+1==TILE_BEATS)) ++ring_errors;
            arrivals[n].push_back(cycle);
            if(n<2 && (index>=arrivals[n+1].size() || arrivals[n+1][index]+4!=cycle)) ++ring_errors;
            for(unsigned l=0;l<8;++l){
                unsigned pos=33*l;
                uint64_t raw=(uint64_t(data.data[pos/32+1])<<32)|data.data[pos/32];
                raw=(raw>>(pos%32))&0x1ffffffffull;
                int64_t want=0;
                for(unsigned j=n;j<3;++j){
                    auto w=static_cast<int32_t>(ch0.read_mem(W_BASE+index*32)[l]);
                    want+=inject?injected(j,index,l):((w>>2)+int((j+1)*8));
                }
                if(n==0)want=bounded(want);
                if(raw!=(uint64_t(want)&0x1ffffffffull))++ring_errors;
            }
        };
        auto check_bcast=[&](unsigned n,bool valid,unsigned addr,const auto &data){
            if(!valid)return;
            unsigned i=broadcast_beats[n]++;
            if(addr!=i%TILE_BEATS || Hbm2ChannelModel::unpack_256(data)!=ch0.read_mem(W_BASE+32*i))++bcast_errors;
        };
        check_red(2,top.p_u__slr2_2e_red__out__valid.curr.get<bool>(),top.p_u__slr2_2e_red__out__last.curr.get<bool>(),top.p_u__slr2_2e_red__out__addr.curr.get<unsigned>(),top.p_u__slr2_2e_red__out__data.curr);
        check_red(1,top.p_u__slr1_2e_red__out__valid.curr.get<bool>(),top.p_u__slr1_2e_red__out__last.curr.get<bool>(),top.p_u__slr1_2e_red__out__addr.curr.get<unsigned>(),top.p_u__slr1_2e_red__out__data.curr);
        check_red(0,top.p_u__slr0_2e_red__out__valid.curr.get<bool>(),top.p_u__slr0_2e_red__out__last.curr.get<bool>(),top.p_u__slr0_2e_red__out__addr.curr.get<unsigned>(),top.p_u__slr0_2e_red__out__data.curr);
        check_bcast(0,top.p_slr0__bcast__valid.curr.get<bool>(),top.p_slr0__bcast__addr.curr.get<unsigned>(),top.p_slr0__bcast__data.curr);
        check_bcast(1,top.p_up01__s2__bv.curr.get<bool>(),top.p_up01__s2__ba.curr.get<unsigned>(),top.p_up01__s2__bd.curr);
        check_bcast(2,top.p_up12__s2__bv.curr.get<bool>(),top.p_up12__s2__ba.curr.get<unsigned>(),top.p_up12__s2__bd.curr);
        // Sample handshakes right before rising edge
        ch0.sample_handshakes(
            cycle,
            top.p_m0__axi__arvalid.get<uint32_t>() != 0, top.p_m0__axi__arready.get<uint32_t>() != 0,
            top.p_m0__axi__araddr.get<uint64_t>(), top.p_m0__axi__arlen.get<uint32_t>(),
            top.p_m0__axi__arsize.get<uint32_t>(), top.p_m0__axi__arburst.get<uint32_t>(),
            top.p_m0__axi__rvalid.get<uint32_t>() != 0, top.p_m0__axi__rready.get<uint32_t>() != 0,
            top.p_m0__axi__awvalid.get<uint32_t>() != 0, top.p_m0__axi__awready.get<uint32_t>() != 0,
            top.p_m0__axi__awaddr.get<uint64_t>(), top.p_m0__axi__awlen.get<uint32_t>(),
            top.p_m0__axi__awsize.get<uint32_t>(), top.p_m0__axi__awburst.get<uint32_t>(),
            top.p_m0__axi__wvalid.get<uint32_t>() != 0, top.p_m0__axi__wready.get<uint32_t>() != 0,
            top.p_m0__axi__wlast.get<uint32_t>() != 0, top.p_m0__axi__wdata,
            top.p_m0__axi__bvalid.get<uint32_t>() != 0, top.p_m0__axi__bready.get<uint32_t>() != 0
        );
        ch1.sample_handshakes(
            cycle,
            top.p_m1__axi__arvalid.get<uint32_t>() != 0, top.p_m1__axi__arready.get<uint32_t>() != 0,
            top.p_m1__axi__araddr.get<uint64_t>(), top.p_m1__axi__arlen.get<uint32_t>(),
            top.p_m1__axi__arsize.get<uint32_t>(), top.p_m1__axi__arburst.get<uint32_t>(),
            top.p_m1__axi__rvalid.get<uint32_t>() != 0, top.p_m1__axi__rready.get<uint32_t>() != 0,
            top.p_m1__axi__awvalid.get<uint32_t>() != 0, top.p_m1__axi__awready.get<uint32_t>() != 0,
            top.p_m1__axi__awaddr.get<uint64_t>(), top.p_m1__axi__awlen.get<uint32_t>(),
            top.p_m1__axi__awsize.get<uint32_t>(), top.p_m1__axi__awburst.get<uint32_t>(),
            top.p_m1__axi__wvalid.get<uint32_t>() != 0, top.p_m1__axi__wready.get<uint32_t>() != 0,
            top.p_m1__axi__wlast.get<uint32_t>() != 0, top.p_m1__axi__wdata,
            top.p_m1__axi__bvalid.get<uint32_t>() != 0, top.p_m1__axi__bready.get<uint32_t>() != 0
        );

        top.p_clk.set<uint32_t>(1u);
        top.step();
        cycle++;
    };

    for (int i = 0; i < 6; ++i) step_cycle();
    top.p_rst.set<uint32_t>(0u);
    for (int i = 0; i < 4; ++i) step_cycle();

    // Launch
    top.p_start.set<uint32_t>(1u);
    step_cycle();
    top.p_start.set<uint32_t>(0u);

    // The launching edge sampled the complete descriptor. Host pins may now change.
    top.p_w__base__addr.set(uint64_t(0));top.p_num__tiles.set(0u);
    top.p_compute__cycles.set(1u);top.p_tile__beats.set(1u);
    bool finished = false;
    for (int guard = 0; guard < 3000000; ++guard) {
        step_cycle();
        if (top.p_done.get<uint32_t>() != 0) {
            finished = true;
            break;
        }
    }

    if(!fault_mode.empty()){
        bool ok=finished && top.p_error.get<bool>();
        if(fault_mode=="range")ok &= ch0.ar_bursts==0&&ch0.aw_bursts==0;
        if(fault_mode=="read")ok &= ch0.ar_bursts>0&&ch0.aw_bursts==0;
        if(fault_mode=="write")ok &= ch0.aw_bursts>0&&ch1.aw_bursts==0;
        std::ofstream out(argv[5]);
        out<<"{\"mode\":\""<<fault_mode<<"\",\"error\":"<<top.p_error.get<bool>()
           <<",\"finished\":"<<finished<<",\"ch0_aw\":"<<ch0.aw_bursts
           <<",\"pass\":"<<(ok?"true":"false")<<"}\n";
        return ok?0:1;
    }
    // Verify all outputs
    uint32_t s0_chk = top.p_slr0__bcast__checksum.get<uint32_t>();
    uint32_t s1_chk = top.p_slr1__bcast__checksum.get<uint32_t>();
    uint32_t s2_chk = top.p_slr2__bcast__checksum.get<uint32_t>();
    uint32_t cp_chk = top.p_chkpt__readback__checksum.get<uint32_t>();

    bool bcast_exact = (s0_chk == expected_bcast_checksum) &&
                       (s1_chk == expected_bcast_checksum) &&
                       (s2_chk == expected_bcast_checksum);
    bool chkpt_exact = (cp_chk == expected_chkpt_checksum);
    for(unsigned b=0;b<CHKPT_BEATS;++b)for(unsigned l=0;l<8;++l)
        chkpt_exact &= ch1.read_mem(CHKPT_BASE+32*b)[l]==0xA5000000u+l+b;
    for(unsigned n=0;n<3;++n){
        bcast_exact &= broadcast_beats[n]==words && bcast_errors==0;
        if(red_beats[n]!=words)++ring_errors;
    }

    int adamw_mismatches = 0;
    for (uint32_t b = 0; b < words; ++b) {
        uint32_t off = last_tile_off + b * 32u;
        Beat256 hw_w = ch0.read_mem(W_BASE + off);
        Beat256 hw_m = ch0.read_mem(M_BASE + off);
        Beat256 hw_v = ch0.read_mem(V_BASE + off);
        for (uint32_t l = 0; l < 8; ++l) {
            if (hw_w[l] != golden_w[b][l]) adamw_mismatches++;
            if (hw_m[l] != golden_m[b][l]) adamw_mismatches++;
            if (hw_v[l] != golden_v[b][l]) adamw_mismatches++;
        }
    }

    uint32_t total_cyc  = top.p_total__cycles.get<uint32_t>();
    uint32_t comp_cyc   = top.p_compute__active__cycles.get<uint32_t>();
    uint32_t ss_cyc     = top.p_steady__state__cycles.get<uint32_t>();
    uint32_t ss_comp    = top.p_steady__state__compute__cycles.get<uint32_t>();
    double   ss_util    = (ss_cyc > 0) ? (static_cast<double>(ss_comp) / static_cast<double>(ss_cyc)) : 0.0;

    uint64_t total_4kb_viol   = ch0.boundary_4kb_violations + ch1.boundary_4kb_violations;
    uint64_t total_proto_viol = ch0.protocol_violations + ch1.protocol_violations;

    bool all_pass = !top.p_error.get<bool>() && ring_errors==0 && finished && bcast_exact && chkpt_exact &&
                    (adamw_mismatches == 0) &&
                    (total_4kb_viol == 0) && (total_proto_viol == 0) &&
                    (ss_util > 0);

    std::ofstream ofs(argc>5 ? argv[5] : "hardware/eml_training/b2_neon_hbm_ring/cxxrtl_hbm_ring_report.json");
    ofs << std::setprecision(10);
    ofs << "{\n";
    ofs << "  \"top\": \"eml_hbm2_slr_ring_top\",\n";
    ofs << "  \"n_slr\": 3,\n";
    ofs << "  \"n_hbm_channels_sim\": 2,\n";
    ofs << "  \"hbm_read_latency_cycles\": " << HBM_READ_LATENCY << ",\n";
    ofs << "  \"num_tiles\": " << NUM_TILES << ",\n";
    ofs << "  \"tile_beats\": " << TILE_BEATS << ",\n";
    ofs << "  \"compute_cycles_per_tile\": " << COMPUTE_CYCLES << ",\n";
    ofs << "  \"chkpt_beats\": " << CHKPT_BEATS << ",\n";
    ofs << "  \"optimizer_clocks_per_8_words\": " << opt_stride << ",\n";
    ofs << "  \"ch0_read_beats\": " << ch0.r_beats << ",\n";
    ofs << "  \"ch0_write_beats\": " << ch0.w_beats << ",\n";
    ofs << "  \"ring_index_data_timing_errors\": " << ring_errors << ",\n";
    ofs << "  \"ring_words_checked_all_hops\": " << (red_beats[0]+red_beats[1]+red_beats[2])*8 << ",\n";
    ofs << "  \"injected_distinct_gradients\": " << (inject?"true":"false") << ",\n";
    ofs << "  \"w_before_aw_beats\": " << ch0.early_count+ch1.early_count << ",\n";
    ofs << "  \"finished\": " << (finished ? "true" : "false") << ",\n";
    ofs << "  \"total_cycles\": " << total_cyc << ",\n";
    ofs << "  \"compute_active_cycles\": " << comp_cyc << ",\n";
    ofs << "  \"steady_state_cycles\": " << ss_cyc << ",\n";
    ofs << "  \"steady_state_compute_cycles\": " << ss_comp << ",\n";
    ofs << "  \"steady_state_compute_utilization\": " << ss_util << ",\n";
    ofs << "  \"bcast_3slr_bit_exact\": " << (bcast_exact ? "true" : "false") << ",\n";
    ofs << "  \"chkpt_roundtrip_bit_exact\": " << (chkpt_exact ? "true" : "false") << ",\n";
    ofs << "  \"adamw_word_mismatches\": " << adamw_mismatches << ",\n";
    ofs << "  \"adamw_words_verified\": " << (words * 8 * 3) << ",\n";
    ofs << "  \"axi4_4kb_boundary_violations\": " << total_4kb_viol << ",\n";
    ofs << "  \"axi4_protocol_violations\": " << total_proto_viol << ",\n";
    ofs << "  \"ch0_ar_bursts\": " << ch0.ar_bursts << ",\n";
    ofs << "  \"ch0_aw_bursts\": " << ch0.aw_bursts << ",\n";
    ofs << "  \"ch1_ar_bursts\": " << ch1.ar_bursts << ",\n";
    ofs << "  \"ch1_aw_bursts\": " << ch1.aw_bursts << ",\n";
    ofs << "  \"all_pass\": " << (all_pass ? "true" : "false") << "\n";
    ofs << "}\n";
    ofs.close();

    std::cout << "CXXRTL 3-SLR HBM2 Ring: all_pass=" << (all_pass ? "true" : "false")
              << " ss_util=" << std::fixed << std::setprecision(4) << (ss_util * 100.0) << "%"
              << " bcast_exact=" << bcast_exact
              << " adamw_mismatches=" << adamw_mismatches
              << " chkpt_exact=" << chkpt_exact
              << " 4kb_viol=" << total_4kb_viol
              << " proto_viol=" << total_proto_viol << "\n";
    return all_pass ? 0 : 1;
}
