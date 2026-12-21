#include "Vhbm_bank.h"
#include <array>
#include <cstdint>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <iostream>
#include <random>
#include <stdexcept>
#include <string>
#include <vector>
using U = uint64_t;
#ifdef QWEN_R1
constexpr int short_depth = 1536, long_depth = 8960;
#else
constexpr int short_depth = 896, long_depth = 4864;
#endif
void check(bool ok, const std::string &msg) {
  if (!ok)
    throw std::runtime_error(msg);
}
struct Job {
  U depth, offset;
  int tokens = 1;
  std::vector<U> act, gold;
  std::vector<char> bytes[2];
  int count() const { return bytes[0].size() / 32; }
};
struct Burst {
  int id, pos, left, ready;
};
struct Port {
  std::vector<Burst> queue;
  int next = 0, returned = 0, bursts = 0, max_pending = 0, reordered = 0;
  bool waiting = false;
  U held = 0;
};
#ifdef QWEN_ACTIVITY
#include "verilated_saif_c.h"
static VerilatedSaifC *trace_sink = nullptr;
static U picoseconds = 0;
void sample_activity() {
  if (!trace_sink) return;
  trace_sink->dump(picoseconds);
  picoseconds += 2000;
}
#else
void sample_activity() {}
#endif
void edge(Vhbm_bank &b) {
  b.clk = 1;
  b.eval();
  sample_activity();
  b.clk = 0;
  b.eval();
  sample_activity();
}
void reset(Vhbm_bank &b) {
  b.act_valid = b.rvalid = b.start = b.arready = b.out_ready = 0;
  b.reuse = b.act_tag = 0;
#ifdef QWEN_TILE
  b.quad = 0;
#endif
  b.rst = 1;
  edge(b);
  edge(b);
  b.rst = 0;
  b.eval();
}
void run(Vhbm_bank &b, const Job &job, int mode, int sample, U *reply = nullptr,
         bool reuse = false, unsigned tag = 0) {
  // 0 ideal, 1 variable latency, 2 slow second port, 3 blocked sink,
  // 4 read error, 5 malformed last, 6 unaligned base, 7 truncated activation,
  // 8 address overflow, 9/10 late RRESP/RLAST. Data is provisional until done.
  // On transfer faults the sink keeps accepting results but discards this job.
  const bool invalid = mode >= 6 && mode <= 8;
  const bool late = mode == 9 || mode == 10;
  bool fault_seen = false;
  U loaded = 0;
  std::mt19937 rng(531 + mode * 100 + sample);
  const int n_tokens = job.tokens;
  const int results = 128 * n_tokens;
  const char *sink = std::getenv("QWEN_FIXED_SINK");
  const bool fixed_sink = mode == 3 && sink && std::strcmp(sink, "1") == 0;
  // Each slot holds 32 final results. Two quad groups need eight slots,
  // while all four single-vector groups fit in four slots.
  const int hold_until = (n_tokens == 4 ? 9 : 2) * int(job.depth) + 1000;
#ifdef QWEN_WIDE
  const int units_per_issue = n_tokens == 4 ? 2 : 1;
#else
  const int units_per_issue = 1;
#endif
#ifdef QWEN_TILE
#ifdef QWEN_R1
  check(n_tokens == 1, "R1 requires N=1");
#endif
  b.quad = n_tokens == 4;
#endif
  b.wide = job.depth == long_depth;
  b.base[0] = b.base[1] = job.offset;
  if (mode == 6)
    b.base[0]++;
  if (mode == 8)
    b.base[1] = (U(1) << 34) - 32;
  b.reuse = reuse;
  b.act_tag = tag;
  b.act_valid = 1;
  b.start = b.rvalid = b.out_ready = b.arready = 0;
  for (U i = 0; !reuse && i < job.depth * n_tokens - (mode == 7); i++) {
    b.act = job.act[i];
    b.eval();
    check(b.act_ready, "activation not accepted");
    edge(b);
    ++loaded;
  }
  b.act_valid = 0;
  b.start = 1;
  b.eval();
  edge(b);
  b.start = 0;
  Port ports[2];
  int outputs = 0, issues = 0, starved = 0, blocked = 0, hold = 0, first = -1;
  bool pending = false, injected = false;
  bool output_stalled = false;
  U saved = 0;
  for (int tick = 1; tick < 200000; ++tick) {
    b.rvalid = b.rlast = b.arready = 0;
    if (fixed_sink)
      b.out_ready = tick > hold_until && tick % 4 == 0;
    else
      b.out_ready = mode != 3 ||
                    (hold >= int(job.depth) * n_tokens + 240 && rng() % 4 == 0);
    if (b.out_valid)
      ++hold;
    for (int p = 0; p < 2; p++) {
      Port &port = ports[p];
      auto &q = port.queue;
      if (mode != 1 && mode != 2 || rng() % 4 != 0)
        b.arready |= 1 << p;
      b.rresp[p] = 0;
      if (q.empty() || (mode == 1 && rng() % 5 == 0) ||
          (mode == 2 && p == 1 && tick % 3))
        continue;
      int k = 0;
      if (mode == 1 || mode == 2) {
        k = int(q.size()) - 1;
        while (k > 0 && q[k].ready > tick)
          --k;
      }
      if (q[k].ready > tick)
        continue;
      auto &r = q[k];
      if (k)
        ++port.reordered;
      b.rvalid |= 1 << p;
      b.rid[p] = r.id;
      if (r.left == 1)
        b.rlast |= 1 << p;
      if (!injected && ((p == 1 && (mode == 4 || mode == 5)) ||
                        (late && p == 0 && outputs >= 32 &&
                         port.returned >= job.count() * 3 / 4))) {
        injected = true;
        if (mode == 4 || mode == 9)
          b.rresp[p] = 2;
        else
          b.rlast ^= 1 << p;
      }
      std::memcpy(&b.rdata[p][0], job.bytes[p].data() + 32 * r.pos, 32);
      ++port.returned;
      ++r.pos;
      if (--r.left == 0)
        q.erase(q.begin() + k);
    }
    b.eval();
    if (b.fault) {
      check((invalid && tick == 1) || injected,
            "unexpected fault " + std::to_string(tick));
      check(!b.done, "fault reported success");
      fault_seen = true;
      if (!b.busy) {
        if (!invalid) {
          for (auto &port : ports)
            check(port.returned == job.count() && port.queue.empty(),
                  "reset with reads outstanding");
          check(outputs == results, "sink did not drain");
        }
        edge(b);
        check(b.fault && !b.act_ready, "fault cleared without reset");
        if (n_tokens == 4) {
          std::cout << "tile_reject depth=" << job.depth << " N=" << n_tokens
                    << " mode=" << mode << " loaded=" << loaded
                    << " outputs=" << outputs
                    << " beats=" << ports[0].returned + ports[1].returned
                    << "\n";
          return;
        }
        std::cout << "reject " << mode << " " << job.depth << " " << outputs
                  << " " << ports[0].returned + ports[1].returned << "\n";
        return;
      }
    }
    check(!invalid && (!fault_seen || b.fault), "missing fault");
    check(b.rready == 3, "streamer unexpectedly stalled a read");
    for (int p = 0; p < 2; p++) {
      auto &port = ports[p];
      bool valid = (b.arvalid >> p) & 1;
      U tag = (b.araddr[p] << 12) | (b.arlen[p] << 3) | b.arid[p];
      check(!port.waiting || (valid && tag == port.held),
            "AR changed while stalled");
      port.waiting = valid && !((b.arready >> p) & 1);
      port.held = tag;
      if (!valid || port.waiting)
        continue;
      int n = b.arlen[p] + 1, id = b.arid[p];
      check(b.arsize[p] == 5 && b.arburst[p] == 1 && n <= 16,
            "unsupported burst");
      check(b.araddr[p] == job.offset + 32 * port.next &&
                port.next + n <= job.count(),
            "read bounds");
      check((b.araddr[p] & 4095) + 32 * n <= 4096, "4K boundary");
      for (auto &r : port.queue)
        check(r.id != id, "duplicate live ID");
      int delay = (mode == 1 || mode == 2) ? 15 + int(rng() % 48) : 1;
      port.queue.push_back({id, port.next, n, tick + delay});
      port.max_pending = std::max(port.max_pending, int(port.queue.size()));
      port.next += n;
      ++port.bursts;
    }
    if (b.issue && first < 0)
      first = tick;
    issues += b.issue * units_per_issue;
    starved += b.starved;
    blocked += b.blocked;
    if (pending)
      check(b.out_valid && saved == b.out_data, "output not held");
    pending = b.out_valid && !b.out_ready;
    output_stalled |= pending;
    if (fixed_sink && tick == hold_until) {
      check(output_stalled, "no output during fixed sink stall");
      if (n_tokens == 4)
        check(blocked > 0, "quad producer did not block during fixed stall");
    }
    saved = b.out_data;
    if (b.out_valid) {
      int pos = 0;
#ifdef QWEN_TILE
      pos = b.out_pos;
#endif
      check(outputs < results && pos == (outputs / 32) % n_tokens &&
                b.out_row == (outputs / (32 * n_tokens)) * 32 + outputs % 32,
            "bad output index");
      int index = pos * 128 + b.out_row;
      if (reply)
        reply[index] = b.out_data;
      else if (b.out_data != job.gold[index]) {
        std::cerr << "pos " << pos << " row " << int(b.out_row) << " got "
                  << int64_t(b.out_data) << " expected "
                  << int64_t(job.gold[index]) << "\n";
        throw std::runtime_error("wrong output");
      }
      if (b.out_ready)
        ++outputs;
    }
    if (b.done) {
      check(mode < 4 && outputs == results &&
                issues == 4 * job.depth * n_tokens,
            "completion counts");
      for (auto &p : ports)
        check(p.returned == job.count() && p.queue.empty() &&
                  p.next == p.returned,
              "incomplete transfer");
      if (mode == 3) {
        check(output_stalled, "output stall untested");
#ifdef QWEN_QUEUE
        if (n_tokens == 4)
#endif
          check(blocked > 0, "backpressure untested");
      }
      if (reply) {
        U *stats = reply + results;
        stats[0] = tick;
        stats[1] = starved;
        stats[2] = ports[0].returned + ports[1].returned;
        stats[3] = issues;
        stats[4] = loaded;
      } else if (sample >= 0 && n_tokens == 4) {
        std::cout << "tile_pass sample=" << sample << " depth=" << job.depth
                  << " N=" << n_tokens << " mode=" << mode << " reuse=" << reuse
                  << " loaded=" << loaded << " cycles=" << tick
                  << " first_issue=" << first << " issues=" << issues
                  << " starved=" << starved << " blocked=" << blocked
                  << " outputs=" << outputs
                  << " beats=" << ports[0].returned + ports[1].returned
                  << " bursts=" << ports[0].bursts + ports[1].bursts
                  << " reordered=" << ports[0].reordered + ports[1].reordered
                  << " max_pending="
                  << std::max(ports[0].max_pending, ports[1].max_pending)
                  << std::endl;
      } else if (sample >= 0) {
        if (tag)
          std::cout << "preload " << sample << " " << mode << " " << loaded
                    << '\n';
        std::cout << "pass " << sample << " " << mode << " " << job.depth << " "
                  << tick << " " << first << " " << issues << " " << starved
                  << " " << blocked << " " << outputs << " "
                  << ports[0].returned + ports[1].returned << " "
                  << ports[0].bursts + ports[1].bursts << " "
                  << ports[0].reordered + ports[1].reordered << " "
                  << std::max(ports[0].max_pending, ports[1].max_pending)
                  << std::endl;
      }
      edge(b);
      return;
    }
    edge(b);
  }
  throw std::runtime_error("timeout");
}
// Binary mode: receive one activation vector and a matrix image range.
// Return 128 signed results followed by four counters per command.
// Reuse mode adds the measured number of accepted activation words.
// Tile mode appends N to the header and uses token-major inputs and results.
void serve(const std::string &folder, bool reuse, bool tile = false) {
  Vhbm_bank b;
  b.clk = 0;
  b.eval();
  reset(b);
  std::ifstream files[2];
  for (int p = 0; p < 2; p++)
    files[p].open(folder + "/channel" + std::to_string(p) + ".bin",
                  std::ios::binary);
  U request[4] = {0, 0, 0, 1};
  const auto header = (tile ? 4 : 3) * sizeof(U);
  U cached_depth = 0, cached_tokens = 0;
  int seq = 0;
  std::vector<U> cached;
  unsigned tag = 0;
  while (std::cin.read(reinterpret_cast<char *>(request), header)) {
    Job job;
    job.depth = request[0];
    job.offset = request[1];
    U rows = request[2];
    check((job.depth == short_depth || job.depth == long_depth) && rows && rows <= 151936 &&
              rows % 128 == 0,
          "shape");
#ifdef QWEN_R1
    check(request[3] == 1, "R1 requires N=1");
#else
    check(request[3] == 1 || request[3] == 4, "token count");
#endif
    job.tokens = request[3];
    job.act.resize(job.depth * job.tokens);
    check(bool(std::cin.read(reinterpret_cast<char *>(job.act.data()),
                             8 * job.act.size())),
          "activation");
    bool hit = reuse && cached_depth == job.depth &&
               cached_tokens == request[3] && cached == job.act;
    if (!hit)
      ++tag;
    if (reuse && !hit) {
      cached_depth = job.depth;
      cached_tokens = request[3];
      cached = job.act;
    }
    size_t size = 4 * (2 + job.depth * 7 / 8) * 32;
    for (int p = 0; p < 2; p++) {
      files[p].seekg(job.offset);
      job.bytes[p].resize(size);
    }
    for (U row = 0; row < rows; row += 128) {
      for (int p = 0; p < 2; p++)
        check(bool(files[p].read(job.bytes[p].data(), size)), "weight image");
      U reply[4 * 128 + 5] = {};
      run(b, job, 0, seq++, reply, hit || (reuse && row != 0), tag);
      std::cout.write(reinterpret_cast<char *>(reply),
                      (128 * job.tokens + (reuse ? 5 : 4)) * sizeof(U));
      job.offset += size;
    }
    std::cout.flush();
  }
  b.final();
}
// Each illegal start must fail before either memory channel is touched.
void check_cache(Vhbm_bank &b, const Job &job) {
  for (int test = 0; test < 5; test++) {
    reset(b);
    if (test != 0)
      run(b, job, 0, -1, nullptr, false, 42);
    if (test == 1)
      b.wide = !b.wide;
    if (test == 2)
      b.act_tag++;
    if (test == 3) {
      b.act_valid = 1;
      b.eval();
      check(b.act_ready, "partial preload");
      edge(b);
      b.act_valid = 0;
    }
    b.reuse = test != 4;
    b.start = 1;
    edge(b);
    check(b.fault && !b.busy && !b.arvalid && !b.done, "invalid cache use");
    std::cout << "cache_reject " << job.depth << " " << test << "\n";
  }
  reset(b);
}
#ifdef QWEN_TILE
// Change shape during the third vector (last word of the first for R1).
// No command may issue until reset even if the start shape looks valid.
void check_load_shape() {
  Vhbm_bank b;
  b.clk = 0;
  for (int depth : {short_depth, long_depth}) {
    for (int field = 0; field < 2; ++field) {
      reset(b);
      b.wide = depth == long_depth;
#ifdef QWEN_R1
      constexpr bool quad = false;
#else
      constexpr bool quad = true;
#endif
      b.quad = quad;
      b.act_valid = 1;
      for (int i = 0; i < (quad ? 2 * depth + 1 : depth - 1); ++i) {
        b.act = i;
        b.eval();
        check(b.act_ready && !b.fault, "valid prefix rejected");
        edge(b);
      }
      b.wide ^= field == 0;
      b.quad ^= field == 1;
      edge(b);
      b.act_valid = 0;
      b.wide = depth == long_depth;
      b.quad = quad;
      b.start = 1;
      edge(b);
      check(b.fault && !b.act_ready && !b.busy && !b.arvalid && !b.done,
            "shape change during preload");
    }
  }
  reset(b);
  check(b.act_ready && !b.fault, "reset failed");
  b.final();
  std::cout << "4 invalid mid-load shape changes rejected\n";
}

void check_stale_tokens(Vhbm_bank &b, const Job &job) {
  reset(b);
  run(b, job, 0, -1, nullptr, false, 42);
  b.quad = !b.quad;
  b.reuse = b.start = 1;
  b.eval();
  check(!b.arvalid, "read before stale token rejection");
  edge(b);
  check(b.fault && !b.busy && !b.arvalid && !b.done, "stale token count");
  std::cout << "tile_cache_reject depth=" << job.depth
            << " cached_N=" << job.tokens << " requested_N=" << (b.quad ? 4 : 1)
            << "\n";
  reset(b);
}

void check_tiles(Vhbm_bank &b, const std::vector<Job> &jobs) {
  // Each width has two activations A and B with seven matching weight blocks.
  // AABB and BABA together distinguish every pair of output positions.
  for (int base : {0, 14}) {
    check_stale_tokens(b, jobs[base]);
    for (int pattern = 0; pattern < 2; ++pattern) {
      const char *order = pattern ? "BABA" : "AABB";
      unsigned tag = 1 + base / 7 + pattern;
      std::cout << "tile_order depth=" << jobs[base].depth << " order=" << order
                << " first_sample=" << base + 7 * pattern << "\n";
      std::vector<Job> tiles;
      for (int block = 0; block < 7; ++block) {
        const Job &a = jobs[base + block], &other = jobs[base + 7 + block];
        check(a.depth == other.depth && a.offset == other.offset &&
                  a.act != other.act && a.act == jobs[base].act &&
                  other.act == jobs[base + 7].act,
              "tile fixture mismatch");
        Job tile = a;
        tile.tokens = 4;
        tile.act.clear();
        tile.gold.clear();
        for (int pos = 0; pos < 4; ++pos) {
          const Job &src = order[pos] == 'A' ? a : other;
          tile.act.insert(tile.act.end(), src.act.begin(), src.act.end());
          tile.gold.insert(tile.gold.end(), src.gold.begin(), src.gold.end());
        }
        tiles.push_back(std::move(tile));
      }
      if (pattern == 0) {
        // Re-enter quad mode without reset after a partial counter wrap.
        run(b, jobs[base], 0, -1);
        run(b, tiles.front(), 0, -1);
        run(b, jobs[base+7], 0, -1);
        run(b, tiles.back(), 0, -1);
        std::cout << "tile_mixed depth=" << jobs[base].depth << " commands=4\n";
        check_stale_tokens(b, tiles.front());
        for (int mode = 4; mode <= 10; ++mode) {
          run(b, tiles.front(), mode, base);
          reset(b);
        }
      }
      for (int mode = 0; mode < 4; ++mode)
        for (int block = 0; block < 7; ++block)
          run(b, tiles[block], mode, base + 7 * pattern + block, nullptr,
              block != 0, tag);
    }
  }
}
#endif

int main(int argc, char **argv) {
#ifdef QWEN_TILE
  if (argc == 2 && std::string(argv[1]) == "--check-preload") {
    check_load_shape();
    return 0;
  }
  if (argc == 3 && std::string(argv[1]) == "--serve-tile") {
    serve(argv[2], true, true);
    return 0;
  }
#endif
  if (argc == 3 && (std::string(argv[1]) == "--serve" ||
                    std::string(argv[1]) == "--serve-reuse")) {
    serve(argv[2], std::string(argv[1]) == "--serve-reuse");
    return 0;
  }
  bool reuse = argc == 4 && std::string(argv[3]) == "--reuse";
#ifdef QWEN_TILE
  const bool tile = argc == 4 && std::string(argv[3]) == "--tile";
#ifdef QWEN_R1
  check(!tile, "R1 does not support quad fixtures");
#endif
  check(argc == 3 || reuse || tile, "cases.bin image_dir [--reuse|--tile]");
#else
  check(argc == 3 || reuse, "cases.bin image_dir [--reuse]");
#endif
#ifdef QWEN_ACTIVITY
  Verilated::traceEverOn(true);
#endif
  std::vector<Job> jobs;
  std::ifstream input(argv[1], std::ios::binary);
  Vhbm_bank b;
  b.clk = 0;
  b.eval();
#ifdef QWEN_ACTIVITY
  // Destroy the trace before the model and Verilator context.
  VerilatedSaifC activity;
  trace_sink = &activity;
  b.trace(&activity, 99);
  const char *path = std::getenv("QWEN_ACTIVITY_FILE");
  check(path && *path, "set QWEN_ACTIVITY_FILE");
  activity.set_time_unit("1ps");
  activity.set_time_resolution("1ps");
  activity.open(path);
  sample_activity();
#endif
  reset(b);
  for (int i = 0; i < 28; i++) {
    Job job;
    auto read = [&](U *p, size_t n) {
      check(bool(input.read(reinterpret_cast<char *>(p), 8 * n)), "fixture");
    };
    read(&job.depth, 1);
    read(&job.offset, 1);
    check(job.depth == short_depth || job.depth == long_depth, "depth");
    job.act.resize(job.depth);
    job.gold.resize(128);
    read(job.act.data(), job.depth);
    read(job.gold.data(), 128);
    for (int p = 0; p < 2; p++) {
      std::ifstream file(std::string(argv[2]) + "/channel" + std::to_string(p) +
                             ".bin",
                         std::ios::binary);
      file.seekg(job.offset);
      auto &data = job.bytes[p];
      data.resize(4 * (2 + job.depth * 7 / 8) * 32);
      check(bool(file.read(data.data(), data.size())), "image");
    }
#ifdef QWEN_ACTIVITY
    jobs.push_back(std::move(job));
    continue;
#endif
#ifdef QWEN_TILE
    if (tile) {
      jobs.push_back(std::move(job));
      continue;
    }
#endif
    if (i == 0 || i == 14)
      for (int mode = 4; mode <= 10; mode++) {
        run(b, job, mode, i);
        reset(b);
      }
    if (!reuse) {
      for (int mode = 0; mode < 4; mode++)
        run(b, job, mode, i);
    } else {
      if (i == 0 || i == 14)
        check_cache(b, job);
      jobs.push_back(std::move(job));
    }
  }
#ifdef QWEN_ACTIVITY
  // One 128-row block per width. Identical sequence of four inputs on both.
  for (int base : {0, 14}) {
#if defined(QWEN_TILE) && !defined(QWEN_R1)
    Job group = jobs[base];
    group.tokens = 4;
    group.act.clear();
    group.gold.clear();
#endif
    for (int offset : {7, 0, 7, 0}) {
      const auto &item = jobs[base + offset];
#if defined(QWEN_TILE) && !defined(QWEN_R1)
      check(item.offset == group.offset, "different weight block");
      group.act.insert(group.act.end(), item.act.begin(), item.act.end());
      group.gold.insert(group.gold.end(), item.gold.begin(), item.gold.end());
#else
      run(b, item, 0, base + offset);
#endif
    }
#if defined(QWEN_TILE) && !defined(QWEN_R1)
    run(b, group, 0, base);
#endif
  }
  b.final();
  activity.close();
  trace_sink = nullptr;
  return 0;
#endif
#ifdef QWEN_TILE
  if (tile)
    check_tiles(b, jobs);
#endif
  if (reuse)
    for (int mode = 0; mode < 4; mode++) {
      for (int i = 0; i < 28; i++) {
        bool hit = i % 7 != 0;
        check(!hit || jobs[i].act == jobs[i - 1].act, "fixture changed vector");
        run(b, jobs[i], mode, i, nullptr, hit, 1 + i / 7);
      }
    }
  b.final();
}
