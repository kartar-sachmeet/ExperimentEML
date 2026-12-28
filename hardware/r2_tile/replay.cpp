// Settled, zero-delay replay of the flat OpenROAD Nangate netlist.
// All pins on one net share a VCD identifier. Adapted from
// r1_tile/v2_replay.cpp for latch-gated clocks.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <map>
#include <sstream>
#include <string>
#include <unordered_map>
#include <vector>
using namespace std;

struct Gate {
  uint64_t lut;
  int out, in[6];
};
struct FF {
  int d, q, qn, ck;
};
vector<Gate> gates;
vector<FF> regs;
map<int, int> enables;
unordered_map<string, int> nets;
vector<string> ids;
vector<unsigned char> v, prior;
ofstream trace;

int net(string name) {
  name.erase(remove(name.begin(), name.end(), ' '), name.end());
  auto [it, added] = nets.emplace(name, nets.size() + 1);
  return it->second;
}

void pin(const string &name, int n) {
  while (ids.size() <= size_t(n)) {
    int i = ids.size();
    string id;
    do {
      id += char(33 + i % 94);
      i /= 94;
    } while (i);
    ids.push_back(id);
  }
  trace << "$var wire 1 " << ids[n] << " " << name << " $end\n";
}

vector<int> port(string name, int width = 1) {
  vector<int> p;
  for (int i = 0; i < width; i++) {
    string s = width == 1 ? name : name + "[" + to_string(i) + "]";
    p.push_back(net(s));
    pin(s, p.back());
  }
  return p;
}

void parse() {
  ifstream table("truth.txt"), file("gates.v");
  map<string, uint64_t> lut;
  string type, line;
  int bit, value;
  while (table >> type >> bit >> value) {
    assert((value == 0 || value == 1) && bit >= 0 && bit < 64);
    lut[type] |= uint64_t(value) << bit;
  }
  assert(table.eof() && file.good());
  vector<Gate> pending;
  while (getline(file, line)) {
    if (line.rfind(" assign ", 0) == 0) {
      istringstream ss(line);
      string a, b;
      ss >> type >> a >> type >> b;
      b.pop_back();
      pending.push_back({2, net(a), {net(b)}});
      continue;
    }
    if (line.find(" (.") == string::npos)
      continue;
    string inst;
    istringstream(line) >> type >> inst;
    if (inst[0] == '\\')
      inst.erase(0, 1);
    trace << "$scope module " << inst << " $end\n";
    map<string, int> pins;
    do {
      // The first pin follows " (." and subsequent pins start a line.
      auto pos = (pins.empty() ? line.find(" (.") + 2 : line.find('.')) + 1;
      auto start = line.find('(', pos), end = line.find(')', start);
      assert(pos > 1 && end != string::npos);
      string p = line.substr(pos, start - pos);
      int n = net(line.substr(start + 1, end - start - 1));
      pins[p] = n;
      pin(p, n);
      if (line.back() == ';')
        break;
    } while (getline(file, line));
    trace << "$upscope $end\n";
    if (type == "CLKGATE_X1") {
      assert(pins.at("CK") == net("clk"));
      enables[pins.at("GCK")] = pins.at("E");
    } else if (type == "DFF_X1") {
      assert(pins.size() == 4);
      regs.push_back(
          {pins.at("D"), pins.at("Q"), pins.at("QN"), pins.at("CK")});
    } else {
      auto last = pins.rbegin();
      assert(last->first == "Z" || last->first == "ZN");
      Gate g{lut.at(type), last->second, {}};
      pins.erase(last->first);
      assert(pins.size() <= 6);
      int i = 0;
      for (auto &[p, n] : pins)
        g.in[i++] = n;
      pending.push_back(g);
    }
  }
  trace << "$upscope $end\n$upscope $end\n$enddefinitions $end\n";
  assert(!regs.empty() && ids.size() == nets.size() + 1);
  v.resize(nets.size() + 1);
  prior.assign(v.size(), 2);
  vector<bool> ready(v.size(), true);
  for (auto &g : pending)
    ready[g.out] = false;
  while (!pending.empty()) {
    vector<Gate> later;
    for (auto &g : pending) {
      bool ok = true;
      for (int n : g.in)
        ok &= ready[n];
      if (ok) {
        gates.push_back(g);
        ready[g.out] = true;
      } else
        later.push_back(g);
    }
    assert(later.size() < pending.size());
    pending.swap(later);
  }
  cerr << regs.size() << " flops " << gates.size()
       << " gates including aliases\n";
}

void settle() {
  for (auto &g : gates) {
    int idx = 0;
    for (int j = 0; j < 6; j++)
      idx |= v[g.in[j]] << j;
    v[g.out] = (g.lut >> idx) & 1;
  }
}

void dump(int ps) {
  trace << '#' << ps << '\n';
  for (size_t i = 1; i < v.size(); i++)
    if (v[i] != prior[i]) {
      trace << char('0' + v[i]) << ids.at(i) << '\n';
      prior[i] = v[i];
    }
}

void word(ifstream &f, const vector<int> &bus, bool check = false) {
  string s;
  f >> s;
  assert(s.size() == (bus.size() + 3) / 4);
  for (size_t i = 0; i < bus.size(); i++) {
    char c = s[s.size() - 1 - i / 4];
    int bit = ((c <= '9' ? c - '0' : c - 'a' + 10) >> (i % 4)) & 1;
    if (check) {
      if (v[bus[i]] != bit) cerr << "bit " << i << " expected " << s << " at " << f.tellg() << endl;
      assert(v[bus[i]] == bit);
    } else
      v[bus[i]] = bit;
  }
}

int main(int argc, char **argv) {
  assert(argc == 2);
  int width = stoi(argv[1]);
  trace.open("normalized.vcd");
  trace
      << "$timescale 1ps $end\n$scope module tb $end\n$scope module dut $end\n";
  int clk = port("clk")[0];
  vector<vector<int>> inputs, outputs;
  if (width < 0) {
    width = -width;
    inputs = {port("rst"), port("load_valid"), port("x_valid"), port("reuse"),
              port("scale_valid"), port("depth_minus_one", 14),
              port("weights", 64 * width), port("x", 4 * width),
              port("scale", 32), port("base", 64)};
    outputs = {port("load_ready"), port("x_ready"), port("out_valid"),
               port("we", 2), port("re", 2), port("wa", 14), port("ra", 14),
               port("ctx", 2), port("pair", 5), port("done"), port("overflow", 2),
               port("y", 64)};
  } else if (width == 1) {
    inputs = {port("rst"), port("op", 4), port("a", 32), port("b", 32), port("c", 32)};
    outputs = {port("overflow"), port("clip"), port("y", 32)};
  } else if (width) {
    inputs = {port("rst"),
              port("load_valid"),
              port("x_valid"),
              port("out_ready"),
              port("reuse"),
              port("depth_minus_one", 14),
              port("weights", 64 * width),
              port("x", 4 * width)};
    outputs = {port("load_ready"), port("x_ready"), port("out_valid"),
               port("we", 2),      port("re", 2),   port("wa", 14),
               port("ra", 14),     port("ctx", 2),  port("results", 2048)};
  } else {
    inputs = {port("rst"), port("op", 4), port("a", 32), port("b", 32),
              port("c", 32)};
    outputs = {port("y", 32)};
  }
  parse();
  for (auto r : regs) {
    assert(r.ck == clk || enables.count(r.ck));
    v[r.qn] = 1;
  }
  ifstream f("real.txt");
  int active, check, cycles = 0, beats = 0;
  while (f >> active >> check) {
    if (active && !cycles)
      dump(0);
    for (auto &p : inputs)
      word(f, p);
    settle();
    for (auto &p : outputs) {
      if (&p == &outputs.back() && !check) {
        string skip;
        f >> skip;
      } else
        word(f, p, true);
    }
    assert(f);
    if (active)
      dump(cycles * 10000 + 200);
    v[clk] = 1;
    for (auto [ck, en] : enables)
      v[ck] = v[en];
    vector<unsigned char> next;
    next.reserve(regs.size());
    for (auto r : regs)
      next.push_back(v[v[r.ck] ? r.d : r.q]);
    int i = 0;
    for (auto r : regs) {
      v[r.q] = next[i++];
      v[r.qn] = !v[r.q];
    }
    settle();
    if (active)
      dump(cycles * 10000 + 5000);
    v[clk] = 0;
    for (auto [ck, en] : enables)
      v[ck] = 0;
    if (active) {
      dump(++cycles * 10000);
      beats += check;
    }
  }
  trace.close();
  assert(trace.good() && f.eof() && cycles && (beats || stoi(argv[1]) < 0));
  cout << "PASS cycles=" << cycles << " checked=" << beats
       << " gates=" << enables.size() << endl;
}
