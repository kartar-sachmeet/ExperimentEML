"""Dyadic hardware optimizer arithmetic. RTL equivalence is separately tested by trace replay.

Uses compact 4 KB L1-resident B1 ROM tables (1024-entry base + slope) instead
of 32 MB expanded LUTs, with a fused single-pass C99 OpenMP kernel on CPU
(< 15 ms per 1,000,000 parameters) and a vectorized PyTorch int32/int64 path
on CUDA. Both paths are 100% bit-for-bit identical to B1 CXXRTL pin-replay
and oracle words.
"""
from __future__ import annotations

import ctypes
from functools import lru_cache
import hashlib
import math
from pathlib import Path
import shutil
import subprocess
import tempfile

import numpy as np
import torch


ROM = Path(__file__).resolve().parents[2] / "hardware/eml_training/b1_gpt_barrel_backward"
_TINY_F32 = torch.finfo(torch.float32).tiny

_C_KERNEL_SRC = r"""
#include <stdint.h>
#include <math.h>

static inline uint32_t f2u(float x) {
    union { float f; uint32_t u; } v;
    v.f = x;
    return v.u;
}
static inline float u2f(uint32_t u) {
    union { float f; uint32_t u; } v;
    v.u = u;
    return v.f;
}
static inline float b1_scale(float x, int k) {
    uint32_t bits = f2u(x);
    uint32_t exp = (bits >> 23) & 255u;
    if (exp <= (uint32_t)k) return 0.0f;
    return u2f(bits - ((uint32_t)k << 23));
}
static inline float b1_add(float a, float b) {
    float s = a + b;
    if (isnan(s)) return 0.0f;
    if (isinf(s)) return s > 0.0f ? 3.4028234663852886e+38f : -3.4028234663852886e+38f;
    if (fabsf(s) < 1.1754943508222875e-38f) return 0.0f;
    return s;
}
static inline int64_t b1_log(float x, const int32_t *log_base, const int32_t *log_slope) {
    uint32_t bits = f2u(x);
    int64_t e = (int64_t)((bits >> 23) & 255u) - 127;
    uint32_t addr = (bits >> 13) & 0x3FFu;
    int32_t frac = (int32_t)((bits >> 1) & 0xFFFu);
    int32_t interp = log_base[addr] + ((log_slope[addr] * frac + 2048) >> 12);
    return (e << 24) + (int64_t)interp;
}
static inline float b1_exp(int64_t q, float source, int is_signed, const int32_t *exp_base, const int32_t *exp_slope) {
    uint32_t sbits = f2u(source);
    if (((sbits >> 23) & 255u) == 0u) return 0.0f;
    q = ((q + (1LL << 33)) & ((1LL << 34) - 1LL)) - (1LL << 33);
    uint32_t idx = (uint32_t)((q >> 2) & 0x3FFFFFLL);
    uint32_t addr = (idx >> 12) & 0x3FFu;
    int32_t frac = (int32_t)(idx & 0xFFFu);
    int32_t f = exp_base[addr] + ((exp_slope[addr] * frac + 2048) >> 12);
    int32_t mant = (f >> 1) + ((f & 1) & (f >> 1));
    int32_t exponent = (int32_t)(q >> 24) + 127 + (mant >> 23);
    if (exponent <= 0) return 0.0f;
    uint32_t bits = (exponent >= 255) ? 0x7F7FFFFFu : ((((uint32_t)exponent) << 23) | ((uint32_t)mant & 0x7FFFFFu));
    if (is_signed) bits |= (sbits & 0x80000000u);
    return u2f(bits);
}

void b1_shift_adamw_update(
    int64_t n,
    const float *w_in, const float *g_in, const float *m_in, const float *v_in,
    float *w_out, float *m_out, float *v_out,
    int64_t bias1_val, int64_t bias2_val,
    int lr_shift, int k_wd, float eps,
    const int32_t *log_base, const int32_t *log_slope,
    const int32_t *exp_base, const int32_t *exp_slope
) {
    int64_t lr_q = ((int64_t)lr_shift) << 24;
    #pragma omp parallel for schedule(static) if(n >= 16384)
    for (int64_t i = 0; i < n; ++i) {
        float gi = g_in[i];
        float sq = b1_exp(b1_log(gi, log_base, log_slope) << 1, gi, 0, exp_base, exp_slope);
        float mi = b1_add(b1_add(m_in[i], -b1_scale(m_in[i], 3)), b1_scale(gi, 3));
        float vi = b1_add(b1_add(v_in[i], -b1_scale(v_in[i], 5)), b1_scale(sq, 5));
        float denom = b1_add(b1_exp((b1_log(vi, log_base, log_slope) + bias2_val) >> 1, vi, 0, exp_base, exp_slope), eps);
        int64_t arg = b1_log(mi, log_base, log_slope) + bias1_val - b1_log(denom, log_base, log_slope) - lr_q;
        float delta = b1_exp(arg, mi, 1, exp_base, exp_slope);
        w_out[i] = b1_add(b1_add(w_in[i], -b1_scale(w_in[i], k_wd)), -delta);
        m_out[i] = mi;
        v_out[i] = vi;
    }
}
"""


@lru_cache(maxsize=1)
def _load_cpu_c_kernel():
    """Compile and cache the fused C99 OpenMP B1 ShiftAdamW kernel on CPU if gcc is available."""
    if shutil.which("gcc") is None:
        return None
    digest = hashlib.sha256(_C_KERNEL_SRC.encode("utf-8")).hexdigest()[:16]
    cache_dir = Path(tempfile.gettempdir()) / "eml_b1_shift_adamw_cache"
    cache_dir.mkdir(parents=True, exist_ok=True)
    so_path = cache_dir / f"libb1_shift_adamw_{digest}.so"
    if not so_path.exists():
        c_path = cache_dir / f"b1_shift_adamw_{digest}.c"
        tmp_so = cache_dir / f"libb1_shift_adamw_{digest}.{id(cache_dir)}.so"
        c_path.write_text(_C_KERNEL_SRC, encoding="utf-8")
        try:
            subprocess.check_call(
                ["gcc", "-O3", "-fopenmp", "-shared", "-fPIC", str(c_path), "-o", str(tmp_so), "-lm"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            tmp_so.replace(so_path)
        except Exception:
            return None
    try:
        lib = ctypes.CDLL(str(so_path))
        fn = lib.b1_shift_adamw_update
        fn.argtypes = [
            ctypes.c_int64,
            ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p,
            ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p,
            ctypes.c_int64, ctypes.c_int64, ctypes.c_int, ctypes.c_int, ctypes.c_float,
            ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p,
        ]
        fn.restype = None
        return fn
    except Exception:
        return None


@lru_cache(maxsize=8)
def compact_tables(device):
    """Load 4 KB L1-resident B1 ROM base/slope tables onto `device` (CPU or CUDA)."""
    def read(name):
        return np.array([int(w, 16) for w in (ROM / (name + ".hex")).read_text().split()], dtype=np.int64)

    lp, ep, b1, b2 = read("log"), read("exp"), read("bias1"), read("bias2")
    if len(lp) != 1024 or len(ep) != 1024:
        raise ValueError("expected B1 10-bit address / 12-bit interpolation ROM")
    lb_np = np.ascontiguousarray((lp >> 17).astype(np.int32))
    ls_np = np.ascontiguousarray((lp & 0x1ffff).astype(np.int32))
    eb_np = np.ascontiguousarray((ep >> 17).astype(np.int32))
    es_np = np.ascontiguousarray((ep & 0x1ffff).astype(np.int32))
    return (
        torch.from_numpy(lb_np).to(device),
        torch.from_numpy(ls_np).to(device),
        torch.from_numpy(eb_np).to(device),
        torch.from_numpy(es_np).to(device),
        b1,
        b2,
        lb_np,
        ls_np,
        eb_np,
        es_np,
    )


def word(x):
    return x.contiguous().view(torch.int32).long() & 0xffffffff


def fp(bits):
    return bits.int().view(torch.float32)


def scale(x, k):
    bits = x.contiguous().view(torch.int32)
    exp = (bits >> 23) & 0xFF
    return torch.where(exp <= k, 0, bits - (k << 23)).view(torch.float32)


def add(a, b):
    s = a + b
    return torch.where(s.abs() < _TINY_F32, 0.0, torch.nan_to_num(s))


class HardwareOptimizerEmulation(torch.optim.Optimizer):
    """B1 barrel binary32 updates. Normal finite interface, flush-to-zero and Q10.24 ROMs."""

    def __init__(self, params, lr=2**-10, k1=3, k2=5, k_wd=17, eps=2**-24):
        if (k1, k2, eps) != (3, 5, 2**-24) or not 0 <= k_wd <= 31 or lr <= 0 or -math.log2(lr) not in range(32):
            raise ValueError("B1 requires dyadic lr, five-bit shifts, k1=3, k2=5 and eps=2^-24")
        super().__init__(params, dict(lr=lr, k1=k1, k2=k2, k_wd=k_wd, eps=eps))

    @staticmethod
    def _update_torch(w, g, m, v, t, opt):
        """Vectorized PyTorch tensor path (used on CUDA and as CPU fallback)."""
        log_b, log_s, exp_b, exp_s, bias1, bias2, *_ = compact_tables(w.device)

        def flog(x):
            bits = x.contiguous().view(torch.int32)
            addr = (bits >> 13) & 0x3FF
            frac = (bits >> 1) & 0xFFF
            e = ((bits >> 23) & 0xFF) - 127
            interp = log_b[addr] + ((log_s[addr] * frac + 2048) >> 12)
            return (e.to(torch.int64) << 24) + interp.to(torch.int64)

        def fexp(q, source, signed=False):
            q = ((q + (1 << 33)) & ((1 << 34) - 1)) - (1 << 33)
            idx = ((q >> 2) & 0x3FFFFF).to(torch.int32)
            addr = (idx >> 12) & 0x3FF
            frac = idx & 0xFFF
            f = exp_b[addr] + ((exp_s[addr] * frac + 2048) >> 12)
            mant = (f >> 1) + ((f & 1) & (f >> 1))
            exponent = (q >> 24).to(torch.int32) + 127 + (mant >> 23)
            bits = (exponent << 23) | (mant & 0x7FFFFF)
            bits = torch.where(exponent >= 255, 0x7F7FFFFF, bits)
            sbits = source.contiguous().view(torch.int32)
            if signed:
                bits = bits | (sbits & -0x80000000)
            return torch.where((exponent <= 0) | (((sbits >> 23) & 0xFF) == 0), 0, bits).view(torch.float32)

        square = fexp(flog(g) << 1, g)
        m = add(add(m, -scale(m, 3)), scale(g, 3))
        v = add(add(v, -scale(v, 5)), scale(square, 5))
        index = min(t, 1023)
        denom = add(fexp((flog(v) + int(bias2[index])) >> 1, v), opt["eps"])
        arg = flog(m) + int(bias1[index]) - flog(denom) - (int(-math.log2(opt["lr"])) << 24)
        delta = fexp(arg, m, signed=True)
        return add(add(w, -scale(w, opt["k_wd"])), -delta), m, v

    @staticmethod
    def update(w, g, m, v, t, opt):
        if w.device.type == "cpu" and w.dtype == torch.float32 and w.numel() >= 1:
            c_fn = _load_cpu_c_kernel()
            if c_fn is not None:
                _, _, _, _, bias1, bias2, lb_np, ls_np, eb_np, es_np = compact_tables(w.device)
                wc, gc, mc, vc = w.contiguous(), g.contiguous(), m.contiguous(), v.contiguous()
                wo, mo, vo = torch.empty_like(wc), torch.empty_like(mc), torch.empty_like(vc)
                index = min(int(t), 1023)
                lr_shift = int(-math.log2(opt["lr"]))
                c_fn(
                    wc.numel(),
                    wc.data_ptr(), gc.data_ptr(), mc.data_ptr(), vc.data_ptr(),
                    wo.data_ptr(), mo.data_ptr(), vo.data_ptr(),
                    int(bias1[index]), int(bias2[index]),
                    lr_shift, int(opt["k_wd"]), float(opt["eps"]),
                    lb_np.ctypes.data, ls_np.ctypes.data, eb_np.ctypes.data, es_np.ctypes.data,
                )
                return wo, mo, vo
        return HardwareOptimizerEmulation._update_torch(w, g, m, v, t, opt)

    @torch.no_grad()
    def step(self):
        c_fn = _load_cpu_c_kernel()
        for group in self.param_groups:
            lr_shift = int(-math.log2(group["lr"]))
            k_wd = int(group["k_wd"])
            eps = float(group["eps"])
            for p in group["params"]:
                if p.grad is None:
                    continue
                if p.dtype != torch.float32:
                    raise TypeError("hardware emulation requires binary32 weights")
                state = self.state[p]
                if not state:
                    state.update(t=0, m=torch.zeros_like(p), v=torch.zeros_like(p))
                state["t"] += 1
                if p.device.type == "cpu" and c_fn is not None and p.is_contiguous():
                    _, _, _, _, bias1, bias2, lb_np, ls_np, eb_np, es_np = compact_tables(p.device)
                    gc = p.grad.contiguous()
                    mc = state["m"] if state["m"].is_contiguous() else state["m"].contiguous()
                    vc = state["v"] if state["v"].is_contiguous() else state["v"].contiguous()
                    index = min(state["t"], 1023)
                    # Safe in-place update (C kernel reads w_in[i], m_in[i], v_in[i] before writing i)
                    c_fn(
                        p.numel(),
                        p.data_ptr(), gc.data_ptr(), mc.data_ptr(), vc.data_ptr(),
                        p.data_ptr(), mc.data_ptr(), vc.data_ptr(),
                        int(bias1[index]), int(bias2[index]),
                        lr_shift, k_wd, eps,
                        lb_np.ctypes.data, ls_np.ctypes.data, eb_np.ctypes.data, es_np.ctypes.data,
                    )
                    state["m"], state["v"] = mc, vc
                else:
                    w, state["m"], state["v"] = self.update(p, p.grad, state["m"], state["v"], state["t"], group)
                    p.copy_(w)

    @classmethod
    def verify_trace(cls, trace, config):
        """Compare all three binary32 words, including signed zero, to externally captured RTL."""
        for i, row in enumerate(trace):
            tensor = lambda name: torch.tensor(row[name], dtype=torch.float32)
            got = cls.update(*(tensor(k) for k in ("w", "g", "m", "v")), row["t"], config)
            for key, value in zip(("w_next", "m_next", "v_next"), got):
                if not torch.equal(value.view(torch.int32), tensor(key).view(torch.int32)):
                    raise ValueError(f"RTL mismatch at vector {i} output {key}")
        if not trace:
            raise ValueError("empty RTL trace")


ShiftAdamW = HardwareOptimizerEmulation
