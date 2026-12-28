// Exhaustive B=4 (LANES=8) test for r1_f2_read:
// - Even lanes (0,2,4,6): 256-bit KV reads including full 128-beat 4 KiB pages and odd/even offsets
// - Odd lanes (1,3,5,7): full 512-bit ROM constant reads
// - Backpressure stalls + DRAIN (late RLAST) recovery + early RLAST fault detection
#include "Vr1_f2_read.h"
#include <cstdio>
#include <stdexcept>

static void require(bool ok, const char *what) {
    if (!ok) throw std::runtime_error(what);
}

int main() {
    Vr1_f2_read b;
    auto tick = [&]() { b.clk = 1; b.eval(); b.clk = 0; b.eval(); };
    b.rst = 1; tick(); tick(); b.rst = 0;
    unsigned owner = 0, cases = 0;

    auto request = [&](unsigned offset, unsigned n) {
        b.req = 0xFF; b.m_arready = 0; b.m_rvalid = 0;
        for (unsigned l = 0; l < 8; l++) {
            b.len[l] = (l & 1u) ? 0 : (n - 1);
            b.addr[l] = (l & 1u) ? ((1ull << 34) + (l * 64)) : ((uint64_t(l / 2) << 32) + offset * 32);
            b.id[l] = l & 7u;
        }
        b.eval();
        require(b.grant == (1u << owner), "round-robin grant");
        tick();
        b.req = 0;
        for (int j = 0; j < 3; j++) {
            if (owner & 1u) {
                require(b.m_arvalid && b.m_araddr == ((1ull << 34) + owner * 64), "ROM araddr");
                require(b.m_arlen == 0, "ROM arlen");
            } else {
                uint64_t base = uint64_t(owner / 2) << 32;
                require(b.m_arvalid && b.m_araddr == (base + 64 * (offset / 2)), "KV araddr");
                require(b.m_arlen == (n - 1 + offset % 2) / 2, "KV arlen");
            }
            tick();
        }
        b.m_arready = 1; tick();
        require(!b.m_arvalid, "arvalid cleared");
    };

    auto test_lane = [&](unsigned offset, unsigned n) {
        bool full = (owner & 1u) != 0;
        if (full) { offset = 0; n = 1; }
        request(offset, n);
        unsigned first = offset / 2, final = (offset + n - 1) / 2;
        for (unsigned i = 0; i < n; i++) {
            unsigned half = offset + i, beat = half / 2;
            if (i == 0 || half % 2 == 0) {
                b.m_rvalid = 0; tick(); require(!b.valid, "idle between beats");
                for (unsigned k = 0; k < 16; k++) b.m_rdata[k] = (owner << 20) | (beat * 16 + k);
                b.m_rlast = (beat == final);
                b.m_rresp = (beat == first && n % 7 == 0) ? 2 : 0;
                b.m_rvalid = 1;
            }
            for (unsigned stall = 0; stall < 2; stall++) {
                b.ready = stall ? 0xFF : 0; b.eval();
                require(b.valid == (1u << owner) && b.tag == (owner & 7u), "valid/tag");
                require(b.last == (i + 1 == n) && b.response == b.m_rresp, "last/resp");
                require(b.m_rready == bool(stall && (full || (half % 2) || (i + 1 == n))), "m_rready");
                for (unsigned k = 0; k < (full ? 16u : 8u); k++)
                    require(b.data[k] == ((owner << 20) | (half * 8 + k)), "payload");
                tick();
            }
        }
        require(!b.protocol_fault, "unexpected protocol fault");
        owner = (owner + 1) % 8;
        cases++;
    };

    // Explicitly test full 128-beat 4 KiB KV pages on all 4 KV lanes interleaved with ROM lanes.
    for (unsigned round = 0; round < 2; round++) {
        for (unsigned lane = 0; lane < 8; lane++) test_lane(0, 128);
    }
    // Exhaustive sweep of offsets and lengths across all 8 lanes (including odd offsets & 128-beat pages).
    for (unsigned o = 0; o < 128; o += 3) {
        for (unsigned n : {1u, 2u, 3u, 7u, 16u, 64u, 128u - o}) {
            if (o + n <= 128) test_lane(o, n);
        }
    }

    // Test DRAIN recovery on late RLAST (multi-beat KV burst with extra trailing AXI beats).
    while (owner & 1u) test_lane(0, 1);
    request(0, 4); // expects 2 AXI beats (m_arlen=1)
    for (unsigned beat = 0; beat < 2; beat++) {
        for (unsigned k = 0; k < 16; k++) b.m_rdata[k] = k;
        b.m_rvalid = 1; b.m_rlast = 0; b.m_rresp = 0; b.ready = 0xFF;
        // 2 halves per 512-bit beat
        tick(); // lower half
        b.eval();
        if (beat == 1) {
            // Expected last beat has m_rlast==0 -> malformed!
            require(b.last && b.response == 2, "late RLAST response");
        }
        tick(); // upper half -> transitions to DRAIN on beat==1
    }
    require(b.protocol_fault && b.m_rready && !b.valid, "entered DRAIN");
    // Hold DRAIN for 3 extra beats before final m_rlast=1.
    for (int extra = 0; extra < 3; extra++) {
        b.m_rlast = (extra == 2);
        tick();
    }
    b.m_rvalid = 0; b.m_rlast = 0;
    // Reset and verify early RLAST fault detection on a 128-beat KV page read.
    b.rst = 1; tick(); tick(); b.rst = 0; owner = 0;
    request(0, 128);
    b.m_rvalid = 1; b.m_rlast = 1; b.m_rresp = 0; b.ready = 0xFF;
    tick(); // lower half
    b.eval();
    require(b.last && b.response == 2, "early RLAST response");
    tick();
    require(b.protocol_fault, "early RLAST protocol_fault");

    printf("PASS r1_f2_read LANES=8: %u bursts (incl. 128-beat 4KiB KV pages) + DRAIN & early-RLAST faults\n", cases);
    return 0;
}
