"""256-bit Arb continuum certificates (eml_certify, fp_certification) for the formulas in Family A."""
import common  # noqa: F401  (puts the product on sys.path)
import eml_certify
import fp_certification as fp

TANH = "0.5*x*(1+tanh(sqrt(2/pi)*(x+0.044715*x**3)))"
GELU = "0.5*x*(1+erf(x/sqrt(2)))"
PAIRS = [  # name, target, vLLM formula, domain, meaning
    ("gelu_tanh_formula_vs_gelu", GELU, TANH, (-8, 8), "documented tanh approximation"),
    ("gelu_quick_formula_vs_gelu", GELU, "x/(1+exp(-1.702*x))", (-8, 8), "documented quick approximation"),
    ("silu_quotient_form_vs_silu", "x*sigmoid(x)", "x/(1+exp(-x))", (-20, 20), "csrc silu_kernel form"),
    ("gelu_new_cuda_constant_vs_sqrt_2_over_pi", TANH, "0.5*x*(1+tanh(0.79788456*(x+0.044715*x**3)))", (-8, 8), "0.79788456f"),
    ("gelu_fast_python_constant_vs_sqrt_2_over_pi", TANH, "0.5*x*(1+tanh(x*0.7978845608*(1.0+0.044715*x*x)))", (-8, 8), "0.7978845608"),
    ("situ_sigmoid_identity", "sigmoid(x)", "(1+tanh(x*0.5))*0.5", (-20, 20), "csrc situ_activation"),
]
FP32 = [  # certified fp32 rounding-error bound for the CUDA expression, over the continuum
    ("silu_kernel_fp32", "x*sigmoid(x)", "x/(1+exp(-x))", (-20, 20)),
    ("gelu_quick_kernel_fp32", "x*sigmoid(1.702*x)", "x/(1+exp(-1.702*x))", (-20, 20)),
    ("gelu_tanh_kernel_fp32", TANH, "0.5*x*(1+tanh(0.7978845608028654*(x+0.044715*(x*x*x))))", (-5, 5)),
]


def audit():
    res = {"formula_vs_target": {}, "fp32_rounding": {}, "exhaustive_product_simulation": {}}
    for name, target, approx, dom, why in PAIRS:
        c = eml_certify.certify_1d_interval(name, target, approx, dom, n_intervals=8192)
        res["formula_vs_target"][name] = {
            "domain": list(dom), "linf_lower": float(c.certified_linf_lower_bound), "linf_upper": float(c.certified_linf_upper_bound),
            "output_range": [float(c.approx_min_lower_bound), float(c.approx_max_upper_bound)],
            "finite_everywhere": bool(c.all_finite_no_domain_error), "note": why}
    for name, target, expr, dom in FP32:
        c = fp.certify_float_expr(name, target, expr, dom, dtype="fp32", n_intervals=32768, round_input=False)
        res["fp32_rounding"][name] = {"max_abs_err_bound": c["max_abs_err_bound"], "domain": list(dom),
                                      "intervals": 32768, "within_vllm_fp32_atol_1e-5": c["max_abs_err_bound"] <= 1e-5,
                                      "assumes": "correctly rounded exp and tanh; no FMA"}
    for dt, hi in (("bf16", 65504), ("fp16", 255)):  # 255.9^2 is the last finite fp16 square
        c = fp.certify_exhaustive_lowprec("relu_squared", "x*x", "x*x", (0, hi), dt)
        res["exhaustive_product_simulation"][f"relu_squared_{dt}"] = {k: c[k] for k in ("max_ulp_err", "num_inputs_tested", "epistemic_grade", "domain")}
    return res


if __name__ == "__main__":
    import json
    print(json.dumps(audit(), indent=1, default=str))
