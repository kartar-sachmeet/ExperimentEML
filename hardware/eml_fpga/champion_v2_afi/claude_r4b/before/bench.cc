#include "model.cc"
#include <algorithm>
#include <array>
#include <cmath>
#include <cstring>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>

constexpr unsigned contexts=24, lanes=4, tokens=contexts*lanes;
using Core=cxxrtl_design::p_ARCH__CHAMPION__V2__BINARY32__URAM;
struct Gate {unsigned dst,left,right;};
struct Counters {unsigned clocks=1, commits=0, first=0, last=0, traps=0;};
void require(bool ok,const std::string& message){if(!ok)throw std::runtime_error(message);}
unsigned bits(float x){unsigned w;std::memcpy(&w,&x,4);return w;}
float unpack(unsigned w){float x;std::memcpy(&x,&w,4);return x;}
struct Bench {
 Core d;
 Bench(){d.p_reset.set(true);tick();d.p_reset.set(false);}
 void tick(){
  d.p_clk.set(false);d.step();d.p_clk.set(true);d.step();d.p_clk.set(false);d.step();
 }
 void select(unsigned tag,unsigned slot){
  d.p_lane.set(tag/contexts);d.p_hostaddr.set((slot<<5)|(tag%contexts));
 }
 void put(unsigned tag,unsigned slot,float value){
  select(tag,slot);d.p_hostdata.set(bits(value));d.p_load.set(true);tick();d.p_load.set(false);
 }
 unsigned get(unsigned tag,unsigned slot){
  select(tag,slot);tick();tick();return d.p_hostout.get<unsigned>();
 }
 void install(const std::vector<Gate>& gates){
  d.p_iw.set(true);
  for(unsigned i=0;i<gates.size();++i){
   auto g=gates[i];d.p_ia.set(i);d.p_ins.set((g.dst<<18)|(g.left<<9)|g.right);tick();
  }
  d.p_iw.set(false);
 }
 Counters run(const std::vector<Gate>& gates,const std::vector<unsigned>& expected,
              unsigned expected_ov=0,unsigned expected_un=0){
  Counters m;d.p_length.set(unsigned(gates.size()));d.p_start.set(true);tick();d.p_start.set(false);
  unsigned flags=0;
  while(d.p_busy.get<bool>()){
   ++m.clocks;
   if(d.p_commit__valid.get<bool>()){
    unsigned ctx=m.commits%contexts,pc=m.commits/contexts;
    require(d.p_commit__ctx.get<unsigned>()==ctx && d.p_commit__pc.get<unsigned>()==pc,"commit PC/context");
    require(d.p_completed__addr.get<unsigned>()==((gates.at(pc).dst<<5)|ctx),"commit destination");
    unsigned mask=d.p_lane__gate0.get<unsigned>(),ov=d.p_lane__ovf.get<unsigned>(),un=d.p_lane__udf.get<unsigned>();
    require(mask==(expected.empty()?0:expected.at(m.commits)),"gate0 mask at "+std::to_string(pc)+"/"+std::to_string(ctx));
    require(ov==expected_ov && un==expected_un,"overflow/underflow mask");
    flags|=(mask?1:0)|(ov?2:0)|(un?4:0);
    m.traps+=__builtin_popcount(mask);
    if(!m.commits)m.first=m.clocks;
    m.last=m.clocks;++m.commits;
   }else require(!d.p_lane__gate0.get<unsigned>()&&!d.p_lane__ovf.get<unsigned>()&&!d.p_lane__udf.get<unsigned>(),"unqualified flag");
   tick();require(m.clocks<=contexts*gates.size()+32,"drain timeout");
  }
  require(m.commits==contexts*gates.size() && m.last-m.first+1==m.commits,"retirement bubble");
  require(d.p_sticky.get<unsigned>()==flags,"sticky flag mismatch");
  return m;
 }
};

void wrap_test(Bench& b){
 std::vector<Gate> prog(18346,{330,0,1});
 prog.front()={334,0,335};prog.back()={335,0,333};
 for(unsigned edge : {4096u,8192u,12288u,16384u}){
  prog[edge-1]={331,0,333};prog[edge]={332,0,331};
 }
 b.install(prog);
 for(unsigned t=0;t<tokens;t++){
  b.put(t,0,0);b.put(t,1,1);b.put(t,333,1.0+t/512.0);b.put(t,335,1);
 }
 for(unsigned pass=0;pass<2;pass++){
  b.run(prog,{});
  for(unsigned t=0;t<tokens;t++){
   double last=1-std::log(1.+t/512.), second=1-std::log(last);
   require(std::abs(unpack(b.get(t,335))-last)<1e-6,"last-PC writeback");
   require(std::abs(unpack(b.get(t,334))-(pass?second:1.0))<1e-6,"RAW across program restart");
   require(std::abs(unpack(b.get(t,332))-second)<1e-6,"RAW across 4K bank boundary");
  }
 }
 std::vector<Gate> fault={{2,0,1}};
 std::vector<unsigned> mask(contexts);
 b.install(fault);
 for(unsigned t=0;t<tokens;t++){
  unsigned lane=t/contexts,ctx=t%contexts;
  bool invalid=(lane+ctx)%3==0;
  if(invalid)mask[ctx]|=1u<<lane;
  b.put(t,0,lane%2?-100:100);b.put(t,1,invalid?-1:1);
 }
 b.run(fault,mask,5,10);
}

int main(int argc,char**argv){
 require(argc==2,"expected vectors file");
 Bench b;wrap_test(b);
 std::ifstream in(argv[1]);std::string name;
 unsigned vars,outputs,n,records=0;
 std::cout<<std::setprecision(15)<<"{\"wrap_test\":\"two full executions, last-PC to PC-zero RAW and adjacent 4K boundaries\",\"directed_fault_masks_verified\":true,\"runs\":[";
 while(in>>name>>vars>>outputs>>n){
  std::vector<unsigned> roots(outputs);for(auto&v:roots)in>>v;
  std::vector<Gate> prog(n);for(auto&g:prog)in>>g.dst>>g.left>>g.right;
  b.install(prog);
  for(std::string suite : {"canonical","adjacent_binary32","last_coordinate","first_coordinate"}){
   std::vector<std::vector<double>> x(tokens,std::vector<double>(vars)),gold(tokens,std::vector<double>(outputs));
   std::vector<std::vector<unsigned>> words(tokens,std::vector<unsigned>(outputs));
   for(unsigned t=0;t<tokens;t++){
    for(auto&v:x[t])in>>v;
    for(auto&v:words[t])in>>v;
    for(auto&v:gold[t])in>>v;
   }
   unsigned events;in>>events;
   std::vector<std::pair<unsigned,unsigned>> flags(events);
   for(auto&v:flags)in>>v.first>>v.second;
   for(unsigned rotation : {0u,31u}){
    std::vector<unsigned> mask(n*contexts);
    for(auto f:flags){
     unsigned t=(f.second+tokens-rotation)%tokens;
     mask[f.first*contexts+t%contexts]|=1u<<(t/contexts);
    }
    for(unsigned t=0;t<tokens;t++){
     b.put(t,0,1);
     for(unsigned i=0;i<vars;i++)b.put(t,i+1,x[(t+rotation)%tokens][i]);
    }
    auto m=b.run(prog,mask);double mx=0,sq=0;
    for(unsigned t=0;t<tokens;t++)for(unsigned i=0;i<outputs;i++){
     unsigned id=(t+rotation)%tokens,word=b.get(t,roots[i]);
     require(word==words[id][i],"oracle output mismatch for "+name+" vector "+std::to_string(id)+" root "+std::to_string(i));
     double err=unpack(word)-gold[id][i];mx=std::max(mx,std::abs(err));sq+=err*err;
    }
    require(std::isfinite(sq),"nonfinite error");
    if(suite=="canonical" || suite=="adjacent_binary32")require(mx<=3e-6,"fixture precision");
    if(name!="rtx_spheres5")require(m.traps==0,"unexpected domain error");
    if(records++)std::cout<<",";
    std::cout<<"{\"fixture\":\""<<name<<"\",\"suite\":\""<<suite<<"\",\"rotation\":"<<rotation
     <<",\"cycles\":"<<m.clocks<<",\"first_commit\":"<<m.first<<",\"last_commit\":"<<m.last<<",\"commit_tuples_checked\":"<<m.commits
     <<",\"steady_state_CPI\":"<<double(m.last-m.first+1)/m.commits<<",\"effective_gates_per_cycle\":"<<double(lanes*m.commits)/m.clocks
     <<",\"gate0_events\":"<<m.traps<<",\"max_abs_err_vs_fp64\":"<<mx<<",\"rmse\":"<<std::sqrt(sq/(tokens*outputs))<<"}"<<std::flush;
   }
  }
 }
 require(records==24,"missing fixture");std::cout<<"]}\n";
}
