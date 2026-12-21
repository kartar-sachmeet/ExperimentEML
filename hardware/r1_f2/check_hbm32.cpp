// Independent scoreboard. Reconstruct each source word from the physical
// address and port, without consulting the DUT's reader selection.
#include "Vr1_hbm32.h"
#include <algorithm>
#include <cassert>
#include <cstdio>
#include <random>

int main() {
    Vr1_hbm32 b;
    std::mt19937 rng(20261218);
    auto tick=[&](){b.clk=1;b.eval();b.clk=0;b.eval();};
    auto reset=[&](){
        b.arvalid=b.rready=b.hvdata=b.hack=b.hend=0;
        b.rst=1; tick(); b.rst=0; b.eval();
        assert(!b.h_fault && !b.hv);
    };
    reset();
    unsigned peak=0, cases=0, delivered[32]={}, n[32]={}, word[32]={};
    uint32_t waiting=0;
    uint64_t held_addr[32]={};
    unsigned held_len[32]={};
    // All possible nonempty 32-byte windows within a 4 KiB page.
    for(int first=127;first>=0;--first) for(int size=128-first;size>0;--size) {
        unsigned page[4], progress[4]={}, active=4;
        for(int g=0;g<4;g++){
            page[g]=(rng()&0x7ffff)*128;
            b.hbm_addr[g]=(uint64_t(g%2)<<31)+32ull*(page[g]+first);
            b.arid[g]=rng()%8; b.arlen[g]=size-1;
        }
        assert(b.arready==15);
        b.arvalid=15; tick(); b.arvalid=0;
        for(int cycle=0;active && cycle<2000;cycle++) {
            b.rready=rng()&15; b.hack=rng();
            for(unsigned p=0;p<32;p++){
                uint32_t bit=1u<<p;
                if(n[p] && !(b.hvdata&bit) && rng()%4){
                    b.hvdata|=bit;
                    if(n[p]==1) b.hend|=bit; else b.hend&=~bit;
                    for(int i=0;i<8;i++) b.hd[p][i]=word[p]*8+i;
                }
            }
            b.eval();
            assert(!b.h_fault);
            for(int g=0;g<4;g++) if(b.rvalid>>g&1){
                assert(b.rid[g]==b.arid[g] && b.rresp[g]==0);
                assert(((b.rlast>>g)&1)==(progress[g]+1==unsigned(size)));
                for(int i=0;i<8;i++)
                    assert(b.rdata[g][i]==8*(page[g]+first+progress[g])+i);
                if((b.rready>>g&1) && ++progress[g]==unsigned(size)) active--;
            }
            unsigned in_flight=0;
            for(unsigned p=0;p<32;p++){
                uint32_t bit=1u<<p;
                if(waiting&bit) assert((b.hv&bit) && b.ha[p]==held_addr[p] && b.hl[p]==held_len[p]);
                held_addr[p]=b.ha[p];held_len[p]=b.hl[p];
                if(b.hv&b.hack&bit){
                    assert(!n[p] && (b.ha[p]>>29)==p && !(b.ha[p]&31));
                    n[p]=b.hl[p]+1;
                    assert((b.ha[p]&4095)+32*n[p]<=4096);
                    word[p]=((b.ha[p]&0x1fffffff)>>5)*8+p%8;
                }
                in_flight+=n[p]!=0;
                if(b.hr&b.hvdata&bit){
                    assert(n[p]); n[p]--; word[p]+=8; delivered[p]++;
                }
            }
            peak=std::max(peak,in_flight);
            waiting=b.hv&~b.hack;
            uint32_t consumed=b.hr&b.hvdata;
            tick(); b.hvdata&=~consumed;
        }
        assert(!active && !waiting && !b.hvdata && !b.h_fault);
        for(int p=0;p<32;p++) assert(!n[p] && delivered[p]==b.beats[p]);
        cases++;
    }
    assert(peak==32);
    for(int fault=0;fault<6;fault++){
        reset();
        b.hbm_addr[0]=fault==0?1:fault==1?4064:fault==2?1ull<<31:0;
        b.arlen[0]=fault==4?8:1; b.arvalid=1; tick(); b.arvalid=0;
        if(fault>=3){
            b.hack=255;tick();
            b.hvdata=1; b.hend=fault!=3; b.he[0]=fault==5?2:0;
            b.rready=1;tick();
        } else assert(!b.hv);
        assert(b.h_fault); tick(); assert(b.h_fault);
    }
    printf("PASS windows=%u readers=4 peak_in_flight=%u faults=6\n",cases,peak);
}
