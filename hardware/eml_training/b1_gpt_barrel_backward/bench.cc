// Pin-level CXXRTL host. A transaction group ends with "end", which flushes all responses.
#ifndef B1_MODEL
#define B1_MODEL "model.cc"
#endif
#include B1_MODEL
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <string>
using Design=cxxrtl_design::p_champion__bwd__top;
int main(){
 Design d;
 auto tick=[&](){d.p_clk.set(false);d.step();d.p_clk.set(true);d.step();};
 d.p_reset.set(true);tick();d.p_reset.set(false);tick();
 std::string op;
 while(std::cin>>op){
  if(op=="end"){std::cout<<"end\n"<<std::flush;continue;}
  if(op=="read"||op=="write"){
   unsigned lane,kind,slot,ctx;std::cin>>lane>>kind>>slot>>ctx;
   d.p_lane.set(lane);d.p_kind.set(kind);d.p_slot.set(slot);d.p_ctx.set(ctx);
   if(op=="write"){uint32_t data;std::cin>>data;d.p_data.set(data);d.p_hwe.set(true);}
   tick();d.p_hwe.set(false);
   if(op=="read")std::cout<<d.p_dout.get<uint32_t>()<<'\n';
  } else if(op=="run"){
   unsigned cmd,len,slot,step,lr,wd;std::cin>>cmd>>len>>slot>>step>>lr>>wd;
   d.p_command.set(cmd);d.p_length.set(len);d.p_param__slot.set(slot);d.p_step__index.set(step>1023?1023u:step);
   d.p_lr__shift.set(lr);d.p_wd__shift.set(wd);d.p_start.set(true);tick();d.p_start.set(false);
   unsigned cycles=1;
   while(d.p_busy.get<bool>()){tick();if(++cycles>20000)throw std::runtime_error("timeout");}
   if(d.p_fault.get<bool>())throw std::runtime_error("domain or command fault");
   std::cout<<cycles<<'\n';
  } else if(op=="grad"){
   unsigned lane;std::cin>>lane;d.p_lane.set(lane);d.step();std::cout<<d.p_grad.get<uint32_t>()<<'\n';
  } else return 2;
 }
}
