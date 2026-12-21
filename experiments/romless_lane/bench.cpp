#include "Vcompare_lanes.h"
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <deque>
#include <iostream>
#include <limits>
#include <random>
#include <stdexcept>
#include <vector>

uint64_t pack(double v) {
    uint64_t sign=uint64_t(std::signbit(v))<<34;
    if(v==0) return sign;
    if(!std::isfinite(v)) return sign|(2047ull<<23)|uint64_t(std::isnan(v));
    int e;
    double m=std::frexp(std::abs(v), &e);
    uint64_t s=std::llround(m*(1u<<24));
    return sign+((uint64_t(e+1021))<<23)+s;
}
double unpack(uint64_t v) {
    unsigned e=(v>>23)&2047,m=v&0x7fffff;
    double x=e==2047 ? (m?NAN:INFINITY) : e?std::ldexp(1.+m/double(1<<23),int(e)-1023):0.;
    return v>>34?-x:x;
}
int main() {
    Vcompare_lanes dut;
    std::mt19937_64 gen(731);
    auto uniform=[&](double a,double b){return std::uniform_real_distribution<double>(a,b)(gen);};
    std::vector<std::pair<double,double>> inputs;
    for(double a:{-INFINITY, -1.f, 0.f, 1.f, INFINITY, NAN})
        for(double b:{-1.f,0.f,.75f,1.f,1.5f,2.f,INFINITY,NAN}) inputs.emplace_back(a,b);
    for(int i=0;i<50000;i++) {
        double a=uniform(-20,6), b=std::exp2(uniform(-32,32));
        if(i%3==0) { a=-INFINITY; b=uniform(.75,6.25); }
        if(i%3==1) { a=uniform(-1.84,.29); b=1.; }
        inputs.emplace_back(a,b);
    }
    for(int i=0;i<10000;i++) {
        double a=uniform(-4,3);
        inputs.emplace_back(a,std::exp(std::exp(a)));
        inputs.emplace_back(uniform(-700,700),std::exp2(uniform(-1000,1000)));
    }
    double worst[2]{};
    size_t identical=0;
    std::deque<std::pair<double,double>> pipeline;
    dut.eval();
    if(dut.ls!=dut.lp || !dut.ls) throw std::runtime_error("lane timing mismatch");
    const unsigned latency=dut.ls;
    for(size_t i=0;i<inputs.size()+latency-1;i++) {
        auto [a,b]=inputs[std::min(i,inputs.size()-1)];
        dut.a=pack(a); dut.b=pack(b); pipeline.emplace_back(unpack(dut.a),unpack(dut.b));
        dut.clk=0; dut.eval(); dut.clk=1; dut.eval();
        if(pipeline.size()<latency) continue;
        auto [x,y]=pipeline.front(); pipeline.pop_front();
        double exp=std::exp(x), ln=std::log(y), ref=exp-ln;
        uint64_t words[]={dut.stock,dut.poly};
        for(int j=0;j<2;j++){
            double actual=unpack(words[j]);
            if(!std::isfinite(ref)) {
                if(!(actual==ref || (std::isnan(actual)&&std::isnan(ref)))) throw std::runtime_error("special mismatch");
            } else {
                double error=std::abs(actual-ref)/std::max({1.,std::abs(exp),std::abs(ln)});
                if(!std::isfinite(error)||error>2e-6) throw std::runtime_error("accuracy threshold failed");
                worst[j]=std::max(worst[j],error);
            }
        }
        identical+=words[0]==words[1];
    }
    std::cout<<"inputs "<<inputs.size()<<" identical "<<identical<<" latency "<<latency
             <<" worst_scaled_errors "<<worst[0]<<" "<<worst[1]<<std::endl;
}
