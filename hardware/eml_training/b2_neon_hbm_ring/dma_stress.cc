// Concurrent DMA commands, both channel orderings, held payloads and error responses.
#include "dma_model.cc"
#include <array>
#include <algorithm>
#include <cstdint>
#include <iostream>
#include <stdexcept>
using D=cxxrtl_design::p_eml__hbm2__axi__dma;
static void require(bool v,const char* why){if(!v) throw std::runtime_error(why);}
static auto beat(unsigned idx){
    cxxrtl::value<256> v;
    for(unsigned k=0;k<8;++k)v.data[k]=0x6badbeefu^(idx*1009u+k*313u);
    return v;
}
static bool same(const cxxrtl::value<256>&a,const cxxrtl::value<256>&b){
    return std::equal(a.data,a.data+8,b.data);
}
struct Stats {unsigned bursts=0,one=0,early=0,addr_first=0,rstall=0,wstall=0,gaps=0;};
static Stats run(unsigned len,bool inject){
    D d;
    auto settle=[&](){d.p_clk.set(false);d.step();};
    auto edge=[&](){settle();d.p_clk.set(true);d.step();};
    d.p_rst.set(true);edge();d.p_rst.set(false);
    d.p_rd__cmd__valid.set(true);d.p_wr__cmd__valid.set(true);
    d.p_rd__cmd__addr.set(0x100000fe0ull);d.p_wr__cmd__addr.set(0x100010fe0ull);
    d.p_rd__cmd__beats.set(len);d.p_wr__cmd__beats.set(len);edge();
    d.p_rd__cmd__valid.set(false);d.p_wr__cmd__valid.set(false);
    Stats s;unsigned ri=0,wi=0,rleft=0,start=0,wburst=0,bcycle=0,rcmds=0;
    bool rv=false,aw=false,bp=false,dr=false,dw=false,er=false,ew=false;
    bool hold_ar=false,hold_aw=false,hold_w=false,prior_last=false;
    uint64_t old_ar=0,old_al=0,old_aw=0,old_wl=0;
    cxxrtl::value<256> old_data{};
    auto count=[&](unsigned i){return std::min({16u,len-i,128u-(((0xfe0u>>5)+i)%128u)});};
    for(unsigned c=0;c<100000;++c){
        bool early=(s.bursts%2==0);
        bool arready=c%11>4;
        bool awready=!bp&&!aw&&(early?wi>start:c%7>2);
        bool wready=!bp&&(early?!aw?wi==start:c%9>3:aw&&c%13>6);
        if(!rv && rleft && c%7>=3)rv=true;
        bool sr=c%19>=10;
        d.p_m__axi__arready.set(arready);d.p_m__axi__awready.set(awready);d.p_m__axi__wready.set(wready);
        d.p_m__axi__bvalid.set(bp&&c>=bcycle);d.p_m__axi__bresp.set(inject?2u:0u);
        d.p_m__axi__rvalid.set(rv);d.p_m__axi__rlast.set(rleft==1);d.p_m__axi__rdata=beat(ri);
        d.p_m__axi__rresp.set(inject?2u:0u);d.p_rd__stream__ready.set(sr);
        d.p_wr__stream__valid.set(wi<len);d.p_wr__stream__data=beat(wi);settle();
        bool av=d.p_m__axi__arvalid.get<bool>(),wv=d.p_m__axi__wvalid.get<bool>();
        bool avalid=d.p_m__axi__awvalid.get<bool>(),last=d.p_m__axi__wlast.get<bool>();
        uint64_t ra=d.p_m__axi__araddr.get<uint64_t>(),rl=d.p_m__axi__arlen.get<unsigned>();
        uint64_t wa=d.p_m__axi__awaddr.get<uint64_t>(),wl=d.p_m__axi__awlen.get<unsigned>();
        if(hold_ar)require(av&&ra==old_ar&&rl==old_al,"unstable AR");
        if(hold_aw)require(avalid&&wa==old_aw&&wl==old_wl,"unstable AW");
        if(hold_w)require(wv&&last==prior_last&&same(d.p_m__axi__wdata,old_data),"unstable W");
        hold_ar=av&&!arready;old_ar=ra;old_al=rl;
        hold_aw=avalid&&!awready;old_aw=wa;old_wl=wl;
        hold_w=wv&&!wready;prior_last=last;old_data=d.p_m__axi__wdata;
        if(bp&&c>=bcycle&&d.p_m__axi__bready.get<bool>()){bp=false;aw=false;start=wi;++s.bursts;}
        if(av&&arready){require(!rleft&&ra==0x100000fe0ull+32*ri&&rl+1==count(ri),"AR split");rleft=rl+1;++rcmds;}
        if(rv&&d.p_m__axi__rready.get<bool>()){
            require(sr&&d.p_rd__stream__valid.get<bool>()&&same(d.p_rd__stream__data,beat(ri)),"R payload");
            require(d.p_rd__stream__last.get<bool>()==(ri+1==len),"stream LAST");
            --rleft;++ri;rv=false;
        } else if(rv) ++s.rstall;else if(rleft) ++s.gaps;
        if(avalid&&awready){
            require(!aw&&wa==0x100010fe0ull+start*32&&wl+1==count(start),"AW split");
            aw=true;wburst=wl+1;s.one+=wl==0;
            if(wi>start)++s.early;else ++s.addr_first;
        }
        if(wv&&wready){
            require(same(d.p_m__axi__wdata,beat(wi))&&d.p_m__axi__wstrb.get<unsigned>()==UINT32_MAX,"W payload");
            require(last==(wi+1-start==count(start)),"WLAST");++wi;
        } else if(wv) ++s.wstall;
        if(aw && wi-start==wburst && !bp){bp=true;bcycle=c+89;}
        edge();
        dr|=d.p_rd__done.get<bool>();dw|=d.p_wr__done.get<bool>();
        er|=d.p_rd__error.get<bool>();ew|=d.p_wr__error.get<bool>();
        if(dr&&dw){require(ri==len&&wi==len&&start==len&&s.bursts==rcmds,"completion/count");
            require(er==inject&&ew==inject,"AXI error reporting");return s;}
    }
    throw std::runtime_error("DMA timeout");
}
static void malformed_last(bool early){
    D d;
    auto tick=[&](){d.p_clk.set(false);d.step();d.p_clk.set(true);d.step();d.p_clk.set(false);d.step();};
    d.p_rst.set(true);tick();d.p_rst.set(false);
    d.p_rd__cmd__addr.set(uint64_t(0));d.p_rd__cmd__beats.set(2u);d.p_rd__cmd__valid.set(true);
    d.p_m__axi__arready.set(true);d.p_rd__stream__ready.set(true);
    tick();d.p_rd__cmd__valid.set(false);tick();tick();
    d.p_m__axi__rvalid.set(true);d.p_m__axi__rlast.set(early);tick();
    if(!early)tick();
    require(d.p_rd__error.get<bool>(),"missing RLAST error");
    if(!early){
        require(!d.p_rd__stream__valid.get<bool>()&&!d.p_rd__done.get<bool>(),"late RLAST drain");
        d.p_m__axi__rlast.set(true);tick();
    }
    require(d.p_rd__done.get<bool>()&&d.p_rd__cmd__ready.get<bool>(),"malformed burst completion");
}
int main(){
    malformed_last(true);malformed_last(false);
    auto s=run(386,false);run(1,true);
    require(s.one>=2&&s.early&&s.addr_first&&s.gaps&&s.rstall&&s.wstall,"coverage");
    std::cout<<"{\"beats_each_direction\":386,\"bursts\":"<<s.bursts<<",\"singletons\":"<<s.one
      <<",\"w_before_aw\":"<<s.early<<",\"aw_before_w\":"<<s.addr_first<<",\"r_stalls\":"<<s.rstall
      <<",\"w_stalls\":"<<s.wstall<<",\"r_gaps\":"<<s.gaps<<"}\n";
}
