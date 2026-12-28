// Bit-exact OpenMP C++ kernel for routed R3-1b hardware arithmetic:
//   1. r3_clog8_matmul_i32  (row8_r3_q10_24b & row8_r3_q14_32b, 0 multipliers, no max-shift)
//   2. real_log8_matmul_i32 (Mode 0 / hardware/r1_local/pe.sv 1/8-oct Q14, 0 multipliers)
//   3. fp8_q14_complex_matmul (row8_fp8_q14 single shared complex scale + Q14 truncation)
// Compiled locally at $0 via: g++ -O3 -march=native -fopenmp -shared -fPIC

#include <cmath>
#include <cstdint>

extern "C" {

void r3_clog8_matmul_i32(
    const int32_t* ux, const int32_t* thx, const float* sx,
    const int32_t* uw, const int32_t* thw, const float* sw,
    const int32_t* atten_cos, const int32_t* atten_sin, const uint8_t* sin_zero,
    const int32_t* exp2_64,
    float* out_re, float* out_im,
    int32_t M, int32_t N, int32_t K, int32_t acc_frac_bits
) {
    const float q_inv = 1.0f / static_cast<float>(1 << acc_frac_bits);

    #pragma omp parallel for schedule(static)
    for (int32_t m = 0; m < M; ++m) {
        const int32_t* ux_m = ux + static_cast<int64_t>(m) * K;
        const int32_t* thx_m = thx + static_cast<int64_t>(m) * K;
        const float sx_m = sx[m];
        float* ore_m = out_re + static_cast<int64_t>(m) * N;
        float* oim_m = out_im + static_cast<int64_t>(m) * N;

        for (int32_t n = 0; n < N; ++n) {
            const int32_t* uw_n = uw + static_cast<int64_t>(n) * K;
            const int32_t* thw_n = thw + static_cast<int64_t>(n) * K;
            int64_t acc_re = 0;
            int64_t acc_im = 0;

            for (int32_t k = 0; k < K; ++k) {
                const int32_t u_a = ux_m[k];
                const int32_t u_b = uw_n[k];
                if (u_a == 0 || u_b == 0) continue;

                const int32_t k_step = u_a + u_b - 2;
                const int32_t th = (thx_m[k] + thw_n[k]) & 0xFF;
                const int32_t q = (th >> 6) & 3;
                const int32_t rem = th & 0x3F;
                const int32_t odd_q = (q == 1 || q == 3);
                const int32_t m_oct = (rem > 32) ? (64 - rem) : rem;
                const int32_t swap_cs = odd_q ? (rem < 32) : (rem > 32);

                const int32_t k64_base = k_step << 2;
                const int32_t kc = k64_base + atten_cos[m_oct];
                const int32_t ks = k64_base + atten_sin[m_oct];
                const uint8_t sz = sin_zero[m_oct];

                const int32_t k_re = swap_cs ? ks : kc;
                const int32_t k_im = swap_cs ? kc : ks;
                const int32_t sh_re = k_re >> 6;
                const int32_t sh_im = k_im >> 6;

                int32_t vre = 0;
                if (!(swap_cs && sz) && sh_re < 31) {
                    vre = exp2_64[k_re & 0x3F] >> sh_re;
                }
                int32_t vim = 0;
                if (!(!swap_cs && sz) && sh_im < 31) {
                    vim = exp2_64[k_im & 0x3F] >> sh_im;
                }

                if (q == 1 || q == 2) vre = -vre;
                if (q == 2 || q == 3) vim = -vim;
                acc_re += vre;
                acc_im += vim;
            }
            const float sc = sx_m * sw[n] * q_inv;
            ore_m[n] = static_cast<float>(acc_re) * sc;
            oim_m[n] = static_cast<float>(acc_im) * sc;
        }
    }
}

void real_log8_matmul_i32(
    const int32_t* xm, const int32_t* xs, const float* sx,
    const int32_t* wm, const int32_t* ws, const float* sw,
    const int32_t* exp2_8,
    float* out,
    int32_t M, int32_t N, int32_t K, int32_t acc_frac_bits
) {
    const float q_inv = 1.0f / static_cast<float>(1 << acc_frac_bits);

    #pragma omp parallel for schedule(static)
    for (int32_t m = 0; m < M; ++m) {
        const int32_t* xm_m = xm + static_cast<int64_t>(m) * K;
        const int32_t* xs_m = xs + static_cast<int64_t>(m) * K;
        const float sx_m = sx[m];
        float* out_m = out + static_cast<int64_t>(m) * N;

        for (int32_t n = 0; n < N; ++n) {
            const int32_t* wm_n = wm + static_cast<int64_t>(n) * K;
            const int32_t* ws_n = ws + static_cast<int64_t>(n) * K;
            int64_t acc = 0;
            for (int32_t k = 0; k < K; ++k) {
                const int32_t a = xm_m[k];
                const int32_t b = wm_n[k];
                if (a == 0 || b == 0) continue;
                const int32_t ks = a + b - 2;
                const int32_t sh = ks >> 3;
                if (sh >= 31) continue;
                int32_t v = exp2_8[ks & 7] >> sh;
                if (xs_m[k] ^ ws_n[k]) v = -v;
                acc += v;
            }
            out_m[n] = static_cast<float>(acc) * (sx_m * sw[n] * q_inv);
        }
    }
}

void fp8_q14_complex_matmul(
    const float* xr, const float* xi, const float* sx,
    const float* wr, const float* wi, const float* sw,
    float* out_re, float* out_im,
    int32_t M, int32_t N, int32_t K, int32_t frac_bits
) {
    const float q_scale = static_cast<float>(1 << frac_bits);
    const float q_inv = 1.0f / q_scale;

    #pragma omp parallel for schedule(static)
    for (int32_t m = 0; m < M; ++m) {
        const float* xr_m = xr + static_cast<int64_t>(m) * K;
        const float* xi_m = xi + static_cast<int64_t>(m) * K;
        const float sx_m = sx[m];
        float* ore_m = out_re + static_cast<int64_t>(m) * N;
        float* oim_m = out_im + static_cast<int64_t>(m) * N;

        for (int32_t n = 0; n < N; ++n) {
            const float* wr_n = wr + static_cast<int64_t>(n) * K;
            const float* wi_n = wi + static_cast<int64_t>(n) * K;
            int64_t acc_re = 0;
            int64_t acc_im = 0;
            for (int32_t k = 0; k < K; ++k) {
                const float ar = xr_m[k];
                const float ai = xi_m[k];
                const float br = wr_n[k];
                const float bi = wi_n[k];
                const int64_t prr = static_cast<int64_t>(std::trunc(ar * br * q_scale));
                const int64_t pii = static_cast<int64_t>(std::trunc(ai * bi * q_scale));
                const int64_t pri = static_cast<int64_t>(std::trunc(ar * bi * q_scale));
                const int64_t pir = static_cast<int64_t>(std::trunc(ai * br * q_scale));
                acc_re += (prr - pii);
                acc_im += (pri + pir);
            }
            const float sc = sx_m * sw[n] * q_inv;
            ore_m[n] = static_cast<float>(acc_re) * sc;
            oim_m[n] = static_cast<float>(acc_im) * sc;
        }
    }
}

}  // extern "C"
