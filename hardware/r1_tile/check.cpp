#include "Vr1_tile.h"
#include <cstdint>
#include <cstdlib>
#include <iostream>

// Read cycle vectors and check outputs after each rising edge.
int main() {
    Vr1_tile dut;
    int reset, valid, run, index, op, minus, ready;
    uint32_t x, w;
    int can_request, response, error, tolerance;
    int64_t expected;
    int cycles = 0, worst = 0;
    bool held = false;
    int64_t previous = 0;
    while (std::cin >> reset >> valid >> run >> index >> x >> w >> op >> minus >> ready
                    >> can_request >> response >> error >> expected >> tolerance) {
        dut.rst = reset;
        dut.req_valid = valid;
        dut.run = run;
        dut.index = index;
        dut.x = x;
        dut.w = w;
        dut.op = op;
        dut.minus = minus;
        dut.rsp_ready = ready;
        dut.clk = 0;
        dut.eval();
        dut.clk = 1;
        dut.eval();
        ++cycles;
        int64_t value = dut.result;
        if (value & (1LL << 33)) value -= 1LL << 34;
        auto diff = std::abs(value - expected);
        if ((held && !reset && !ready && value != previous) ||
            dut.req_ready != can_request || dut.rsp_valid != response ||
            (response && (dut.error != error || diff > tolerance))) {
            std::cerr << "cycle " << cycles << " got ready/valid/error/value "
                      << +dut.req_ready << " " << +dut.rsp_valid << " " << +dut.error
                      << " " << value << " expected " << can_request << " " << response
                      << " " << error << " " << expected << " tolerance " << tolerance << "\n";
            return 1;
        }
        held = response;
        previous = value;
        if (response && diff > worst) worst = diff;
    }
    std::cout << cycles << " cycles, max error " << worst << " LSB\n";
    return !std::cin.eof() || !cycles;
}
