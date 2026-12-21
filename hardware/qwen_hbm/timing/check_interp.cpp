// Exhaust the reachable ROM entries and all interpolation residues.
#include "Vqf_interp.h"
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
int main() {
  Vqf_interp dut;
  unsigned entries = 0;
  for (auto path :
       {"hardware/qwen_fixed/exp.hex", "hardware/qwen_fixed/log.hex"}) {
    std::ifstream in(path);
    uint64_t word;
    unsigned rows = 0;
    while (in >> std::hex >> word) {
      ++rows;
      dut.word = word;
      for (unsigned rem = 0; rem < 512; ++rem) {
        dut.rem = rem;
        dut.eval();
        uint64_t expected =
            (word >> 32) + (((word & 0xffffffffULL) * rem + 256) >> 9);
        if (dut.m != expected)
          throw std::runtime_error("interpolation mismatch");
        ++entries;
      }
    }
    if (rows != 512)
      throw std::runtime_error("ROM size");
  }
  std::cout << entries << " cases matched\n";
}
