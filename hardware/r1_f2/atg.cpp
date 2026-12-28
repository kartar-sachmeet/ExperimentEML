// Drive the 512-bit memory boundary and OCL configuration pulses, no internal taps.
#include "Vr1_f2_atg.h"
#include "../r1_system/memory.hpp"
#include <cstdlib>
int main(int argc,char **argv){
    check(argc==3 || argc==4,"image constants [rom-error|weight-error]");
    std::string root=argv[1], mode=argc==4 ? argv[3] : "";
#ifdef R1_DIRECT32
    std::vector<Image> ports;
    for(unsigned p=0;p<32;p++){
        char name[32];
        snprintf(name,sizeof name,"/port%02u.bin",p);
        ports.emplace_back(root+name);
    }
#ifdef R1_BATCH4
    constexpr unsigned signature=0x4c384434;
#elif defined(R1_BATCH2)
    constexpr unsigned signature=0x4c384433;
#elif defined(R1_LOG8_V2)
    constexpr unsigned signature=0x4c384432;
#elif defined(R1_LOG8)
    constexpr unsigned signature=0x4c384431;
#else
    constexpr unsigned signature=0x44333231;
#endif
#else
#ifdef R1_HBM32
    constexpr unsigned signature=0x48424d32;
#endif
    Image weights[2]={root+"/channel0.bin",root+"/channel1.bin"};
#endif
    Image rom(argv[2]);
#ifdef R1_BATCH4
    // Contexts 0..3 own disjoint 4 GiB KV apertures at 0, 4, 8, 12 GiB.
    constexpr U region=1ull<<32;
    std::vector<unsigned char> kvs[4]={std::vector<unsigned char>(2*28*4096),
                                       std::vector<unsigned char>(2*28*4096),
                                       std::vector<unsigned char>(2*28*4096),
                                       std::vector<unsigned char>(2*28*4096)};
    auto kv_at=[&](U addr,U n){
        U ctx=addr>>32; U x=addr&(region-1);
        check(ctx<4 && x+n<=kvs[ctx].size(),"KV range"); return kvs[ctx].data()+x;
    };
#elif defined(R1_BATCH2)
    // Context 1 owns the KV aperture at 2^33. Neither context may cross it.
    constexpr U region=1ull<<33;
    std::vector<unsigned char> kvs[2]={std::vector<unsigned char>(2*28*4096),
                                       std::vector<unsigned char>(2*28*4096)};
    auto kv_at=[&](U addr,U n){
        auto &m=kvs[addr>=region]; U x=addr%region;
        check(addr<2*region && x+n<=m.size(),"KV range"); return m.data()+x;
    };
#else
    std::vector<unsigned char> kv(2*28*4096);
    auto kv_at=[&](U addr,U n){check(addr+n<=kv.size(),"KV range"); return kv.data()+addr;};
#endif
    Vr1_f2_atg b;
    auto tick=[&](){b.clk=1;b.eval();b.clk=0;b.eval();};
    auto cfg=[&](unsigned offset,bool write=false){
        b.cfg_wr=write;b.cfg_rd=!write;b.cfg_addr=0x500+offset;b.cfg_wdata=1;tick();
        check(b.cfg_ack,"cfg ack");b.cfg_wr=b.cfg_rd=0;return b.cfg_rdata;
    };
#ifdef R1_BATCH2
    // The first eval() sees no clock edge, so one reset tick never resets the
    // design. B=1 survives that because its KV base is 0. Context 1's KV
    // origin (2^33) is latched only from the RESET state.
    b.rst=1;tick();tick();b.rst=0;
#else
    b.rst=1;tick();b.rst=0;
#endif
    check(cfg(28)==0x52313634,"identity");
    cfg(0,true);
    check(cfg(0)==128,"must refuse early launch");
    b.hbm_ready=b.ddr_ready=1;tick();tick();
    cfg(0,true);
    U a=0,wa=0,hbm=0,ddr=0,stores=0;
    U peak=0,parallel=0,accepted=0;
    unsigned remaining=0,wleft=0,ddr_wait=0;
    const unsigned ddr_lat=getenv("R1_ATG_DDR_LATENCY") ? unsigned(strtoul(getenv("R1_ATG_DDR_LATENCY"),nullptr,10)) : 0u;
    bool pending=false,reply=false,injected=false;
#ifdef R1_HBM32
    U where[32]={},received[32]={};
    unsigned left[32]={};
    uint32_t issued=0;
#endif
    for(U t=0;t<600000000;t++){
        b.cfg_rd=1;b.cfg_addr=0x500;
        b.m_arready=!remaining && t%13;
        b.m_awready=!wleft && !reply && t%17;
        b.m_wready=wleft && t%11;
        b.m_bvalid=reply;b.m_bresp=0;
        if(remaining && !pending && !ddr_wait && t%7){
            b.m_rresp=0;b.m_rlast=remaining==1;
            if(a>=1ull<<36){
#ifdef R1_DIRECT32
                check(false,"unexpected shared HBM access");
#else
                auto x=a-(1ull<<36);
                check(x<1ull<<32,"HBM range");
                memcpy(&b.m_rdata[0],weights[x>>31].get(x&0x7fffffff,64),64);
                if(!injected && mode=="weight-error"){b.m_rresp=2;injected=true;}
                hbm++;
#endif
            }else if(a>=1ull<<34){
                auto x=a-(1ull<<34);check(x<rom.size,"ROM range");
                auto n=std::min<U>(rom.size-x,64);memset(&b.m_rdata[0],0,64);
                memcpy(&b.m_rdata[0],rom.get(x,n),n);
                if(!injected && mode=="rom-error"){b.m_rresp=2;injected=true;}
                ddr++;
            }else{
                memcpy(&b.m_rdata[0],kv_at(a,64),64);
            }
            pending=true;
        }
        b.m_rvalid=pending;
#ifdef R1_HBM32
        b.hack=~issued;
        b.hvdata=issued;
#endif
        b.eval();
#ifdef R1_HBM32
        uint32_t done=issued & b.hr, requests=b.hv & b.hack;
        // Capture AR before tick. A registered output may be replaced
        // on the same edge that consumes it.
        U address[32];
        unsigned length[32];
        for(uint32_t mask=requests;mask;mask&=mask-1){
            unsigned p=__builtin_ctz(mask);
            address[p]=b.ha[p];
            length[p]=b.hl[p]+1;
        }
        if(b.m_arvalid) check(b.m_araddr<(1ull<<36),"weights leaked to DDR bridge");
#endif
        unsigned width=__builtin_popcount(b.weight_accept);
        peak=std::max<U>(peak,width);parallel+=width>1;accepted+=width;
        if(ddr_wait) ddr_wait--;
        if(b.m_arvalid && b.m_arready){
            a=b.m_araddr;remaining=b.m_arlen+1;ddr_wait=ddr_lat;
            check(!(a&63) && (a&4095)+64*remaining<=4096,"AR burst");
        }
        if(pending && b.m_rready){remaining--;a+=64;pending=false;}
        if(b.m_awready && b.m_awvalid){
            wa=b.m_awaddr;wleft=b.m_awlen+1;
            check(!(wa&4095) && wleft==64,"AW burst"); kv_at(wa,4096);
        }
        if(b.m_bready && reply)reply=false;
        if(b.m_wready && b.m_wvalid){
            check(b.m_wstrb==~U(0) && b.m_wlast==(wleft==1),"W");
            memcpy(kv_at(wa,64),&b.m_wdata[0],64);wa+=64;stores++;
            if(!--wleft)reply=true;
        }
        tick();
#ifdef R1_HBM32
        for(uint32_t mask=done|requests;mask;mask&=mask-1){
            unsigned p=__builtin_ctz(mask);
            uint32_t bit=1u<<p;
            if(done&bit){
                received[p]++;
#ifdef R1_DIRECT32
                where[p]+=32;
#else
                where[p]+=256;
#endif
                if(!--left[p]){issued&=~bit;continue;}
            }else{
                const U addr=address[p];
                check((addr>>29)==p && !(addr&31) && (addr&4095)+32*length[p]<=4096,"physical AR");
#ifdef R1_DIRECT32
                where[p]=addr&0x1fffffff;
#else
                where[p]=(addr&0x1fffffff)*8+(p%8)*32;
#endif
                left[p]=length[p];issued|=bit;
            }
#ifdef R1_DIRECT32
            memcpy(&b.hd[p][0],ports[p].get(where[p],32),32);
#else
            memcpy(&b.hd[p][0],weights[(p/8)%2].get(where[p],32),32);
#endif
            b.hend=(b.hend&~bit)|(left[p]==1?bit:0u);
            b.he[p]=0;
            if(!injected && mode=="weight-error"){b.he[p]=2;injected=true;}
        }
#endif
        unsigned status=b.cfg_rdata;
        if(t%10000000==0)fprintf(stderr,"cycle %lu HBM %lu constants %lu stores %lu\n",t,hbm,ddr,stores);
        if(status&0x50){
#ifdef R1_HBM32
            check(injected && (status&0x50),"unexpected fault");
#else
            check(injected && (status&0x70)==16,"unexpected fault");
#endif
            printf("PASS %s rejected at %lu\n",mode.c_str(),t);return 0;
        }
        if(status&8){
            if(!(mode.empty() && status==47 && !remaining && !reply && !wleft)){
                fprintf(stderr,"completion status %u remaining %u reply %d wleft %u stores %lu\n",
                        status,remaining,int(reply),wleft,stores);
                fprintf(stderr,"tokens %u %u beats %u",cfg(4),cfg(8),cfg(20));
#ifdef R1_BATCH4
                fprintf(stderr," peers c1=%u %u c2=%u %u c3=%u %u",
                        cfg(40),cfg(44),cfg(48),cfg(52),cfg(56),cfg(60));
#elif defined(R1_BATCH2)
                fprintf(stderr," peer %u %u",cfg(40),cfg(44));
#endif
                fputc('\n',stderr);
            }
            check(mode.empty() && status==47 && !remaining && !reply && !wleft,"completion");
#ifdef R1_LOG8
            unsigned first=cfg(4), second=cfg(8);
            check(first==692 && second==151649,"Log8 tokens");
            printf("Log8 tokens %u %u\n", first,second);
            check(cfg(20)==96672352 && cfg(24)==0 && accepted==96672352,"Log8 traffic");
#ifdef R1_BATCH4
            unsigned c1_first=cfg(40), c1_second=cfg(44);
            unsigned c2_first=cfg(48), c2_second=cfg(52);
            unsigned c3_first=cfg(56), c3_second=cfg(60);
            check(c1_first==92 && c1_second==609,"context 1 tokens");
            check(c2_first==16 && c2_second==8,"context 2 tokens");
            check(c3_first==13 && c3_second==16,"context 3 tokens");
            printf("B4 tokens c0=%u %u c1=%u %u c2=%u %u c3=%u %u\n",
                   first,second,c1_first,c1_second,c2_first,c2_second,c3_first,c3_second);
#elif defined(R1_BATCH2)
            unsigned peer_first=cfg(40), peer_second=cfg(44);
            check(peer_first==92 && peer_second==609,"peer tokens");
            printf("B2 peer tokens %u %u\n",peer_first,peer_second);
#endif
#else
            check(cfg(4)==692 && cfg(8)==151649 && cfg(20)==169027168 && cfg(24)==0,"result");
            check(accepted==169027168,"observed weight delivery");
#endif
#ifdef R1_BATCH4
            check(stores==4*3584,"DDR traffic");
#elif defined(R1_BATCH2)
            check(stores==2*3584,"DDR traffic");
#else
#ifdef R1_ROM_ROPE_CACHE
            check(stores==3584 && ddr==37011,"DDR traffic");
#else
            check(stores==3584 && ddr==237651,"DDR traffic");
#endif
#endif
#ifdef R1_HBM32
#ifdef R1_DIRECT32
            check(peak==32,"32-way delivery");
#endif
            check(!issued && cfg(32)==signature && cfg(36)==0xffffffff,"port coverage");
            for(unsigned p=0;p<32;p++){
                check(received[p]==cfg(64+4*p),"port counter");
                printf("port %u beats %lu\n",p,received[p]);
            }
#endif
            printf("weight_peak %lu parallel_clocks %lu accepted %lu\n",peak,parallel,accepted);
#ifdef R1_LOG8
            printf("Log8 cycles %u constant_lines %lu KV_stores %lu\n",cfg(12),ddr,stores);
#else
            printf("PASS cycles %u tokens 692 151649 HBM_lines %lu constant_lines %lu KV_stores %lu\n",cfg(12),hbm,ddr,stores);
#endif
            return 0;
        }
    }
    throw std::runtime_error("timeout");
}
