#define main exp23_original_main
#include "exp23.c"
#undef main
#include "Vargon_trajectory.h"
#include <array>
#include <complex>
#include <iostream>
#include <iomanip>
#include <fstream>
#include <stdexcept>

constexpr int atoms=108, dim=3*atoms, bins=100;
constexpr uint64_t word_mask=(uint64_t(1)<<48)-1;
constexpr double scale=1073741824.;
using Vec=std::array<double,dim>;
using Histogram=std::array<double,bins>;
static void tick(Vargon_trajectory& dut) {
    dut.clk=0; dut.eval(); dut.clk=1; dut.eval();
}
static void read_state(Vargon_trajectory& dut, Vec& q, Vec& p) {
    for(int k=0;k<dim;k++) for(int vel=0;vel<2;vel++) {
        dut.atom=k/3; dut.axis=k%3; dut.velocity=vel; dut.eval();
        uint64_t word=dut.data_out & word_mask;
        (vel?p:q)[k]=(double(word)-((word>>47)?281474976710656.:0.))/scale;
    }
}
static std::complex<double> density(const Vec& q,int k,double side) {
    std::complex<double> sum{};
    const double frequency=2*std::acos(-1.)*(k<3?1:6)/side;
    for(int j=0;j<atoms;j++) sum+=std::polar(1.,frequency*q[j*3+k%3]);
    return sum;
}
int main(int argc, char** argv) {
    std::ofstream trace;
    if(argc==2) {trace.exceptions(std::ios::failbit | std::ios::badbit); trace.open(argv[1],std::ios::binary);}
    lj_ctx_t ctx{}; ctx.n_atoms=atoms; ctx.L=cbrt(atoms/.8442); ctx.inv_L=1/ctx.L;
    ctx.ron2=4; ctx.rc2=6.25; ctx.inv_span=1/2.25;
    Vec q{},p{},g{};
    init_fcc_and_equilibrate(q.data(),p.data(),g.data(),&ctx,.85);
    Vargon_trajectory dut;
    dut.reset=1; tick(dut); dut.reset=0; dut.write_en=1;
    dut.box=std::llround(ctx.L*scale); dut.inverse_box=std::llround(ctx.inv_L*scale);
    for(int k=0;k<dim;k++) for(int vel=0;vel<2;vel++) {
        dut.atom=k/3; dut.axis=k%3; dut.velocity=vel;
        double x=vel?p[k]:q[k]-ctx.L*std::floor(q[k]/ctx.L);
        dut.data_in=uint64_t(std::llround(x*scale)) & word_mask; tick(dut);
    }
    dut.write_en=0;
    Vec loaded_q, loaded_p;
    read_state(dut,loaded_q,loaded_p);
    for(int k=0;k<dim;k++) {
        if(std::abs(wrap_delta(q[k]-loaded_q[k],ctx.L,ctx.inv_L))>1./scale ||
           std::abs(p[k]-loaded_p[k])>1./scale)
            throw std::runtime_error("initial particle state readback mismatch at " + std::to_string(k));
    }
    q=loaded_q; p=loaded_p;
    const double e0=total_energy(q.data(),p.data(),g.data(),&ctx);
    Vec q1=q,p1=p;
    eml_symplectic_step(q1.data(),p1.data(),g.data(),dim,1./70,1.,lj_grad_v,&ctx,&BASE_PEFRL);
    Histogram reference{},rdf{};
    double structure[2]{}, reference_structure[2]{};
    for(int i=1;i<=10000;i++) {
        eml_symplectic_step(q.data(),p.data(),g.data(),dim,.001,1.,lj_grad_v,&ctx,&BASE_VERLET);
        if(i%100==0) {
            accum_rdf(q.data(),atoms,ctx.L,ctx.inv_L,bins,ctx.L/2,reference.data());
            for(int k=0;k<6;k++) reference_structure[k/3]+=std::norm(density(q,k,ctx.L))/(300.*atoms);
        }
    }
    normalize_rdf(reference.data(),bins,ctx.L/2,atoms,ctx.L,100);
    dut.steps=700; dut.start=1; tick(dut); dut.start=0;
    int cycles=1,samples=0;
    double drift=0,wave_error=0,first_error=0;
    std::cout<<std::setprecision(12);
    while(!dut.done && cycles<18000000) {
        const int before=dut.steps_done;
        tick(dut); ++cycles;
        if(trace.is_open() && before!=dut.steps_done) {
            read_state(dut,q,p);
            trace.write(reinterpret_cast<const char*>(q.data()),sizeof(q));
            trace.write(reinterpret_cast<const char*>(p.data()),sizeof(p));
        }
        if(before==0 && dut.steps_done==1) {
            read_state(dut,q,p);
            for(int k=0;k<dim;k++) {
                first_error=std::max(first_error,std::abs(wrap_delta(q[k]-q1[k],ctx.L,ctx.inv_L)));
                first_error=std::max(first_error,std::abs(p[k]-p1[k]));
            }
        }
        if(!dut.sample_valid) continue;
        if(dut.steps_done!=7*(++samples)) throw std::runtime_error("sample cadence");
        read_state(dut,q,p); // simulator probes, no feedback or extra clocks
        drift+=std::pow((total_energy(q.data(),p.data(),g.data(),&ctx)-e0)/e0,2);
        accum_rdf(q.data(),atoms,ctx.L,ctx.inv_L,bins,ctx.L/2,rdf.data());
        for(int k=0;k<6;k++) {
            dut.mode_sel=k; dut.eval();
            std::complex<double> measured(int32_t(dut.rho_re),int32_t(dut.rho_im));
            measured/=32767.;
            auto exact=density(q,k,ctx.L);
            structure[k/3]+=std::norm(measured)/(300.*atoms);
            wave_error=std::max(wave_error,std::abs(measured-exact)/atoms);
        }
    }
    if(!dut.done || dut.domain_error || dut.steps_done!=700 || samples!=100)
        throw std::runtime_error("trajectory incomplete or outside force domain");
    normalize_rdf(rdf.data(),bins,ctx.L/2,atoms,ctx.L,100);
    double rms=std::sqrt(drift/samples), rdf2=0;
    for(int i=0;i<bins;i++) rdf2+=std::pow(rdf[i]-reference[i],2);
    rdf2=std::sqrt(rdf2/bins);
    // A failed job must terminate and the next start must clear its error.
    dut.write_en=1; dut.velocity=0;
    for(int atom=0;atom<atoms;atom++) for(int d=0;d<3;d++) {
        dut.atom=atom; dut.axis=d; dut.data_in=0; tick(dut);
        dut.velocity=1; tick(dut); dut.velocity=0;
    }
    dut.write_en=0; dut.steps=1; dut.start=1; tick(dut); dut.start=0;
    for(int t=0;t<7000 && !dut.done;t++) tick(dut);
    if(!dut.done || !dut.domain_error || dut.steps_done!=0)
        throw std::runtime_error("coincident particles must terminate with a domain error");
    dut.steps=0; dut.start=1; tick(dut); dut.start=0;
    if(!dut.done || dut.domain_error || dut.steps_done!=0)
        throw std::runtime_error("empty trajectory restart failed");
    std::cout<<"{\"steps\":700,\"force_calls\":2800,\"compute_cycles\":"<<cycles
             <<",\"fourier_samples\":"<<samples<<",\"modes_per_sample\":6,\"relative_rms_energy_drift\":"<<rms
             <<",\"rdf_l2\":"<<rdf2<<",\"max_one_step_component_error\":"<<first_error
             <<",\"mean_structure_factor_m1_m6\":["<<structure[0]<<','<<structure[1]<<']'
             <<",\"verlet_mean_structure_factor_m1_m6\":["<<reference_structure[0]<<','<<reference_structure[1]<<']'
             <<",\"max_complex_mode_error_per_atom\":"<<wave_error<<"}"<<std::endl;
    if(rms>1e-5 || rdf2>.05 || wave_error>.0032 || first_error>1e-5)
        throw std::runtime_error("accuracy threshold failed");
}
