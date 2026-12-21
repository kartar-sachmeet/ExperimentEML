// Test only. Seed the operands of one attention command, bypassing prefill.
#include "Vr1_system.h"
#include "Vr1_system___024root.h"
#include <cstring>
#include <iostream>
#include <stdexcept>
#include <vector>
using U=uint64_t;
void check(bool ok,const char* err){if(!ok)throw std::runtime_error(err);}
int main(int argc,char** argv){
    check(argc==3 || argc==4,"length, mode and optional all-head read count");
    unsigned n=std::stoul(argv[1]),mode=std::stoul(argv[2]);
    check(n>=2 && n<=131072,"length");
    bool all=argc==4;
    Vr1_system d;
    auto& r=*d.rootp;
    auto& ram=r.r1_system__DOT__engine__DOT__ram;
    auto tick=[&](){d.clk=1;d.eval();d.clk=0;d.eval();};
    d.rst=1;tick();tick();d.rst=0;
    d.base=1ull<<31;d.prompt=1;d.decisions=1;d.start=1;tick();d.start=0;
    d.layer=27;d.op=10;d.step=1;d.batch_count=1;
    r.r1_system__DOT__controller__DOT__pos=n-1;
    r.r1_system__DOT__controller__DOT__length=n;
    // Direct injection bypasses the preceding FETCH cycle, including its combinational row offset.
    r.r1_system__DOT__engine__DOT__first_pos=n-1;
    r.r1_system__DOT__controller__DOT__head=all?0:11;
    auto sample=[](U i){return (int64_t((i*173+17)%401)-200)*int64_t(12345678);};
    for(unsigned h=0;h<12;h++)
        for(unsigned j=0;j<128;j++)ram[5120+h*128+j]=sample(j+99+137*(11-h));
    for(unsigned j=0;j<512;j++)ram[32768+j]=sample((n-1)*512+j);
    U pending=0,reads=0;bool jumped=false;
    for(unsigned t=0;t<200000000;t++){
        d.kv_arready=!pending && t%5!=0;
        d.kv_rvalid=pending && t%7!=0;
        d.kv_rlast=1;d.kv_rid=0;d.kv_rresp=mode==2?2:0;
        if(pending){
            U word=(pending-(1ull<<31))/8;
            U row=word/512;
            check(row%28==27 && row/28<n-1,"history address");
            for(unsigned i=0;i<4;i++){
                U v=sample(row/28*512+word%512+i);
                memcpy(&d.kv_rdata[i*2],&v,8);
            }
        }
        d.eval();
        if(mode==1 && !jumped && d.debug_state!=0){
            r.r1_system__DOT__engine__DOT__idx=n-2;
            jumped=true;
        }
        if(d.kv_arvalid && d.kv_arready){
            check(!pending && !d.kv_arlen && d.kv_arsize==5,"single beat");
            pending=d.kv_araddr;reads++;
            if(mode==1){
                check(pending==(1ull<<31)+((U(n-2)*28+27)<<12)+1024,"high address");
                std::cerr<<"high address "<<pending<<" OK\n";return 0;
            }
        }
        if(d.kv_rvalid && d.kv_rready)pending=0;
        if(d.fault){check(mode==2 && reads==1,"fault");std::cerr<<"read error rejected\n";return 0;}
        if(d.op==11){
            check(!mode && reads==(all?std::stoull(argv[3]):320ull*(n-1)),"read coverage");
            std::cerr<<"length "<<n<<" cycles "<<t<<" reads "<<reads<<"\n";
            for(unsigned j=all?0:11*128;j<12*128;j++) std::cout<<int64_t(ram[6912+j])<<"\n";
            return 0;
        }
        tick();
    }
    throw std::runtime_error("timeout");
}
