#include <cmath>
#include "Vcheck_pe.h"
#include <cstdint>
#include <cstdio>
#include <stdexcept>
int main(){
    Vcheck_pe top;
    uint32_t x[16][1536], w[64][1536];
    if(fread(x,sizeof(x),1,stdin)!=1 || fread(w,sizeof(w),1,stdin)!=1 || getchar()!=EOF)
        throw std::runtime_error("bad input");
    for(auto &row:x) for(auto &weight:w){
        int64_t si=0,sf=0,sl=0;
        constexpr int latency=
#ifdef PE_PIPE
            1;
#else
            0;
#endif
        for(int t=0;t<1536+latency;t++){
            int j=t%1536;
            top.a=row[j]; top.b=weight[j]; top.clear=j==0;
            top.clk=0; top.eval();top.clk=1;top.eval();
            if(t<latency) continue;
            j=t-latency;
            int a=row[j]>>16,b=weight[j]>>16;
            int shift=254-((a>>7)&255)-((b>>7)&255);
            if(shift<0)throw std::runtime_error("scale");
            int prod=shift>=16?0:(((a&127)+128)*((b&127)+128))>>shift;
            sf+=((a^b)&32768)?-prod:prod;
            si+=int8_t(row[j])*int8_t(weight[j]);
            int p=row[j]>>8,q=weight[j]>>8;
            int k=(p&127)+(q&127)-2;
            int mag=(p&127)&&(q&127)?int(std::round(16384*std::exp2(-(k%8)/8.)))>>(k/8):0;
            sl+=((p^q)&128)?-mag:mag;
            if(int32_t(top.i)!=si || int32_t(top.f)!=sf || int32_t(top.l)!=sl)
                throw std::runtime_error("RTL prefix mismatch");
        }
        printf("%ld %ld %ld\n",si,sf,sl);
    }
}
