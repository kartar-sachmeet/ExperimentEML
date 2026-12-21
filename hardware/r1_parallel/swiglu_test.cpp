// Same deterministic G/U/expected triples for the standalone and executor tests.
#include <array>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <string>
#ifdef EXEC_TEST
#include "Vr1_exec.h"
#include "Vr1_exec___024root.h"
#else
#include "Vr1_swiglu.h"
#endif

using Word = uint64_t;
constexpr unsigned N = 8960;
using Ram = std::array<Word, 2*N>;
Ram input;
std::array<Word, N> expected;

static void check(bool ok, const std::string &what) {
    if (!ok) throw std::runtime_error(what);
}

#ifdef EXEC_TEST
static unsigned run(Vr1_exec &d) {
    auto &ram = d.rootp->r1_exec__DOT__ram;
    for (unsigned i=0; i<2*N; ++i) ram[9984+i] = input[i];
    d.valid=1; d.op=16; d.batch_count=1; d.length=1;
    for (unsigned cycle=1; cycle<=400000; ++cycle) {
        d.clk=0; d.eval();
        bool accepted=d.ready;
        check(!d.exec_error, "executor fault");
        d.clk=1; d.eval();
        if (accepted) {
            d.valid=0;
            for (unsigned i=0; i<N; ++i) {
                check(ram[9984+i]==expected[i], "executor mismatch at "+std::to_string(i));
                check(ram[9984+N+i]==input[N+i], "U changed");
            }
            return cycle;
        }
    }
    throw std::runtime_error("executor timeout");
}
#else
struct Parent {
    Vr1_swiglu dut;
    Ram ram{};
    unsigned rd=0, wr=0, count=0;
    bool we=false;
    Word wd=0;
    // Sample the ports before the rising edge. Both nonblocking assignments
    // (mem from old rd, ram from old we/wr/wd) use the previous latched values.
    void edge(bool rst=false, bool start=false) {
        dut.rst=rst; dut.start=start; dut.clk=0; dut.eval();
        unsigned next_rd=dut.rd, next_wr=dut.wr;
        Word next_mem=ram[rd], next_wd=dut.wd;
        bool next_we=dut.we;
        check(next_rd<2*N, "read out of range");
        if (next_we) {
            check(!rst && !dut.fault && !dut.done && next_wr<N, "illegal write");
            check(next_wr==count, "write order");
            check(next_wd==expected[next_wr], "wrong data at "+std::to_string(next_wr));
            ++count;
        }
        dut.clk=1; dut.eval();
        if (we && !rst) ram[wr]=wd;
        dut.mem=next_mem;
        rd=next_rd; wr=next_wr; wd=next_wd; we=next_we;
        if (rst) count=0;
    }

    void launch() {
        ram=input; count=0;
        edge(false,true);
        check(!dut.fault && !dut.done, "launch");
    }

    unsigned run() {
        launch();
        for (unsigned clocks=1; clocks<=50000; ++clocks) {
            // First two passes read consecutive G and U lanes. Other
            // passes ignore the parent read value.
            unsigned slot=(clocks-1)%40, base=((clocks-1)/40)*8;
            if (base<N && slot<16)
                check(dut.rd==base+slot%8+(slot>=8 ? N : 0), "unexpected G/U request");
            edge(false,clocks==22400); // a busy launch cannot restart the batch
            check(!dut.fault, "unexpected fault");
            if (dut.done) {
                check(!we && count==N, "early done");
                for (unsigned i=0; i<N; ++i) {
                    check(ram[i]==expected[i], "uncommitted write");
                    check(ram[i+N]==input[i+N], "U changed");
                }
                return clocks;
            }
        }
        throw std::runtime_error("pipeline timeout");
    }

    void abort_tests() {
        for (unsigned delay : {5u, 27u, 43u, 44808u, 44809u}) {
            launch();
            for (unsigned i=0; i<delay; ++i) edge();
            edge(true);
            for (int i=0; i<10; ++i) {
                edge();
                check(!dut.done && !dut.fault && !we, "reset did not flush");
            }
        }
        launch();
        // Positive 2^20 * 2^20 overflows Q32.32 at an interior lane.
        ram[19]=ram[N+19]=Word(1)<<52;
        for (int i=0; i<200 && !dut.fault; ++i) edge();
        check(dut.fault && count==19, "missing or late overflow");
        for (int i=0; i<12; ++i) {
            edge(false,i==3);
            check(dut.fault && !we && !dut.done, "fault not sticky");
        }
        edge(true);
    }
};
#endif

int main() {
    Verilated::threadContextp()->threads(1);
#ifdef EXEC_TEST
    Vr1_exec d;
    d.rst=1; d.clk=0; d.eval(); d.clk=1; d.eval(); d.rst=0;
#else
    Parent p;
    p.edge(true);
#endif
    for (int batch=0; batch<2; ++batch) {
        for (unsigned i=0; i<N; ++i)
            check(bool(std::cin>>std::hex>>input[i]>>input[N+i]>>expected[i]), "missing vectors");
#ifdef EXEC_TEST
        unsigned cycles=run(d);
#else
        if (!batch) p.abort_tests();
        unsigned cycles=p.run();
#endif
        std::cout<<"PASS batch "<<batch<<" elements "<<N<<" cycles "<<cycles<<"\n";
    }
#ifndef EXEC_TEST
    for (int i=0; i<12; ++i) {
        p.edge();
        check(!p.dut.done && !p.dut.fault && !p.we, "late response");
    }
#endif
}
