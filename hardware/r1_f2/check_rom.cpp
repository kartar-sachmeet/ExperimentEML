#include "Vr1_f2_rom.h"
#include <stdexcept>
void require(bool ok) { if (!ok) throw std::runtime_error("ROM bridge"); }
int main() {
    Vr1_f2_rom b;
    auto tick=[&](){b.clk=1;b.eval();b.clk=0;b.eval();};
    auto reset=[&](){b.rst=1;tick();b.rst=0;b.rom_valid=1;b.rvalid=0;};
    auto request=[&](unsigned word){
        b.rom_addr=word;b.arready=0;tick();
        require(b.arvalid && b.araddr==(0x400000000ull+8ull*(word&~7u)) && !b.rom_ready);
        b.arready=1;tick();
        require(!b.arvalid && b.rready && !b.rom_ready);
    };
    reset();
    for(unsigned word:{0u,0x10000008u,0x20000002u,0x30038000u,0x40000374u}){
        request(word);
        b.rlast=1;b.rresp=0;b.rvalid=1;
        for(unsigned i=0;i<16;i++)b.rdata[i]=word+i;
        tick();b.rvalid=0;
        for(unsigned i=0;i<8;i++){
            b.rom_addr=(word&~7u)+i;tick();
            require(!b.arvalid && b.rom_ready && !b.rom_error);
            require(b.rom_data==((uint64_t(word+2*i+1)<<32)|(word+2*i)));
        }
    }
    request(77);b.rvalid=1;b.rlast=0;tick();
    require(b.rready && !b.rom_ready);
    b.rlast=1;tick();require(b.rom_ready && b.rom_error);
    reset();request(1);b.rvalid=1;b.rresp=2;tick();
    require(b.rom_ready && b.rom_error);
    reset();b.rom_addr=0x80000000;tick();
    require(!b.arvalid && b.rom_error && b.rom_ready);
}
