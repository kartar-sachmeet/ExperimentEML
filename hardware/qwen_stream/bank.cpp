#include "Vbank.h"
#include <cstdint>
#include <fstream>
#include <iostream>
#include <memory>
#include <stdexcept>
#include <vector>
using U = uint64_t;
static std::vector<U> read(std::istream &file, int n) {
  std::vector<U> v(n);
  if (!file.read(reinterpret_cast<char *>(v.data()), n * sizeof(U)))
    throw std::runtime_error("short fixture");
  return v;
}
int main(int argc, char **argv) {
  if (argc != 2)
    return 1;
  std::ifstream file(argv[1], std::ios::binary);
  auto shape = read(file, 2);
  int m = shape[0], d = shape[1];
  if (m != 128 || d != 4864)
    return 2;
  auto x = read(file, d), w = read(file, m * d), f = read(file, m),
       gold = read(file, m);
  auto bank = std::make_unique<Vbank>();
  auto &b = *bank;
  constexpr int n = LANES;
  for (int bits : {0, 128, 512, 1024, 2048, 4096}) {
    b.rst = 1;
    b.valid = 0;
    b.link_bits = bits;
    b.clk = 0;
    b.eval();
    b.clk = 1;
    b.eval();
    b.rst = 0;
    int sent = 0, received = 0, ticks = 0;
    while (received < m) {
      int row = sent / d * n, k = sent % d;
      b.valid = row < m;
      if (b.valid) {
        b.first = k == 0;
        b.last = k == d - 1;
        b.activation = x[k];
        for (int j = 0; j < n; ++j) {
          b.weight[j] = w[(row + j) * d + k];
          b.fraction[j] = f[row + j];
        }
      }
      b.clk = 0;
      b.eval();
      if (b.accept)
        ++sent;
      b.clk = 1;
      b.eval();
      ++ticks;
      if (b.fault || ticks > 2 * m * d)
        throw std::runtime_error("fault or timeout");
      if (b.done)
        for (int j = 0; j < n; ++j) {
          if (b.result[j] != gold[received++])
            throw std::runtime_error("wrong result");
        }
    }
    if (sent != m * d / n)
      return 3;
    std::cout << n << " " << bits << " " << ticks << " " << sent << " "
              << received << std::endl;
  }
}
