// Scoreboard both handshakes separately. Model HBM with no return IDs.
#include "Vr1_direct32.h"
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <deque>
#include <random>

constexpr uint32_t all = UINT32_MAX;
struct Burst {
    uint64_t addr;
    unsigned len, id, beat = 0;
};
struct Port {
    std::deque<Burst> requests, issued;
    unsigned sent = 0, words = 0;
};
static uint32_t data(const Burst &b, unsigned lane) {
    // Mix all 29 word address bits into each lane.
    return uint32_t((b.addr >> 5) + b.beat) * 0x9e3779b1u + lane;
}

int main() {
    Vr1_direct32 d;
    std::mt19937 rng(20261218);
    auto tick = [&]() { d.clk=1; d.eval(); d.clk=0; d.eval(); };
    auto reset = [&]() {
        d.rst=1; d.eval();
        assert(!(d.hv | d.hr | d.arready | d.rvalid));
        tick();
        d.arvalid=d.hack=d.hvdata=d.hend=d.rready=0;
        for (unsigned p=0; p<32; ++p) {
            d.he[p]=0;
            d.hbm_addr[p]=uint64_t(p)<<29;
            d.arid[p]=p%8;
            d.arlen[p]=0;
            assert(!d.beats[p]);
        }
        d.rst=0; d.eval();
        assert(!d.h_fault && d.arready==all && !d.hv && !d.rvalid);
    };

    // Saturate all eight slots, then continuously replace completed bursts.
    // Measure actual simultaneous transfers, including across burst boundaries.
    for (unsigned length : {1u,16u,0u}) {
        reset();
        Port ports[32];
        const bool random = length==0;
        const unsigned target = random ? 400 : 520;
        unsigned continuous=0, cycles=0, total=0;
        for (; cycles<20000; ++cycles) {
            d.hack=random ? rng() : all;
            d.rready=random ? rng() : all;
            if (random && cycles<512) {
                d.hack &= ~1u;       // Block port 0 before its first issue.
                d.rready &= ~(1u<<31);
            }
            for (unsigned p=0; p<32; ++p) {
                auto &s=ports[p];
                uint32_t bit=1u<<p;
                if (!(d.arvalid&bit) && s.sent<target && (!random || rng()%4)) {
                    unsigned n=random ? 1+rng()%16 : length;
                    unsigned first=s.sent%3 ? rng()%(129-n) : 128-n;
                    d.hbm_addr[p]=(uint64_t(p)<<29) | ((rng()&0x1ffff)<<12) | (first<<5);
                    d.arlen[p]=n-1;
                    d.arid[p]=(p+5*s.sent)%8;
                    d.arvalid |= bit;
                }
                if (!(d.hvdata&bit) && !s.issued.empty() &&
                    (random ? rng()%4!=0 : cycles>=10)) {
                    const Burst &b=s.issued.front();
                    d.hvdata |= bit;
                    if (b.beat==b.len) d.hend |= bit;
                    else d.hend &= ~bit;
                    for (unsigned i=0;i<8;++i) d.hd[p][i]=data(b,i);
                }
            }
            d.eval();
            assert(!d.h_fault && d.rvalid==d.hvdata);
            uint32_t accepted=d.arvalid & d.arready;
            uint32_t delivered=d.rvalid & d.rready;
            assert(delivered==(d.hvdata & d.hr));
            if (!random && cycles>=10) {
                assert(delivered==all);
                ++continuous;
            }
            bool done=true;
            for (unsigned p=0; p<32; ++p) {
                auto &s=ports[p];
                uint32_t bit=1u<<p;
                assert(d.beats[p]==s.words);
                assert(bool(d.hv&bit)==!s.requests.empty());
                if (d.hv&bit) {
                    const Burst b=s.requests.front();
                    assert(d.ha[p]==b.addr && d.hl[p]==b.len);
                    if (d.hack&bit) {
                        s.issued.push_back(b);
                        s.requests.pop_front();
                    }
                }
                if (accepted&bit) {
                    s.requests.push_back({d.hbm_addr[p],d.arlen[p],d.arid[p]});
                    ++s.sent;
                }
                if (d.rvalid&bit) {
                    assert(!s.issued.empty());
                    Burst &b=s.issued.front();
                    assert(d.rid[p]==b.id && !d.rresp[p]);
                    assert(bool(d.rlast&bit)==(b.beat==b.len));
                    for (unsigned i=0;i<8;++i) assert(d.rdata[p][i]==data(b,i));
                    if (delivered&bit) {
                        if (b.beat++==b.len) s.issued.pop_front();
                        ++s.words;
                        ++total;
                    }
                }
                assert(s.requests.size()+s.issued.size()<=8);
                if (!random && cycles==9) assert(s.issued.size()==8 && !(d.arready&bit));
                if (random && cycles==511) {
                    if (p==0) assert(s.requests.size()==1 && s.issued.empty());
                    else if (p==31) assert(s.issued.size()==8 && !s.words);
                    else assert(s.words>50);
                }
                if (s.sent<target || !s.requests.empty() || !s.issued.empty()) done=false;
            }
            tick();
            d.arvalid &= ~accepted;
            d.hvdata &= ~delivered;
            if (done) break;
        }
        assert(cycles<20000 && !d.h_fault && !d.hv && !d.rvalid && d.arready==all);
        for (unsigned p=0;p<32;++p) assert(d.beats[p]==ports[p].words);
        if (!random) {
            assert(continuous==target*length);
            printf("PASS burst=%u consecutive clocks=%u words=%u (32/clock)\n",
                   length,continuous,total);
        } else printf("PASS independent stalls bursts=%u words=%u\n",target*32,total);
    }

    // Reset with outstanding requests, stalled AR and a partial return.
    reset();
    d.arvalid=d.hack=all;
    for (unsigned p=0;p<32;++p) d.arlen[p]=15;
    for (int i=0;i<5;++i) tick();
    d.hack=0;
    d.hvdata=d.rready=all;
    tick();
    d.rready=0;
    tick();
    assert(d.hv==all && d.rvalid==all && !d.h_fault);
    reset();
    d.arvalid=d.hack=all;
    tick(); d.arvalid=0; tick();
    d.hvdata=d.rready=d.hend=all;
    d.eval();
    assert(d.rvalid==all && d.rlast==all);
    for (unsigned p=0;p<32;++p) assert(d.rid[p]==p%8);
    tick();
    d.hvdata=0; d.eval();
    assert(!d.h_fault);
    for (unsigned p=0;p<32;++p) assert(d.beats[p]==1);
    puts("PASS reset during stalled and partially returned traffic");

    // Malformed requests, orphan response, early/missing LAST, all nonzero
    // response codes. A neighboring port must keep working after each fault.
    constexpr unsigned f=31;
    constexpr uint32_t bit=1u<<f;
    for (int fault=0;fault<11;++fault) {
        reset();
        d.hack=all;
        d.arvalid=bit;
        switch (fault) {
        case 0: d.hbm_addr[f]^=1ull<<29; break;
        case 1: d.hbm_addr[f]|=1; break;
        case 2: d.hbm_addr[f]|=4064; d.arlen[f]=1; break;
        case 3: d.arlen[f]=16; break;
        case 4: d.arlen[f]=255; break;
        case 5: d.arvalid=0; d.hvdata=bit; break;
        case 6: d.arlen[f]=1; break;
        }
        tick();
        d.arvalid=0;
        if (fault>=6) {
            assert(d.hv==bit);
            tick();
            d.hvdata=bit;
            d.hend=fault==7 ? 0 : bit;
            d.he[f]=fault>=8 ? fault-7 : 0;
            tick(); // stalled error must remain visible
            assert(d.rvalid==bit && d.rresp[f]==(fault>=8 ? fault-7 : 2));
            assert(bool(d.rlast&bit)==(fault!=6));
            d.rready=all;
            tick();
        }
        assert(d.h_fault && !d.hv && !(d.arready&bit) && !(d.hr&bit) && !(d.rvalid&bit));
        d.hvdata=0;
        d.arvalid=bit|1u;
        tick();
        assert(d.hv==1 && d.h_fault);
        d.arvalid=0;
        tick();
        d.rready=all;
        d.hvdata=d.hend=1;
        d.eval();
        assert(d.rvalid==1 && (d.hr&1) && !d.rresp[0]);
        tick();
        assert(d.beats[0]==1 && d.beats[f]==unsigned(fault>=6) && d.h_fault);
    }
    reset();
    puts("PASS faults=11 sticky and isolated");

    // A bad AR must not retract a stalled return. Younger queued bursts
    // must not leak through once that one visible beat has transferred.
    d.hack=d.arvalid=bit;
    for (int i=0;i<3;++i) tick();
    d.arvalid=0;
    tick();
    d.hvdata=d.hend=bit;
    d.hd[f][0]=123;
    tick();
    d.arvalid=bit;
    d.arlen[f]=16;
    tick();
    assert(d.h_fault && !d.hv && d.rvalid==bit && (d.rlast&bit));
    assert(d.rdata[f][0]==123 && d.rid[f]==7 && !d.rresp[f]);
    d.rready=bit;
    tick();
    assert(!d.rvalid && !d.hr && d.beats[f]==1 && d.h_fault);

    // Conversely, preserve an unaccepted HBM address across a return error.
    reset();
    d.arvalid=d.hack=bit;
    tick();
    d.hbm_addr[f]+=512;
    d.arlen[f]=15;
    tick();
    d.hack=0;
    d.hvdata=d.hend=d.rready=bit;
    d.he[f]=2;
    tick();
    d.hvdata=0;
    tick();
    assert(d.h_fault && d.hv==bit && d.ha[f]==d.hbm_addr[f] && d.hl[f]==15);
    d.hack=bit;
    tick();
    assert(!d.hv && !(d.arready&bit) && !d.hr && d.h_fault);
    reset();
    puts("PASS stalled VALID preserved across opposite-channel faults");
}
