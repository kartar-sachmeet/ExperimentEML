// Called by argon_force_rtl.py against the companion four-lane Verilator model.
#define main exp23_original_main
#include "exp23.c"
#undef main
#include "Veml_multiprocessor.h"
#include <algorithm>
#include <cfenv>
#include <array>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <stdexcept>
#include <vector>

constexpr int atoms = 108, dim3 = 3 * atoms, warp = 64;
using State = std::array<double, dim3>;
using Words = std::array<uint64_t, 2>;
using Powers = std::array<Words, 3>;
struct Pair { int i, j; double x, y, z, r2; Words input; };
struct Program {
    std::vector<std::array<uint32_t, 3>> instructions;
    std::vector<std::pair<int, Words>> constants;
    std::vector<std::pair<int, Words>> resident;
    std::vector<int> inputs, outputs;
    int results_per_pair;
    bool force_only;
};

Program read_program(const char* path) {
    Program p;
    std::ifstream in(path);
    unsigned n{}, c{};
    int width;
    if (!(in >> n >> c >> width >> p.results_per_pair >> p.force_only) || width < 1 || width > 32 ||
        p.results_per_pair < 1 || p.results_per_pair > 3) throw std::runtime_error("invalid program shape");
    p.inputs.resize(width); p.outputs.resize(width*p.results_per_pair);
    for(auto& slot:p.inputs) in >> slot;
    for(auto& slot:p.outputs) in >> slot;
    p.instructions.resize(n);
    for (auto& w : p.instructions) in >> w[0] >> w[1] >> w[2];
    for (unsigned i = 0; i < c; ++i) {
        int slot;
        Words w;
        bool resident;
        in >> slot >> w[0] >> w[1] >> resident;
        (resident ? p.resident : p.constants).emplace_back(slot, w);
    }
    if (!in) throw std::runtime_error("invalid program");
    return p;
}
void tick(Veml_multiprocessor& m) {
    m.clock = 0; m.eval(); m.clock = 1; m.eval();
}
void put(Veml_multiprocessor& m, int t, int slot, Words w) {
    uint64_t low = (w[0] << 35) | w[1];
    m.rf_host_thread = t; m.rf_host_slot = slot; m.rf_host_we = 1;
    m.rf_host_wdata[0] = uint32_t(low); m.rf_host_wdata[1] = low >> 32;
    m.rf_host_wdata[2] = w[0] >> 29;
    tick(m); m.rf_host_we = 0;
}
Words get(Veml_multiprocessor& m, int t, int slot) {
    m.rf_host_thread = t; m.rf_host_slot = slot; tick(m);
    uint64_t low = m.rf_host_rdata[0] | (uint64_t(m.rf_host_rdata[1]) << 32);
    return {(uint64_t(m.rf_host_rdata[2]) << 29) | (low >> 35), low & ((1ULL << 35) - 1)};
}
// All active squared distances are normal, positive, binary32-range values.
uint64_t encode(double v) {
    double rounded = static_cast<float>(v);
    uint64_t bits; memcpy(&bits, &rounded, 8); return bits >> 29;
}
double decode(uint64_t word) {
    uint64_t bits = word << 29; double v; memcpy(&v, &bits, 8); return v;
}
// nearbyint uses a hardware instruction here. Correct halfway cases to the
// original round-away-from-zero rule, including negative half-box distances.
double fast_wrap(double d, double L, double inv_L) {
    double scaled=d*inv_L, image=std::nearbyint(scaled);
    if (std::abs(scaled-image)==0.5)
        image=std::trunc(scaled)+std::copysign(1.0,scaled);
    return d-L*image;
}
#include "fast_grad.inc"
template<auto Wrap>
void prepare(const State& q, const lj_ctx_t& ctx, std::vector<Pair>& pairs) {
    pairs.clear();
    for (int i = 0; i < atoms; ++i) for (int j = i+1; j < atoms; ++j) {
        double x = Wrap(q[3*i]-q[3*j], ctx.L, ctx.inv_L);
        double y = Wrap(q[3*i+1]-q[3*j+1], ctx.L, ctx.inv_L);
        double z = Wrap(q[3*i+2]-q[3*j+2], ctx.L, ctx.inv_L);
        double r2 = x*x + y*y + z*z;
        if (r2 < ctx.rc2) pairs.push_back({i,j,x,y,z,r2,{encode(r2),0}});
    }
}
template<class PowerAt>
double finish(const std::vector<Pair>& pairs, PowerAt power_at,
              const lj_ctx_t& ctx, State& f) {
    f.fill(0); double energy = 0;
    for (size_t k = 0; k < pairs.size(); ++k) {
        const auto& p = pairs[k];
        auto [v,dv] = power_at(k);
        if (p.r2 > ctx.ron2) {
            double u = (p.r2-ctx.ron2)*ctx.inv_span, u2 = u*u, u4 = u2*u2;
            double s = 1 + u4*u*(-126 + u*(420 + u*(-540 + u*(315 - 70*u))));
            double ds = u4*(-630 + u*(2520 + u*(-3780 + u*(2520 - 630*u))))*ctx.inv_span;
            dv = dv*s + v*ds; v *= s;
        }
        energy += v;
        std::array<double,3> delta{p.x,p.y,p.z};
        for (int d=0; d<3; ++d) {
            double force = -2*dv*delta[d];
            f[3*p.i+d] += force; f[3*p.j+d] -= force;
        }
    }
    return energy;
}
template<class Fn> double median_us(Fn fn) {
    std::array<double,31> times;
    for (double& t: times) {
        double start = now_ms(); fn(); t = 1000*(now_ms()-start);
    }
    std::sort(times.begin(),times.end()); return times[times.size()/2];
}

int main(int argc, char** argv) {
    if (argc != 2 && argc != 3) return 1;
    if (std::fegetround()!=FE_TONEAREST) throw std::runtime_error("nearest rounding required");
    for(int i=-15;i<16;++i) {
        double tie=i+0.5;
        for(double scaled : {std::nextafter(tie,-INFINITY),tie,std::nextafter(tie,INFINITY)}) {
            if(fast_wrap(scaled,1.,1.)!=wrap_delta(scaled,1.,1.))
                throw std::runtime_error("periodic wrap boundary mismatch");
        }
    }
    Program p = read_program(argv[1]);
    lj_ctx_t ctx{}; ctx.n_atoms = atoms; ctx.L = cbrt(atoms/0.8442);
    ctx.inv_L = 1/ctx.L; ctx.ron2 = 4; ctx.rc2 = 6.25; ctx.inv_span = 1/2.25;
    State q{}, momentum{}, grad{}, f{};
    init_fcc_and_equilibrate(q.data(),momentum.data(),grad.data(),&ctx,0.85);
    if (argc==3) {
        State reference_q{}, reference_p{};
        for (int run=0; run<10; ++run) {
            bool fast=(run%4==1 || run%4==2);
            State trial_q=q, trial_p=momentum;
            eml_grad_v_fn gradient=fast ? fast_grad : lj_grad_v;
            double start=now_ms();
            for(int step=0;step<700;++step)
                eml_symplectic_step(trial_q.data(),trial_p.data(),grad.data(),dim3,10./700,1.,gradient,&ctx,&BASE_PEFRL);
            double elapsed=now_ms()-start;
            if(run==0) { reference_q=trial_q; reference_p=trial_p; }
            if(memcmp(trial_q.data(),reference_q.data(),dim3*sizeof(double)) ||
               memcmp(trial_p.data(),reference_p.data(),dim3*sizeof(double)))
                throw std::runtime_error("trajectory endpoint differs from baseline");
            std::cout << "TRAJECTORY " << (fast ? "fast_wrap" : "stock") << ' ' << elapsed << '\n';
        }
    }
    Veml_multiprocessor m;
    m.reset=1; m.start=0; m.start_pc=0; m.uni_we=0; m.imem_we=0; m.rf_host_we=0;
    tick(m); tick(m); m.reset=0; tick(m);
    // Program stays resident. Reload constants each warp: their slots may be reused.
    for (size_t pc=0; pc<p.instructions.size(); ++pc) {
        m.imem_we=1; m.imem_addr=pc;
        for(int i=0;i<3;++i) m.imem_wdata[i]=p.instructions[pc][i];
        tick(m);
    }
    m.imem_we=0;
    for (int t=0; t<warp; ++t) for (const auto& entry:p.resident) put(m,t,entry.first,entry.second);
    std::vector<Pair> pairs; pairs.reserve(atoms*(atoms-1)/2);
    volatile double sink = 0;
    std::cout << std::setprecision(17);
    for (int step : {0,350,700}) {
        if (step) for (int i=0;i<350;++i)
            eml_symplectic_step(q.data(),momentum.data(),grad.data(),dim3,10./700,1.,lj_grad_v,&ctx,&BASE_PEFRL);
        double cpu = median_us([&] { lj_grad_v(q.data(),grad.data(),dim3,&ctx); sink=grad[0]+ctx.last_pe; });
        double prep = median_us([&] { prepare<wrap_delta>(q,ctx,pairs); });
        State alternate;
        const double reference_energy=ctx.last_pe;
        double fast_cpu=median_us([&] { fast_grad(q.data(),alternate.data(),dim3,&ctx); sink=alternate[0]+ctx.last_pe; });
        if(alternate!=grad || reference_energy!=ctx.last_pe) throw std::runtime_error("optimized periodic wrap changed forces");
        double fast_prep=median_us([&] { prepare<fast_wrap>(q,ctx,pairs); });
        // Isolate preparation/accumulation errors with unquantized CPU powers.
        double control_energy=finish(pairs, [&](size_t k) {
            double a=1/pairs[k].r2, b=a*a*a;
            return std::array<double,2>{4*(b*b-b), -12*a*(2*b*b-b)};
        },ctx,f);
        double control_error=0;
        for(int i=0;i<dim3;++i) control_error=std::max(control_error,std::abs(f[i]+grad[i]));
        if (control_error>1e-10 || std::abs(control_energy-ctx.last_pe)>1e-10)
            throw std::runtime_error("host-only force roundtrip disagrees with reference");
        std::vector<Powers> out(pairs.size());
        uint64_t compute=0, writes=0, reads=0, launches=0;
        const int width = p.inputs.size(), capacity = warp*width;
        for(size_t k=0;k<pairs.size();k+=capacity) {
            int count=std::min<size_t>(capacity,pairs.size()-k);
            for(int t=0;t<warp;++t) {
                for(int j=0;j<width;++j) {
                    int offset=t*width+j;
                    put(m,t,p.inputs[j],pairs[k+(offset<count ? offset : 0)].input); ++writes;
                }
                for(const auto& entry:p.constants) { put(m,t,entry.first,entry.second); ++writes; }
            }
            m.active_threads_minus1=warp-1; m.start=1; tick(m); m.start=0; ++launches;
            unsigned elapsed=0;
            while(!m.done && elapsed<100000) { tick(m); ++elapsed; }
            if (!m.done || elapsed!=m.cycle_count) throw std::runtime_error("RTL execution counter mismatch");
            compute+=elapsed;
            for(int offset=0;offset<count;++offset) for(int o=0;o<p.results_per_pair;++o) {
                int slot=p.outputs[(offset%width)*p.results_per_pair+o];
                out[k+offset][o]=get(m,offset/width,slot); ++reads;
            }
        }
        double energy=0;
        double post=median_us([&] { energy=finish(pairs,[&](size_t k) {
            double first=decode(out[k][0][0]);
            if (p.force_only) {
                double a=1/pairs[k].r2, b=a*a*a;
                return std::array<double,2>{4*(b*b-b),-12*first};
            }
            if (p.results_per_pair==2)
                return std::array<double,2>{4*first,-12*decode(out[k][1][0])};
            double b=p.results_per_pair==1 ? first*first*first : decode(out[k][1][0]);
            double c=p.results_per_pair==1 ? b*b : decode(out[k][2][0]);
            return std::array<double,2>{4*(c-b),-12*first*(2*c-b)};
        },ctx,f); sink=f[0]+energy; });
        double err2=0, norm2=0, largest=0, imag=0;
        for(int i=0;i<dim3;++i) {
            double err=f[i]+grad[i];
            err2+=err*err; norm2+=grad[i]*grad[i]; largest=std::max(largest,std::abs(err));
        }
        for(const auto& powers:out) for(const auto& w:powers)
            imag=std::max(imag,std::abs(decode(w[1])));
        double rel=std::sqrt(err2/norm2);
        if (!std::isfinite(rel) || !std::isfinite(energy)) throw std::runtime_error("invalid forces");
        std::cout << step << ' ' << pairs.size() << ' ' << compute << ' ' << writes << ' ' << reads
            << ' ' << launches << ' ' << cpu << ' ' << prep << ' ' << post << ' ' << rel << ' '
            << largest << ' ' << std::abs(energy-ctx.last_pe)/std::abs(ctx.last_pe) << ' ' << imag << ' ' << control_error << ' ' << fast_cpu << ' ' << fast_prep << '\n';
    }
    m.final();
}
