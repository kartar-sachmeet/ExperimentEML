// Run the same real 128-row tiles with synthetic signed activations.
#include "Vr1_parallel.h"
#include "../r1_system/memory.hpp"
constexpr unsigned ports=2*BANK_COUNT;
int main(int argc,char **argv){
    check(argc==3,"image and result path");
    std::string folder=argv[1];
    Image w[2]={folder+"/channel0.bin",folder+"/channel1.bin"};
    FILE* file=fopen(argv[2],"wb");check(file,"result");
    Vr1_parallel b;
    auto tick=[&](){ b.clk=1;b.eval();b.clk=0;b.eval(); };
    for(unsigned depth:{1536u,8960u}) for(unsigned mode=0;mode<3;mode++){
        U base=depth==1536?0:28944384;
        U size=4*(2+depth*7/8)*32;
        b.base[0]=b.base[1]=base;b.wide=depth==8960;
        b.start=0;b.reuse=0;b.rst=1;b.act_valid=0;b.act_tag=12;
        b.rvalid=0;b.rlast=0;b.arready=(1<<ports)-1;b.out_ready=1;
        tick();tick();b.rst=0;b.act_valid=1;
        for(unsigned j=0;j<depth;j++){
            b.act=(U(j%3==0)<<32)|uint32_t(int(j%23)*5000-90000);
            check(b.act_ready,"preload");tick();
        }
        b.act_valid=0;
        for(int warm=0;warm<2;warm++){
            std::deque<Burst> pending[ports];
            b.reuse=warm;b.start=1;
            U next[ports],beats=0,rows=0,held=0,cycles=0;
            for(unsigned j=0;j<ports;j++)next[j]=base+(j/2)*(size/BANK_COUNT);
            while(true){
                check(++cycles<300000,"watchdog");
                b.out_ready=mode!=2 || cycles%11==0;
                b.arready=mode==2 && cycles%7==0?0:(1<<ports)-1;
                b.rvalid=0;b.rlast=0;
                for(unsigned j=0;j<ports;j++){
                    if(pending[j].empty())continue;
                    if(!(held>>j&1)){
                        if(mode==1 && cycles%BANK_COUNT!=j/2)continue;
                        if(mode==2 && (cycles+j)%5<2)continue;
                    }
                    auto& r=pending[j].front();
                    b.rvalid|=1<<j;b.rlast|=(r.left==1)<<j;b.rid[j]=r.id;b.rresp[j]=0;
                    memcpy(&b.rdata[j][0],w[j%2].get(r.addr,32),32);
                }
                b.eval();check(!b.fault,"bank fault");
                if(b.done)break;
                held=b.rvalid & ~b.rready;
                for(unsigned j=0;j<ports;j++){
                    if((b.rvalid & b.rready)>>j&1){
                        auto& r=pending[j].front();beats++;r.addr+=32;
                        if(!--r.left)pending[j].pop_front();
                    }
                    if((b.arvalid & b.arready)>>j&1){
                        unsigned len=b.arlen[j]+1u;
                        check(b.araddr[j]==next[j] && b.arsize[j]==5 && b.arburst[j]==1,"burst");
                        pending[j].push_back({next[j],len,b.arid[j]});next[j]+=len*32;
                    }
                }
                if(b.out_valid && b.out_ready){
                    check(b.out_row==rows++,"ordering");
                    check(fwrite(&b.out_data,8,1,file)==1,"write");
                }
                tick();b.start=0;
            }
            check(rows==128 && beats==size/16,"coverage");
            for(unsigned j=0;j<ports;j++)check(pending[j].empty() && next[j]==base+(1+j/2)*(size/BANK_COUNT),"partition");
            printf("%u %u %u %d %lu %lu\n",BANK_COUNT,depth,mode,warm,cycles,beats);
            tick();
        }
        b.base[0]=(1ull<<34)-32;b.start=1;tick();check(b.fault && !b.arvalid,"address overflow");
    }
    return fclose(file);
}
