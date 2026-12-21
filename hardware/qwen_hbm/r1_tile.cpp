#include "Vtile_bank.h"
#include <cstdint>

namespace {
constexpr int lanes = 32;
enum Status { ok, invalid_input, overflow, fraction_mismatch, timeout, simulation_error };

// Match qwen_integer.cc: round magnitude half up, then restore the sign.
bool rescale(uint64_t bits, int f, int64_t &out) {
  const bool negative = bits >> 63;
  uint64_t mag = negative ? -bits : bits;
  if (mag > INT64_MAX)
    return false;
  if (f < 32) {
    if (mag > (uint64_t(INT64_MAX) >> (32 - f)))
      return false;
    mag <<= 32 - f;
  } else if (f > 32) {
    mag = (mag + (uint64_t{1} << (f - 33))) >> (f - 32);
  }
  out = negative ? -int64_t(mag) : int64_t(mag);
  return true;
}
} // namespace

extern "C" int replay(const uint64_t *activation, const uint16_t *weights,
                      const uint8_t *fraction, int rows, int depth,
                      int64_t *output, uint64_t *cycles) try {
  if (!cycles)
    return invalid_input;
  *cycles = 0;
  if (!activation || !weights || !fraction || !output || rows <= 0 ||
      rows % lanes || (depth != 1536 && depth != 8960))
    return invalid_input;
  for (int i = 0; i < rows; ++i)
    if (fraction[i] > 62)
      return invalid_input;
  for (int k = 0; k < depth; ++k)
    if (activation[k] >> 34)
      return invalid_input;

  VerilatedContext context;
  context.threads(1);
  Vtile_bank tile(&context);
  auto tick = [&] {
    tile.clk = 0;
    tile.eval();
    tile.clk = 1;
    tile.eval();
    ++*cycles;
  };
  tile.quad = tile.valid = tile.first = tile.last = 0;
  tile.rst = 1;
  tick();
  tile.rst = 0;

  // accept mirrors valid. Start the next group immediately while the
  // previous group's last term travels through the six-stage pipeline.
  const uint64_t limit = uint64_t(rows / lanes) * depth + 6; // reset + 5 drain
  int sent = 0, received = 0, k = 0;
  while (received < rows) {
    if (*cycles >= limit)
      return timeout;
    tile.valid = sent < rows;
    tile.first = tile.valid && k == 0;
    tile.last = tile.valid && k == depth - 1;
    if (tile.valid) {
      tile.activation = activation[k];
      for (int j = 0; j < lanes; ++j) {
        const auto w = weights[uint64_t(sent + j) * depth + k];
        if (w >> 14)
          return invalid_input;
        tile.weight[j] = w;
        tile.fraction[j] = fraction[sent + j];
      }
    }
    tick();
    if (tile.fault)
      return overflow;
    if (tile.accept && ++k == depth) {
      sent += lanes;
      k = 0;
    }
    if (tile.done) {
      if (received >= sent)
        return simulation_error;
      for (int j = 0; j < lanes; ++j) {
        const auto &r = tile.result[j];
        if (r[2] != fraction[received + j])
          return fraction_mismatch;
        if (!rescale((uint64_t(r[1]) << 32) | r[0], r[2], output[received + j]))
          return overflow;
      }
      received += lanes;
    }
  }
  tile.final();
  return ok;
} catch (...) {
  return simulation_error;
}
