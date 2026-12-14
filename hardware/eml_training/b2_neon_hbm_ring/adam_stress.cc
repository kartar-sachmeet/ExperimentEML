#include "adam_model.cc"
#include <cstdint>
#include <iostream>
int main(){
    cxxrtl_design::p_shift__adam__lane d;
    auto tick=[&](){d.p_clk.set(false);d.step();d.p_clk.set(true);d.step();};
    d.p_rst.set(true);tick();d.p_rst.set(false);
    uint32_t w,m,v,g,b1,b2;
    while(std::cin>>w>>m>>v>>g>>b1>>b2){
        d.p_w.set(w);d.p_m.set(m);d.p_v.set(v);d.p_g.set(g);
        d.p_bc1.set(b1);d.p_bc2.set(b2);d.p_start.set(true);tick();d.p_start.set(false);
        int n=0;
        while(!d.p_done.get<bool>()){tick();if(++n>300)return 2;}
        std::cout<<d.p_wn.get<uint32_t>()<<' '<<d.p_mn.get<uint32_t>()<<' '<<d.p_vn.get<uint32_t>()<<'\n';
    }
}
