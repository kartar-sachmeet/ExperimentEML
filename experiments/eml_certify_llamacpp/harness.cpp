// Thin C ABI over the real ggml library. No kernel is reimplemented here: every function
// builds a ggml graph and runs it, or calls a function exported by libggml-base/libggml-cpu.
#include "ggml.h"
#include "ggml-cpu.h"
#include "ggml-alloc.h"
#include "ggml-backend.h"
#include "ggml-quants.h"
#include "quants.h"
#include <cstring>
#include <vector>

#define API extern "C" __attribute__((visibility("default")))

namespace {
struct Ctx {
    ggml_context * c;
    explicit Ctx(size_t bytes) { c = ggml_init({bytes + (size_t) (16u << 20), nullptr, false}); }
    ~Ctx() { ggml_free(c); }
};
void run(ggml_context * c, ggml_tensor * out, int threads) {
    ggml_cgraph * g = ggml_new_graph(c);
    ggml_build_forward_expand(g, out);
    ggml_graph_compute_with_ctx(c, g, threads);
}
}

API void au_init() { ggml_cpu_init(); }

// data moves in and out in the tensor's own storage type
API int au_unary(int op, int type, int64_t ne0, int64_t rows, const void * in, void * out) {
    const size_t nb = ggml_row_size((ggml_type) type, ne0) * rows;
    Ctx x(4 * nb);
    ggml_tensor * a = ggml_new_tensor_2d(x.c, (ggml_type) type, ne0, rows);
    memcpy(a->data, in, nb);
    ggml_tensor * r = ggml_unary(x.c, a, (ggml_unary_op) op);
    run(x.c, r, 1);
    memcpy(out, r->data, nb);
    return 0;
}

API int au_glu(int op, int type, int64_t ne0, int64_t rows, const void * a_, const void * b_, void * out) {
    const size_t nb = ggml_row_size((ggml_type) type, ne0) * rows;
    Ctx x(6 * nb);
    ggml_tensor * a = ggml_new_tensor_2d(x.c, (ggml_type) type, ne0, rows);
    ggml_tensor * b = ggml_new_tensor_2d(x.c, (ggml_type) type, ne0, rows);
    memcpy(a->data, a_, nb);
    memcpy(b->data, b_, nb);
    ggml_tensor * r = ggml_glu_split(x.c, a, b, (ggml_glu_op) op);
    run(x.c, r, 1);
    memcpy(out, r->data, nb);
    return 0;
}

// kind: 0 = norm, 1 = rms_norm, 2 = rms_norm followed by mul(w) (the backend may fuse it)
API int au_norm(int kind, int type, int64_t ne0, int64_t rows, float eps, const void * in, const float * w, void * out) {
    const size_t nb = ggml_row_size((ggml_type) type, ne0) * rows;
    Ctx x(8 * nb);
    ggml_tensor * a = ggml_new_tensor_2d(x.c, (ggml_type) type, ne0, rows);
    memcpy(a->data, in, nb);
    ggml_tensor * r = kind == 0 ? ggml_norm(x.c, a, eps) : ggml_rms_norm(x.c, a, eps);
    if (kind == 2) {
        ggml_tensor * tw = ggml_new_tensor_1d(x.c, GGML_TYPE_F32, ne0);
        memcpy(tw->data, w, ne0 * sizeof(float));
        r = ggml_mul(x.c, r, tw);
    }
    run(x.c, r, 1);
    memcpy(out, r->data, nb);
    return 0;
}

// mask_type < 0: no mask. The mask is [ne0, rows] in its own type. logits are [ne0, rows, heads].
API int au_softmax(int64_t ne0, int64_t rows, int64_t heads, float scale, float max_bias,
                   const float * in, int mask_type, const void * mask, float * out) {
    const size_t nb = ne0 * rows * heads * sizeof(float);
    Ctx x(8 * nb);
    ggml_tensor * a = ggml_new_tensor_3d(x.c, GGML_TYPE_F32, ne0, rows, heads);
    memcpy(a->data, in, nb);
    ggml_tensor * m = nullptr;
    if (mask_type >= 0) {
        m = ggml_new_tensor_2d(x.c, (ggml_type) mask_type, ne0, rows);
        memcpy(m->data, mask, ggml_nbytes(m));
    }
    ggml_tensor * r = ggml_soft_max_ext(x.c, a, m, scale, max_bias);
    run(x.c, r, 1);
    memcpy(out, r->data, nb);
    return 0;
}

// final-logit softcap as llama.cpp builds it: scale(1/c), tanh, scale(c)
API int au_softcap(int64_t n, float cap, const float * in, float * out) {
    Ctx x(16 * n * sizeof(float));
    ggml_tensor * a = ggml_new_tensor_1d(x.c, GGML_TYPE_F32, n);
    memcpy(a->data, in, n * sizeof(float));
    ggml_tensor * r = ggml_scale(x.c, ggml_tanh(x.c, ggml_scale(x.c, a, 1.0f / cap)), cap);
    run(x.c, r, 1);
    memcpy(out, r->data, n * sizeof(float));
    return 0;
}

// input is [ne0, 1, npos]
API int au_rope(int type, int64_t ne0, int64_t npos, int n_dims, int mode, int n_ctx_orig, float base, float scale,
                float ext, float attn, float beta_fast, float beta_slow, const int32_t * pos, const float * factors,
                const void * in, void * out) {
    const size_t nb = ggml_row_size((ggml_type) type, ne0) * npos;
    Ctx x(8 * nb + 4096 * npos);
    ggml_tensor * a = ggml_new_tensor_3d(x.c, (ggml_type) type, ne0, 1, npos);
    memcpy(a->data, in, nb);
    ggml_tensor * p = ggml_new_tensor_1d(x.c, GGML_TYPE_I32, npos);
    memcpy(p->data, pos, npos * sizeof(int32_t));
    ggml_tensor * f = nullptr;
    if (factors) {
        f = ggml_new_tensor_1d(x.c, GGML_TYPE_F32, n_dims / 2);
        memcpy(f->data, factors, n_dims / 2 * sizeof(float));
    }
    ggml_tensor * r = ggml_rope_ext(x.c, a, p, f, n_dims, mode, n_ctx_orig, base, scale, ext, attn, beta_fast, beta_slow);
    run(x.c, r, 1);
    memcpy(out, r->data, nb);
    return 0;
}

API size_t au_row_size(int type, int64_t n) { return ggml_row_size((ggml_type) type, n); }
API void au_quantize_ref(int type, const float * x, void * y, int64_t n) {
    if (type == GGML_TYPE_Q8_K) { quantize_row_q8_K_ref(x, (block_q8_K *) y, n); return; } // no from_float_ref in the traits table
    ggml_get_type_traits((ggml_type) type)->from_float_ref(x, y, n);
}
API void au_quantize_cpu(int type, const float * x, void * y, int64_t n) { ggml_get_type_traits_cpu((ggml_type) type)->from_float(x, y, n); }
API void au_dequantize(int type, const void * x, float * y, int64_t n) {
    if (type == GGML_TYPE_Q8_K) { dequantize_row_q8_K((const block_q8_K *) x, y, n); return; }
    if (type == GGML_TYPE_Q8_1) { // no to_float upstream; same first 34 bytes as q8_0
        const block_q8_1 * b = (const block_q8_1 *) x;
        for (int64_t i = 0; i < n / QK8_1; i++) for (int j = 0; j < QK8_1; j++) y[i*QK8_1 + j] = b[i].qs[j]*ggml_fp16_to_fp32(b[i].d);
        return;
    }
    ggml_get_type_traits((ggml_type) type)->to_float(x, y, n);
}
API size_t au_quantize_chunk(int type, const float * x, void * y, int64_t rows, int64_t n, const float * imatrix) {
    return ggml_quantize_chunk((ggml_type) type, x, y, 0, rows, n, imatrix);
}
API int au_validate(int type, const void * y, size_t nbytes) { return ggml_validate_row_data((ggml_type) type, y, nbytes); }
API int au_vec_dot_type(int type) { return ggml_get_type_traits_cpu((ggml_type) type)->vec_dot_type; }
API float au_vec_dot(int type, int n, const void * x, const void * y) {
    float s = 0;
    ggml_get_type_traits_cpu((ggml_type) type)->vec_dot(n, &s, 0, x, 0, y, 0, 1);
    return s;
}
API float au_vec_dot_generic(int type, int n, const void * x, const void * y) {
    float s = 0;
    switch (type) {
#define D(T, f) case GGML_TYPE_##T: f(n, &s, 0, x, 0, y, 0, 1); break
        D(Q4_0, ggml_vec_dot_q4_0_q8_0_generic);
        D(Q4_1, ggml_vec_dot_q4_1_q8_1_generic);
        D(Q5_0, ggml_vec_dot_q5_0_q8_0_generic);
        D(Q5_1, ggml_vec_dot_q5_1_q8_1_generic);
        D(Q8_0, ggml_vec_dot_q8_0_q8_0_generic);
        D(Q2_K, ggml_vec_dot_q2_K_q8_K_generic);
        D(Q3_K, ggml_vec_dot_q3_K_q8_K_generic);
        D(Q4_K, ggml_vec_dot_q4_K_q8_K_generic);
        D(Q6_K, ggml_vec_dot_q6_K_q8_K_generic);
        default: return 0.0f/0.0f;
    }
    return s;
}

// out = mul_mat(W[n, wrows] in type wtype, X[n, xrows] f32). repack=1 puts W in the CPU repack buffer,
// which is what llama.cpp does by default. Returns 1 if a repack buffer was requested but not available,
// 2 if the op is not supported there.
API int au_mul_mat(int wtype, int64_t n, int64_t wrows, int64_t xrows, const float * W, const float * X, float * out, int repack) {
    ggml_context * c = ggml_init({(size_t) 1 << 20, nullptr, true});
    ggml_tensor * w = ggml_new_tensor_2d(c, (ggml_type) wtype, n, wrows);
    ggml_context * cx = ggml_init({(size_t) 1 << 20, nullptr, true});
    ggml_tensor * xt = ggml_new_tensor_2d(cx, GGML_TYPE_F32, n, xrows);
    ggml_tensor * r = ggml_mul_mat(cx, w, xt);
    ggml_backend_t be = ggml_backend_cpu_init();
    ggml_backend_cpu_set_n_threads(be, 1);
    ggml_backend_buffer_type_t bt = ggml_backend_cpu_buffer_type();
    int rc = 0;
    if (repack) {
        ggml_backend_dev_t dev = ggml_backend_get_device(be);
        auto get = (ggml_backend_dev_get_extra_bufts_t) ggml_backend_reg_get_proc_address(
            ggml_backend_dev_backend_reg(dev), "ggml_backend_dev_get_extra_bufts");
        ggml_backend_buffer_type_t * b = get ? get(dev) : nullptr;
        bt = nullptr;
        for (; b && *b; b++) if (strcmp(ggml_backend_buft_name(*b), "CPU_REPACK") == 0) bt = *b;
        if (!bt) rc = 1;
    }
    if (rc == 0) {
        ggml_backend_buffer_t bw = ggml_backend_alloc_ctx_tensors_from_buft(c, bt);
        ggml_backend_buffer_t bx = ggml_backend_alloc_ctx_tensors_from_buft(cx, ggml_backend_cpu_buffer_type());
        if (repack && !ggml_backend_supports_op(be, r)) {
            rc = 2;
        } else {
            std::vector<char> q(ggml_nbytes(w));
            if (ggml_is_quantized((ggml_type) wtype)) ggml_quantize_chunk((ggml_type) wtype, W, q.data(), 0, wrows, n, nullptr);
            else if (wtype == GGML_TYPE_F32) memcpy(q.data(), W, q.size());
            else ggml_get_type_traits_cpu((ggml_type) wtype)->from_float(W, q.data(), n * wrows);
            ggml_backend_tensor_set(w, q.data(), 0, q.size());
            ggml_backend_tensor_set(xt, X, 0, ggml_nbytes(xt));
            ggml_cgraph * g = ggml_new_graph(cx);
            ggml_build_forward_expand(g, r);
            if (ggml_backend_graph_compute(be, g) != GGML_STATUS_SUCCESS) rc = 3;
            ggml_backend_tensor_get(r, out, 0, ggml_nbytes(r));
        }
        ggml_backend_buffer_free(bw);
        ggml_backend_buffer_free(bx);
    }
    ggml_backend_free(be);
    ggml_free(cx);
    ggml_free(c);
    return rc;
}
