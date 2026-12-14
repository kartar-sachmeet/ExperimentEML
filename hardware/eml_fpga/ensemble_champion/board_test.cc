#include "board_model.cc"
#include <cstdint>
#include <iostream>
#include <stdexcept>
struct Link{
 cxxrtl_design::p_board b;
 void clock(unsigned n){
  while(n--){b.p_clk.set(false);b.step();b.p_clk.set(true);b.step();b.p_clk.set(false);b.step();}
 }
 uint64_t transfer(uint64_t frame){
  uint64_t rx=0;
  for(int i=63;i>=0;--i){
   b.p_din.set(bool((frame>>i)&1));clock(4);rx=(rx<<1)|b.p_dout.get<bool>();
   b.p_shift.set(true);clock(4);b.p_shift.set(false);clock(4);
  }
  b.p_latch.set(true);clock(4);b.p_latch.set(false);clock(4);return rx;
 }
 void command(unsigned op,uint64_t data){transfer((uint64_t(op)<<61)|data);}
 void write(unsigned lane,unsigned ctx,unsigned slot,unsigned data){
  command(2,((uint64_t(lane)<<45)|(uint64_t(slot*16+ctx)<<32)|data));
 }
 uint64_t read(unsigned lane,unsigned ctx,unsigned slot){
  command(3,(uint64_t(lane)<<45)|(uint64_t(slot*16+ctx)<<32));command(5,0);return transfer(0);
 }
};
int main(int argc,char**argv){
 unsigned contexts=std::stoul(argv[1]);Link l;
 l.b.p_rst__n.set(false);l.clock(8);l.b.p_rst__n.set(true);l.clock(8);
 l.command(1,(335u<<18)|(334u<<9)|333u);
 for(unsigned g=0;g<4;g++)for(unsigned c=0;c<contexts;c++){
  l.write(g,c,334,0);l.write(g,c,333,0x3f800000);
 }
 l.command(4,1);l.clock(64);
 for(unsigned g=0;g<4;g++)for(unsigned c=0;c<contexts;c++)
  if(l.read(g,c,335)!=0x3f800000u)throw std::runtime_error("serial readback");
 l.write(3,contexts-1,333,0);l.command(4,1);l.clock(64);
 if((l.read(3,contexts-1,335)>>32)!=1)throw std::runtime_error("serial status");
 std::cout<<"Verified 64-bit serial commands, slot 335 and sticky Gate-0 across "<<contexts<<" contexts and four lanes.\n";
}
