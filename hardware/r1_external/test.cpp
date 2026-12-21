#ifdef BACKEND
#include "Vr1_external_kv.h"
using Dut = Vr1_external_kv;
#else
#include "Vr1_external_control.h"
using Dut = Vr1_external_control;
#endif
#include <array>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <unordered_map>

using U = uint64_t;
using Row = std::array<U,512>;
constexpr U BASE = 2ULL<<30; // last legal base for 14 GiB
static U pattern(unsigned l, unsigned p, unsigned w) {
    return (1ULL + (28ULL*p+l)*512+w)*0x9e3779b97f4a7c15ULL;
}
static U address(unsigned l, unsigned p) { return BASE+(28ULL*p+l)*4096; }
#define CHECK(x) do { if (!(x)) {fprintf(stderr,"line %d cycle %llu: %s\n",__LINE__,(unsigned long long)cycles,#x); abort();} } while(0)
enum Error { NONE, BRESP, BID, RRESP, RID, EARLY, LATE };

// Single outstanding AXI subordinate. Buffer W independently from AW.
// Persist memory through synchronous fabric reset.
struct Sim {
    Dut d;
    std::unordered_map<U,Row> memory;
    Row pending;
    U cycles=0, writes=0, reads=0, aw_stalls=0, w_stalls=0, ar_stalls=0,
      b_wait=0, r_wait=0, pauses=0, data_first=0, aw=0, ar=0, want=0;
    unsigned wi=0, ri=0, seed=112358;
    Error error=NONE;
    bool hold_aw=false, hold_ar=false, hold_w=false;
    std::array<unsigned,8> held;
    unsigned random_bits() {
        seed^=seed<<13; seed^=seed>>17; seed^=seed<<5; return seed;
    }
    void tick() {
        CHECK(++cycles<200000000);
        unsigned x=random_bits();
        if (d.rst) {
            aw=ar=wi=ri=0;
            hold_aw=hold_ar=hold_w=false;
            error=NONE;
        }
        // Periodically force a complete W burst before AW.
        d.awready=(writes%17 || wi==128) && (x&1);
        d.wready=(x&6)!=0;
        d.arready=(x&8)!=0;
        d.bvalid=aw && wi==128 && (x&16);
        d.bid=error==BID; d.bresp=error==BRESP ? 2:0;
        d.rvalid=ar && (x&96);
        d.rlast=ri==unsigned(error==EARLY ? 5 : error==LATE ? 128 : 127);
        d.rid=error==RID && ri==3;
        d.rresp=(error==RRESP && ri==2) ? 2:0;
        if (d.rvalid && ri<128) {
            const auto &row=memory.at(ar);
            for (int j=0;j<8;j++) d.rdata[j]=row[ri*4+j/2]>>(32*(j%2));
        }
        d.clk=0; d.eval();
        if (d.rst) CHECK(!d.awvalid && !d.wvalid && !d.arvalid && !d.rready && !d.bready);
        if (hold_aw) CHECK(d.awvalid);
        if (hold_ar) CHECK(d.arvalid);
        if (hold_w) {
            CHECK(d.wvalid);
            for(int j=0;j<8;j++) CHECK(held[j]==d.wdata[j]);
        }
        hold_aw=d.awvalid && !d.awready;
        hold_ar=d.arvalid && !d.arready;
        hold_w=d.wvalid && !d.wready;
        aw_stalls+=hold_aw; ar_stalls+=hold_ar; w_stalls+=hold_w;
        b_wait+=d.bready && !d.bvalid; r_wait+=d.rready && !d.rvalid;
        if (hold_w) for(int j=0;j<8;j++) held[j]=d.wdata[j];
#ifdef BACKEND
        bool fetch=d.accept && d.request && d.ready && !d.store && !d.rst;
        unsigned word=d.word_idx;
        if (d.request && d.store && d.ready && d.accept && word==0)
            want=address(d.layer,d.pos);
#else
        bool fetch=d.valid && d.ready && d.op==9 && !d.exec_error && !d.rst;
        unsigned word=d.word_index;
        if (d.valid && d.ready && d.op==8 && word==0) want=address(d.layer,d.pos);
#endif
        U expected=pattern(d.layer,d.pos,word);
        if (d.awvalid) {
            CHECK(!aw && !ar && d.awaddr==want && d.awlen==127 && d.awsize==5 &&
                  d.awburst==1 && !d.awid);
            if (d.awready) { aw=d.awaddr; data_first+=wi==128; }
        }
        if (d.wvalid) {
            CHECK(!ar && wi<128 && d.wlast==(wi==127) && d.wstrb==0xffffffffu);
            if (d.wready) {
                U row=(want-BASE)/4096;
                for(int j=0;j<4;j++) {
                    U v=d.wdata[2*j] | (U(d.wdata[2*j+1])<<32);
                    CHECK(v==pattern(row%28,row/28,wi*4+j));
                    pending[wi*4+j]=v;
                }
                ++wi;
            }
        }
        if (d.bvalid) {
            CHECK(d.bready);
            memory[aw]=pending; aw=wi=0; ++writes;
        }
        if (d.arvalid) {
            CHECK(!aw && !wi && !ar && d.araddr==address(d.layer,d.pos) &&
                  d.arlen==127 && d.arsize==5 && d.arburst==1 && !d.arid);
            if (d.arready) { ar=d.araddr; ++reads; }
        }
        if (d.rvalid) {
            CHECK(d.rready);
            if (d.rlast) ar=ri=0;
            else ++ri;
        }
        d.clk=1; d.eval();
        CHECK(d.cache_valid==fetch);
        if (fetch) CHECK(d.cache_data==expected);
    }
    void reset() {
        d.rst=1;
#ifdef BACKEND
        d.init=d.request=d.accept=0;
#else
        d.start=d.exec_error=d.ready=0;
#endif
        tick(); d.rst=0; CHECK(!d.fault);
    }
#ifdef BACKEND
    void begin() {
        reset(); d.base=BASE; d.init=1; tick(); d.init=0;
    }
    void word(bool store,unsigned l,unsigned p,unsigned w) {
        d.request=1; d.store=store; d.layer=l; d.pos=p; d.word_idx=w;
        d.data=pattern(l,p,w);
        for(int n=0;n<2000;n++) {
            d.eval();
            d.accept=d.ready && (random_bits()&7);
            pauses+=d.ready && !d.accept;
            tick();
            if (d.accept || d.fault) break;
        }
        CHECK(d.accept || d.fault);
        d.request=d.accept=0;
    }
    void row(bool store,unsigned l,unsigned p) {
        for(unsigned w=0;w<512;w++) {
            word(store,l,p,w);
            if (d.fault) return;
        }
        if (store) {
            U before=writes;
            while(writes==before) tick();
        }
    }
    void failed() {
        CHECK(d.fault);
        while(ar) tick();
        for(int n=0;n<4;n++) {
            tick(); CHECK(d.fault && !d.ready && !d.awvalid && !d.arvalid && !d.wvalid);
        }
    }
    void test() {
        begin(); word(false,0,0,0); failed();
        begin(); word(true,28,0,0); failed();
        begin(); word(true,0,131072,0); failed();
        begin(); word(true,0,1,0); failed();
        begin(); word(true,0,0,0); word(true,0,0,2); failed();
        begin(); word(true,0,0,0); word(true,1,0,1); failed();
        begin(); row(true,0,0); word(true,0,0,0); failed();
        begin(); row(true,0,0); word(false,1,0,0); failed();
        begin(); word(false,0,0,0); failed(); // stale memory after reset
        begin(); row(true,0,0); word(false,0,0,0); word(false,0,0,2); failed();
        begin(); for(int i=0;i<512;i++) word(true,0,0,i);
        while(wi<10) tick();
        begin(); word(false,0,0,0); failed();
        begin(); row(true,0,0); d.store=0; d.word_idx=0; d.request=1;
        while(ri<10) tick();
        begin(); word(false,0,0,0); failed();
        for(Error e:{BID,BRESP,RID,RRESP,EARLY,LATE}) {
            begin(); error=e; row(true,0,0);
            if (e!=BID && e!=BRESP) { CHECK(!d.fault); word(false,0,0,0); }
            failed();
        }
        begin();
        U start=writes;
        for(unsigned p=0;p<131072;p++) {
            row(true,27,p); CHECK(!d.fault);
        }
        CHECK(writes-start==131072 && memory.count((1ULL<<34)-4096));
        for(unsigned p:{0,1,65535,65536,131070,131071}) {
            row(false,27,p); CHECK(!d.fault);
        }
        word(false,27,131072,0); failed();
    }
#else
    void begin(unsigned prompt,unsigned decisions,U base=BASE) {
        reset(); d.base=base; d.prompt=prompt; d.decisions=decisions;
        d.start=1; tick(); d.start=0;
    }
    void test() {
        begin(0,1); CHECK(d.fault);
        begin(1,0); CHECK(d.fault);
        begin(131072,2); CHECK(d.fault);
        begin(262143,262143); CHECK(d.fault);
        begin(1,1,BASE+4096); CHECK(d.fault);
        begin(1,1,1); CHECK(d.fault);
        begin(131072,1); CHECK(d.valid && d.length==131072 && d.batch_count==131072);
        begin(1,131072); CHECK(d.valid);
        d.exec_error=d.ready=1; tick(); CHECK(d.fault);
        begin(3,2);
        unsigned stores=0,fetches=0,emits=0;
        while(!d.done) {
            CHECK(!d.fault && cycles<2000000);
            d.ready=(random_bits()&3)!=0;
            d.data=d.op==21 ? (d.word_index==151935 ? 20:10) :
                   pattern(d.layer,d.pos,d.word_index);
            unsigned op=d.op,l=d.layer,p=d.pos,w=d.word_index;
            bool stalled=d.valid && !d.ready;
            pauses+=stalled;
            if (d.valid && d.ready) {
                CHECK(d.length==3+emits && d.step==emits);
                if (op==8 || op==9) {
                    unsigned &count=op==8 ? stores:fetches;
                    unsigned row=count/512-84*emits;
                    unsigned span=emits ? (op==8 ? 1:4):3;
                    CHECK(l==row/span && p==row%span+(emits && op==8 ? 3:0) && w==count%512);
                    ++count;
                }
                if (op==22) { CHECK(d.token==151935); ++emits; }
            }
            tick();
            if (stalled) CHECK(d.valid && d.op==op && d.pos==p && d.layer==l && d.word_index==w);
        }
        CHECK(emits==2 && stores==112*512 && fetches==196*512 && writes==112 && reads==196);
    }
#endif
    void report() {
        CHECK(aw_stalls && ar_stalls && w_stalls && b_wait && r_wait && pauses && data_first);
        printf("{\"cycles\":%lu,\"aw_stalls\":%lu,\"ar_stalls\":%lu,\"w_stalls\":%lu,"
               "\"b_wait\":%lu,\"r_wait\":%lu,\"executor_stalls\":%lu,"
               "\"w_complete_before_aw\":%lu,\"b_responses\":%lu,\"ar_requests\":%lu}\n",
               cycles,aw_stalls,ar_stalls,w_stalls,b_wait,r_wait,pauses,data_first,writes,reads);
    }
};
int main() { Sim sim; sim.test(); sim.report(); }
