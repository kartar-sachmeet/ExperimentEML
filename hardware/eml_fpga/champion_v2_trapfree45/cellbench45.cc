// cellbench45.cc -- stream (a, b) pairs through eml45_cell, one per cycle, and
// compare result/flags 19 cycles later with model45.py (cellvec45.txt).
#include "cell45_cxxrtl.cc"
#include <cstdint>
#include <fstream>
#include <iostream>
#include <vector>
using Cell = cxxrtl_design::p_eml45__cell;
int main(int argc, char** argv) {
  std::ifstream in(argv[1]); size_t n; in >> n;
  std::vector<uint64_t> A(n), B(n), R(n); std::vector<unsigned> F(n);
  for (size_t i = 0; i < n; ++i) { unsigned g, o, u; in >> std::hex >> A[i] >> B[i] >> R[i] >> std::dec >> g >> o >> u; F[i] = g | o << 1 | u << 2; }
  Cell c; const size_t LAT = 19; size_t bad = 0, badflag = 0, first_bad = ~size_t(0);
  for (size_t t = 0; t < n + LAT; ++t) {
    c.p_a.set(t < n ? A[t] : 0); c.p_b.set(t < n ? B[t] : 0);
    c.p_clk.set(false); c.step(); c.p_clk.set(true); c.step(); c.p_clk.set(false); c.step();
    if (t + 1 >= LAT) {
      size_t k = t + 1 - LAT; if (k >= n) continue;
      uint64_t r = c.p_result.get<uint64_t>();
      unsigned f = c.p_gate0.get<unsigned>() | c.p_overflow.get<unsigned>() << 1 | c.p_underflow.get<unsigned>() << 2;
      if (r != R[k]) { ++bad; if (first_bad == ~size_t(0)) first_bad = k; }
      if (f != F[k]) ++badflag;
    }
  }
  std::cout << "{\"pairs\":" << n << ",\"latency_cycles\":" << LAT << ",\"result_mismatches\":" << bad
            << ",\"flag_mismatches\":" << badflag << ",\"first_mismatch_index\":" << (bad ? (long long)first_bad : -1) << "}\n";
  return bad || badflag;
}
