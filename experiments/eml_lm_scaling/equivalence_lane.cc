// Reuse the project's mode-2 driver, with fresh CXXRTL generated in a temp dir.
#define main legacy_fixture_main
#include "test_fused_lse_cxxrtl.cc"
#undef main
int main() {
    LaneDriver lane;
    lane.reset();
    double a, b;
    std::vector<int32_t> xs, ws;
    while (std::cin >> a >> b) {
        xs.push_back(to_q22(a));
        ws.push_back(to_q22(b));
    }
    std::vector<double> dx(xs.size()), pos(xs.size()), neg(xs.size());
    uint64_t cycles = 0;
    lane.run_branch_bwd(xs, ws, ws, 0, 0, false, false, dx, pos, neg, cycles);
    for (auto value : pos) std::cout << std::setprecision(17) << value << "\n";
}
