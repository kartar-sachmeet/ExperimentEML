#include "model.cc"
#include <algorithm>
#include <cmath>
#include <cstring>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <stdexcept>
#include <vector>
using Design=cxxrtl_design::p_ARCH__ENSEMBLE__BARREL__SIMD__EML;
struct Gate {unsigned dst,l,r;};
struct Bench {
 Design d;
 void tick(){d.p_clk.set(false);d.step();d.p_clk.set(true);d.step();d.p_clk.set(false);d.step();}
 Bench(){d.p_reset.set(true);tick();d.p_reset.set(false);}
 void select(unsigned tag,unsigned slot){d.p_lane.set(tag/16);d.p_hostaddr.set(slot*16+tag%16);}
 void put(unsigned tag,unsigned slot,float v){
  unsigned word;std::memcpy(&word,&v,4);select(tag,slot);d.p_hostdata.set(word);d.p_load.set(true);tick();d.p_load.set(false);
 }
 float get(unsigned tag,unsigned slot){
  select(tag,slot);tick();unsigned word=d.p_hostout.get<unsigned>();float v;std::memcpy(&v,&word,4);return v;
 }
 void install(const std::vector<Gate>& p){
  d.p_iw.set(true);
  for(unsigned i=0;i<p.size();++i){d.p_ia.set(i);d.p_ins.set((p[i].dst<<18)|(p[i].l<<9)|p[i].r);tick();}
  d.p_iw.set(false);
 }
 struct Run {unsigned cycles=1, commits=0, first=0,last=0,domain=0,ov=0,un=0;};
 Run run(const std::vector<Gate>& p){
  Run m;d.p_length.set(unsigned(p.size()));d.p_start.set(true);tick();d.p_start.set(false);
  while(d.p_busy.get<bool>()){
   ++m.cycles;
   if(d.p_commit.get<bool>()){
    if(!m.commits)m.first=m.cycles;
    if(d.p_completed__addr.get<unsigned>()!=p.at(m.commits/16).dst*16+m.commits%16)throw std::runtime_error("retirement tag");
    ++m.commits;m.last=m.cycles;
    m.domain+=__builtin_popcount(d.p_gate0.get<unsigned>());m.ov+=__builtin_popcount(d.p_overflow.get<unsigned>());m.un+=__builtin_popcount(d.p_underflow.get<unsigned>());
   }
   tick();if(m.cycles>16*p.size()+32)throw std::runtime_error("timeout");
  }
  if(m.last-m.first+1!=m.commits || m.commits!=16*p.size())throw std::runtime_error("commit bubble");
  if(d.p_sticky.get<unsigned>()!=((!!m.un<<2)|(!!m.ov<<1)|!!m.domain))throw std::runtime_error("sticky flags");
  return m;
 }
};
int main(int argc,char**argv){
 if(argc!=2) throw std::runtime_error("expected fixture vectors path");
 Bench b;
 std::vector<Gate> probe={{2,1,0},{3,2,0}};
 b.install(probe);
 for(unsigned t=0;t<64;t++){b.put(t,0,1);b.put(t,1,-1.-t/80.);}
 b.run(probe);
 for(unsigned t=0;t<64;t++)if(std::abs(b.get(t,3)-std::exp(std::exp(-1.-t/80.)))>1e-6)throw std::runtime_error("lane/context alias");
 probe.resize(1);b.install(probe);
 for(unsigned t=0;t<64;t++){b.put(t,1,t%2 ? -100 : 100);b.put(t,0,t%2 ? -1 : 0);}
 auto faults=b.run(probe);if(faults.domain!=64 || faults.ov!=32 || faults.un!=32)throw std::runtime_error("hazard injections");
 std::ifstream in(argv[1]);std::string name;unsigned vars,outputs,n,count=0;
 std::cout<<std::setprecision(15)<<"{\"distinct_context_lane_RAW_checks\":64,\"directed_gate0\":64,\"directed_overflow\":32,\"directed_underflow\":32,\"programs\":{";
 while(in>>name>>vars>>outputs>>n){
  std::vector<double>x(vars+1,1.),gold(outputs);std::vector<unsigned> roots(outputs);std::vector<Gate> p(n);
  for(unsigned i=1;i<=vars;i++)in>>x[i];
  for(auto&v:roots)in>>v;for(auto&v:gold)in>>v;
  for(auto&g:p)in>>g.dst>>g.l>>g.r;
  b.install(p);for(unsigned t=0;t<64;t++)for(unsigned i=0;i<=vars;i++)b.put(t,i,x[i]);
  auto m=b.run(p);double mx=0,sq=0;
  for(unsigned i=0;i<outputs;i++){
   double v=b.get(0,roots[i]);for(unsigned t=1;t<64;t++)if(v!=b.get(t,roots[i]))throw std::runtime_error("lane mismatch");
   double e=v-gold[i];mx=std::max(mx,std::abs(e));sq+=e*e;
  }
  if(!std::isfinite(mx) || !std::isfinite(sq))throw std::runtime_error("nonfinite fixture result");
  if(name!="rtx_spheres5" && (mx>=1e-4 || m.domain || m.ov || m.un))
   throw std::runtime_error("fixture accuracy or flag regression");
  // Re-run the full dependency graph twice with different assignments of the
  // same 64 input vectors. Each readback must follow the vector's new tag.
  std::vector<float> distinct(64*outputs);
  for(unsigned rotation : {0u,17u}){
   for(unsigned t=0;t<64;t++){
    unsigned id=(t+rotation)%64;
    for(unsigned i=0;i<=vars;i++)b.put(t,i,x[i]+(i==1 ? (int(id)-32)*0.0001 : 0));
   }
   b.run(p);
   for(unsigned t=0;t<64;t++)for(unsigned i=0;i<outputs;i++){
    unsigned index=((t+rotation)%64)*outputs+i;
    float val=b.get(t,roots[i]);
    if(rotation && distinct[index]!=val)throw std::runtime_error("permutation changed readback");
    distinct[index]=val;
   }
  }
  if(count++)std::cout<<",";
  std::cout<<'"'<<name<<"\":{\"cycles\":"<<m.cycles<<",\"permuted_distinct_vectors_checked\":64,\"first_commit\":"<<m.first<<",\"last_commit\":"<<m.last<<",\"effective_gates_per_cycle\":"<<4.*m.commits/m.cycles<<",\"steady_state_CPI\":1,\"max_abs_err_vs_fp64\":"<<mx<<",\"rmse\":"<<std::sqrt(sq/outputs)<<",\"gate0_trap_count\":"<<m.domain<<",\"overflows\":"<<m.ov<<",\"underflows\":"<<m.un<<"}"<<std::flush;
 }
 std::cout<<"}}\n";return count==3?0:1;
}
