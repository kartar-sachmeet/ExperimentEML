// Two-cycle scratchpad and stalled, aligned history responder.
#include "Vr1_shared_attention.h"
#include <fstream>
#include <iostream>
#include <random>
#include <stdexcept>
#include <vector>
using I=int64_t;
using Vec=std::vector<I>;
static void check(bool ok,const char *why) {
    if(!ok) throw std::runtime_error(why);
}
extern "C" void init_rom(const uint64_t*,const uint64_t*,int);
extern "C" I binary_op(const I*,const I*,I*,int,int);
extern "C" void dot(const I*,const I*,I*,int,int,int,I*);
extern "C" I softmax(const I*,const uint8_t*,I*,int,int,int);
int main(int argc,char **) {
    uint64_t exp_rom[512],log_rom[512];
    std::ifstream e("hardware/qwen_fixed/exp.hex"),l("hardware/qwen_fixed/log.hex");
    for(int j=0;j<512;j++)
        check((e>>std::hex>>exp_rom[j]) && (l>>std::hex>>log_rom[j]),"ROM");
    init_rom(exp_rom,log_rom,2);
    Vr1_shared_attention d;
    auto tick=[&](){ d.clk=1; d.eval(); d.clk=0; d.eval(); };
    d.rst=1; tick(); d.rst=0;
    d.query_base=5120; d.context_base=6912; d.cache_base=32768;
    std::mt19937 gen(314159);
    for(int n:{1,2,3,8,17,64,129,4096}) {
        if(n==4096 && argc<2) continue;
        int group=n%2, off=group*768;
        Vec q(768),k(n*128),v(n*128),scores(n*6),scale(n*6,379625062),
            p(n*6),ctx(768),ram(33280);
        auto sample=[&]() { return (I(gen()%101)-50)*I(137777777); };
        for(int j=0;j<768;j++) ram[5120+off+j]=q[j]=j<128 ? 0 : sample();
        for(int t=0;t<n;t++) for(int j=0;j<128;j++) {
            I key=k[t*128+j]=n==3 ? q[j+128]*(t-1)*4 : sample();
            I val=v[j*n+t]=j==7 ? 0 : sample()*(I(1)<<(j%16));
            if(t==n-1) {
                ram[32768+group*128+j]=key;
                ram[33024+group*128+j]=val;
            }
        }
        I stats[8]={};
        std::vector<uint8_t> visible(n*6,1);
        dot(q.data(),k.data(),scores.data(),6,n,128,stats);
        check(!stats[0],"QK fault");
        check(!binary_op(scores.data(),scale.data(),scores.data(),6*n,1),"scale");
        check(!softmax(scores.data(),visible.data(),p.data(),6,n,0),"softmax");
        dot(p.data(),v.data(),ctx.data(),6,128,n,stats);
        check(!stats[0],"reference fault");
        d.upper=group; d.pos=n-1; d.start=1; tick(); d.start=0;
        int cycles=0,reads=0,writes=0,prev=0;
        std::vector<bool> seen(n*64),written(768);
        while(!d.done) {
            check(!d.fault && ++cycles<10000+2000*n,"fault or timeout");
            d.hist_ready=cycles%5!=1 && cycles%7!=2;
            if(d.request) {
                int t=d.position,c=d.channel,j=c&127;
                check(t<n-1 && ((c>>7)&1)==group && !(j&3),"history address");
                int id=t*64+(c>>8)*32+j/4;
                if(d.hist_ready) {
                    check(!seen[id],"repeat read"); seen[id]=true; ++reads;
                }
                for(int a=0;a<4;a++) {
                    uint64_t x=c>=256 ? v[(j+a)*n+t] : k[t*128+j+a];
                    d.hist_line[2*a]=x; d.hist_line[2*a+1]=x>>32;
                }
            }
            if(d.we) {
                int j=d.wr-6912-off;
                check(j>=0 && j<768 && !written[j],"write address");
                written[j]=true; ++writes;
                if(I(d.wd)!=ctx[j]) {
                    std::cerr<<"n="<<n<<" index="<<j<<" actual="<<I(d.wd)<<" expected="<<ctx[j]<<"\n";
                    throw std::runtime_error("context mismatch");
                }
            }
            int addr=d.rd;
            tick(); d.mem=ram.at(prev); prev=addr;
        }
        check(reads==64*(n-1) && writes==768,"coverage");
        std::cout<<"n="<<n<<" cycles="<<cycles<<" reads="<<reads<<" PASS\n";
        tick();
    }
    d.pos=1; d.start=1; tick(); d.start=0;
    for(int c=0;c<1000 && !d.request;c++) tick();
    check(d.request,"missing history request");
    d.hist_ready=0; d.hist_fault=1; tick(); d.hist_fault=0; tick();
    check(d.fault && !d.request && !d.done,"sticky history fault");
    d.rst=1; tick();
    check(!d.fault && !d.request,"reset");
}
