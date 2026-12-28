"""Family A: activations. Native forward_native on CPU, literal CUDA kernels on the host, Arb."""
import ctypes
import sys

import torch

from common import (DEFAULT_TOL, DT, SEEDS, all_patterns, arb_table, close, detects, f64_table, parity, summarize)
import native as N
import upstream as up

sys.path.insert(0, str(up.HERE / "cuda_host"))
import build  # noqa: E402

PY, CU = "vllm/model_executor/layers/activation.py", "csrc/activation_kernels.cu"
SILU = "x*sigmoid(x)"
GELU = "0.5*x*(1+erf(x/sqrt(2)))"
TANH = "0.5*x*(1+tanh(sqrt(2/pi)*(x+0.044715*x**3)))"
SWIGLU_TOL = {"bf16": (1e-3, 2e-2), "fp16": (1e-3, 2e-3), "fp32": (1e-5, 1.3e-6)}  # test_activation.py override
B_SLICES = (1.0, -1.0, 0.5, 16376.0)  # frozen {1, -1, 0.5} plus max_fp16/4


def _cat(f):
    return lambda a, b: f(torch.cat([a, b], -1))


def _interleave(f):
    return lambda a, b: f(torch.stack([a, b], -1).flatten(-2))


def _unary(f):
    return lambda a, b: f(a)


class K:
    def __init__(self, name, cls, native, cuda, params, exprs, pre=lambda v: v, tol=DEFAULT_TOL,
                 two=True, native_anchor=None, cuda_anchor=None, packed=False):
        self.__dict__.update(locals())

    def cites(self):
        after = f"class {self.cls}("
        first = up.line_of(PY, "def forward_native(", after)
        c = up.line_of(CU, self.cuda_anchor)
        return {"native": f"{PY}:{first}", "cuda": f"{CU}:{c}"}


def scaled(expr, g=lambda b: b):
    return lambda b: (expr, g(b))


def _clip(b, lim):
    return max(-lim, min(lim, b))


A = N.activation
KERNELS = [
    K("silu_and_mul", "SiluAndMul", _cat(A("SiluAndMul")), "silu_and_mul", (0, 1, 0), scaled(SILU),
      cuda_anchor="T silu_kernel(", packed=True),
    K("mul_and_silu", "MulAndSilu", lambda a, b: A("MulAndSilu")(torch.cat([b, a], -1)), "mul_and_silu",
      (0, 1, 0), scaled(SILU), cuda_anchor="T silu_kernel(", packed=True),
    K("gelu_and_mul_erf", "GeluAndMul", _cat(A("GeluAndMul", approximate="none")), "gelu_and_mul", (0, 1, 0),
      scaled(GELU), cuda_anchor="T gelu_kernel(", packed=True),
    K("gelu_and_mul_tanh", "GeluAndMul", _cat(A("GeluAndMul", approximate="tanh")), "gelu_tanh_and_mul",
      (0, 1, 0), scaled(TANH), cuda_anchor="T gelu_tanh_kernel(", packed=True),
    K("silu_and_mul_with_clamp", "SiluAndMulWithClamp",
      _cat(A("SiluAndMulWithClamp", swiglu_limit=7.0, alpha=1.0, beta=0.0)), "silu_and_mul_with_clamp",
      (7, 1, 0), scaled(SILU, lambda b: _clip(b, 7)), pre=lambda v: min(v, 7.0), tol=SWIGLU_TOL,
      cuda_anchor="__device__ __forceinline__ scalar_t compute(", packed=True),
    K("silu_and_mul_with_clamp_oai", "SiluAndMulWithClamp",
      _cat(A("SiluAndMulWithClamp", swiglu_limit=7.0, alpha=1.702, beta=1.0)), "silu_and_mul_with_clamp",
      (7, 1.702, 1), scaled("x*sigmoid(1.702*x)", lambda b: _clip(b, 7) + 1), pre=lambda v: min(v, 7.0),
      tol=SWIGLU_TOL, cuda_anchor="__device__ __forceinline__ scalar_t compute(", packed=True),
    K("swigluoai_and_mul", "SwigluOAIAndMul", _interleave(A("SwigluOAIAndMul", alpha=1.702, limit=7.0)),
      "swigluoai_and_mul", (7, 1.702, 0), scaled("x*sigmoid(1.702*x)", lambda b: _clip(b, 7) + 1),
      pre=lambda v: min(v, 7.0), tol=SWIGLU_TOL, cuda_anchor="T swigluoai_and_mul("),
    K("situ_and_mul", "SituAndMul", _cat(A("SituAndMul", beta=4.0, linear_beta=25.0)), "situ_and_mul",
      (4, 25, 0), lambda b: (f"(4*tanh(x/4)*sigmoid(x))*(25*tanh({b!r}/25))", None),
      cuda_anchor="float situ_activation("),
    K("fatrelu_and_mul", "FatreluAndMul", _cat(A("FatreluAndMul", threshold=0.3)), "fatrelu_and_mul",
      (0.3, 0, 0), scaled("x"), pre=lambda v: v if v > 0.3 else 0.0, cuda_anchor="T fatrelu_kernel("),
    K("gelu_new", "NewGELU", _unary(A("NewGELU")), "gelu_new", (0, 0, 0), scaled(TANH), two=False,
      cuda_anchor="T gelu_new_kernel("),
    K("gelu_fast", "FastGELU", _unary(A("FastGELU")), "gelu_fast", (0, 0, 0),
      scaled("0.5*x*(1+tanh(0.7978845608*x*(1+0.044715*x**2)))"), two=False, cuda_anchor="T gelu_fast_kernel("),
    K("gelu_quick", "QuickGELU", _unary(A("QuickGELU")), "gelu_quick", (0, 0, 0), scaled("x*sigmoid(1.702*x)"),
      two=False, cuda_anchor="T gelu_quick_kernel("),
    K("relu_squared", "ReLUSquaredActivation", _unary(A("ReLUSquaredActivation")), "relu_squared", (0, 0, 0),
      scaled("x**2"), pre=lambda v: max(v, 0.0), two=False, cuda_anchor="T relu_squared_kernel("),
]


def cuda(lib, name, dt, a, b, params):
    a, b = a.contiguous(), b.contiguous()
    out = torch.empty_like(a)
    fn = getattr(lib, f"{name}_{dt}")
    fn(ctypes.c_void_p(a.data_ptr()), ctypes.c_void_p(b.data_ptr()), ctypes.c_void_p(out.data_ptr()),
       ctypes.c_int64(a.numel()), *map(ctypes.c_float, params))
    return out


def audit_kernel(k, libs, dtypes=("bf16", "fp16", "fp32")):
    res = {"kernel": k.name, "cites": k.cites(), "tolerance_atol_rtol": k.tol, "dtypes": {}}
    for dt in dtypes:
        atol, rtol = k.tol[dt]
        x = all_patterns(dt)
        if x.numel() % 2:
            x = x[:-1] if x[-1] == 0 else torch.cat([x, x[-1:]])
        xs = [k.pre(float(v)) for v in x.double()]
        rows = {}
        for b in (B_SLICES if k.two else (1.0,)):
            y = torch.full_like(x, b)
            expr, scale = k.exprs(b)
            ref, prec = arb_table(expr, xs, dt, scale if scale != 1.0 else None)
            f64 = f64_table(expr, xs, dt, scale)
            nat = k.native(x, y)
            cu = [cuda(lib, k.cuda, dt, x, y, k.params) for lib in libs]
            row = {"arb_max_prec": prec, "f64_ref_differs_from_arb": int(((f64 != ref) & ~(f64.isnan() & ref.isnan())).sum())}
            for who, out in (("native", nat), ("cuda", cu[0]), ("cuda_fma", cu[1])):
                s, code = summarize(x, out, ref, atol, rtol)
                _, code64 = summarize(x, out, f64, atol, rtol)
                s["f64_reference_agrees"] = bool((code == code64).all())
                row[who] = s
            row["native_vs_cuda"] = parity(nat, cu[0], atol, rtol)
            row["native_vs_cuda_fma"] = parity(nat, cu[1], atol, rtol)
            if k.packed and dt != "fp32":
                row["packed_vs_scalar_not_equal"] = parity(cu[0], cuda(libs[0], "packed_" + k.cuda, dt, x, y, k.params), 0, 0)["not_equal"]
            rows[f"b={b:g}" if k.two else "unary"] = row
        res["dtypes"][dt] = {"slices": rows, "random_20seed": random_baseline(k, libs[0], dt)}
    return res


def random_baseline(k, lib, dt):
    """Baseline 1 on randn(0,1): against the float64 reference, and vLLM's own CUDA-vs-native form."""
    atol, rtol = k.tol[dt]
    bad = {"native_vs_f64": [], "cuda_vs_f64": [], "cuda_vs_native": []}
    for seed in SEEDS:
        torch.manual_seed(seed)
        a, b = torch.randn(10000).to(DT[dt]), torch.randn(10000).to(DT[dt])
        nat, cu = k.native(a, b), cuda(lib, k.cuda, dt, a, b, k.params)
        ax = [k.pre(float(v)) for v in a.double()]
        if k.name == "situ_and_mul":
            f = f64_mul("4*tanh(x/4)*sigmoid(x)", ax) * 25 * torch.tanh(b.double() / 25)
        else:
            expr, _ = k.exprs(1.0)
            e = f64_mul(expr, ax)
            f = e * torch.tensor([k.exprs(float(v))[1] for v in b.double()], dtype=torch.float64) if k.two else e
        f = f.to(DT[dt])
        bad["native_vs_f64"].append(not close(nat, f, atol, rtol))
        bad["cuda_vs_f64"].append(not close(cu, f, atol, rtol))
        bad["cuda_vs_native"].append(not close(cu, nat, atol, rtol))
    return {n: detects(v) for n, v in bad.items()}


def f64_mul(expr, xs):
    import kernel_adapter as ka
    return ka._compile_torch_f64_fn(ka.parse_contract_expr(expr))(torch.tensor(xs, dtype=torch.float64))


def audit_xielu():
    """XIELU._xielu_python with default parameters. The CUDA kernel is an external package: not audited."""
    res = {"cites": {"native": up.cite(PY, "def _xielu_python(")}, "dtypes": {}}
    for dt in DT:
        m = N.xielu(DT[dt])
        p, n, beta, eps = (float(v.detach()) for v in (m.alpha_p, m.alpha_n, m.beta, m.eps))
        x = all_patterns(dt)
        d = x.double()
        ref, f64 = torch.empty_like(d), torch.empty_like(d)
        neg = f"(softplus({n!r})+{beta!r})"
        for mask, expr in ((d > 0, f"softplus({p!r})*x**2+{beta!r}*x"),
                           ((d <= 0) & (d > eps), f"(exp({eps!r})-1-x)*{neg}+{beta!r}*x"),
                           (d <= eps, f"(exp(x)-1-x)*{neg}+{beta!r}*x")):
            xs = d[mask].tolist()
            ref[mask], f64[mask] = arb_table(expr, xs, dt)[0], f64_table(expr, xs, dt)
        out = m.forward_native(x).detach()
        s, code = summarize(x, out, ref, *DEFAULT_TOL[dt])
        s["f64_reference_agrees"] = bool((summarize(x, out, f64, *DEFAULT_TOL[dt])[1] == code).all())
        f = lambda t: f64_mul(f"softplus({p!r})*x**2+{beta!r}*x", t.tolist()).where(
            t > 0, f64_mul(f"(exp(x)-1-x)*{neg}+{beta!r}*x", t.clamp(max=eps).tolist()))
        bad = []
        for seed in SEEDS:
            torch.manual_seed(seed)
            t = torch.randn(10000).to(DT[dt])
            bad.append(not close(m.forward_native(t).detach(), f(t.double()).to(DT[dt]), *DEFAULT_TOL[dt]))
        res["dtypes"][dt] = {"native": s, "random_20seed_native_vs_f64": detects(bad)}
    return res


def libs():
    return build.load(False), build.load(True)


if __name__ == "__main__":
    L = libs()
    only = sys.argv[1:]
    if only == ["xielu"]:
        import json
        print(json.dumps(audit_xielu(), indent=1))
    for k in KERNELS:
        if only and k.name not in only:
            continue
        r = audit_kernel(k, L)
        print("==", k.name, r["cites"])
        for dt, d in r["dtypes"].items():
            for sl, row in d["slices"].items():
                print(f"  {dt} {sl:9}", " | ".join(
                    f"{w}: B1={row[w]['B1']} B2={row[w]['B2']} B3={row[w]['B3']} err={row[w]['max_abs_err_le20']:.2g}@{row[w]['at_x']:.3g}"
                    f"{'' if row[w]['f64_reference_agrees'] else ' F64DIFF'}" for w in ("native", "cuda", "cuda_fma")),
                    "| B5", row["native_vs_cuda"]["outside_tol"], row["native_vs_cuda"]["not_equal"],
                    "pk", row.get("packed_vs_scalar_not_equal"), "f64ref", row["f64_ref_differs_from_arb"])
            print("   rand", dt, {n: v["seeds_flagging"] for n, v in d["random_20seed"].items()})
