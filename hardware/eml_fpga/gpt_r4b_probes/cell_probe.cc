#include "cell.cc"
#include <cstdint>
#include <iostream>
int main() {
    cxxrtl_design::p_eml45__cell cell;
    uint64_t a, b;
    while (std::cin >> a >> b) {
        cell.p_a.set(a);
        cell.p_b.set(b);
        for (int i = 0; i < 19; ++i) {
            cell.p_clk.set(false); cell.step();
            cell.p_clk.set(true); cell.step();
        }
        std::cout << cell.p_result.get<uint64_t>() << ' '
                  << cell.p_gate0.get<unsigned>() << ' ' << cell.p_overflow.get<unsigned>()
                  << ' ' << cell.p_underflow.get<unsigned>() << '\n';
    }
}
