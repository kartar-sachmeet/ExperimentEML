// Replay groups of four signed exponentials through the project's generated RTL.
#include "hardware/eml_training/fused_lse_unit/fused_lse_cxxrtl.cc"
#include <cstdint>
#include <iostream>
#include <vector>

int main() {
    cxxrtl_design::p_eml__fused__signed4__lane lane;
    auto tick = [&] {
        lane.p_clk.set(false);
        lane.step();
        lane.p_clk.set(true);
        lane.step();
        lane.p_clk.set(false);
        lane.step();
    };
    lane.p_rst.set(true);
    lane.p_stall.set(false);
    lane.p_in__valid.set(false);
    lane.p_g__zero.set(false);
    lane.p_clear__acc.set(false);
    lane.p_ln__start.set(false);
    lane.p_ln__abs__g.set<uint32_t>(0);
    lane.p_ref__lse.set<uint64_t>(0);
    lane.p_mode.set<uint32_t>(2);
    tick();
    lane.p_rst.set(false);
    int32_t pair[2];
    uint64_t issued = 0, cycles = 0;
    std::vector<int32_t> results;
    while (true) {
        bool valid = bool(std::cin.read(reinterpret_cast<char*>(pair), sizeof(pair)));
        if (!valid && results.size() == issued) break;
        lane.p_in__valid.set(valid);
        if (valid) {
            lane.p_x__in.set<uint32_t>(pair[0]);
            lane.p_w__in.set<uint32_t>(pair[1]);
            lane.p_op__neg.set(bool(issued & 1));
            lane.p_g__sign.set(issued % 4 == 1 || issued % 4 == 2);
            ++issued;
        }
        tick();
        ++cycles;
        if (lane.p_out__valid.get<bool>()) {
            if (lane.p_out__mode.get<uint32_t>() != 2) return 2;
            results.push_back(static_cast<int32_t>(lane.p_term__grad.get<uint32_t>()));
        }
        if (cycles > issued + 16) return 3;
    }
    std::cerr << cycles << '\n';
    std::cout.write(reinterpret_cast<const char*>(results.data()),results.size()*sizeof(int32_t));
}
