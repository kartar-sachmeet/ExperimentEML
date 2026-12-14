#include "neon_cell.cc"
#include <cmath>
#include <cstring>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <vector>
struct Cell{
 cxxrtl_design::p_eml__cell__mf d;
 void tick(){d.p_clk.set(false);d.step();d.p_clk.set(true);d.step();d.p_clk.set(false);d.step();}
 Cell(){d.p_en.set(true);d.p_rst.set(true);tick();d.p_rst.set(false);}
 float eval(float a,float b,bool& trip){
  unsigned aw,bw;std::memcpy(&aw,&a,4);std::memcpy(&bw,&b,4);
  d.p_a__in.set(aw);d.p_b__in.set(bw);for(int i=0;i<5;i++)tick();
  trip=d.p_gate0__trip__out.get<bool>();unsigned w=d.p_y__out.get<unsigned>();float y;std::memcpy(&y,&w,4);return y;
 }
};
int main(int argc,char** argv){
 std::ifstream in(argv[1]);std::string name;unsigned vars,n,outs;
 in>>name>>vars>>outs>>n;std::vector<float>a(336),b(336);a[0]=1;
 for(unsigned i=1;i<=vars;i++)in>>a[i];b=a;
 std::vector<unsigned> roots(outs);std::vector<double> gold(outs);
 for(auto&i:roots)in>>i;for(auto&i:gold)in>>i;
 Cell c;unsigned clamps=0,changed=0;
 for(unsigned i=0;i<n;i++){
  unsigned barrier,d,l,r;in>>barrier>>d>>l>>r;bool t,u;
  float y=c.eval(a[l],a[r],t),z=c.eval(b[l],b[r]<=0 ? std::ldexp(1.f,-32) : b[r],u);
  a[d]=y;b[d]=z;clamps+=t;changed+=y!=z;
 }
 std::cout<<std::setprecision(16)<<"{\"gates_with_native_clamp\":"<<clamps<<",\"changed_gate_values\":"<<changed<<",\"roots\":[";
 for(unsigned i=0;i<outs;i++){if(i)std::cout<<",";std::cout<<"["<<gold[i]<<","<<a[roots[i]]<<","<<b[roots[i]]<<"]";}std::cout<<"]}\n";
}
