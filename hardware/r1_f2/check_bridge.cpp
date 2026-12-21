// Exhaust all narrow offsets and lengths within a page, including backpressure.
#include "Vr1_f2_read.h"
#include <stdexcept>
static void require(bool ok) { if(!ok) throw std::runtime_error("read bridge"); }
int main(){
    Vr1_f2_read b;
    auto tick=[&](){b.clk=1;b.eval();b.clk=0;b.eval();};
    b.rst=1;tick();b.rst=0;
    unsigned owner=0,cases=0;
    auto request=[&](unsigned offset,unsigned n){
        // All ports request service, so each must win in turn.
        b.req=63;b.m_arready=0;b.m_rvalid=0;
        b.len[owner]=n-1;b.addr[owner]=(1ull<<36)+offset*32;b.id[owner]=owner+1;
        b.eval();require(b.grant==(1u<<owner));tick();
        b.req=0;
        for(int j=0;j<3;j++){
            require(b.m_arvalid && b.m_araddr==((1ull<<36)+64*(offset/2)));
            require(b.m_arlen==(n-1+offset%2)/2);
            tick();
        }
        b.m_arready=1;tick();require(!b.m_arvalid);
    };
    auto test=[&](unsigned offset,unsigned n){
        request(offset,n);
        unsigned first=offset/2, final=(offset+n-1)/2;
        for(unsigned i=0;i<n;i++){
            unsigned half=offset+i, beat=half/2;
            if(i==0 || half%2==0){
                b.m_rvalid=0;tick();require(!b.valid);
                for(unsigned k=0;k<16;k++)b.m_rdata[k]=beat*16+k;
                b.m_rlast=beat==final;
                b.m_rresp=(beat==first && n%7==0)?2:0;
                b.m_rvalid=1;
            }
            unsigned words=1;
#ifdef R1_BUFFERED
            if(owner<4 && !(half%2) && i+1<n) words=2;
#endif
            for(unsigned stall=0;stall<2;stall++){
                b.ready=stall?63:0;b.eval();
                require(b.valid==(1u<<owner) && b.tag==owner+1);
#ifdef R1_BUFFERED
                require(b.pair_line==(words==2));
#endif
                require(b.last==(i+words==n) && b.response==b.m_rresp);
                require(b.m_rready==bool(stall && (words==2 || half%2 || i+1==n)));
                for(unsigned k=0;k<((owner==5 || words==2)?16u:8u);k++)
                    require(b.data[k]==half*8+k);
                tick();
            }
            i+=words-1;
        }
        require(!b.protocol_fault);
        owner=(owner+1)%6;cases++;
    };
    for(unsigned o=0;o<128;o++)for(unsigned n=1;n<=128-o;n++){
        if(owner==5)test(0,1);
        test(o,n);
    }
    request(0,1);b.m_rvalid=1;b.m_rlast=0;b.m_rresp=0;b.eval();
    require(b.last && b.response==2);tick();
    require(b.protocol_fault && b.m_rready && !b.valid);
    b.m_rlast=1;tick();
    b.rst=1;tick();b.rst=0;owner=0;
    request(1,4);b.m_rvalid=1;b.m_rlast=1;b.eval();
    require(b.last && b.response==2);tick();require(b.protocol_fault);
    printf("PASS %u requests plus early and late RLAST faults\n",cases);
}
