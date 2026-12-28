// Compare exactly the same output rows on the existing four readers and direct32.
// Drive each AXI port independently, including a fixed-delay, backpressured case.
#include "Vr1_parallel.h"
#include "../r1_system/memory.hpp"
#include <algorithm>
constexpr unsigned ports=2*BANK_COUNT;
constexpr bool direct=ports==32;
struct Request { U addr, due; unsigned left, id; };
struct Job { U base; unsigned depth, rows; };
int main(int argc,char** argv){
    check(argc==3,"image directory and output file");
    std::vector<Image> images;
    for(unsigned p=0;p<(direct?32:2);p++){
        char name[32];
        snprintf(name,sizeof name,direct?"/port%02u.bin":"/channel%u.bin",p);
        images.emplace_back(std::string(argv[1])+name);
    }
    FILE* out=fopen(argv[2],"wb");
    check(out,"output");
    Vr1_parallel b;
    auto tick=[&](){b.clk=1;b.eval();b.clk=0;b.eval();};
    b.rst=1;b.start=b.act_valid=b.arready=b.rvalid=0;
    tick();tick();b.rst=0;tick();
#ifdef R1_FULL_PROJECTIONS
    for(auto job:{Job{0,1536,1536},Job{4824064,1536,8960},Job{28944384,8960,1536}}){
#else
    // Q (two waves), K, last vocabulary wave, down projection.
    for(auto job:{Job{0,1536,1024},Job{2067456,1536,256},
                  Job{1147711488ull+296*16*43072,1536,384},Job{28944384,8960,512}}){
#endif
        const U stride=32*(2+7*job.depth/8);
#ifdef R1_LOG8
        const U group=32*(2+job.depth/2);
#else
        const U group=stride;
#endif
        for(unsigned stall:{0u,1u}){
            b.wide=job.depth==8960;
            b.act_tag=job.rows;
            b.act_valid=1;
            for(unsigned j=0;j<job.depth;j++){
                b.act=(U(j%3==0)<<32)|uint32_t(int(j%23)*5000-90000);
                b.eval();check(b.act_ready,"preload");tick();
            }
            b.act_valid=0;
            U t=0,beats=0,all=0,delivered[ports]={};
            unsigned peak=0;
            for(unsigned first=0;first<job.rows;first+=direct?512:128){
                unsigned rows=std::min(job.rows-first,direct?512u:128u);
                U base=job.base+first/32*stride;
                b.base[0]=b.base[1]=base;b.start=1;b.reuse=first!=0;
#ifdef R1_DIRECT32
                b.groups=rows/32;
#endif
                unsigned got=0,held=0;
                std::deque<Request> q[ports];
                U next[ports],limit[ports];
                for(unsigned j=0;j<ports;j++){
                    next[j]=direct?((U(j)<<29)+(base>>3)):base+j/2*2*group;
                    limit[j]=next[j]+(direct?(j/2<rows/32?group:0):2*group);
                }
                while(true){
                    check(++t<200000,"timeout");
                    b.out_ready=!stall || t%5>1;
                    b.arready=b.rvalid=b.rlast=0;
                    for(unsigned p=0;p<ports;p++){
                        unsigned bit=1u<<p;
                        if(!stall || (p+t)%7) b.arready|=bit;
                        if(q[p].empty())continue;
                        auto &r=q[p].front();
                        if(r.due>t || (stall && !(bit&held) && (t+3*p)%11<3))continue;
                        b.rid[p]=r.id;b.rresp[p]=0;b.rvalid|=bit;
                        if(r.left==1)b.rlast|=bit;
                        memcpy(&b.rdata[p][0],images[direct?p:p%2].get(direct?r.addr&0x1fffffff:r.addr,32),32);
                    }
                    b.eval();check(!b.fault,"bank fault");
                    if(b.done)break;
                    held=b.rvalid&~b.rready;
                    unsigned accepted=b.rvalid&b.rready;
                    unsigned n=__builtin_popcount(accepted);
                    peak=std::max(peak,n);all+=n==ports;beats+=n;
                    for(unsigned p=0;p<ports;p++){
                        if(accepted>>p&1){
                            delivered[p]++;
                            auto &r=q[p].front();r.addr+=32;
                            if(!--r.left)q[p].pop_front();
                        }
                        if((b.arvalid&b.arready)>>p&1){
                            unsigned len=b.arlen[p]+1;
                            check(b.araddr[p]==next[p] && b.arsize[p]==5 && b.arburst[p]==1
                                && len<=16 && (next[p]&4095)+32*len<=4096,"address");
                            q[p].push_back({next[p],t+(stall?32:1),len,b.arid[p]});
                            next[p]+=len*32;check(next[p]<=limit[p],"inactive port or overread");
                        }
                    }
                    if(b.out_valid && b.out_ready){
                        check(b.out_row==got++,"ordered drain");
                        check(fwrite(&b.out_data,8,1,out)==1,"write");
                    }
                    tick();b.start=0;
                }
                check(got==rows,"row count");
                for(unsigned p=0;p<ports;p++)check(q[p].empty() && next[p]==limit[p],"drain");
                tick();
            }
            check(beats==job.rows/32*group/16,"traffic");
            if(!stall)check(peak==(direct?std::min(32u,job.rows/16):4u),"peak");
            printf("ports %u depth %u rows %u stalls %u clocks %lu beats %lu peak %u full %lu\n",
                ports,job.depth,job.rows,stall,t,beats,peak,all);
        }
    }
    return fclose(out);
}
