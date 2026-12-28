// Settled, zero-delay replay of the flat OpenROAD Nangate netlist.
// All pins on one net share a VCD identifier. Only DFF_X1 is sequential.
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
  int d, q, qn;
};
vector<Gate> gates;
vector<FF> regs;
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
    if (type == "DFF_X1") {
      assert(pins.at("CK") == net("clk") && pins.size() == 4);
      regs.push_back({pins.at("D"), pins.at("Q"), pins.at("QN")});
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
  assert(4 * s.size() == bus.size());
  for (size_t i = 0; i < bus.size(); i++) {
    char c = s[s.size() - 1 - i / 4];
    int bit = ((c <= '9' ? c - '0' : c - 'a' + 10) >> (i % 4)) & 1;
    if (check) {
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
  int clk = port("clk")[0], rst = port("rst")[0], wv = port("weight_valid")[0],
      wr = port("weight_ready")[0], xv = port("x_valid")[0],
      xr = port("x_ready")[0], ov = port("out_valid")[0],
      sink = port("out_ready")[0];
  auto w = port("weights", 16 * width), x = port("x", width),
       group = port("out_group", 4), y = port("results", 512);
  parse();
  ifstream weights("weights.hex"), golden("golden.hex");
  v[sink] = 1;
  for (int epoch = 0; epoch < 2; epoch++) {
    ifstream vectors("vectors.hex");
    if (epoch)
      dump(0);
    int beats = 0;
    for (int cycle = epoch ? 0 : -1; cycle < 785; cycle++) {
      v[rst] = cycle < 0;
      v[wv] = cycle >= 0 && cycle < 256;
      v[xv] = cycle >= 256 && cycle < 768;
      if (v[wv])
        word(weights, w);
      if (v[xv])
        word(vectors, x);
      else
        for (int n : x)
          v[n] = 0;
      settle();
      assert((!v[wv] || v[wr]) && (!v[xv] || v[xr]));
      assert(v[ov] == (cycle >= 273));
      if (v[ov]) {
        for (int j = 0; j < 4; j++)
          assert(v[group[j]] == ((beats >> j) & 1));
        word(golden, y, true);
        beats++;
      }
      if (epoch)
        dump(cycle * 5000 + 200);
      v[clk] = 1;
      // D inputs may directly alias another flop output.
      vector<unsigned char> next;
      next.reserve(regs.size());
      for (auto r : regs)
        next.push_back(v[r.d]);
      int i = 0;
      for (auto r : regs) {
        v[r.q] = next[i++];
        v[r.qn] = !v[r.q];
      }
      settle();
      if (epoch)
        dump(cycle * 5000 + 2500);
      v[clk] = 0;
      if (epoch)
        dump(cycle * 5000 + 5000);
    }
    assert(beats == 512);
    cout << "PASS epoch=" << epoch << " cycles=785 beats=512 rows=8192" << endl;
  }
  trace.close();
  assert(trace.good());
}
