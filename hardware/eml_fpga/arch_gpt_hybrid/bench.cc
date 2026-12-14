#include "rtl_sim.cc"
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>

using Design = cxxrtl_design::p_core;
struct Gate {unsigned dst, l, r;};

uint32_t encode(double x) {
    if (x==0) return 0;
    int exponent;
    double fraction = std::frexp(std::abs(x), &exponent);
    unsigned mantissa=std::lround((2*fraction-1)*(1<<20));
    if(mantissa==(1<<20)){++exponent;mantissa=0;}
    return ((x<0 ? 1u : 0u)<<28) | ((exponent+126)<<20) | mantissa;
}
double decode(uint32_t word) {
    unsigned exponent=(word>>20)&255;
    if(exponent==0) return 0.;
    return ((word>>28) ? -1. : 1.)*std::ldexp(1.+(word&0xfffff)/1048576.,int(exponent)-127);
}
struct Bench {
    Design d;
    unsigned long clocks=0;
    double shadow[336][8]{};
    Bench(){d.p_reset.set(true);tick();d.p_reset.set(false);}
    void tick(){
        d.p_clk.set(false);d.step();
        d.p_clk.set(true);d.step(); d.p_clk.set(false);d.step();++clocks;
    }
    void slot(unsigned s,unsigned ctx,double x){
        shadow[s][ctx]=decode(encode(x));
        d.p_load.set(true);d.p_hostaddr.set((s<<3)|ctx);
        d.p_hostdata.set(encode(x));tick();d.p_load.set(false);
    }
    double read(unsigned s,unsigned ctx){
        d.p_hostaddr.set((s<<3)|ctx);tick();
        return decode(d.p_hostout.get<uint32_t>());
    }
    void install(unsigned i,Gate g){
        d.p_iw.set(true);d.p_ia.set(i);d.p_ins.set((g.dst<<18)|(g.l<<9)|g.r);
        tick();d.p_iw.set(false);
    }
    struct Run {unsigned commits=0,first=0,last=0,traps=0,cycles=0,domain=0,underflow=0,overflow=0;};
    Run run(const std::vector<Gate>& prog){
        Run r;
        d.p_start.set(true);d.p_length.set(unsigned(prog.size()));tick();
        d.p_start.set(false);
        // Cycle one is the accepted start edge. Inspect commit before its
        // rising write edge and include that edge in the elapsed interval.
        r.cycles=1;
        while(d.p_busy.get<bool>()){
            ++r.cycles;
            if(d.p_commit.get<bool>()){
                if(r.commits==0) r.first=r.cycles;
                unsigned expected=(prog.at(r.commits/8).dst<<3)|(r.commits%8);
                if(d.p_completed__addr.get<unsigned>()!=expected) throw std::runtime_error("write tag mismatch");
                const Gate &g=prog.at(r.commits/8);
                const unsigned ctx=r.commits%8;
                if(d.p_trap.get<bool>()) {
                    const double l=shadow[g.l][ctx],v=shadow[g.r][ctx];
                    if(v<=0)++r.domain;
                    else if(l < -126*std::log(2.)) ++r.underflow;
                    else if(l > 127*std::log(2.)) ++r.overflow;
                    if(ctx==0) std::cerr<<"flag gate "<<r.commits/8<<" l="<<l<<" r="<<v<<"\n";
                }
                shadow[g.dst][ctx]=decode(d.p_completed__data.get<unsigned>());
                ++r.commits;r.last=r.cycles;
                r.traps+=d.p_trap.get<bool>();
            }
            tick();
            if(r.cycles>prog.size()*8+20) throw std::runtime_error("did not drain");
        }
        std::cerr<<"gates "<<prog.size()<<" commits "<<r.commits<<" cycles "<<r.cycles<<" edges "<<r.first<<","<<r.last<<"\n";
        if(r.commits!=prog.size()*8 || r.last-r.first+1!=r.commits) throw std::runtime_error("commit bubble");
        return r;
    }
};

int main(int argc,char** argv){
    if(argc!=2) return 2;
    Bench b;
    std::vector<Gate> probe={{3,1,2},{4,3,0}};
    for(unsigned i=0;i<2;i++) b.install(i,probe[i]);
    for(unsigned c=0;c<8;c++){b.slot(0,c,1.);b.slot(1,c,-1.-.1*c);b.slot(2,c,1.);}
    auto r=b.run(probe);
    if(r.traps) throw std::runtime_error("unexpected domain flag");
    for(unsigned c=0;c<8;c++){
        double want=std::exp(std::exp(-1.-.1*c));
        if(std::abs(want-b.read(4,c))>0.001) throw std::runtime_error("context or RAW error");
    }
    probe={{3,1,2}};b.install(0,probe[0]);
    for(unsigned c=0;c<8;c++){b.slot(1,c,0.);b.slot(2,c,c%2?-1.:0.);}
    if(b.run(probe).traps!=8) throw std::runtime_error("domain flag");
    for(unsigned c=0;c<8;c++){b.slot(1,c,-std::exp(std::exp(1.)));b.slot(2,c,1.);}
    if(b.run(probe).traps) throw std::runtime_error("anchor trap");
    double anchor=b.read(3,0);
    if(std::abs(anchor/std::exp(-std::exp(std::exp(1.)))-1)>0.0001) throw std::runtime_error("anchor underflow");
    const double low=std::ldexp(1.,-126),high=std::ldexp(1.,126);
    b.slot(0,0,low); b.slot(0,1,high);
    if(b.read(0,0)!=low || b.read(0,1)!=high) throw std::runtime_error("exponent range");
    // Subtract nearly equal positive terms on both sides of the zero crossing.
    for(unsigned c=0;c<8;c++){
        b.slot(1,c,0.);
        b.slot(2,c,std::exp(1.+(int(c)-3)*.0001));
    }
    if(b.run(probe).traps) throw std::runtime_error("cancellation trap");
    double cancel_error=0.;
    for(unsigned c=0;c<8;c++){
        const double want=1.-std::log(b.shadow[2][c]),got=b.read(3,c);
        if(std::abs(want)>1e-5 && want*got<=0) throw std::runtime_error("cancellation sign");
        cancel_error=std::max(cancel_error,std::abs(want-got));
    }
    std::ifstream in(argv[1]); if(!in) return 3;
    std::cout<<std::setprecision(15)<<"{\"anchor\":"<<anchor<<",\"cancellation_max_abs_error\":"<<cancel_error<<",\"endpoint_readbacks_exact\":true,\"invalid_rhs_traps\":8,\"programs\":{";
    std::string name;unsigned vars,outputs,n,programs=0;
    while(in>>name>>vars>>outputs>>n){
        if(programs++)std::cout<<",";
        std::vector<double>x(vars+1,1.),gold(outputs),actual;
        std::vector<unsigned> roots(outputs);
        for(unsigned i=1;i<=vars;i++)in>>x[i];
        for(auto& v:roots) in>>v;
        for(auto& v:gold) in>>v;
        std::vector<Gate> prog(n);
        for(unsigned i=0;i<n;i++){auto& g=prog[i];in>>g.dst>>g.l>>g.r;b.install(i,g);}
        for(unsigned i=0;i<=vars;i++) for(unsigned c=0;c<8;c++) b.slot(i,c,x[i]);
        auto m=b.run(prog);
        double maxerr=0,sq=0;
        for(unsigned i=0;i<outputs;i++){
            double val=b.read(roots[i],0);actual.push_back(val);
            for(unsigned c=1;c<8;c++) if(val!=b.read(roots[i],c)) throw std::runtime_error("context mismatch");
            double error=val-gold[i];maxerr=std::max(maxerr,std::abs(error));sq+=error*error;
        }
        std::cout<<"\""<<name<<"\":{\"commits\":"<<m.commits<<",\"cycles_from_start_through_drain\":"<<m.cycles
            <<",\"first_commit_edge\":"<<m.first<<",\"last_commit_edge\":"<<m.last<<",\"trap_count\":"<<m.traps
            <<",\"rhs_domain_flags\":"<<m.domain<<",\"exp_underflow_flags\":"<<m.underflow<<",\"exp_overflow_flags\":"<<m.overflow
            <<",\"gates_per_cycle\":"<<double(m.commits)/m.cycles<<",\"max_abs_error\":"<<maxerr
            <<",\"rmse\":"<<std::sqrt(sq/outputs)<<",\"outputs\":[";
        for(unsigned i=0;i<outputs;i++){if(i)std::cout<<",";std::cout<<actual[i];}std::cout<<"]}";
    }
    std::cout<<"}}\n";return programs==3 ? 0 : 4;
}
