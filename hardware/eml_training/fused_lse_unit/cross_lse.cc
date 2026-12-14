#include "fused_lse_cxxrtl.cc"
#include <cmath>
#include <cstdio>
#include <cstdint>
#include <array>
#include <random>
#include <stdexcept>
using Lane=cxxrtl_design::p_eml__fused__signed4__lane;
template<class V> void put(V& p,double x){p.template set<uint64_t>(uint64_t(std::llround(x*4194304)) & ((1ull<<V::bits)-1));}
template<class V> double q(V& p){uint64_t v=p.template get<uint64_t>(), sign=1ull<<(V::bits-1);return int64_t((v^sign)-sign)/4194304.;}
int main(){
 Lane d;
 auto tick=[&]{d.p_clk.set(false);d.step();d.p_clk.set(true);d.step();d.p_clk.set(false);d.step();};
 d.p_rst.set(true);tick();d.p_rst.set(false);
 auto idle=[&](int n){d.p_in__valid.set(false);for(int i=0;i<n;i++)tick();};
 auto clear=[&]{d.p_clear__acc.set(true);idle(1);d.p_clear__acc.set(false);};
 auto send=[&](int mode,double x,double w){d.p_mode.set(unsigned(mode));d.p_in__valid.set(true);put(d.p_x__in,x);put(d.p_w__in,w);tick();};
 auto finish=[&]{auto sum=d.p_sum__acc.get<uint64_t>();d.p_ln__acc__in.set<uint64_t>(sum);d.p_ln__start.set(true);idle(1);d.p_ln__start.set(false);idle(3);return q(d.p_lse__out);};
 for(int width:{128,512,1024,1031,4096}){
   clear();put(d.p_ref__lse,0);put(d.p_ln__max__in,0);
   for(int i=0;i<2*width;i++)send(1,0,0);
   idle(4);double lse=finish();
   printf("equal %d %.0f %.12g\n",width,d.p_sum__acc.get<uint64_t>()/4194304.,lse);
 }
 for(int u:{-500,-100,100,500}){
   clear();send(0,u,u);double mx=q(d.p_max__u);
   put(d.p_ref__lse,500);send(1,u,0);idle(4);
   printf("extreme %d %.9g %.9g\n",u,mx,d.p_sum__acc.get<uint64_t>()/4194304.);
 }
 clear();d.p_g__zero.set(true);put(d.p_ref__lse,0);send(1,0,0);idle(4);
 printf("zero_flag_forward %lu\n",(unsigned long)d.p_sum__acc.get<uint64_t>());
 for(double g:{0.,1e-7,-.75,127.,128.,-128.,200.}){
   d.p_g__zero.set(g==0);d.p_g__sign.set(g<0);put(d.p_ln__abs__g,g?log(fabs(g)):0);send(2,0,0);idle(4);
   printf("grad %.12g %.12g\n",g,int32_t(d.p_term__grad.get<uint32_t>())/16777216.);
 }
 d.p_g__zero.set(false); clear();send(1,0,0);send(1,0,0);
 d.p_clear__acc.set(true);send(1,0,0);d.p_clear__acc.set(false);send(1,0,0);idle(4);
 printf("back_to_back %.12g\n",d.p_sum__acc.get<uint64_t>()/4194304.);
 clear();d.p_op__neg.set(false);put(d.p_ref__lse,0);put(d.p_ln__max__in,0);
 send(1,0,0);for(int i=1;i<8192;i++)send(1,-16,0);idle(4);
 printf("small_terms %.12g\n",finish());
 // Independent LSE oracle, nearly cancelling full-range branches and alternating signs.
 for(double offset:{-500.,500.}){
   double results[2];
   for(int branch=0;branch<2;branch++){
     clear();double peak=-2048.,total=0.;
     for(int pass=0;pass<2;pass++){
       if(pass) put(d.p_ref__lse,peak);
       for(int j=0;j<2048;j++){
         double x=(j%2==0?500.:-500.), w=offset+branch/1024.;
         d.p_op__neg.set(false);
         send(pass,x,w);
         if(!pass) peak=std::max(peak,x+w);else total+=exp(x+w-peak);
       }
     }
     idle(4);put(d.p_ln__max__in,peak);results[branch]=finish();
     if(fabs(results[branch]-peak-log(total))>4e-6) throw std::runtime_error("wide LSE");
   }
   printf("cancel %.0f %.12g\n",offset,results[1]-results[0]);
 }
 d.p_ln__acc__in.set<uint64_t>(0);d.p_ln__start.set(true);idle(1);d.p_ln__start.set(false);idle(3);
 printf("invalid_log %u %u\n",d.p_ln__domain__error.get<unsigned>(),d.p_ln__valid.get<unsigned>());
 // Compare every externally visible state against an unstalled reference at logical cycles.
 Lane ref,held;
 auto edge=[](Lane& a){a.p_clk.set(false);a.step();a.p_clk.set(true);a.step();a.p_clk.set(false);a.step();};
 auto state=[](Lane& a){return std::array<uint64_t,9>{a.p_out__valid.get<unsigned>(),a.p_out__mode.get<unsigned>(),
   a.p_out__op__neg.get<unsigned>(),a.p_term__grad.get<unsigned>(),a.p_sum__acc.get<uint64_t>(),
   a.p_max__u.get<uint64_t>(),a.p_ln__valid.get<unsigned>(),a.p_lse__out.get<uint64_t>(),a.p_ln__domain__error.get<unsigned>()};};
 std::mt19937 rng(179); unsigned pauses=0;
 auto drive=[](Lane& a,unsigned r){
   a.p_in__valid.set(bool(r&1));a.p_mode.set((r>>3)%3);a.p_clear__acc.set(r%19==0);a.p_op__neg.set(bool(r&4));
   put(a.p_x__in,int(r%31)-15);put(a.p_w__in,int(r%23)-11);put(a.p_ref__lse,20);
   a.p_g__zero.set(r%13==0);a.p_g__sign.set(bool(r&2));a.p_ln__start.set(r%5==0);
   a.p_ln__acc__in.set<uint64_t>(1+(r%8192ull<<22));put(a.p_ln__max__in,int(r%127)-63);
 };
 ref.p_rst.set(true);held.p_rst.set(true);edge(ref);edge(held);ref.p_rst.set(false);held.p_rst.set(false);
 for(unsigned i=0;i<2048;i++){
   auto before=state(held);
   for(unsigned j=rng()%4;j;j--){held.p_stall.set(true);drive(held,rng());edge(held);pauses++;
     if(state(held)!=before){auto now=state(held);for(unsigned k=0;k<now.size();k++)if(now[k]!=before[k])std::fprintf(stderr,"cycle %u field %u before %llu after %llu\n",i,k,(unsigned long long)before[k],(unsigned long long)now[k]);throw std::runtime_error("stalled output changed");}}
   unsigned r=rng();drive(ref,r);drive(held,r);ref.p_stall.set(false);held.p_stall.set(false);edge(ref);edge(held);
   if(state(ref)!=state(held))throw std::runtime_error("lost or duplicated token");
 }
 printf("stalls %u 2048\n",pauses);
}
