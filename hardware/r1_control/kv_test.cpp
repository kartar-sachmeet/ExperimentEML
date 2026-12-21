#include "Vr1_kv.h"
#include <cstdint>
#include <cstdio>
#include <cstdlib>

#ifndef TEST_CAP
#define TEST_CAP 8
#endif

int main() {
    Vr1_kv dut;
    unsigned cycles = 0;
    constexpr unsigned words = TEST_CAP * 512;
    auto data = [](unsigned l, unsigned n) {
        return UINT64_C(0x9e3779b97f4a7c15) * (1 + (uint64_t(l) << 32) + n);
    };
    enum Op { Read, Write, Idle, Reset };
    auto step = [&](Op op, unsigned l, unsigned n, bool reject = false) {
        dut.clk = 0;
        dut.rst = op == Reset;
        dut.valid = op != Idle;
        dut.write_en = op != Read;
        dut.layer = l;
        dut.pos = n / 512;
        dut.is_v = (n / 256) % 2;
        dut.channel = n % 256;
        dut.wdata = reject || op != Write ? ~data(l,n) : data(l,n);
        dut.eval();
        bool ready = dut.ready;
        dut.clk = 1;
        dut.eval();
        ++cycles;
        bool response = op == Read && !reject;
        if (ready != (op != Reset) || dut.fault != reject ||
            dut.rvalid != response || (response && dut.rdata != data(l,n))) {
            std::fprintf(stderr, "cycle %u op %d layer %u word %u ready %d "
                         "fault %d/%d rvalid %d/%d data %016llx/%016llx\n",
                         cycles, int(op), l, n, ready, dut.fault, reject,
                         dut.rvalid, response, (unsigned long long)dut.rdata,
                         (unsigned long long)data(l,n));
            std::exit(1);
        }
    };
    step(Reset, 0, 0);
    step(Idle, 0, 0);
    step(Read, 0, 0, true);
    step(Write, 28, 0, true);
    step(Read, 31, 0, true);
    step(Write, 0, 1, true);
    step(Write, 0, 256, true);
    step(Write, 0, 512, true);
    step(Write, 0, 0);
    step(Read, 0, 0);
    step(Read, 1, 0, true);
    step(Write, 0, 0, true);
    step(Read, 0, 0);
    step(Reset, 31, 0);
    step(Read, 0, 0, true);

    // Interleave all layers, with bubbles and reads across each K/V boundary.
    for (unsigned n = 0; n < words; ++n) {
        for (unsigned l = 0; l < 28; ++l) {
            if (n % 256 == 255) {
                step(Write, l, n+1, true);
                step(Idle, l, n);
                step(Read, l, n, true);
                step(Read, l, n-1);
            }
            step(Write, l, n);
            if (n % 256 == 0) {
                step(Read, l, n);
                step(Idle, 31, words);
                step(Read, l, n+1, true);
            }
        }
    }
    for (unsigned l = 0; l < 28; ++l) {
        step(Write, l, words, true);
        step(Read, l, words, true);
        step(Read, l, 65535u * 512 + 511, true);
        step(Write, l, 0, true);
        for (unsigned n = words; n > 0; --n)
            step(Read, l, n-1);
    }
    step(Reset, 0, 0);
    for (unsigned l = 0; l < 28; ++l) {
        step(Read, l, 0, true);
        step(Read, l, words-1, true);
        step(Write, l, 0);
        step(Read, l, 0);
    }
    dut.final();
    std::printf("PASS CAP=%d, 28 layers, %u cycles\n", TEST_CAP, cycles);
}
