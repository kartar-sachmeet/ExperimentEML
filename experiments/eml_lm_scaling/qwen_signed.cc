// Inference only. CPU contiguous float64 buffers. No product of model values.
// Magnitudes below the logged domain (exact zeros) contribute exactly zero.
#include <cmath>
#include <algorithm>
#include <vector>
extern "C" void signed_dot(const double *x, const double *w, double *y,
                           int rows, int outputs, int width, int threads) {
    // Bound the activation and log working set for long prefix replays.
    // Each output still uses the same signed-log reduction in the same order.
    if (rows > 256 && width >= 512) {
        for (int i = 0; i < rows; i += 32)
            signed_dot(x + i * width, w, y + i * outputs,
                       std::min(32, rows - i), outputs, width, threads);
        return;
    }
    std::vector<double> lx(rows * width);
    for (int i=0; i<rows*width; ++i)
        lx[i] = x[i] == 0 ? -2000.0 : std::log(std::abs(x[i]));
    #pragma omp parallel num_threads(threads)
    {
        std::vector<double> lw(width);
        #pragma omp for schedule(static)
        for (int j=0; j<outputs; ++j) {
            const auto *wj=w+j*width;
            #pragma omp simd
            for (int k=0; k<width; ++k)
                lw[k] = wj[k] == 0 ? -2000.0 : std::log(std::abs(wj[k]));
            for (int i=0; i<rows; ++i) {
                const auto *xi=x+i*width;
                const auto *li=lx.data()+i*width;
                double sum=0;
                #pragma omp simd reduction(+:sum)
                for (int k=0; k<width; ++k) {
                    const double term=std::exp(li[k]+lw[k]);
                    sum += wj[k] >= 0
                        ? std::copysign(term,xi[k]) : -std::copysign(term,xi[k]);
                }
                y[i*outputs+j]=sum;
            }
        }
    }
}
