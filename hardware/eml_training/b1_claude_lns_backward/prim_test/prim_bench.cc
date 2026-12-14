#include "prim_model.cc"
#include <cstdio>
#include <cstdint>
#include <vector>
// stdin: N lines "a b l q x ly" (hex, signed fields as two's complement 64-bit hex)
// stdout: per input line: s la sa za ya oa ua fq cx cl sh (aligned by latency)
int main(){
  cxxrtl_design::p_prim__top t;
  std::vector<uint64_t> A,B,L,Q,X,LY; unsigned long long a,b,l,q,x,ly;
  while(scanf("%llx %llx %llx %llx %llx %llx",&a,&b,&l,&q,&x,&ly)==6){A.push_back(a);B.push_back(b);L.push_back(l);Q.push_back(q);X.push_back(x);LY.push_back(ly);}
  size_t n=A.size(); const int LAT=6;
  std::vector<uint64_t> s(n),la(n),sa(n),za(n),ya(n),oa(n),ua(n),fq(n),cx(n),cl(n),sh(n);
  for(size_t c=0;c<n+LAT+1;c++){
    size_t i=c<n?c:n-1;
    t.p_a.set<uint64_t>(A[i]); t.p_b.set<uint64_t>(B[i]); t.p_l.set<uint64_t>(L[i]&((1ULL<<36)-1));
    t.p_q.set<uint64_t>(Q[i]&((1ULL<<34)-1)); t.p_x.set<uint64_t>(X[i]&((1ULL<<36)-1)); t.p_ly.set<uint64_t>(LY[i]&0xffffffffULL);
    t.eval();
    if(c<n) sh[c]=t.p_sh.get<uint64_t>();
    t.p_clk.set<bool>(true); t.step(); t.p_clk.set<bool>(false); t.step();
    // after edge number c+1, a unit of latency k shows input c+1-k
    auto put=[&](int k,std::vector<uint64_t>&v,uint64_t val){ long j=(long)c+1-k; if(j>=0&&j<(long)n) v[j]=val; };
    put(4,s,t.p_s.get<uint64_t>()); put(6,la,t.p_la.get<uint64_t>()); put(6,sa,t.p_sa.get<bool>()); put(6,za,t.p_za.get<bool>());
    put(6,ya,t.p_ya.get<uint64_t>()); put(6,oa,t.p_oa.get<bool>()); put(6,ua,t.p_ua.get<bool>());
    put(2,fq,t.p_fq.get<uint64_t>()); put(2,cx,t.p_cx.get<uint64_t>()); put(2,cl,t.p_cl.get<uint64_t>());
  }
  for(size_t i=0;i<n;i++) printf("%llx %llx %llx %llx %llx %llx %llx %llx %llx %llx %llx\n",(unsigned long long)s[i],(unsigned long long)la[i],(unsigned long long)sa[i],(unsigned long long)za[i],(unsigned long long)ya[i],(unsigned long long)oa[i],(unsigned long long)ua[i],(unsigned long long)fq[i],(unsigned long long)cx[i],(unsigned long long)cl[i],(unsigned long long)sh[i]);
}
