#define main exp23_original_main
#include "exp23.c"
#undef main
#include "Vargon_resident.h"
#include <algorithm>
#include <array>
#include <cfenv>
#include <iomanip>
#include <iostream>
#include <stdexcept>

constexpr int N=108, D=3*N;
constexpr double scale=1073741824.;
using Vec=std::array<double,D>;
using Coords=std::array<int64_t,D>;
static double fast_wrap(double d,double L,double inv_L) {
    double s=d*inv_L, n=std::nearbyint(s);
    if(std::abs(s-n)==.5) n=std::trunc(s)+std::copysign(1.,s);
    return d-L*n;
}
#include "fast_grad.inc"
static void tick(Vargon_resident& dut) {
    dut.clk=0; dut.eval(); dut.clk=1; dut.eval();
}
static void pack(const Vec& q,double box,Coords& data) {
    for(int k=0;k<D;k++) {
        double v=q[k]-box*std::floor(q[k]/box);
        data[k]=std::llround(v*scale);
    }
}
struct Frame {
    std::array<uint64_t,D+1> words{};
    unsigned writes=0,run=0,reads=0;
};
static Frame execute(Vargon_resident& dut,const Coords& data,double box) {
    Frame frame;
    dut.coord_we=1;
    for(int k=0;k<D;k++) {
        dut.atom=k/3; dut.axis=k%3; dut.coord=data[k]; tick(dut); ++frame.writes;
    }
    dut.coord_we=0; dut.box=std::llround(box*scale); dut.start=1;
    tick(dut); ++frame.run; dut.start=0;
    while(!dut.done && frame.run<10000) {tick(dut); ++frame.run;}
    if(!dut.done) throw std::runtime_error("timeout");
    for(int k=0;k<D;k++) {
        dut.atom=k/3; dut.axis=k%3; tick(dut); frame.words[k]=dut.read_force; ++frame.reads;
    }
    tick(dut); frame.words[D]=dut.potential; ++frame.reads;
    return frame;
}
static void unpack(const Frame& frame,Vec& force,double& energy) {
    for(int k=0;k<D;k++) force[k]=static_cast<int64_t>(frame.words[k])/scale;
    energy=static_cast<int64_t>(frame.words[D])/scale;
}
template<class F> double median_us(F fn) {
    std::array<double,31> times;
    for(double& t:times) {
        double start=now_ms();
        for(int repeat=0;repeat<8;repeat++) {
            fn(); asm volatile("" ::: "memory");
        }
        t=125*(now_ms()-start);
    }
    std::sort(times.begin(),times.end()); return times[15];
}
struct ResidentContext {
    Vargon_resident& dut;
    double box;
    int calls=0;
    uint64_t cycles=0;
};
static void resident_gradient(const double* positions,double* grad,size_t dim,void* opaque) {
    auto& ctx=*static_cast<ResidentContext*>(opaque);
    Vec q,f; Coords words;
    if(dim!=D) throw std::runtime_error("incorrect particle count");
    std::copy_n(positions,D,q.begin());
    pack(q,ctx.box,words);
    auto frame=execute(ctx.dut,words,ctx.box);
    if(ctx.dut.domain_error) throw std::runtime_error("trajectory left representable domain");
    double pe;
    unpack(frame,f,pe);
    for(int i=0;i<D;i++) grad[i]=-f[i];
    ctx.calls++; ctx.cycles+=frame.writes+frame.run+frame.reads;
}
static void check_trajectory(const Vec& initial_q,const Vec& initial_p,lj_ctx_t& ctx,Vargon_resident& dut) {
    constexpr int bins=100;
    std::array<double,bins> reference{};
    Vec q=initial_q,p=initial_p,g;
    const double e0=total_energy(q.data(),p.data(),g.data(),&ctx);
    for(int i=1;i<=10000;i++) {
        eml_symplectic_step(q.data(),p.data(),g.data(),D,.001,1.,lj_grad_v,&ctx,&BASE_VERLET);
        if(i%100==0) accum_rdf(q.data(),N,ctx.L,ctx.inv_L,bins,ctx.L/2,reference.data());
    }
    normalize_rdf(reference.data(),bins,ctx.L/2,N,ctx.L,100);
    for(bool on_device:{false,true}) {
        q=initial_q; p=initial_p;
        ResidentContext resident{dut,ctx.L};
        eml_grad_v_fn gradient=on_device ? resident_gradient : fast_grad;
        void* context=on_device ? static_cast<void*>(&resident) : static_cast<void*>(&ctx);
        std::array<double,bins> rdf{};
        double sum=0;
        for(int i=1;i<=700;i++) {
            eml_symplectic_step(q.data(),p.data(),g.data(),D,10./700,1.,gradient,context,&BASE_PEFRL);
            if(i%7==0) {
                double energy=total_energy(q.data(),p.data(),g.data(),&ctx);
                sum+=(energy-e0)*(energy-e0);
                accum_rdf(q.data(),N,ctx.L,ctx.inv_L,bins,ctx.L/2,rdf.data());
            }
        }
        normalize_rdf(rdf.data(),bins,ctx.L/2,N,ctx.L,100);
        double l2=0;
        for(int i=0;i<bins;i++) l2+=(rdf[i]-reference[i])*(rdf[i]-reference[i]);
        double rel=std::sqrt(sum/100)/std::abs(e0);
        l2=std::sqrt(l2/bins);
        std::cout<<"TRAJECTORY "<<on_device<<' '<<resident.calls<<' '<<resident.cycles<<' '<<rel<<' '<<l2<<'\n';
        if(on_device && resident.calls!=2800) throw std::runtime_error("incorrect force-call count");
    }
}
int main(int argc,char**) {
    if (std::fegetround()!=FE_TONEAREST) throw std::runtime_error("nearest rounding required");
    lj_ctx_t ctx{}; ctx.n_atoms=N; ctx.L=cbrt(N/.8442); ctx.inv_L=1/ctx.L;
    ctx.ron2=4; ctx.rc2=6.25; ctx.inv_span=1/2.25;
    Vec q{},p{},g{},fast{},f{}; Coords data;
    init_fcc_and_equilibrate(q.data(),p.data(),g.data(),&ctx,.85);
    const Vec initial_q=q,initial_p=p;
    Vargon_resident dut;
    dut.start=0; dut.coord_we=0; dut.reset=1; tick(dut); dut.reset=0;
    std::cout<<std::setprecision(17);
    for(int step:{0,350,700}) {
        if(step) for(int i=0;i<350;i++)
            eml_symplectic_step(q.data(),p.data(),g.data(),D,10./700,1.,lj_grad_v,&ctx,&BASE_PEFRL);
        lj_grad_v(q.data(),g.data(),D,&ctx);
        double reference_energy=ctx.last_pe;
        double cpu=median_us([&]{fast_grad(q.data(),fast.data(),D,&ctx);});
        if(fast!=g || ctx.last_pe!=reference_energy) throw std::runtime_error("CPU reference mismatch");
        double prep=median_us([&]{pack(q,ctx.L,data);});
        auto frame=execute(dut,data,ctx.L);
        if(dut.domain_error) throw std::runtime_error("frame outside supported range");
        int expected_pairs=0;
        for(int i=0;i<N;i++) for(int j=i+1;j<N;j++) {
            double r2=0;
            for(int d=0;d<3;d++) {
                double delta=wrap_delta(q[3*i+d]-q[3*j+d],ctx.L,ctx.inv_L);
                r2+=delta*delta;
            }
            expected_pairs+=r2<ctx.rc2;
        }
        if(expected_pairs!=dut.pair_count) throw std::runtime_error("pair cutoff mismatch");
        double energy=0, post=median_us([&]{unpack(frame,f,energy);});
        double err2=0,norm2=0,max_error=0;
        for(int d=0;d<3;d++) {
            int64_t net=0;
            for(int i=0;i<N;i++) {
                int k=3*i+d;
                net+=static_cast<int64_t>(frame.words[k]);
                double e=f[k]+g[k]; err2+=e*e; norm2+=g[k]*g[k];
                max_error=std::max(max_error,std::abs(e));
            }
            if(net!=0) throw std::runtime_error("net internal force is nonzero");
        }
        double rel=std::sqrt(err2/norm2), erel=std::abs(energy-reference_energy)/std::abs(reference_energy);
        if(!(rel<1e-6 && erel<1e-6)) {
            std::cerr<<"force error "<<rel<<" potential error "<<erel<<"\n";
            throw std::runtime_error("accuracy threshold failed");
        }
        std::cout<<step<<' '<<expected_pairs<<' '<<frame.writes<<' '<<frame.run<<' '<<frame.reads
            <<' '<<cpu<<' '<<prep<<' '<<post<<' '<<rel<<' '<<max_error<<' '<<erel<<'\n';
    }
    data[0]=data[3]; data[1]=data[4]; data[2]=data[5];
    execute(dut,data,ctx.L);
    if(!dut.domain_error) throw std::runtime_error("overlap not flagged");
    pack(q,ctx.L,data); execute(dut,data,ctx.L);
    if(dut.domain_error) throw std::runtime_error("valid frame failed after overlap");
    if(argc>1) check_trajectory(initial_q,initial_p,ctx,dut);
    dut.final();
}
