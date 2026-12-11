#define main exp23_main
#include "exp23.c"
#undef main
#include "Vargon_arty.h"
#include <array>
#include <cstring>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <vector>

// One serial frame on the board pins, including every start/stop bit.
struct Link {
    Vargon_arty dut;
    int cycles=0;
    void tick(int clocks) {
        while(clocks--) { dut.clk=0; dut.eval(); dut.clk=1; dut.eval(); ++cycles; }
    }
    void write(uint8_t value) {
        dut.rx=0; tick(100);
        for(int bit=0;bit<8;bit++) { dut.rx=(value>>bit)&1; tick(100); }
        dut.rx=1; tick(100);
    }
    uint8_t read() {
        int timeout=10000;
        while(dut.tx && timeout>0) { tick(1); --timeout; }
        if(timeout==0) throw std::runtime_error("board response timed out");
        tick(150); uint8_t value=0;
        for(int bit=0;bit<8;bit++) { value|=dut.tx<<bit; tick(100); }
        if(!dut.tx) throw std::runtime_error("invalid stop bit");
        tick(49);
        return value;
    }
};
int main(int argc,char** argv) {
    if(argc!=2) return 2;
    const std::string dir=argv[1];
    constexpr int N=108,D=3*N;
    constexpr double scale=1073741824.;
    lj_ctx_t ctx{};
    ctx.n_atoms=N; ctx.L=cbrt(N/.8442); ctx.inv_L=1/ctx.L;
    ctx.ron2=4; ctx.rc2=6.25; ctx.inv_span=1/2.25;
    std::array<double,D> q{},p{},g{};
    init_fcc_and_equilibrate(q.data(),p.data(),g.data(),&ctx,.85);
    for(int i=0;i<350;i++) eml_symplectic_step(q.data(),p.data(),g.data(),D,10./700,1.,lj_grad_v,&ctx,&BASE_PEFRL);
    lj_grad_v(q.data(),g.data(),D,&ctx);
    std::vector<uint8_t> request{0xa7},response;
    auto append=[&](double v) {
        uint64_t word=std::llround(v*scale);
        for(int i=0;i<6;i++) request.push_back((word>>(8*i))&255);
    };
    append(ctx.L);
    for(double v:q) append(v-ctx.L*std::floor(v/ctx.L));
    Link link; link.dut.rx=1; link.dut.reset_btn=1; link.tick(8); link.dut.reset_btn=0; link.tick(8);
    const int start=link.cycles;
    for(auto b:request) link.write(b);
    response.push_back(link.read());
    if(response.front()!=0) throw std::runtime_error("invalid argon snapshot");
    double err2=0,norm2=0,energy=0;
    for(int k=0;k<=D;k++) {
        uint64_t word=0;
        for(int i=0;i<8;i++) { uint8_t b=link.read(); response.push_back(b); word|=uint64_t(b)<<(8*i); }
        int64_t signed_word; std::memcpy(&signed_word,&word,8);
        const double val=signed_word/scale;
        if(k<D) {err2+=(val+g[k])*(val+g[k]); norm2+=g[k]*g[k];} else energy=val;
    }
    const double force_error=std::sqrt(err2/norm2);
    const double energy_error=std::abs(energy-ctx.last_pe)/std::abs(ctx.last_pe);
    if(!(force_error<1e-6 && energy_error<1e-6)) throw std::runtime_error("UART results differ from CPU");
    for(auto fixture : {std::make_pair("request.bin",&request),std::make_pair("response.bin",&response)}) {
        std::ofstream file(dir+"/"+fixture.first,std::ios::binary);
        file.write(reinterpret_cast<const char*>(fixture.second->data()),fixture.second->size());
        if(!file) throw std::runtime_error("cannot write fixture");
    }
    std::cout<<"request_bytes "<<request.size()<<" response_bytes "<<response.size()
             <<" interface_cycles "<<link.cycles-start<<" relative_force_l2 "<<force_error
             <<" relative_energy_error "<<energy_error<<"\n";
    link.dut.final();
}
