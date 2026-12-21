// Feed the existing B1 optimizer directly at its scalar word interface.
#include "Vchampion_adamw_unit.h"
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <stdexcept>
int main(int argc,char** argv){
    if(argc!=2) return 2;
    Vchampion_adamw_unit d;
    auto tick=[&](){d.clk=0;d.eval();d.clk=1;d.eval();};
    d.reset=1;tick();d.reset=0;
    d.lr_shift=10;d.wd_shift=17;d.step_index=std::stoul(argv[1]);
    uint32_t v[4];
    while(fread(v,sizeof(v),1,stdin)==1){
        d.w=v[0];d.g=v[1];d.m=v[2];d.v=v[3];d.start=1;tick();d.start=0;
        unsigned cycles=1;
        while(!d.done){tick();if(++cycles>32)throw std::runtime_error("optimizer timeout");}
        uint32_t out[]={d.wn,d.mn,d.vn,cycles};
        if(fwrite(out,sizeof(out),1,stdout)!=1) return 3;
    }
    return ferror(stdin)?4:0;
}
