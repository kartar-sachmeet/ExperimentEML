// Generic CXXRTL stress driver for ARCH_CHAMPION_V2_BINARY32_URAM (N_LANES=4).
// stdin-free: argv[1] = stimulus file, argv[2] = output file.
// Stimulus: NPROG, NPROG lines "dst left right"; then NRUN runs, each:
//   NLOAD lines "token slot word_hex"; NREAD lines "token slot"; REPEAT
// Per run the driver loads, starts REPEAT times back to back (no reload),
// checks commit order, completed_addr and bubble-free retirement on every
// start, records every nonzero lane_gate0/ovf/udf mask and the sticky bits,
// then reads back the requested slots.
#include "model.cc"
#include <cstdio>
#include <stdexcept>
#include <string>
#include <vector>
constexpr unsigned contexts=24, lanes=4;
using Core=cxxrtl_design::p_ARCH__CHAMPION__V2__BINARY32__URAM;
struct Gate {unsigned dst,left,right;};
static void require(bool ok,const std::string& m){if(!ok)throw std::runtime_error(m);}
struct Bench {
 Core d;
 Bench(){d.p_reset.set(true);tick();d.p_reset.set(false);tick();}
 unsigned long long busy_checks=0;
 void tick(){
  d.p_clk.set(false);d.step();d.p_clk.set(true);d.step();d.p_clk.set(false);d.step();
#ifdef CHECK_BUSY
  // Registered busy must equal the combinational OR it replaced, every cycle.
  bool comb=d.p_running.curr.get<bool>()||d.p_enf.curr.get<bool>()||d.p_en0.curr.get<bool>()||d.p_en.curr.get<bool>()||d.p_valid.curr.get<unsigned>()!=0;
  require(d.p_busy.get<bool>()==comb,"busy_r != combinational busy");
  ++busy_checks;
#endif
 }
 void select(unsigned tag,unsigned slot){d.p_lane.set(tag/contexts);d.p_hostaddr.set((slot<<5)|(tag%contexts));}
 void put(unsigned tag,unsigned slot,unsigned w){select(tag,slot);d.p_hostdata.set(w);d.p_load.set(true);tick();d.p_load.set(false);}
 unsigned get(unsigned tag,unsigned slot){select(tag,slot);tick();tick();return d.p_hostout.get<unsigned>();}
 void install(const std::vector<Gate>& g){
  d.p_iw.set(true);
  for(unsigned i=0;i<g.size();++i){d.p_ia.set(i);d.p_ins.set((g[i].dst<<18)|(g[i].left<<9)|g[i].right);tick();}
  d.p_iw.set(false);
 }
};
int main(int argc,char**argv){
 require(argc==3,"usage: stress_bench stim out");
 FILE* in=fopen(argv[1],"r"); FILE* out=fopen(argv[2],"w");
 require(in&&out,"open");
 unsigned n; require(fscanf(in,"%u",&n)==1,"nprog");
 std::vector<Gate> prog(n);
 for(auto& g:prog) require(fscanf(in,"%u %u %u",&g.dst,&g.left,&g.right)==3,"gate");
 Bench b; b.install(prog);
 unsigned runs; require(fscanf(in,"%u",&runs)==1,"nrun");
 fprintf(out,"{\"runs\":[");
 for(unsigned r=0;r<runs;r++){
  unsigned nl; require(fscanf(in,"%u",&nl)==1,"nload");
  for(unsigned i=0;i<nl;i++){unsigned t,s,w;require(fscanf(in,"%u %u %x",&t,&s,&w)==3,"load");b.put(t,s,w);}
  unsigned nr; require(fscanf(in,"%u",&nr)==1,"nread");
  std::vector<std::pair<unsigned,unsigned>> reads(nr);
  for(auto& q:reads) require(fscanf(in,"%u %u",&q.first,&q.second)==2,"read");
  unsigned rep; require(fscanf(in,"%u",&rep)==1,"repeat");
  fprintf(out,"%s{\"starts\":[",r?",":"");
  for(unsigned k=0;k<rep;k++){
   b.d.p_length.set(n); b.d.p_start.set(true); b.tick(); b.d.p_start.set(false);
   unsigned clocks=1,commits=0,first=0,last=0;
   fprintf(out,"%s{\"events\":[",k?",":"");
   bool firstev=true;
   while(b.d.p_busy.get<bool>()){
    ++clocks;
    if(b.d.p_commit__valid.get<bool>()){
     unsigned ctx=commits%contexts, pc=commits/contexts;
     require(b.d.p_commit__ctx.get<unsigned>()==ctx && b.d.p_commit__pc.get<unsigned>()==pc,"commit order");
     require(b.d.p_completed__addr.get<unsigned>()==((prog[pc].dst<<5)|ctx),"completed_addr");
     unsigned g=b.d.p_lane__gate0.get<unsigned>(),o=b.d.p_lane__ovf.get<unsigned>(),u=b.d.p_lane__udf.get<unsigned>();
     if(g|o|u){fprintf(out,"%s[%u,%u,%u,%u,%u]",firstev?"":",",pc,ctx,g,o,u);firstev=false;}
     if(!commits)first=clocks; last=clocks; ++commits;
    } else require(!b.d.p_lane__gate0.get<unsigned>()&&!b.d.p_lane__ovf.get<unsigned>()&&!b.d.p_lane__udf.get<unsigned>(),"unqualified flag");
    b.tick(); require(clocks<=contexts*n+64,"drain timeout");
   }
   require(commits==contexts*n && last-first+1==commits,"retirement bubble");
   fprintf(out,"],\"cycles\":%u,\"first_commit\":%u,\"last_commit\":%u,\"commits\":%u,\"sticky\":%u}",clocks,first,last,commits,b.d.p_sticky.get<unsigned>());
  }
  fprintf(out,"],\"words\":[");
  for(unsigned i=0;i<nr;i++) fprintf(out,"%s%u",i?",":"",b.get(reads[i].first,reads[i].second));
  fprintf(out,"]}");
  fflush(out);
 }
 fprintf(out,"],\"busy_equivalence_checks\":%llu}\n",b.busy_checks); fclose(out);
 return 0;
}
