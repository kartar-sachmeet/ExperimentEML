#include "board_sim.cc"
#include <cstdint>
#include <stdexcept>
#include <iostream>
struct Link {
    cxxrtl_design::p_board b;
    void clocks(int n){
        for(int i=0;i<n;i++){
            b.p_clk.set(false);b.step();b.p_clk.set(true);b.step();b.p_clk.set(false);b.step();
        }
    }
    uint64_t transfer(uint64_t data){
        uint64_t rx=0;
        for(int i=49;i>=0;--i){
            b.p_din.set(bool((data>>i)&1)); clocks(4);
            rx=(rx<<1)|b.p_dout.get<bool>();
            b.p_shift.set(true); clocks(4); b.p_shift.set(false); clocks(4);
        }
        b.p_latch.set(true);clocks(4);b.p_latch.set(false);clocks(4);
        return rx;
    }
    void cmd(unsigned op,uint64_t arg){transfer((uint64_t(op)<<47)|arg);}
};
int main(){
    Link link;
    link.b.p_rst__n.set(false);link.clocks(6);link.b.p_rst__n.set(true);link.clocks(6);
    // A single gate evaluates exp(0)-ln(1) in each context.
    link.cmd(1, (uint64_t(2)<<18)|(uint64_t(0)<<9)|1);
    for(unsigned c=0;c<8;c++){
        link.cmd(2,uint64_t(c)<<29);
        link.cmd(2,(uint64_t(8+c)<<29)|(127u<<20));
    }
    link.cmd(4,1);link.clocks(40);
    for(unsigned c=0;c<8;c++){
        link.cmd(3,16+c);link.cmd(5,0);
        if(link.transfer(0)!=(127u<<20))throw std::runtime_error("bridge readback");
    }
    link.cmd(2,uint64_t(8)<<29);
    link.cmd(4,1);link.clocks(40);link.cmd(5,0);
    if(!(link.transfer(0)>>49))throw std::runtime_error("missing sticky flag");
    std::cout<<"Board serial command, readback and sticky trap passed\n";
}
