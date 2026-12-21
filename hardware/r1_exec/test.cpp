// Directed command source, independent ROM/AXI responders and stream oracle.
// No controller instance. Backdoor RAM access is confined to this test.
#include "Vr1_exec.h"
#include "Vr1_exec___024root.h"
#include <deque>
#include <dlfcn.h>
#include <iostream>
#include <stdexcept>
#include <vector>
using I = int64_t;
using Vec = std::vector<I>;
constexpr I one = I(1)<<32;
static void check(bool ok, const char *why) {
    if (!ok) throw std::runtime_error(why);
}
static I sample(int i) { return (i%13-6)*I(845512373); }
static I rom(unsigned addr) {
    switch(addr>>28) {
        case 0: return 7+addr;
        case 1: return sample(addr-0x10000000);
        case 2: return (addr&128) ? one/2 : 3*one/4;
        case 3: return sample(addr&8191);
        case 4: return 4096;
        default: throw std::runtime_error("bad ROM region");
    }
}
struct Burst { unsigned id, beat, left; };
int main(int argc,char **argv) {
    check(argc==2,"stream.so required");
    auto lib=dlopen(argv[1],RTLD_NOW|RTLD_LOCAL);
    if (!lib) throw std::runtime_error(dlerror());
    auto rms=(void(*)(I*,I*,I*,int,int,int,int,I*))dlsym(lib,"rms");
    auto binary=(I(*)(I*,I*,I*,int,int))dlsym(lib,"binary_op");
    auto dot=(void(*)(I*,I*,I*,int,int,int,I*))dlsym(lib,"dot");
    auto soft=(I(*)(I*,uint8_t*,I*,int,int,int))dlsym(lib,"softmax");
    ((void(*)())dlsym(lib,"start"))();
    Vr1_exec d;
    auto &ram=d.rootp->r1_exec__DOT__ram;
    std::deque<Burst> q[2];
    unsigned cycle=0, beats[2]={};
    bool inject=false;
    auto tick=[&]() {
        d.clk=0; d.eval();
        d.rom_ready=cycle%3!=0;
        d.rom_data=d.rom_valid ? rom(d.rom_addr) : 0;
        d.arready=cycle%5 ? 3 : 0;
        d.rvalid=d.rlast=0;
        for(int p=0;p<2;p++) {
            if(q[p].empty() || (cycle+p)%7==0) continue;
            auto &b=q[p].front();
            d.rvalid|=1<<p; d.rid[p]=b.id; d.rresp[p]=inject ? 2 : 0;
            if(b.left==1) d.rlast|=1<<p;
            for(int k=0;k<8;k++) d.rdata[p][k]=0;
            // One unit weight in column zero for every lane. Other
            // packed columns and the Q18 peak headers are all zero.
            if(b.beat%(d.op==17 ? 7842 : 1346)==2)
                for(int j=0;j<32;j++) {
                    int bit=j*14+7-256*p;
                    for(int i: {bit,bit+5}) if(i>=0 && i<256)
                        d.rdata[p][i/32]|=1u<<(i%32);
                }
        }
        d.eval();
        for(int p=0;p<2;p++) {
            if((d.arvalid & d.arready)>>p&1) {
                check(d.araddr[p]>=4096 && d.arsize[p]==5,"AXI address");
                q[p].push_back({d.arid[p],unsigned((d.araddr[p]-4096)/32),unsigned(d.arlen[p])+1});
            }
            if((d.rvalid>>p)&1) {
                check(d.rready>>p&1,"unexpected stalled read");
                auto &b=q[p].front(); b.beat++; beats[p]++;
                if(!--b.left) q[p].pop_front();
            }
        }
        bool fire=d.valid && d.ready;
        d.clk=1; d.eval(); ++cycle;
        return fire;
    };
    auto run=[&](int op,bool fail=false) {
        d.op=op; d.valid=1;
        unsigned start=cycle;
        while(!tick()) check(cycle-start<15000000,"command timeout");
        d.valid=0;
        check(d.exec_error==fail,"command status");
        return I(d.data);
    };
    auto compare=[&](int base,const Vec &v) {
        for(unsigned i=0;i<v.size();i++) if(I(ram[base+i])!=v[i]) {
            std::cerr<<"op "<<int(d.op)<<" addr "<<base+i<<" expected "<<v[i]
                     <<" got "<<I(ram[base+i])<<"\n";
            throw std::runtime_error("arithmetic mismatch");
        }
    };
    d.rst=1; tick(); tick(); d.rst=0;
    d.length=d.batch_count=2; d.layer=3;
    run(1);
    Vec x(1536),w(1536),h(1536);
    I stats[5]={};
    run(2);
    for(int row=0;row<2;row++) {
        for(int i=0;i<1536;i++) {
            x[i]=sample((7+row)*1536+i); w[i]=sample(i);
        }
        compare(row<<15,x);
        rms(x.data(),w.data(),h.data(),1,1536,2774784,-2450157,stats);
        compare((row<<15)+1536,h);
    }
    d.length=d.batch_count=1;
    ram[1536]=one;
    run(4);
    check(beats[0]==10768 && beats[1]==10768,"K tile traffic");
    Vec k(256),rot(256),pair(256),cosine(256,3*one/4),sine(256,one/2),part(256);
    for(int i=0;i<256;i++) k[i]=one+sample(4608+i);
    compare(4608,k);
    for(int i=0;i<256;i++) pair[i]=(i&64) ? k[i^64] : -k[i^64];
    binary(k.data(),cosine.data(),rot.data(),256,1);
    binary(pair.data(),sine.data(),part.data(),256,1);
    binary(rot.data(),part.data(),rot.data(),256,0);
    run(7); compare(6656,rot);
    for(int i=0;i<512;i++) {
        d.word_index=i;
        if(i>=256) ram[4864+i-256]=sample(i);
        check(run(8)==(i<256 ? rot[i] : sample(i)),"STORE");
    }
    d.length=2; d.step=1; d.head=8;
    Vec query(128),keys(256),values(256),scores(2),scale(2,379625062),prob(2),ctx(128);
    for(int i=0;i<128;i++) ram[5120+8*128+i]=query[i]=sample(i)/4;
    for(int t=0;t<2;t++) for(int i=0;i<512;i++) {
        d.pos=t; d.word_index=i;
        I v=sample(t*5+i)/4;
        if(i>=128 && i<256) keys[t*128+i-128]=v;
        if(i>=384) values[(i-384)*2+t]=v;
        run(9);
        d.cache_valid=1; d.cache_data=v; tick(); d.cache_valid=0;
    }
    dot(query.data(),keys.data(),scores.data(),1,2,128,stats);
    binary(scores.data(),scale.data(),scores.data(),2,1);
    uint8_t visible[]={1,1};
    soft(scores.data(),visible,prob.data(),1,2,0);
    dot(prob.data(),values.data(),ctx.data(),1,128,2,stats);
    run(10); compare(6912+8*128,ctx);
    Vec gate(8960),up(8960),gu(8960);
    for(int i=0;i<8960;i++) {
        ram[9984+i]=gate[i]=sample(i); ram[18944+i]=up[i]=sample(i+4);
    }
    binary(gate.data(),up.data(),gu.data(),8960,2);
    run(16); compare(9984,gu);
    ram[9984]=-one;
    run(17); compare(8448,Vec(1536,-one));
    run(18);
    for(int i=0;i<1536;i++) x[i]=sample(7*1536+i)-one;
    compare(0,x);
    d.layer=27; run(19);
    rms(x.data(),w.data(),h.data(),1,1536,2774784,-2450157,stats);
    compare(1536,h);
    // Exercise every remaining projection, including all 1187 vocab tiles.
    ram[1536]=one;
    run(3); run(6); run(5);
    for(int i=0;i<1536;i++) {
        check(I(ram[3072+i])==one+sample(3072+i),"Q bias");
        if(i<256) check(I(ram[4864+i])==one+sample(4864+i),"V bias");
    }
    ram[6912]=one;
    run(11); compare(8448,Vec(1536,one));
    run(12);
    for(int i=0;i<1536;i++) { x[i]+=one; w[i]=sample(1536+i); }
    compare(0,x); run(13);
    rms(x.data(),w.data(),h.data(),1,1536,2774784,-2450157,stats);
    compare(1536,h);
    ram[1536]=-one;
    run(14); run(15);
    compare(9984,Vec(8960,-one)); compare(18944,Vec(8960,-one));
    unsigned before=beats[0];
    run(20);
    check(beats[0]-before==1187*5384 && beats[1]==beats[0],"vocab traffic");
    for(int i=0;i<151936;i++) {
        d.word_index=i;
        check(run(21)==-one,"logit sequence");
    }
    d.word_index=151935;
    check(run(21)==-one,"MAXIMUM");
    d.token=123; d.valid=1; d.op=22;
    for(int i=0;i<5;i++) check(!tick() && d.emit_valid && d.emit_token==123,"EMIT stall");
    d.emit_ready=1; run(22); run(1);
    check(I(ram[0])==sample(123*1536),"decode embedding");
    inject=true; run(5,true);
    check(q[0].empty() && q[1].empty(),"AXI fault drain");
    d.rst=1; tick(); tick(); d.rst=0; d.rom_error=1;
    run(1,true);
    // The symmetric accumulator excludes INT64_MIN, including an exact sum.
    for(I lhs : {INT64_MAX, -INT64_MAX}) {
        d.rst=1; tick(); tick(); d.rst=0; d.rom_error=0;
        ram[0]=lhs; ram[8448]=lhs>0 ? 1 : -1;
        run(12,true);
        check(I(ram[0])==lhs,"overflow wrote residual");
    }
    ((void(*)())dlsym(lib,"finish"))();
    d.final();
    std::cout<<"PASS r1_exec "<<cycle<<" cycles\n";
}
