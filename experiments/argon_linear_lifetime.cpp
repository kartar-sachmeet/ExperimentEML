#define main exp23_original_main
#include "exp23.c"
#undef main
#include <array>
#include <algorithm>
#include <bitset>
#include <vector>
#include <stdexcept>

constexpr int N=108, D=3*N;
using State=std::array<double,D>;
using Hist=std::array<double,100>;
struct Cache {
    lj_ctx_t liquid{};
    State anchor{}, gradient{};
    std::vector<active_pair_t> pairs;
    std::vector<std::pair<int,int>> candidates;
    bool buffered=false, validate=false;
    int period=1, calls=0, builds=0;
};

static void refresh(Cache& c,const double* q) {
    c.pairs.clear();
    std::copy_n(q,D,c.anchor.begin());
    c.gradient.fill(0);
    auto& l=c.liquid;
    for(int i=0;i<N;i++) for(int j=i+1;j<N;j++) {
        double d[3],r2=0;
        for(int k=0;k<3;k++) {
            d[k]=wrap_delta(q[3*i+k]-q[3*j+k],l.L,l.inv_L);
            r2+=d[k]*d[k];
        }
        if(r2>=l.rc2) continue;
        double u,du,ddu;
        eval_c4_lj(r2,l.ron2,l.inv_span,&u,&du,&ddu);
        c.pairs.push_back({i,j,d[0],d[1],d[2],2*du,4*ddu});
        for(int k=0;k<3;k++) {
            double g=2*du*d[k];
            c.gradient[3*i+k]+=g; c.gradient[3*j+k]-=g;
        }
    }
    c.builds++;
}

static void predict(const Cache& c,const double* q,double* grad) {
    State dq;
    for(int k=0;k<D;k++) dq[k]=q[k]-c.anchor[k]; // trajectory coordinates are unwrapped
    std::copy(c.gradient.begin(),c.gradient.end(),grad);
    for(auto& pair:c.pairs) {
        double d[3]={pair.dx,pair.dy,pair.dz},delta[3],dot=0;
        int i=3*pair.i,j=3*pair.j;
        for(int k=0;k<3;k++) {delta[k]=dq[i+k]-dq[j+k]; dot+=d[k]*delta[k];}
        for(int k=0;k<3;k++) {
            double g=pair.phi1*delta[k]+pair.phi2*dot*d[k];
            grad[i+k]+=g; grad[j+k]-=g;
        }
    }
}

// Verlet neighbor list. If each particle moved < skin/2, no excluded
// pair can move the full skin distance and enter the interaction cutoff.
static void buffered_exact(Cache& c,const double* q,double* g) {
    constexpr double skin=.2;
    auto& l=c.liquid;
    bool rebuild=c.calls==1;
    for(int i=0;i<N && !rebuild;i++) {
        double d2=0;
        for(int k=0;k<3;k++) d2+=pow(q[3*i+k]-c.anchor[3*i+k],2);
        rebuild=d2>=skin*skin/4;
    }
    if(rebuild) {
        c.candidates.clear(); std::copy_n(q,D,c.anchor.begin()); c.builds++;
        double radius=sqrt(l.rc2)+skin;
        for(int i=0;i<N;i++) for(int j=i+1;j<N;j++) {
            double r2=0;
            for(int k=0;k<3;k++) r2+=pow(wrap_delta(q[3*i+k]-q[3*j+k],l.L,l.inv_L),2);
            if(r2<=radius*radius) c.candidates.emplace_back(i,j);
        }
    }
    std::fill_n(g,D,0.);
    for(auto [i,j]:c.candidates) {
        double d[3],r2=0;
        for(int k=0;k<3;k++) {
            d[k]=wrap_delta(q[3*i+k]-q[3*j+k],l.L,l.inv_L);
            r2+=d[k]*d[k];
        }
        if(r2>=l.rc2) continue;
        double u,du,ddu;
        eval_c4_lj(r2,l.ron2,l.inv_span,&u,&du,&ddu);
        for(int k=0;k<3;k++) {double f=2*du*d[k]; g[3*i+k]+=f; g[3*j+k]-=f;}
    }
}

static void callback(const double* q,double* g,size_t dim,void* context) {
    auto& c=*static_cast<Cache*>(context);
    c.calls++;
    if(c.buffered) {
        buffered_exact(c,q,g);
        if(c.validate && c.calls%28==0) {
            State reference{};
            lj_grad_v(q,reference.data(),dim,&c.liquid);
            double s=0,n=0;
            for(int k=0;k<D;k++) {s+=pow(g[k]-reference[k],2); n+=reference[k]*reference[k];}
            if(!(s<=1e-24*n)) throw std::runtime_error("buffered force mismatch");
        }
        return;
    }
    if((c.calls-1) % c.period == 0) {
        if(c.period==1) {lj_grad_v(q,g,dim,&c.liquid); c.builds++;}
        else {refresh(c,q); std::copy(c.gradient.begin(),c.gradient.end(),g);}
    } else predict(c,q,g);
}

static double rel(const State& a,const State& b) {
    double s=0,n=0;
    for(int k=0;k<D;k++) {s+=pow(a[k]-b[k],2); n+=b[k]*b[k];}
    return sqrt(s/n);
}
static std::bitset<N*N> membership(const Cache& c) {
    std::bitset<N*N> mask;
    for(auto& p:c.pairs) mask.set(p.i*N+p.j);
    return mask;
}

// Isolate the vector error contributed by entering and leaving pairs.
static double crossing_error(const Cache& old,const Cache& current,const State& q,const State& exact) {
    auto before=membership(old), after=membership(current);
    State error{};
    for(auto& p:current.pairs) if(!before[p.i*N+p.j]) {
        double d[3]={p.dx,p.dy,p.dz};
        for(int k=0;k<3;k++) {
            double g=p.phi1*d[k]; error[3*p.i+k]-=g; error[3*p.j+k]+=g;
        }
    }
    for(auto& p:old.pairs) if(!after[p.i*N+p.j]) {
        double d[3]={p.dx,p.dy,p.dz},delta[3],dot=0;
        for(int k=0;k<3;k++) {
            int i=3*p.i+k,j=3*p.j+k;
            delta[k]=(q[i]-old.anchor[i])-(q[j]-old.anchor[j]); dot+=d[k]*delta[k];
        }
        for(int k=0;k<3;k++) {
            double g=p.phi1*(d[k]+delta[k])+p.phi2*dot*d[k];
            error[3*p.i+k]+=g; error[3*p.j+k]-=g;
        }
    }
    double s=0,n=0;
    for(int k=0;k<D;k++) {s+=error[k]*error[k]; n+=exact[k]*exact[k];}
    return sqrt(s/n);
}

int main() {
    Cache c,probe;
    auto& l=c.liquid;
    l.n_atoms=N; l.L=cbrt(N/.8442); l.inv_L=1/l.L; l.ron2=4; l.rc2=6.25; l.inv_span=1/2.25;
    probe.liquid=l; State q{},v{},g{},estimate{};
    init_fcc_and_equilibrate(q.data(),v.data(),g.data(),&l,.85);
    State q0=q,v0=v;
    double e0=total_energy(q.data(),v.data(),g.data(),&l);
    Hist ref{};
    constexpr int lags[]={1,2,4,8,16,32,64};
    std::array<std::vector<double>,7> errors,turnover,crossings;
    std::bitset<N*N> mask;
    for(int t=0;t<10000;t++) {
        if(t%100==0) {refresh(c,q.data()); mask=membership(c);}
        eml_symplectic_step(q.data(),v.data(),g.data(),D,.001,1,lj_grad_v,&l,&BASE_VERLET);
        int lag=t%100+1;
        for(int j=0;j<7;j++) if(lag==lags[j]) {
            refresh(probe,q.data());
            lj_grad_v(q.data(),g.data(),D,&l);
            if(rel(probe.gradient,g)>1e-12) throw std::runtime_error("cached gradient mismatch");
            predict(c,q.data(),estimate.data()); errors[j].push_back(rel(estimate,g));
            crossings[j].push_back(crossing_error(c,probe,q,g));
            turnover[j].push_back((mask^membership(probe)).count()/double(mask.count()));
        }
        if(lag==100) accum_rdf(q.data(),N,l.L,l.inv_L,100,l.L/2,ref.data());
    }
    normalize_rdf(ref.data(),100,l.L/2,N,l.L,100);
    for(int j=0;j<7;j++) {
        auto &a=errors[j], &b=turnover[j], &x=crossings[j];
        std::sort(x.begin(),x.end());
        std::sort(a.begin(),a.end()); std::sort(b.begin(),b.end());
        printf("{\"lag\":%.3f,\"anchors\":100,\"median_force_error\":%.9g,\"p95_force_error\":%.9g,\"median_changed_pairs_fraction\":%.9g,\"median_crossing_force_error\":%.9g}\n",
               lags[j]*.001,(a[49]+a[50])/2,a[94],(b[49]+b[50])/2,(x[49]+x[50])/2);
    }
    for(int steps:{700,1400}) for(int period:{1,2,4,0}) {
        c.period=period; c.buffered=period==0;
        std::vector<double> times; double rms=0,rdf=0;
        for(int trial=0;trial<4;trial++) {
            q=q0; v=v0; c.calls=c.builds=0; c.validate=trial==3; Hist h{}; double sum=0;
            double start=now_ms();
            for(int s=1;s<=steps;s++) {
                eml_symplectic_step(q.data(),v.data(),g.data(),D,10./steps,1,callback,&c,&BASE_PEFRL);
                if(trial==3 && s%(steps/100)==0) {
                    double e=total_energy(q.data(),v.data(),g.data(),&l);
                    sum+=pow((e-e0)/e0,2);
                    accum_rdf(q.data(),N,l.L,l.inv_L,100,l.L/2,h.data());
                }
            }
            if(trial!=3) times.push_back(now_ms()-start);
            else {
                rms=sqrt(sum/100); normalize_rdf(h.data(),100,l.L/2,N,l.L,100);
                for(int b=0;b<100;b++) rdf+=pow(h[b]-ref[b],2);
                rdf=sqrt(rdf/100);
            }
        }
        if(c.calls!=4*steps || (!c.buffered && c.builds!=4*steps/period)) throw std::runtime_error("refresh schedule mismatch");
        std::sort(times.begin(),times.end());
        printf("{\"steps\":%d,\"refresh_every_calls\":%d,\"method\":\"%s\",\"all_pairs_scans\":%d,\"exact_force_calls\":%d,\"linear_calls\":%d,\"median_ms\":%.5f,\"relative_rms_energy_drift\":%.9g,\"rdf_l2\":%.9g,\"passes\":%s}\n",
               steps,period,c.buffered?"buffered_exact":period==1?"direct":"tangent",c.builds,c.buffered?c.calls:c.builds,c.buffered?0:c.calls-c.builds,times[1],rms,rdf,rms<=1e-5 && rdf<=.05?"true":"false");
    }
}
