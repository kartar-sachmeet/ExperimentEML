#include <cmath>
#include <cblas.h>

// All inputs are finite. The sentinel makes exp2 underflow to zero.
inline float encode(float x) {
    return x == 0 ? -1e20f : log2f(fabsf(x));
}
extern "C" void prepare(int n, const float *w, float *logs) {
    #pragma omp simd
    for(int i=0;i<n;i++) logs[i]=encode(w[i]);
}

template<int mode, int block>
void project(int m,int n,int k,const float *x,const float *w,
             const float *logs,float *lx,float *y) {
    if constexpr(mode) prepare(m*k,x,lx);
    for(int t=0;t<m;t+=block) {
        for(int r=0;r<n;r++) {
            float a=0,b=0,c=0,d=0;
            #pragma omp simd reduction(+:a,b,c,d)
            for(int j=0;j<k;j++) {
                int i=r*k+j;
                float v=w[i], l=mode==2 ? logs[i] : encode(v);
                auto term=[&](int h){
                    int p=(t+h)*k+j;
                    if constexpr(!mode) return v*x[p];
                    float mag=exp2f(l+lx[p]);
                    return copysignf(mag, v) * copysignf(1.f,x[p]);
                };
                a+=term(0);
                if constexpr(block==4) {
                    b+=term(1); c+=term(2); d+=term(3);
                }
            }
            y[t*n+r]=a;
            if constexpr(block==4) {
                y[(t+1)*n+r]=b; y[(t+2)*n+r]=c; y[(t+3)*n+r]=d;
            }
        }
    }
}
extern "C" void run(int mode,int m,int n,int k,const float *x,const float *w,
                    const float *logs,float *lx,float *y) {
    if(mode==3) {
        cblas_sgemm(CblasRowMajor,CblasNoTrans,CblasTrans,m,n,k,1,x,k,w,k,0,y,n);
        return;
    }
    using Fn=decltype(&project<0,1>);
    static Fn f[2][3]={{project<0,1>,project<1,1>,project<2,1>},
                       {project<0,4>,project<1,4>,project<2,4>}};
    f[m>1][mode](m,n,k,x,w,logs,lx,y);
}
