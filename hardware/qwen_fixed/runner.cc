// CXXRTL command-line runner for qf_pe. Input format: FORMAT.md.
// usage: runner [--quiet] [--stress SEED] FILE   (FILE "-" reads stdin)
#include "qf_pe_cxxrtl.cc"

#include <cerrno>
#include <cinttypes>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <deque>
#include <fstream>
#include <iostream>
#include <random>
#include <sstream>
#include <string>
#include <vector>

enum { OP_LOG = 0, OP_EXP = 1, OP_DOT = 2, OP_ADD = 3, OP_SHIFT = 4 };
static const int LATENCY = 6;

struct In {
    int op = OP_ADD;
    bool first = false, last = false;
    int f = 32;
    int64_t a = 0, b = 0;
    int k = 0;
    int32_t la = 0, lb = 0;
    bool sa = false, za = false, sb = false, zb = false;
};
struct Out {
    int op;
    int64_t raw;
    bool ovf;
    int32_t l;
    bool s, z;
};

class PE {
    cxxrtl_design::p_qf__pe top;
    uint64_t cycle = 0;
    void tick() {
        top.p_clk.set<bool>(false);
        top.step();
        top.p_clk.set<bool>(true);
        top.step();
        ++cycle;
    }
    void drive(const In *in) {
        top.p_in__valid.set<bool>(in != nullptr);
        In z;
        const In &v = in ? *in : z;
        top.p_in__op.set<uint32_t>(v.op);
        top.p_in__first.set<bool>(v.first);
        top.p_in__last.set<bool>(v.last);
        top.p_in__f.set<uint32_t>(v.f & 127);
        top.p_in__a.set<uint64_t>((uint64_t)v.a);
        top.p_in__b.set<uint64_t>((uint64_t)v.b);
        top.p_in__k.set<uint32_t>((uint32_t)v.k & 255);
        top.p_in__la.set<uint32_t>((uint32_t)v.la);
        top.p_in__sa.set<bool>(v.sa);
        top.p_in__za.set<bool>(v.za);
        top.p_in__lb.set<uint32_t>((uint32_t)v.lb);
        top.p_in__sb.set<bool>(v.sb);
        top.p_in__zb.set<bool>(v.zb);
    }

public:
    std::mt19937_64 rng;
    bool stress = false;
    PE() {
        top.p_rst.set<bool>(true);
        drive(nullptr);
        tick();
        tick();
        top.p_rst.set<bool>(false);
    }
    // Issue ops back to back (plus random idles / dummy ADDs under --stress)
    // and return the outputs in issue order. Checks the fixed latency.
    std::vector<Out> run(const std::vector<In> &ins) {
        struct Pending { long idx; int op; uint64_t due; };
        std::deque<Pending> pend;
        std::vector<Out> outs;
        auto collect = [&]() {
            if (!top.p_out__valid.get<bool>()) return;
            if (pend.empty()) { fprintf(stderr, "unexpected output\n"); exit(3); }
            Pending p = pend.front();
            pend.pop_front();
            if (cycle != p.due) { fprintf(stderr, "latency violation\n"); exit(3); }
            if ((int)top.p_out__op.get<uint32_t>() != p.op) {
                fprintf(stderr, "output opcode mismatch at cycle %" PRIu64 "\n", cycle);
                exit(3);
            }
            if (p.idx < 0) return;
            outs.push_back({(int)top.p_out__op.get<uint32_t>(), (int64_t)top.p_out__raw.get<uint64_t>(),
                            top.p_out__ovf.get<bool>(), (int32_t)top.p_out__l.get<uint32_t>(),
                            top.p_out__s.get<bool>(), top.p_out__z.get<bool>()});
        };
        auto issue = [&](const In &in, long idx) {
            drive(&in);
            tick();
            if (in.op != OP_DOT || in.last) pend.push_back({idx, in.op, cycle + LATENCY - 1});
            collect();
        };
        for (size_t i = 0; i < ins.size(); ++i) {
            issue(ins[i], (long)i);
            while (stress && i + 1 < ins.size() && rng() % 3 == 0) {
                if (rng() % 2) {
                    drive(nullptr);
                    tick();
                    collect();
                } else {
                    In d;
                    d.op = OP_ADD;
                    d.a = (int64_t)rng();
                    d.b = (int64_t)rng();
                    issue(d, -1);
                }
            }
        }
        drive(nullptr);
        for (int n = 0; n < LATENCY + 2 && !pend.empty(); ++n) {
            tick();
            collect();
        }
        if (!pend.empty()) { fprintf(stderr, "missing outputs\n"); exit(3); }
        return outs;
    }
};

static const long double TWO32 = 4294967296.0L;

struct Term {
    char kind;  // 'l', 'q' or 'f'
    int32_t la = 0, lb = 0;
    bool sa = 0, za = 0, sb = 0, zb = 0;
    int64_t xa = 0, xb = 0;
};
struct Record {
    std::string op;
    int line = 0;
    std::vector<int64_t> expect;
    int f = 32;
    std::vector<Term> terms;
};

[[noreturn]] static void fail(int line, const std::string &msg) {
    fprintf(stderr, "parse error line %d: %s\n", line, msg.c_str());
    exit(2);
}

static int64_t to_int(const std::string &t, int line) {
    errno = 0;
    char *end = nullptr;
    long long v = strtoll(t.c_str(), &end, 10);
    if (errno || *end) fail(line, "bad integer '" + t + "'");
    return v;
}

static int64_t real_to_raw(const std::string &t, int line) {
    char *end = nullptr;
    long double v = strtold(t.c_str(), &end);
    if (*end || !std::isfinite(v) || t.find_first_of("xX") != std::string::npos) fail(line, "bad real '" + t + "'");
    long double r = v * TWO32;
    r = std::round(r);
    if (r >= 9223372036854775808.0L || r < -9223372036854775808.0L) fail(line, "real out of Q32.32 range");
    return (int64_t)r;
}

static bool bit(const std::string &t, int line) {
    if (t == "0") return false;
    if (t == "1") return true;
    fail(line, "flag must be 0 or 1");
}

static std::vector<Record> parse(std::istream &is) {
    std::vector<Record> recs;
    std::string text;
    int line = 0;
    bool in_dot = false;
    while (std::getline(is, text)) {
        ++line;
        auto hash = text.find('#');
        if (hash != std::string::npos) text.resize(hash);
        std::istringstream ss(text);
        std::vector<std::string> tok;
        for (std::string t; ss >> t;) tok.push_back(t);
        if (tok.empty()) continue;
        const std::string &op = tok[0];
        size_t n = tok.size() - 1;
        auto need = [&](size_t lo, size_t hi) {
            if (n < lo || n > hi) fail(line, "wrong number of fields for '" + op + "'");
        };
        if (op == "dot") {
            if (in_dot) fail(line, "dot without end");
            need(1, 1);
            Record r;
            r.op = op;
            r.line = line;
            int64_t f = to_int(tok[1], line);
            if (f < 0 || f > 127) fail(line, "F out of 0..127");
            r.f = (int)f;
            recs.push_back(r);
            in_dot = true;
        } else if (op == "l" || op == "q" || op == "f") {
            if (!in_dot) fail(line, "term outside dot");
            Term t;
            t.kind = op[0];
            if (op == "l") {
                need(6, 6);
                int64_t la = to_int(tok[1], line), lb = to_int(tok[4], line);
                if (la != (int32_t)la || lb != (int32_t)lb) fail(line, "L outside int32");
                t.la = (int32_t)la;
                t.sa = bit(tok[2], line);
                t.za = bit(tok[3], line);
                t.lb = (int32_t)lb;
                t.sb = bit(tok[5], line);
                t.zb = bit(tok[6], line);
            } else {
                need(2, 2);
                t.xa = op == "q" ? to_int(tok[1], line) : real_to_raw(tok[1], line);
                t.xb = op == "q" ? to_int(tok[2], line) : real_to_raw(tok[2], line);
            }
            recs.back().terms.push_back(t);
        } else if (op == "end") {
            if (!in_dot) fail(line, "end without dot");
            need(0, 2);
            if (recs.back().terms.empty()) fail(line, "dot with no terms");
            for (size_t i = 1; i <= n; ++i) recs.back().expect.push_back(to_int(tok[i], line));
            in_dot = false;
        } else if (op == "log" || op == "exp" || op == "add" || op == "shift") {
            if (in_dot) fail(line, "single op inside dot");
            size_t nin = op == "log" ? 1 : op == "exp" ? 3 : 2;
            size_t nexp = op == "log" ? 3 : 2;
            if (n != nin && n != nin + nexp) fail(line, "wrong number of fields for '" + op + "'");
            Record r;
            r.op = op;
            r.line = line;
            std::vector<int64_t> a;
            for (size_t i = 1; i <= nin; ++i) a.push_back(to_int(tok[i], line));
            for (size_t i = nin + 1; i <= n; ++i) r.expect.push_back(to_int(tok[i], line));
            Term t;  // reuse fields: xa, xb for raws, la/sa/za for log codes
            if (op == "exp") {
                if (a[0] != (int32_t)a[0]) fail(line, "L outside int32");
                if ((a[1] | a[2]) & ~1LL) fail(line, "flag must be 0 or 1");
                t.la = (int32_t)a[0];
                t.sa = a[1];
                t.za = a[2];
            } else {
                t.xa = a[0];
                t.xb = n > 1 ? a[1] : 0;
                if (op == "shift" && (t.xb < -128 || t.xb > 127)) fail(line, "k out of -128..127");
            }
            r.terms.push_back(t);
            recs.push_back(r);
        } else {
            fail(line, "unknown record '" + op + "'");
        }
    }
    if (in_dot) fail(line, "missing end");
    return recs;
}

static In single(const Record &r) {
    const Term &t = r.terms[0];
    In in;
    if (r.op == "log") { in.op = OP_LOG; in.a = t.xa; }
    if (r.op == "exp") { in.op = OP_EXP; in.la = t.la; in.sa = t.sa; in.za = t.za; }
    if (r.op == "add") { in.op = OP_ADD; in.a = t.xa; in.b = t.xb; }
    if (r.op == "shift") { in.op = OP_SHIFT; in.a = t.xa; in.k = (int)t.xb; }
    return in;
}

int main(int argc, char **argv) {
    bool quiet = false;
    PE pe;
    std::string path;
    for (int i = 1; i < argc; ++i) {
        std::string a = argv[i];
        if (a == "--quiet") quiet = true;
        else if (a == "--stress" && i + 1 < argc) {
            std::string seed = argv[++i];
            errno = 0;
            char *end = nullptr;
            auto value = strtoull(seed.c_str(), &end, 10);
            if (errno || seed.empty() || seed.find_first_not_of("0123456789") != std::string::npos || *end) {
                fprintf(stderr, "invalid stress seed\n");
                return 2;
            }
            pe.stress = true;
            pe.rng.seed(value);
        }
        else if (!path.empty() || a.rfind("--", 0) == 0) {
            fprintf(stderr, "unexpected argument: %s\n", a.c_str());
            return 2;
        }
        else path = a;
    }
    if (path.empty()) { fprintf(stderr, "usage: runner [--quiet] [--stress SEED] FILE\n"); return 2; }
    std::ifstream file;
    if (path != "-") {
        file.open(path);
        if (!file) { fprintf(stderr, "cannot open %s\n", path.c_str()); return 2; }
    }
    std::vector<Record> recs = parse(path == "-" ? std::cin : file);

    long checked = 0, mismatches = 0;
    int counters[5] = {0, 0, 0, 0, 0};
    auto report = [&](const Record &r, const char *name, int idx, const std::string &body, bool has, bool ok,
                      const std::string &want) {
        if (has) { ++checked; if (!ok) ++mismatches; }
        if (quiet && (!has || ok)) return;
        printf("%s %d %s%s%s\n", name, idx, body.c_str(), has ? (ok ? " ok" : " MISMATCH expect=") : "",
               has && !ok ? (want + " line=" + std::to_string(r.line)).c_str() : "");
    };
    auto lin = [](int64_t raw) { return (long double)raw / TWO32; };
    char buf[512];

    size_t i = 0;
    while (i < recs.size()) {
        if (recs[i].op != "dot") {
            size_t j = i;
            std::vector<In> ins;
            while (j < recs.size() && recs[j].op != "dot") ins.push_back(single(recs[j++]));
            std::vector<Out> outs = pe.run(ins);
            for (size_t n = 0; n < outs.size(); ++n) {
                const Record &r = recs[i + n];
                const Out &o = outs[n];
                const auto &e = r.expect;
                if (r.op == "log") {
                    snprintf(buf, sizeof buf, "L=%d s=%d z=%d", o.l, o.s, o.z);
                    bool ok = !e.empty() && e[0] == o.l && e[1] == o.s && e[2] == o.z;
                    std::string want = e.empty() ? "" : std::to_string(e[0]) + "," + std::to_string(e[1]) + "," + std::to_string(e[2]);
                    report(r, "log", counters[0]++, buf, !e.empty(), ok, want);
                } else {
                    snprintf(buf, sizeof buf, "raw=%" PRId64 " ovf=%d value=%.21Lg", o.raw, o.ovf, lin(o.raw));
                    bool ok = !e.empty() && e[0] == o.raw && (e.size() < 2 || e[1] == o.ovf);
                    std::string want = e.empty() ? "" : std::to_string(e[0]) + (e.size() > 1 ? "," + std::to_string(e[1]) : "");
                    int c = r.op == "exp" ? 1 : r.op == "add" ? 3 : 4;
                    report(r, r.op.c_str(), counters[c]++, buf, !e.empty(), ok, want);
                }
            }
            i = j;
            continue;
        }
        const Record &r = recs[i++];
        // Encode q/f operands with the RTL LOG op first.
        std::vector<In> logs;
        for (const Term &t : r.terms)
            if (t.kind != 'l') {
                In a, b;
                a.op = b.op = OP_LOG;
                a.a = t.xa;
                b.a = t.xb;
                logs.push_back(a);
                logs.push_back(b);
            }
        std::vector<Out> codes = logs.empty() ? std::vector<Out>() : pe.run(logs);
        std::vector<In> dot;
        long double ref = 0;
        size_t c = 0;
        for (const Term &t : r.terms) {
            In in;
            in.op = OP_DOT;
            // Only the first DOT term may set F. Vary later inputs under stress.
            in.f = pe.stress && !dot.empty() ? (r.f ^ 127) : r.f;
            if (t.kind == 'l') {
                in.la = t.la; in.sa = t.sa; in.za = t.za;
                in.lb = t.lb; in.sb = t.sb; in.zb = t.zb;
                if (!t.za && !t.zb) {
                    long double m = std::exp2l(((long double)t.la + (long double)t.lb) / 262144.0L);
                    ref += (t.sa != t.sb) ? -m : m;
                }
            } else {
                const Out &a = codes[c++], &b = codes[c++];
                in.la = a.l; in.sa = a.s; in.za = a.z;
                in.lb = b.l; in.sb = b.s; in.zb = b.z;
                ref += (long double)((__int128)t.xa * t.xb) / (TWO32 * TWO32);
            }
            dot.push_back(in);
        }
        dot.front().first = true;
        dot.back().last = true;
        Out o = pe.run(dot).at(0);
        const auto &e = r.expect;
        snprintf(buf, sizeof buf, "F=%d terms=%zu raw=%" PRId64 " ovf=%d value=%.21Lg ref=%.21Lg err=%.6Lg", r.f,
                 r.terms.size(), o.raw, o.ovf, lin(o.raw), ref, lin(o.raw) - ref);
        bool ok = !e.empty() && e[0] == o.raw && (e.size() < 2 || e[1] == o.ovf);
        std::string want = e.empty() ? "" : std::to_string(e[0]) + (e.size() > 1 ? "," + std::to_string(e[1]) : "");
        report(r, "dot", counters[2]++, buf, !e.empty(), ok, want);
    }
    printf("summary records=%zu checked=%ld mismatches=%ld\n", recs.size(), checked, mismatches);
    return mismatches ? 1 : 0;
}
