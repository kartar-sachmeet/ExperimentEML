"""ctypes bindings to the real ggml build, and the float64 / 256-bit Arb references."""
import ctypes as C
import math

import numpy as np
from flint import arb, ctx

import build

ctx.prec = 256

F32, F16, BF16 = 0, 1, 30
DTYPES = {"fp32": F32, "fp16": F16, "bf16": BF16}
Q = {"q4_0": 2, "q4_1": 3, "q5_0": 6, "q5_1": 7, "q8_0": 8, "q8_1": 9, "q2_K": 10, "q3_K": 11, "q4_K": 12, "q5_K": 13, "q6_K": 14, "q8_K": 15}
BLOCK = {k: (256 if k.endswith("K") else 32) for k in Q}
UNARY = {"tanh": 4, "elu": 5, "sigmoid": 7, "gelu": 8, "gelu_quick": 9, "silu": 10, "exp": 13, "expm1": 14, "softplus": 15, "gelu_erf": 16}
GLU = {"geglu": 1, "swiglu": 2, "geglu_erf": 4, "geglu_quick": 5}
SEEDS = range(20)

_f, _i, _l, _p = C.c_float, C.c_int, C.c_int64, C.c_void_p
_SIG = {
    "au_init": (None, []),
    "au_unary": (_i, [_i, _i, _l, _l, _p, _p]),
    "au_glu": (_i, [_i, _i, _l, _l, _p, _p, _p]),
    "au_norm": (_i, [_i, _i, _l, _l, _f, _p, _p, _p]),
    "au_softmax": (_i, [_l, _l, _l, _f, _f, _p, _i, _p, _p]),
    "au_softcap": (_i, [_l, _f, _p, _p]),
    "au_rope": (_i, [_i, _l, _l, _i, _i, _i, _f, _f, _f, _f, _f, _f, _p, _p, _p, _p]),
    "au_row_size": (C.c_size_t, [_i, _l]),
    "au_quantize_ref": (None, [_i, _p, _p, _l]),
    "au_quantize_cpu": (None, [_i, _p, _p, _l]),
    "au_dequantize": (None, [_i, _p, _p, _l]),
    "au_quantize_chunk": (C.c_size_t, [_i, _p, _p, _l, _l, _p]),
    "au_validate": (_i, [_i, _p, C.c_size_t]),
    "au_vec_dot_type": (_i, [_i]),
    "au_vec_dot": (_f, [_i, _i, _p, _p]),
    "au_vec_dot_generic": (_f, [_i, _i, _p, _p]),
    "au_mul_mat": (_i, [_i, _l, _l, _l, _p, _p, _p, _i]),
}
_ptr = lambda a: None if a is None else a.ctypes.data_as(_p)
_f32 = lambda a: np.ascontiguousarray(a, dtype=np.float32)


class Lib:
    """One build variant of ggml ('native', 'scalar' or 'debug')."""

    def __init__(self, variant="native"):
        self.variant = variant
        self.c = C.CDLL(str(build.build(variant)))
        for name, (res, args) in _SIG.items():
            fn = getattr(self.c, name)
            fn.restype, fn.argtypes = res, args
        self.c.au_init()

    # --- conversions: the production row functions (ref = ggml-base, cpu = ggml-cpu SIMD)
    def widen(self, h, dt, path="ref"):
        h = np.ascontiguousarray(h, dtype=np.uint16)
        out = np.empty(h.shape, np.float32)
        if path == "ref":
            self.c.au_dequantize(DTYPES[dt], _ptr(h), _ptr(out), h.size)
        else:
            fn = getattr(self.c, f"ggml_cpu_{dt}_to_fp32")
            fn.restype, fn.argtypes = None, [_p, _p, _l]
            fn(_ptr(h), _ptr(out), h.size)
        return out

    def narrow(self, x, dt, path="ref"):
        x = _f32(x)
        out = np.empty(x.shape, np.uint16)
        (self.c.au_quantize_ref if path == "ref" else self.c.au_quantize_cpu)(DTYPES[dt], _ptr(x), _ptr(out), x.size)
        return out

    def _enc(self, x, dt):
        return _f32(x) if dt == "fp32" else np.ascontiguousarray(x, dtype=np.uint16)

    # half-precision tensors are passed and returned as uint16 bit patterns
    def unary(self, op, x, dt="fp32", ne0=None):
        x = self._enc(x, dt)
        ne0 = ne0 or x.size
        out = np.empty_like(x)
        self.c.au_unary(UNARY[op], DTYPES[dt], ne0, x.size // ne0, _ptr(x), _ptr(out))
        return out

    def glu(self, op, a, b, dt="fp32", ne0=None):
        a, b = self._enc(a, dt), self._enc(b, dt)
        ne0 = ne0 or a.size
        out = np.empty_like(a)
        self.c.au_glu(GLU[op], DTYPES[dt], ne0, a.size // ne0, _ptr(a), _ptr(b), _ptr(out))
        return out

    def norm(self, x, eps, kind="rms_norm", dt="fp32", w=None):
        x = self._enc(np.atleast_2d(x), dt)
        out = np.empty_like(x)
        k = {"norm": 0, "rms_norm": 1, "rms_norm_mul": 2}[kind]
        self.c.au_norm(k, DTYPES[dt], x.shape[1], x.shape[0], eps, _ptr(x), None if w is None else _ptr(_f32(w)), _ptr(out))
        return out

    def softmax(self, x, mask=None, mask_dt="fp32", scale=1.0, max_bias=0.0):
        """x is [heads, rows, n]; mask is [rows, n]."""
        x = _f32(x)
        x = x.reshape((1,) * (3 - x.ndim) + x.shape)
        out = np.empty_like(x)
        m = None if mask is None else self._enc(np.atleast_2d(mask), mask_dt)
        self.c.au_softmax(x.shape[2], x.shape[1], x.shape[0], scale, max_bias, _ptr(x),
                          -1 if m is None else DTYPES[mask_dt], _ptr(m), _ptr(out))
        return out

    def softcap(self, x, cap):
        x = _f32(x)
        out = np.empty_like(x)
        self.c.au_softcap(x.size, cap, _ptr(x), _ptr(out))
        return out

    def rope(self, x, pos, n_dims, mode="normal", dt="fp32", base=10000.0, scale=1.0, ext=0.0, attn=1.0,
             beta_fast=32.0, beta_slow=1.0, n_ctx_orig=0, factors=None):
        """x is [npos, ne0]."""
        x = self._enc(x, dt)
        out = np.empty_like(x)
        pos = np.ascontiguousarray(pos, np.int32)
        self.c.au_rope(DTYPES[dt], x.shape[1], x.shape[0], n_dims, {"normal": 0, "neox": 2}[mode], n_ctx_orig, base, scale,
                       ext, attn, beta_fast, beta_slow, _ptr(pos), None if factors is None else _ptr(_f32(factors)), _ptr(x), _ptr(out))
        return out

    # --- quantization
    def quantize(self, q, x, path="ref"):
        x = _f32(x)
        out = np.zeros(self.c.au_row_size(Q[q], x.size), np.uint8)
        (self.c.au_quantize_ref if path == "ref" else self.c.au_quantize_cpu)(Q[q], _ptr(x), _ptr(out), x.size)
        return out

    def quantize_imatrix(self, q, x, w):
        x, w = _f32(x), _f32(w)
        out = np.zeros(self.c.au_row_size(Q[q], x.size), np.uint8)
        self.c.au_quantize_chunk(Q[q], _ptr(x), _ptr(out), 1, x.size, _ptr(w))
        return out

    def dequantize(self, q, blob):
        n = blob.size // self.c.au_row_size(Q[q], BLOCK[q]) * BLOCK[q]
        out = np.empty(n, np.float32)
        self.c.au_dequantize(Q[q], _ptr(blob), _ptr(out), n)
        return out

    def roundtrip(self, q, x, path="ref"):
        return self.dequantize(q, self.quantize(q, x, path))

    def valid(self, q, blob):
        return bool(self.c.au_validate(Q[q], _ptr(blob), blob.size))

    def act_type(self, q):
        t = self.c.au_vec_dot_type(Q[q])
        return next(k for k, v in Q.items() if v == t)

    def vec_dot(self, q, wblob, ablob, n, generic=False):
        return (self.c.au_vec_dot_generic if generic else self.c.au_vec_dot)(Q[q], n, _ptr(wblob), _ptr(ablob))

    def mul_mat(self, q, W, X, repack=False):
        W, X = _f32(np.atleast_2d(W)), _f32(np.atleast_2d(X))
        out = np.empty((X.shape[0], W.shape[0]), np.float32)
        t = DTYPES[q] if q in DTYPES else Q[q]
        rc = self.c.au_mul_mat(t, W.shape[1], W.shape[0], X.shape[0], _ptr(W), _ptr(X), _ptr(out), int(repack))
        return out if rc == 0 else None


# ---------------------------------------------------------------- references

def all_u16():
    return np.arange(65536, dtype=np.uint16)


@np.errstate(invalid="ignore")
def exact_widen(h, dt):
    """fp16/bf16 bit patterns to float64, independent of ggml."""
    h = np.asarray(h, np.uint16)
    if dt == "fp16":
        return h.view(np.float16).astype(np.float64)
    return (h.astype(np.uint32) << 16).view(np.float32).astype(np.float64)


@np.errstate(all="ignore")
def round_to(v64, dt):
    """float64 to dtype with one nearest-even rounding; returns float64 values."""
    v64 = np.asarray(v64, np.float64)
    if dt == "fp32":
        return v64.astype(np.float32).astype(np.float64)
    if dt == "fp16":
        return v64.astype(np.float16).astype(np.float64)
    # bf16: fp32 exponent range, 8 significant bits
    m, e = np.frexp(v64)
    q = np.maximum(e - 8, -133)
    r = np.ldexp(np.rint(np.ldexp(v64, -q)), q)
    r = np.where(np.isfinite(v64), r, v64)
    return np.where(np.abs(r) >= 2.0 ** 128, np.copysign(np.inf, r), r)


def ulp(v, dt):
    """Spacing of dtype at |v| (float64 array)."""
    p, emin = {"fp32": (24, -149), "fp16": (11, -24), "bf16": (8, -133)}[dt]
    _, e = np.frexp(np.abs(v))
    return np.ldexp(1.0, np.maximum(e - p, emin))


def arb_to_odd(v):
    """arb ball to float64 with round-to-odd, so that a later nearest rounding to <= 51 bits is exact."""
    f = float(v.mid())
    if not math.isfinite(f) or f == 0.0 and v == 0:
        return f
    d = v - arb(f)
    if d == 0:
        return f
    if d.contains(0):
        raise ArithmeticError("ball too wide")
    if f == 0.0 or not int(math.frexp(f)[0] * 2 ** 53) & 1 or abs(f) < 2.3e-308:
        f = math.nextafter(f, math.inf if d > 0 else -math.inf)
    return f


ONE, HALF, SQ2, S2PI = arb(1), arb("0.5"), arb(2).sqrt(), (arb(2) / arb.pi()).sqrt()
ARB_FN = {
    "exp": lambda x: x.exp(),
    "expm1": lambda x: x.expm1(),
    "tanh": lambda x: x.tanh(),
    "sigmoid": lambda x: ONE / (ONE + (-x).exp()),
    "elu": lambda x: x if x > 0 else x.expm1(),
    "softplus": lambda x: x.exp().log1p(),
    "silu": lambda x: x / (ONE + (-x).exp()),
    # contract constants are the decimal ones upstream documents (vec.h:989-992)
    "gelu": lambda x: x / (ONE + (-2 * S2PI * x * (ONE + arb("0.044715") * x * x)).exp()),
    "gelu_quick": lambda x: x / (ONE + (arb("-1.702") * x).exp()),
    "gelu_erf": lambda x: HALF * x * (-x / SQ2).erfc(),
}


def _expit(x):
    return np.where(x >= 0, 1 / (1 + np.exp(-x)), np.exp(x) / (1 + np.exp(x)))


_erfc = np.vectorize(math.erfc, otypes=[float])
F64_FN = {
    "exp": np.exp, "expm1": np.expm1, "tanh": np.tanh, "sigmoid": _expit,
    "elu": lambda x: np.where(x > 0, x, np.expm1(x)),
    "softplus": lambda x: np.logaddexp(0, x),
    "silu": lambda x: x * _expit(x),
    "gelu": lambda x: x * _expit(2 * math.sqrt(2 / math.pi) * x * (1 + 0.044715 * x * x)),
    "gelu_quick": lambda x: x * _expit(1.702 * x),
    "gelu_erf": lambda x: 0.5 * x * _erfc(-x / math.sqrt(2)),
}


def f64_ref(name, x):
    """The naive reference a careful tester would write: float64 numpy."""
    x = np.asarray(x, np.float64)
    with np.errstate(all="ignore"):
        y = F64_FN[name](x)
    return np.where(np.isnan(y) & (x > 700), 1.0 if name == "sigmoid" else x, np.where(np.isnan(y) & (x < -700), 0.0, y))


def arb_ref(name, x):
    """Exact value at each finite x, as round-to-odd float64. Values beyond float64 become 0 or inf."""
    fn, out = ARB_FN[name], np.empty(len(x))
    for i, v in enumerate(np.asarray(x, np.float64).tolist()):
        if v > 800 or v < -800:  # outside every dtype's non-saturated range for these functions
            out[i] = f64_ref(name, np.array([v]))[0]
        else:
            for prec in (256, 1024, 4096):  # more than 256 bits only where e.g. tanh(x) and x agree that far
                ctx.prec = prec
                try:
                    out[i] = arb_to_odd(fn(arb(v)))
                    break
                except ArithmeticError:
                    if prec == 4096:  # within 2^-4000 of a representable value (gelu(x) = x for large x)
                        out[i] = float(fn(arb(v)).mid())
                finally:
                    ctx.prec = 256
    return out


def rel(a, b):
    return abs(a - b) / max(abs(b), 1e-300)
