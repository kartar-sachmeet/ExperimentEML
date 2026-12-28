#define _POSIX_C_SOURCE 200809L
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include "fast_bilinear_kernels.h"

static int64_t a[65536*10], b[65536*10], out[2][65536*16];
static double now(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return 1e9*t.tv_sec + t.tv_nsec;
}
#define RUN(name, na, nb, no) do { \
    for (int n=256; n<=65536; n*=16) { \
        int reps=65536/n; \
        for(int trial=0;trial<14;++trial) { \
            double ns[2]; \
            for (int j=0;j<2;++j) { \
                int fast=(trial+j)%2; \
                double t=now(); \
                for(int rep=0;rep<reps;++rep){ \
                    if(fast) { for(int i=0;i<n;++i) name(a+i*na,b+i*nb,out[1]+i*no); } \
                    else { for(int i=0;i<n;++i) name##_ref(a+i*na,b+i*nb,out[0]+i*no); } \
                    __asm__ volatile("" ::: "memory"); \
                } \
                ns[fast]=(now()-t)/(reps*n); \
            } \
            if(memcmp(out[0],out[1],n*no*sizeof(int64_t))) abort(); \
            if(trial>=2) printf("%s %d %.6f %.6f\n",#name,n,ns[0],ns[1]); \
        } \
    } \
} while(0)
int main(void){
    srand(101);
    for(int i=0;i<65536*10;++i){
        a[i]=rand()%65536-32768;
        b[i]=rand()%65536-32768;
    }
#include "cases.inc"
}
