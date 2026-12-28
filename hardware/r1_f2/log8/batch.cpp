// Matched B=1/2/4 single-bank replay. Both ports share one address sequence.
// Distinct peaks and byte codes exercise per-context activation storage.
// BATCH>1 builds also skew each extra context's preload valid.
#include "Vhbm_bank.h"
#include "../../r1_system/memory.hpp"
#include <array>
extern "C" void project_bytes(const uint8_t*,const uint8_t*,int*,int,int,int,int);
#ifdef R1_LOG8_BATCH
constexpr int B=BATCH;
static_assert(B==2 || B==4);
#else
constexpr int B=1;
#endif

int main(int argc,char** argv) {
    Vhbm_bank b;
    auto tick=[&](){ b.clk=1; b.eval(); b.clk=0; b.eval(); };
    b.rst=1; b.quad=b.start=b.reuse=b.act_valid=b.rvalid=b.arready=0;
    b.base[0]=b.base[1]=b.act_tag=0;
    tick(); tick(); b.rst=0;
#ifdef R1_LOG8_BATCH
    if(argc==2 && std::string(argv[1])=="reject"){
        // Each extra context in turn stops one value short. Start must fault.
        for(int c=1;c<B;c++){
            b.rst=1; tick(); b.rst=0; b.wide=0;
            for(unsigned i=0;i<1536;i++){
                b.act_valid=1; b.act=0;
                b.extra_valid=((1u<<(B-1))-1) & ~(i==1535 ? 1u<<(c-1) : 0u);
                for(int k=0;k<B-1;k++) b.extra_act[k]=0;
                b.eval(); check(b.act_ready && (b.extra_ready&b.extra_valid)==b.extra_valid,"preload");
                tick();
            }
            b.act_valid=b.extra_valid=0; b.start=1; tick(); b.start=0; b.eval();
            check(b.fault && !b.busy,"short context accepted");
            printf("batch %d context %d short preload rejected\n",B,c);
        }
        return 0;
    }
#endif
    check(argc==1,"usage: Vhbm_bank [reject]");
    for(unsigned depth:{1536u,8960u}) {
        std::vector<uint8_t> w(depth*32), x(depth*B);
        int dots[B][32];
        unsigned rng=42;
        for(auto &v:w) {rng=1664525*rng+1013904223; v=rng>>24;}
        b.wide=depth==8960;
        std::vector<U> acts(depth*B);
        for(unsigned i=0;i<depth;i++){
            for(int c=0;c<B;c++){
                unsigned delta=(i*(c+3)+c)%127;
                bool zero=i%29==28, sign=(i+c)%3==0;
                x[c*depth+i]=(sign<<7)|(zero?0:delta+1);
                acts[c*depth+i]=(U(zero)<<33)|(U(sign)<<32)|uint32_t((c<<18)-(delta<<15));
            }
        }
        // Context 0 streams one value per clock. Context c idles one clock in c+2.
        unsigned next[B]={};
        for(unsigned t=0;;t++){
            bool loaded=true;
            for(int c=0;c<B;c++) loaded&=next[c]==depth;
            if(loaded) break;
            check(t<2*depth,"preload timeout");
            b.act_valid=next[0]<depth;
            if(b.act_valid) b.act=acts[next[0]];
#ifdef R1_LOG8_BATCH
            unsigned offered=0;
            for(int c=1;c<B;c++) if(next[c]<depth && (t+c)%(c+2)){
                offered|=1u<<(c-1); b.extra_act[c-1]=acts[c*depth+next[c]];
            }
            b.extra_valid=offered;
#endif
            b.eval();
            if(b.act_valid){check(b.act_ready,"preload"); next[0]++;}
#ifdef R1_LOG8_BATCH
            for(int c=1;c<B;c++) if(offered>>(c-1)&1){
                check(b.extra_ready>>(c-1)&1,"extra preload"); next[c]++;
            }
#endif
            tick();
        }
        project_bytes(x.data(),w.data(),dots[0],B,32,depth,1);
        b.act_valid=0;
#ifdef R1_LOG8_BATCH
        b.extra_valid=0;
#endif
        for(unsigned stall:{0u,1u}){
            b.reuse=stall; b.start=1;
            std::deque<Burst> q[2];
            U next[2]={},beats=0,issues=0,rows=0,t=0,held=0;
            while(true){
                check(++t<30000,"timeout");
                b.arready=b.rvalid=b.rlast=0;
                b.out_ready=!stall || t%5>1;
                for(int p=0;p<2;p++){
                    unsigned bit=1<<p;
                    if(!stall || (t+p)%7)b.arready|=bit;
                    if(q[p].empty() || (stall && !(held&bit) && (t+p*3)%11<3))continue;
                    auto &r=q[p].front();
                    b.rvalid|=bit; b.rid[p]=r.id; b.rresp[p]=0;
                    if(r.left==1)b.rlast|=bit;
                    unsigned word=r.addr/32;
                    uint8_t data[32]={}; // two headers with zero log scale
                    if(word>=2)for(int j=0;j<32;j++)data[j]=w[j*depth+2*(word-2)+p];
                    memcpy(&b.rdata[p][0],data,32);
                }
                b.eval(); check(!b.fault,"bank fault");
                if(b.done)break;
                held=b.rvalid&~b.rready;
                for(int p=0;p<2;p++){
                    if((b.rvalid&b.rready)>>p&1){
                        auto &r=q[p].front(); r.addr+=32; beats++;
                        if(!--r.left)q[p].pop_front();
                    }
                    if((b.arvalid&b.arready)>>p&1){
                        unsigned n=b.arlen[p]+1;
                        check(b.araddr[p]==next[p] && n<=16,"burst");
                        q[p].push_back({next[p],n,b.arid[p]}); next[p]+=32*n;
                        check(next[p]<=32*(depth/2+2),"range");
                    }
                }
                issues+=b.issue;
                if(b.out_valid && b.out_ready){
                    check(b.out_row==rows && rows<32,"row order");
                    for(int c=0;c<B;c++){
                        U got=b.out_data;
#ifdef R1_LOG8_BATCH
                        if(c)got=b.extra_data[c-1];
#endif
                        check(got==(U(dots[c][rows])<<(18+c)),"Q14 mismatch");
                    }
                    rows++;
                }
                tick(); b.start=0;
            }
            check(rows==32 && issues==depth/2 && beats==depth+4 &&
                  q[0].empty() && q[1].empty(),"retirement");
            printf("batch %d depth %u stalls %u clocks %lu beats %lu issues %lu dots %lu\n",
                   B,depth,stall,t,beats,issues,rows*B);
            tick();
        }
    }
}
