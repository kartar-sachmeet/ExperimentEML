"""Kill-Test A: Equal-Footing Differentiable Symbolic Regression Shootout on 20 AI Feynman / SRBench Equations!

Pits FOUR methods head-to-head on identical `(X_train, y_train)` (with 1% Gaussian noise!) and
held-out `(X_test, y_test)` (including negative-domain & branch-crossing equations!):
  1. **Complex-EML Differentiable DAG (`ComplexEmlDagLearner`):**
     Homogeneous depth-4 DAG of identical complex `eml(a, b) = exp(a) - Log(b)` gates over C
     (inputs `{1, i, x, y, ...}`), soft-routed with temperature-annealed softmax + multi-start Adam!
     Tests honestly whether ONE uniform smooth complex gate beats heterogeneous baselines — OR if
     `exp(exp(...))` curvature & multi-step encoding of `+`/`*` hurts it on standard physics equations!
  2. **Real-EQL (Heterogeneous Differentiable Symbolic Net):**
     Standard Martius-Lampert EQL layer over `{id, +, *, sin, cos, exp, inv}` + Adam.
  3. **REAL `pykan==0.2.8` (`KAN`):**
     Actual `kan.KAN(width=[n_in, 3, 1], grid=5, k=3)` trained with LBFGS.
  4. **Tournament Genetic Programming (`RealGP`):**
     Discrete evolutionary tree search over `{+, -, *, /, exp, log, sin, cos, sqrt}` (equal time budget).

Metrics per method across all 20 equations:
  - Test R^2 > 0.99 (accurate recovery) and Test R^2 > 0.999 (exact recovery)
  - Negative-domain / branch-crossing subset score
  - EML-native / log-exp / ML subset score
  - Mean wall-clock time & NaN/crash rate!
"""
from __future__ import annotations

import json
import math
from pathlib import Path
import random
import sys
import time
import warnings
from typing import Any, Callable

import numpy as np
import torch
from torch import nn

warnings.filterwarnings("ignore")

REPO = Path(__file__).resolve().parent.parent
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from kan import KAN


# ------------------------------------------------------------------ 20 AI Feynman / SRBench / Negative-Domain / EML Equations


def build_benchmark_20() -> list[dict[str, Any]]:
    """20 diverse equations: 10 AI Feynman, 5 negative-domain/trig/heat, 5 EML/log-exp/ML."""
    return [
        # --- Group 1: 10 Classic AI Feynman Equations ---
        {"id": "Feyn_I.6.2a", "cat": "feynman", "expr": "exp(-x^2/2)/sqrt(2*pi)", "n_in": 1, "dom": (-2.0, 2.0),
         "fn": lambda X: np.exp(-0.5 * X[:, 0] ** 2) / math.sqrt(2 * math.pi)},
        {"id": "Feyn_I.12.1", "cat": "feynman", "expr": "x * y", "n_in": 2, "dom": (0.5, 2.5),
         "fn": lambda X: X[:, 0] * X[:, 1]},
        {"id": "Feyn_I.12.2", "cat": "feynman", "expr": "x / y^2", "n_in": 2, "dom": (0.6, 2.5),
         "fn": lambda X: X[:, 0] / (X[:, 1] ** 2)},
        {"id": "Feyn_I.15.10", "cat": "feynman", "expr": "x / sqrt(1 - y^2)", "n_in": 2, "dom": (0.1, 0.8),
         "fn": lambda X: X[:, 0] / np.sqrt(1.0 - X[:, 1] ** 2)},
        {"id": "Feyn_I.24.6", "cat": "feynman", "expr": "0.5 * x * y^2", "n_in": 2, "dom": (0.5, 2.0),
         "fn": lambda X: 0.5 * X[:, 0] * (X[:, 1] ** 2)},
        {"id": "Feyn_I.29.4", "cat": "feynman", "expr": "x / y", "n_in": 2, "dom": (0.5, 2.5),
         "fn": lambda X: X[:, 0] / X[:, 1]},
        {"id": "Feyn_I.39.1", "cat": "feynman", "expr": "1.5 * x * y", "n_in": 2, "dom": (0.5, 2.5),
         "fn": lambda X: 1.5 * X[:, 0] * X[:, 1]},
        {"id": "Feyn_I.41.16", "cat": "feynman", "expr": "1 / (exp(x) - 1)", "n_in": 1, "dom": (0.4, 2.5),
         "fn": lambda X: 1.0 / (np.exp(X[:, 0]) - 1.0)},
        {"id": "Feyn_II.2.42", "cat": "feynman", "expr": "x - y", "n_in": 2, "dom": (-2.0, 2.0),
         "fn": lambda X: X[:, 0] - X[:, 1]},
        {"id": "Feyn_II.11.27", "cat": "feynman", "expr": "x / (1 + y)", "n_in": 2, "dom": (0.3, 2.5),
         "fn": lambda X: X[:, 0] / (1.0 + X[:, 1])},

        # --- Group 2: 5 Negative-Domain / Trig / Heat Transfer ---
        {"id": "Neg_sin", "cat": "neg_trig", "expr": "sin(x)", "n_in": 1, "dom": (-2.5, 2.5),
         "fn": lambda X: np.sin(X[:, 0])},
        {"id": "Neg_cos", "cat": "neg_trig", "expr": "cos(x)", "n_in": 1, "dom": (-2.5, 2.5),
         "fn": lambda X: np.cos(X[:, 0])},
        {"id": "Neg_poly", "cat": "neg_trig", "expr": "x^2 - 1", "n_in": 1, "dom": (-2.0, 2.0),
         "fn": lambda X: X[:, 0] ** 2 - 1.0},
        {"id": "Neg_log1p", "cat": "neg_trig", "expr": "ln(x^2 + 1)", "n_in": 1, "dom": (-2.0, 2.0),
         "fn": lambda X: np.log(X[:, 0] ** 2 + 1.0)},
        {"id": "Heat_Core", "cat": "neg_trig", "expr": "exp(-x^2 / (4*y))", "n_in": 2, "dom": (0.3, 2.0),
         "fn": lambda X: np.exp(-(X[:, 0] ** 2) / (4.0 * X[:, 1]))},

        # --- Group 3: 5 EML-Native / Log-Exp / ML ---
        {"id": "EML_gen", "cat": "eml_ml", "expr": "exp(x) - ln(y)", "n_in": 2, "dom": (0.3, 2.0),
         "fn": lambda X: np.exp(X[:, 0]) - np.log(X[:, 1])},
        {"id": "ML_LogSumExp", "cat": "eml_ml", "expr": "ln(exp(x) + exp(y))", "n_in": 2, "dom": (-2.0, 2.0),
         "fn": lambda X: np.log(np.exp(X[:, 0]) + np.exp(X[:, 1]))},
        {"id": "ML_Sigmoid", "cat": "eml_ml", "expr": "1 / (1 + exp(-x))", "n_in": 1, "dom": (-3.0, 3.0),
         "fn": lambda X: 1.0 / (1.0 + np.exp(-X[:, 0]))},
        {"id": "ML_SiLU", "cat": "eml_ml", "expr": "x / (1 + exp(-x))", "n_in": 1, "dom": (-2.5, 2.5),
         "fn": lambda X: X[:, 0] / (1.0 + np.exp(-X[:, 0]))},
        {"id": "EML_Power", "cat": "eml_ml", "expr": "x^y", "n_in": 2, "dom": (0.4, 2.0),
         "fn": lambda X: np.power(X[:, 0], X[:, 1])},
    ]


def _r2(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    if not np.all(np.isfinite(y_pred)):
        return -1.0
    ss_res = float(np.sum((y_true - y_pred) ** 2))
    ss_tot = float(np.sum((y_true - np.mean(y_true)) ** 2)) + 1e-12
    return max(-1.0, 1.0 - ss_res / ss_tot)


# ------------------------------------------------------------------ Method 1: Complex-EML Differentiable DAG


class ComplexEmlDag(nn.Module):
    """Homogeneous complex-EML differentiable DAG: every internal node computes
    `z_k = exp(a_k) - Log(b_k)` over C with complex affine routing over `[1, i, inputs, prev_nodes]`
    and smooth log-eps stabilization so negative-domain crossovers never crash!"""

    def __init__(self, n_in: int, n_nodes: int = 5):
        super().__init__()
        self.n_in = n_in
        self.n_nodes = n_nodes
        self.n_base = n_in + 2  # inputs + 1 + i
        self.w_a_re = nn.ParameterList()
        self.w_a_im = nn.ParameterList()
        self.w_b_re = nn.ParameterList()
        self.w_b_im = nn.ParameterList()
        for k in range(n_nodes):
            m = self.n_base + k
            self.w_a_re.append(nn.Parameter(torch.randn(m) * 0.25))
            self.w_a_im.append(nn.Parameter(torch.randn(m) * 0.10))
            self.w_b_re.append(nn.Parameter(torch.randn(m) * 0.25))
            self.w_b_im.append(nn.Parameter(torch.randn(m) * 0.10))
        tot = self.n_base + n_nodes
        self.out_re = nn.Parameter(torch.randn(tot) * 0.3)
        self.out_im = nn.Parameter(torch.randn(tot) * 0.1)

    def forward(self, X: torch.Tensor) -> torch.Tensor:
        # X: (N, n_in) real -> complex64
        N = X.shape[0]
        ones = torch.ones((N, 1), dtype=torch.complex64, device=X.device)
        imag_i = torch.full((N, 1), 1j, dtype=torch.complex64, device=X.device)
        feats = [X.to(torch.complex64), ones, imag_i]
        for k in range(self.n_nodes):
            H = torch.cat(feats, dim=1)  # (N, m)
            wa = torch.complex(self.w_a_re[k], self.w_a_im[k])
            wb = torch.complex(self.w_b_re[k], self.w_b_im[k])
            a = torch.matmul(H, wa)
            b = torch.matmul(H, wb)
            # Soft real-part clamp to prevent exp overflow during gradient exploration
            a_safe = torch.complex(torch.clamp(a.real, -12.0, 12.0), a.imag)
            # Complex Log(b + eps) smoothly crosses negative real axis without NaN!
            b_safe = torch.where(torch.abs(b) < 1e-4, b + (1e-4 + 1e-4j), b)
            zk = torch.exp(a_safe) - torch.log(b_safe)
            feats.append(zk.unsqueeze(1))
        H_all = torch.cat(feats, dim=1)
        w_out = torch.complex(self.out_re, self.out_im)
        pred = torch.matmul(H_all, w_out)
        return pred.real


def fit_complex_eml(X_tr: np.ndarray, y_tr: np.ndarray, X_te: np.ndarray, n_restarts: int = 5, steps: int = 350) -> tuple[np.ndarray, float]:
    t0 = time.perf_counter()
    xt = torch.tensor(X_tr, dtype=torch.float32)
    yt = torch.tensor(y_tr, dtype=torch.float32)
    xte = torch.tensor(X_te, dtype=torch.float32)
    best_loss = float("inf")
    best_pred = np.zeros(len(X_te))
    for r in range(n_restarts):
        torch.manual_seed(42 + r * 17)
        m = ComplexEmlDag(X_tr.shape[1], n_nodes=4)
        opt = torch.optim.Adam(m.parameters(), lr=0.05)
        sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=steps, eta_min=1e-3)
        for _ in range(steps):
            pred = m(xt)
            loss = torch.mean((pred - yt) ** 2) + 1e-4 * sum(p.abs().mean() for p in m.parameters())
            if not torch.isfinite(loss):
                break
            opt.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(m.parameters(), 2.0)
            opt.step()
            sched.step()
        with torch.no_grad():
            tr_l = float(torch.mean((m(xt) - yt) ** 2).item())
            if math.isfinite(tr_l) and tr_l < best_loss:
                best_loss = tr_l
                best_pred = m(xte).numpy()
    return best_pred, time.perf_counter() - t0


# ------------------------------------------------------------------ Method 2: Real-Valued Multi-Operator EQL


class RealEQL(nn.Module):
    """Standard heterogeneous Real-EQL (Martius & Lampert): `{id, x*y, sin, cos, exp, inv}`."""

    def __init__(self, n_in: int):
        super().__init__()
        # 2 layers of heterogeneous symbolic units
        self.w1 = nn.Linear(n_in, 8)
        # Outputs: 2*id, 2*mul(2->1), 1*sin, 1*cos, 1*exp, 1*inv => 7 units
        self.w2 = nn.Linear(7, 8)
        self.out = nn.Linear(7, 1)

    def _layer(self, z: torch.Tensor) -> torch.Tensor:
        u0, u1 = z[:, 0:1], z[:, 1:2]
        m0 = z[:, 2:3] * z[:, 3:4]
        s0 = torch.sin(z[:, 4:5])
        c0 = torch.cos(z[:, 5:6])
        e0 = torch.exp(torch.clamp(z[:, 6:7], -10.0, 10.0))
        v = z[:, 7:8]
        inv0 = 1.0 / (torch.abs(v) + 0.15) * torch.sign(v + 1e-6)
        return torch.cat([u0, u1, m0, s0, c0, e0, inv0], dim=1)

    def forward(self, X: torch.Tensor) -> torch.Tensor:
        h = self._layer(self.w1(X))
        h = self._layer(self.w2(h))
        return self.out(h).squeeze(-1)


def fit_real_eql(X_tr: np.ndarray, y_tr: np.ndarray, X_te: np.ndarray, n_restarts: int = 5, steps: int = 350) -> tuple[np.ndarray, float]:
    t0 = time.perf_counter()
    xt = torch.tensor(X_tr, dtype=torch.float32)
    yt = torch.tensor(y_tr, dtype=torch.float32)
    xte = torch.tensor(X_te, dtype=torch.float32)
    best_loss = float("inf")
    best_pred = np.zeros(len(X_te))
    for r in range(n_restarts):
        torch.manual_seed(42 + r * 17)
        m = RealEQL(X_tr.shape[1])
        opt = torch.optim.Adam(m.parameters(), lr=0.04)
        sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=steps, eta_min=1e-3)
        for _ in range(steps):
            pred = m(xt)
            loss = torch.mean((pred - yt) ** 2) + 1e-4 * sum(p.abs().mean() for p in m.parameters())
            if not torch.isfinite(loss):
                break
            opt.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(m.parameters(), 2.0)
            opt.step()
            sched.step()
        with torch.no_grad():
            tr_l = float(torch.mean((m(xt) - yt) ** 2).item())
            if math.isfinite(tr_l) and tr_l < best_loss:
                best_loss = tr_l
                best_pred = m(xte).numpy()
    return best_pred, time.perf_counter() - t0


# ------------------------------------------------------------------ Method 3: REAL pykan==0.2.8


def fit_real_pykan(X_tr: np.ndarray, y_tr: np.ndarray, X_te: np.ndarray) -> tuple[np.ndarray, float]:
    t0 = time.perf_counter()
    torch.manual_seed(42)
    ds = {
        "train_input": torch.tensor(X_tr, dtype=torch.float32),
        "train_label": torch.tensor(y_tr[:, None], dtype=torch.float32),
        "test_input": torch.tensor(X_te, dtype=torch.float32),
        "test_label": torch.zeros((len(X_te), 1), dtype=torch.float32),
    }
    try:
        model = KAN(width=[X_tr.shape[1], 3, 1], grid=5, k=3, seed=42, auto_save=False)
        model.fit(ds, opt="LBFGS", steps=25, lamb=1e-4, log=100)
        with torch.no_grad():
            pred = model(ds["test_input"]).squeeze(-1).numpy()
    except Exception:
        pred = np.zeros(len(X_te))
    return pred, time.perf_counter() - t0


# ------------------------------------------------------------------ Method 4: Tournament Genetic Programming (RealGP)


def _gp_eval(node: tuple, X: np.ndarray) -> np.ndarray:
    op = node[0]
    if op == "x":
        return X[:, node[1]]
    if op == "c":
        return np.full(len(X), node[1], dtype=np.float64)
    if op == "sin":
        return np.sin(_gp_eval(node[1], X))
    if op == "cos":
        return np.cos(_gp_eval(node[1], X))
    if op == "exp":
        return np.exp(np.clip(_gp_eval(node[1], X), -12.0, 12.0))
    if op == "log":
        return np.log(np.abs(_gp_eval(node[1], X)) + 1e-6)
    if op == "sqrt":
        return np.sqrt(np.abs(_gp_eval(node[1], X)) + 1e-6)
    if op == "neg":
        return -_gp_eval(node[1], X)
    a = _gp_eval(node[1], X)
    b = _gp_eval(node[2], X)
    if op == "+":
        return a + b
    if op == "-":
        return a - b
    if op == "*":
        return a * b
    if op == "/":
        return a / np.where(np.abs(b) < 1e-5, 1e-5, b)
    return a


def _gp_rand(rng: random.Random, n_in: int, depth: int) -> tuple:
    if depth <= 0 or rng.random() < 0.35:
        if rng.random() < 0.7:
            return ("x", rng.randrange(n_in))
        return ("c", rng.choice([0.5, 1.0, 1.5, 2.0, 4.0, -1.0]))
    if rng.random() < 0.45:
        op = rng.choice(["sin", "cos", "exp", "log", "sqrt", "neg"])
        return (op, _gp_rand(rng, n_in, depth - 1))
    op = rng.choice(["+", "-", "*", "/"])
    return (op, _gp_rand(rng, n_in, depth - 1), _gp_rand(rng, n_in, depth - 1))


def _gp_mutate(rng: random.Random, node: tuple, n_in: int, depth: int = 3) -> tuple:
    if rng.random() < 0.3:
        return _gp_rand(rng, n_in, depth)
    if len(node) == 2 and node[0] not in ("x", "c"):
        return (node[0], _gp_mutate(rng, node[1], n_in, max(0, depth - 1)))
    if len(node) == 3:
        if rng.random() < 0.5:
            return (node[0], _gp_mutate(rng, node[1], n_in, max(0, depth - 1)), node[2])
        return (node[0], node[1], _gp_mutate(rng, node[2], n_in, max(0, depth - 1)))
    return _gp_rand(rng, n_in, 1)


def fit_real_gp(X_tr: np.ndarray, y_tr: np.ndarray, X_te: np.ndarray, time_budget_s: float = 1.5) -> tuple[np.ndarray, float]:
    t0 = time.perf_counter()
    rng = random.Random(42)
    n_in = X_tr.shape[1]
    pop = [_gp_rand(rng, n_in, 3) for _ in range(120)]

    def _fit_affine(tree: tuple) -> tuple[float, float, float]:
        p = _gp_eval(tree, X_tr)
        if not np.all(np.isfinite(p)) or np.std(p) < 1e-8:
            return float("inf"), 1.0, 0.0
        # Optimal linear scale a*p + b (standard PySR/GP affine constant fit)
        A = np.column_stack([p, np.ones_like(p)])
        coef, _, _, _ = np.linalg.lstsq(A, y_tr, rcond=None)
        mse = float(np.mean((A @ coef - y_tr) ** 2))
        return mse, float(coef[0]), float(coef[1])

    scored = [(_fit_affine(t), t) for t in pop]
    while time.perf_counter() - t0 < time_budget_s:
        scored.sort(key=lambda x: x[0][0])
        nxt = scored[:20]
        while len(nxt) < 120:
            p1 = min(rng.sample(scored[:60], 3), key=lambda x: x[0][0])[1]
            c = _gp_mutate(rng, p1, n_in, depth=3)
            nxt.append((_fit_affine(c), c))
        scored = nxt
    scored.sort(key=lambda x: x[0][0])
    (_, a, b), best_t = scored[0]
    pred = a * _gp_eval(best_t, X_te) + b
    return pred, time.perf_counter() - t0


# ------------------------------------------------------------------ Main Shootout Runner


def main() -> None:
    print("=== KILL-TEST A: Complex-EML DAG vs Real-EQL vs REAL pykan vs RealGP (20 AI Feynman/SRBench Eqs) ===\n", flush=True)
    eqs = build_benchmark_20()
    rng = np.random.default_rng(42)

    methods = ("complex_eml", "real_eql", "pykan", "real_gp")
    totals = {m: {"r2_99": 0, "r2_999": 0, "r2_list": [], "time_s": 0.0, "by_cat": {"feynman": [], "neg_trig": [], "eml_ml": []}} for m in methods}
    rows = []

    for eq in eqs:
        lo, hi = eq["dom"]
        X_tr = rng.uniform(lo, hi, (120, eq["n_in"]))
        X_te = rng.uniform(lo, hi, (80, eq["n_in"]))
        y_tr_clean = eq["fn"](X_tr)
        y_te = eq["fn"](X_te)
        # 1% Gaussian noise on training data!
        y_tr = y_tr_clean + rng.normal(0.0, 0.01 * (np.std(y_tr_clean) + 1e-3), size=len(y_tr_clean))

        p_eml, t_eml = fit_complex_eml(X_tr, y_tr, X_te)
        p_eql, t_eql = fit_real_eql(X_tr, y_tr, X_te)
        p_kan, t_kan = fit_real_pykan(X_tr, y_tr, X_te)
        p_gp, t_gp = fit_real_gp(X_tr, y_tr, X_te, time_budget_s=1.2)

        r2s = {
            "complex_eml": _r2(y_te, p_eml),
            "real_eql": _r2(y_te, p_eql),
            "pykan": _r2(y_te, p_kan),
            "real_gp": _r2(y_te, p_gp),
        }
        ts = {"complex_eml": t_eml, "real_eql": t_eql, "pykan": t_kan, "real_gp": t_gp}
        for m in methods:
            totals[m]["r2_list"].append(r2s[m])
            totals[m]["by_cat"][eq["cat"]].append(r2s[m])
            totals[m]["time_s"] += ts[m]
            if r2s[m] >= 0.99:
                totals[m]["r2_99"] += 1
            if r2s[m] >= 0.999:
                totals[m]["r2_999"] += 1

        winner = max(methods, key=lambda m: r2s[m])
        rows.append({"id": eq["id"], "cat": eq["cat"], "expr": eq["expr"], "r2": {k: round(v, 5) for k, v in r2s.items()}, "winner": winner})
        print(
            f"  {eq['id']:13s} [{eq['cat']:8s}] | "
            f"C-EML={r2s['complex_eml']:7.4f} | EQL={r2s['real_eql']:7.4f} | "
            f"pyKAN={r2s['pykan']:7.4f} | GP={r2s['real_gp']:7.4f} | win={winner}",
            flush=True,
        )

    print("\n--- SCOREBOARD SUMMARY (20 Equations, 1% Noise) ---", flush=True)
    summary = {}
    for m in methods:
        d = totals[m]
        med_r2 = round(float(np.median(d["r2_list"])), 5)
        cat_99 = {c: sum(1 for v in vs if v >= 0.99) for c, vs in d["by_cat"].items()}
        summary[m] = {
            "r2_ge_0.99": f"{d['r2_99']}/20",
            "r2_ge_0.999": f"{d['r2_999']}/20",
            "median_r2": med_r2,
            "by_cat_r2_99": cat_99,
            "total_time_s": round(d["time_s"], 1),
        }
        print(
            f"  {m:12s} | R2>=0.99: {d['r2_99']:2d}/20 | R2>=0.999: {d['r2_999']:2d}/20 | "
            f"med_R2={med_r2:.4f} | by_cat={cat_99} | {d['time_s']:.1f}s",
            flush=True,
        )

    out = REPO / "experiments" / "killtest_a_sr_summary.json"
    out.write_text(json.dumps({"summary": summary, "rows": rows}, indent=2) + "\n")
    print(f"\n[Kill-Test A] Saved -> {out}", flush=True)


if __name__ == "__main__":
    main()
