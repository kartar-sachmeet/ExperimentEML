"""Family C: norm, rms_norm, soft_max, softcap. Finding F4 (LayerNorm of a constant row)."""
import numpy as np
from flint import arb

from common import SEEDS, exact_widen


def ref_norm(x, eps, center, xp="f64"):
    eps = float(np.float32(eps))
    if xp == "f64":
        x = np.asarray(x, np.float64)
        c = x - x.mean(-1, keepdims=True) if center else x
        return c / np.sqrt((c * c).mean(-1, keepdims=True) + eps)
    out = []
    for row in np.asarray(x, np.float64):
        v = [arb(float(t)) for t in row]
        m = sum(v, arb(0)) / len(v) if center else arb(0)
        d = (sum(((t - m) ** 2 for t in v), arb(0)) / len(v) + arb(eps)).sqrt()
        out.append([float((t - m) / d) for t in v])
    return np.array(out)


def norm_cases(n):
    g = np.random.default_rng(0).standard_normal(n)
    return {"randn": g, "randn_300": 300 * g, "spike_1e4": np.where(np.arange(n) == 3, 1e4, g), "tiny_1e-20": 1e-20 * g,
            "subnormal_1e-40": 1e-40 * g, "zeros": 0 * g, "large_1e18": 1e18 * g}


def check_norms(libs):
    out = {}
    for n in (7, 768, 4096):
        for case, x in norm_cases(n).items():
            x = x.astype(np.float32)[None]
            for kind in ("norm", "rms_norm", "rms_norm_mul"):
                f64, ex = (ref_norm(x, 1e-6, kind == "norm", k) for k in ("f64", "arb"))
                row = {}
                for v in ("native", "scalar"):
                    y = libs[v].norm(x, 1e-6, kind, w=np.ones(n))
                    row[v] = {"B1": int((~np.isfinite(y)).sum()), "max_err_vs_arb": float(np.abs(y - ex).max()),
                              "max_err_vs_f64": float(np.abs(y - f64).max())}
                out[f"{kind}/{n}/{case}"] = row
    b = libs["native"].narrow((300 * np.random.default_rng(1).standard_normal((4, 768))).astype(np.float32), "bf16")
    y, ex = exact_widen(libs["native"].norm(b, 1e-6, dt="bf16"), "bf16"), ref_norm(exact_widen(b, "bf16"), 1e-6, False)
    out["rms_norm/768/bf16"] = {"native": {"B1": int((~np.isfinite(y)).sum()), "max_rel_err": float((np.abs(y - ex) / np.abs(ex)).max())}}
    return out


def ref_softmax(z):
    z = np.asarray(z, np.float64)
    e = np.exp(z - z.max(-1, keepdims=True))
    return e / e.sum(-1, keepdims=True)


def arb_softmax(z):
    v = [arb(float(t)) for t in z]
    m = max(float(t) for t in z)
    e = [(t - arb(m)).exp() if float(t) > -np.inf else arb(0) for t in v]
    s = sum(e, arb(0))
    return np.array([float(t / s) for t in e])


def check_softmax(libs):
    out = {}
    inf = np.inf
    for n in (5, 33, 1024):
        g = np.random.default_rng(0).standard_normal(n)
        half = np.where(np.arange(n) >= n // 2, -inf, 0.0)
        cases = {"randn": (g, None, {}), "logits_1e4": (1e4 * g, None, {}), "logits_+-3.4e38": (np.where(np.arange(n) % 2, 3.4e38, -3.4e38), None, {}),
                 "equal": (0 * g, None, {}), "subnormal": (1e-40 * g, None, {}), "mask_f32": (g, half, {}), "mask_f16": (g, half, {"mask_dt": "fp16"}),
                 "scaled": (1e3 * g, half, {"scale": 0.125}), "mask_-flt_max": (g, np.where(half < 0, -3.4028235e38, 0), {}),
                 "alibi": (g, -np.arange(n)[::-1].astype(float), {"max_bias": 8.0}), "all_masked": (g, np.full(n, -inf), {})}
        for name, (x, m, kw) in cases.items():
            x = np.asarray(x, np.float32)
            heads = 3 if name == "alibi" else 1
            slope = [2.0 ** -4, 2.0 ** -8, 2.0 ** -2] if name == "alibi" else [1.0]
            row = {}
            for v in ("native", "scalar"):
                mm = m if m is None or kw.get("mask_dt") != "fp16" else libs[v].narrow(m, "fp16")
                y = libs[v].softmax(np.tile(x, (heads, 1, 1)), mm, **kw)[:, 0].astype(np.float64)
                if name == "all_masked":
                    row[v] = {"nonfinite": int((~np.isfinite(y)).sum())}
                    continue
                z = [x.astype(np.float64) * kw.get("scale", 1.0) + (0 if m is None else s * np.asarray(np.float32(m), np.float64)) for s in slope]
                row[v] = {"B1": int((~np.isfinite(y)).sum()), "max_err_vs_f64": float(np.abs(y - ref_softmax(np.stack(z))).max()),
                          "max_err_vs_arb": float(max(np.abs(y[h] - arb_softmax(z[h])).max() for h in range(heads))),
                          "max_sum_error": float(np.abs(y.sum(-1) - 1).max())}
            out[f"{n}/{name}"] = row
    x = np.concatenate([np.linspace(-200, 200, 4001), [3e38, -3e38, 1e-40]]).astype(np.float32)
    y = libs["native"].softcap(x, 30.0).astype(np.float64)
    out["softcap_30"] = {"max_err": float(np.abs(y - 30 * np.tanh(x.astype(np.float64) / 30)).max()), "B1": int((~np.isfinite(y)).sum())}
    return out


# ---- F4
def constant_rows(lib, trials=4000):
    """The exact result is 0. Counts constants c (log-uniform in [1e-3, 1e4]) whose output exceeds 1e-3."""
    try:
        import torch
    except ImportError:
        torch = None
    out = {}
    for n in (384, 512, 768, 1024, 1280):
        c = np.exp(np.random.default_rng(0).uniform(np.log(1e-3), np.log(1e4), trials)).astype(np.float32)
        x = np.repeat(c[:, None], n, 1)
        for eps in (1e-5, 1e-12):
            y = np.abs(lib.norm(x, eps, "norm")).max(1)
            row = {"wrong": int((y > 1e-3).sum()), "of": trials, "max_output": float(y.max())}
            if torch is not None:
                t = torch.nn.functional.layer_norm(torch.from_numpy(x), (n,), eps=eps).abs().amax(1)
                row["pytorch_wrong"] = int((t > 1e-3).sum())
            out[f"n={n},eps={eps:g}"] = row
    x = np.full((1, 768), 1000.1, np.float32)
    out["example_768x1000.1"] = {"ggml_eps_1e-5": float(lib.norm(x, 1e-5, "norm")[0, 0]), "ggml_eps_1e-12": float(lib.norm(x, 1e-12, "norm")[0, 0]),
                                 "arb": float(ref_norm(x, 1e-12, True, "arb")[0, 0]), "float64": float(ref_norm(x, 1e-12, True)[0, 0])}
    return out


def random_norm(lib):
    bad = 0
    for s in SEEDS:
        x = np.random.default_rng(s).standard_normal((8, 768)).astype(np.float32)
        bad += not np.abs(lib.norm(x, 1e-5, "norm") - ref_norm(x, 1e-5, True)).max() < 1e-5
    return {"seeds_flagging": bad, "of": 20}


def run(libs):
    return {"norms": check_norms(libs), "softmax": check_softmax(libs),
            "F4": {**constant_rows(libs["native"]), "random": random_norm(libs["native"])}}
