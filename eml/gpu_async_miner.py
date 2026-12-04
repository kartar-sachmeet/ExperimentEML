"""Async GPU-Producer / Multi-CPU-Verifier Discovery Engine (RTX 4090 / CUDA).

Decouples GPU synthesis & high-throughput complex128 tensor collision mining from
CPU-heavy EML tree compilation, ``laws.judge``, ``novelty``, and 108-digit Arb
ball / Lean kernel verification:

- **GPU Producer (main CUDA stream):**
  1. Evaluates batches of thousands of higher-layer ``MExpr`` terms in parallel
     in ``torch.complex128`` VRAM, hashing multi-stratum signatures directly on
     GPU via splitmix64 ``torch_value_keys`` and emitting both exact collisions
     and ``mod 2πi`` (``exp(lhs) = exp(rhs)``) collisions into a multiprocessing
     queue without waiting for verification.
  2. Cycles through deeper random cross-layer walks (``ops = 4..7``) and GPU
     neural rounds (``ResidualTreeDecoder`` + ``TreeDiffusion`` + bivariate
     proposer) whenever queue depth permits, maximizing 4090 utilization.
- **CPU Verifier Pool (``N`` worker processes):**
  Continuously pops candidate identities, compiles ``MExpr -> Node``, runs
  ``laws.judge``, ``novelty`` ``mod 2πi`` analysis, ``ruler.derivable``, and
  108-digit Arb ``Circuit.evaluate_ball(360)``, pushing verified results back.
- **Streaming Telemetry & Heartbeat:**
  Appends every verified identity & ``mod 2πi`` congruence to
  ``identities_stream.jsonl`` and atomically rewrites ``heartbeat.json`` so an
  external monitor can verify forward progress and stop the RunPod instance once
  finished.
"""
from __future__ import annotations

import json
import multiprocessing as mp_proc
import os
import queue
import time
from pathlib import Path
from typing import Any

import numpy as np
import torch

from eml import (
    corpus as CO,
    decoder as D,
    discovery_pipeline as DP,
    layer_discovery as LDi,
    laws,
    novelty,
    rankers as R,
    ruler,
    tree_diffusion as TD,
)
from eml.circuit import Circuit
from eml.lawlib import Points, sample as law_sample, vec_eval
from eml.tree import EML, Leaf, Node, pretty

_C1 = -0x40A7B892E31B1A47  # 0xBF58476D1CE4E5B9 in signed int64
_C2 = -0x6B2FB644ECCEEE15  # 0x94D049BB133111EB in signed int64
_GOLD = -0x61C8864680B583EB  # 0x9E3779B97F4A7C15 in signed int64
_SEED = 0x2545F4914F6CDD1D
_MASK30 = (1 << 34) - 1
_MASK27 = (1 << 37) - 1
_MASK31 = (1 << 33) - 1


def _lshr(x: torch.Tensor, shift: int, mask: int) -> torch.Tensor:
    return (x >> shift) & mask


def _mix64_torch(x: torch.Tensor) -> torch.Tensor:
    x = (x ^ _lshr(x, 30, _MASK30)) * _C1
    x = (x ^ _lshr(x, 27, _MASK27)) * _C2
    return x ^ _lshr(x, 31, _MASK31)


def torch_value_keys(v: torch.Tensor, bits: int = 28, tiny: float = 1e-12) -> torch.Tensor:
    """Vectorized GPU/CPU relative splitmix64 hashing over ``(N, P)`` complex128 tensor."""
    if v.ndim == 1:
        v = v[:, None]
    dev = v.device
    N, P = v.shape
    h = torch.full((N,), _SEED, dtype=torch.int64, device=dev)
    nan_zero = 0.0
    vr = torch.nan_to_num(v.real, nan=nan_zero, posinf=nan_zero, neginf=nan_zero)
    vi = torch.nan_to_num(v.imag, nan=nan_zero, posinf=nan_zero, neginf=nan_zero)
    for p in range(P):
        zr = vr[:, p]
        zi = vi[:, p]
        mag = torch.clamp(torch.maximum(zr.abs(), zi.abs()), min=tiny)
        e = torch.floor(torch.log2(mag))
        step = torch.exp2(e - bits)
        qr = torch.round(zr / step).to(torch.int64)
        qi = torch.round(zi / step).to(torch.int64)
        qe = e.to(torch.int64)
        h = _mix64_torch(h ^ _mix64_torch(qr + _GOLD))
        h = _mix64_torch(h ^ _mix64_torch(qi + _C2))
        h = _mix64_torch(h ^ _mix64_torch(qe + _C1))
    return h


def torch_eval_unary(op: str, a: torch.Tensor) -> torch.Tensor:
    nan = complex(float("nan"), 0.0)
    if op == "neg":
        out = -a
    elif op == "inv":
        out = 1.0 / a
    elif op == "sq":
        out = a * a
    elif op == "sqrt":
        out = torch.sqrt(a)
    elif op == "exp":
        safe = torch.where(a.real < 80.0, a, torch.full_like(a, nan))
        out = torch.exp(safe)
    elif op == "ln":
        out = torch.log(a)
    elif op == "cosh":
        safe = torch.where(a.real.abs() < 60.0, a, torch.full_like(a, nan))
        out = torch.cosh(safe)
    elif op == "sinh":
        safe = torch.where(a.real.abs() < 60.0, a, torch.full_like(a, nan))
        out = torch.sinh(safe)
    elif op == "tanh":
        out = torch.tanh(a)
    elif op == "sech":
        safe = torch.where(a.real.abs() < 60.0, a, torch.full_like(a, nan))
        out = 1.0 / torch.cosh(safe)
    elif op == "csch":
        safe = torch.where(a.real.abs() < 60.0, a, torch.full_like(a, nan))
        out = 1.0 / torch.sinh(safe)
    elif op == "coth":
        out = 1.0 / torch.tanh(a)
    elif op == "cos":
        safe = torch.where(a.imag.abs() < 60.0, a, torch.full_like(a, nan))
        out = torch.cos(safe)
    elif op == "sin":
        safe = torch.where(a.imag.abs() < 60.0, a, torch.full_like(a, nan))
        out = torch.sin(safe)
    elif op == "tan":
        safe = torch.where(a.imag.abs() < 60.0, a, torch.full_like(a, nan))
        out = torch.tan(safe)
    elif op == "sec":
        safe = torch.where(a.imag.abs() < 60.0, a, torch.full_like(a, nan))
        out = 1.0 / torch.cos(safe)
    elif op == "csc":
        safe = torch.where(a.imag.abs() < 60.0, a, torch.full_like(a, nan))
        out = 1.0 / torch.sin(safe)
    elif op == "cot":
        safe = torch.where(a.imag.abs() < 60.0, a, torch.full_like(a, nan))
        out = 1.0 / torch.tan(safe)
    elif op == "arsinh":
        out = torch.asinh(a)
    elif op == "arctan":
        out = torch.atan(a)
    elif op == "arcsin":
        out = torch.asin(a)
    elif op == "arccos":
        out = torch.acos(a)
    else:
        raise KeyError(op)
    bad = ~torch.isfinite(out.real) | ~torch.isfinite(out.imag) | (out.abs() >= LDi.MACRO_MAX_ABS)
    return torch.where(bad, torch.full_like(out, nan), out)


def torch_eval_binary(op: str, a: torch.Tensor, b: torch.Tensor) -> torch.Tensor:
    nan = complex(float("nan"), 0.0)
    if op == "add":
        out = a + b
    elif op == "sub":
        out = a - b
    elif op == "mul":
        out = a * b
    elif op == "div":
        out = a / b
    else:
        raise KeyError(op)
    bad = ~torch.isfinite(out.real) | ~torch.isfinite(out.imag) | (out.abs() >= LDi.MACRO_MAX_ABS)
    return torch.where(bad, torch.full_like(out, nan), out)


# ------------------------------------------------------------------ Async CPU Verifier Worker

def _verify_one_candidate(task: dict[str, Any], pts: Points, basis_rules: list[ruler.Rule] | None) -> dict[str, Any]:
    """Verify either a macro ``MExpr`` pair or a raw EML ``Node`` pair through
    EML ``laws.judge``, ``novelty`` (``mod 2πi``), optional ``ruler``, and
    108-digit Arb ``Circuit.evaluate_ball(360)``."""
    kind = task["kind"]
    if kind == "macro":
        lhs_e: LDi.MExpr = task["lhs_expr"]
        rhs_e: LDi.MExpr = task["rhs_expr"]
        memo: dict[LDi.MExpr, Node] = {}
        lhs = LDi.compile_to_eml(lhs_e, memo)
        rhs = LDi.compile_to_eml(rhs_e, memo)
        ldag, ltree = LDi.eml_tree_stats(lhs, tree_cap=16_000)
        rdag, rtree = LDi.eml_tree_stats(rhs, tree_cap=16_000)
        if ltree is None or rtree is None:
            return {"status": "too_large"}
        lhs_str, rhs_str = LDi.format_mexpr(lhs_e), LDi.format_mexpr(rhs_e)
        layer, macro_ops = max(lhs_e.layer, rhs_e.layer), lhs_e.ops + rhs_e.ops
    else:
        lhs = task["lhs_node"]
        rhs = task["rhs_node"]
        ldag, ltree = LDi.eml_tree_stats(lhs, tree_cap=16_000)
        rdag, rtree = LDi.eml_tree_stats(rhs, tree_cap=16_000)
        if ltree is None or rtree is None:
            return {"status": "too_large"}
        lhs_str = task.get("lhs_str") or f"eml_tree({ltree})"
        rhs_str = task.get("rhs_str") or f"eml_tree({rtree})"
        layer, macro_ops = 0, ltree + rtree

    max_sz = max(ltree, rtree)
    idn = laws.judge(lhs, rhs, points=pts, random_search=False)
    if idn.alive:
        rng_fast = np.random.default_rng(77)
        for s in list(idn.holds):
            rx = law_sample(s, rng_fast, 512)
            ry = law_sample(s, rng_fast, 512)
            lv_r = vec_eval(lhs, rx, ry)
            rv_r = vec_eval(rhs, rx, ry)
            ev = ~(lv_r[2] | lv_r[3] | rv_r[2] | rv_r[3])
            if ev.any():
                a_r, b_r = lv_r[0][ev], rv_r[0][ev]
                rel_r = np.abs(a_r - b_r) / np.maximum(1.0, np.maximum(np.abs(a_r), np.abs(b_r)))
                if float(np.max(rel_r)) > 1e-6:
                    idn.status[s] = "fails"
                    idn.reason[s] = "fast_random"

    nov_cls = novelty.classify_rule_value(lhs, rhs, idn.label)
    unw = novelty.analyze_mod2pi_cancellation(lhs, rhs)
    m2p = LDi.inspect_eml_mod2pi(lhs, rhs, pts)
    is_mod2pi = bool(idn.mod2pi) or bool(m2p["is_mod2pi"])

    def _arb_pair(exp_mode: bool, domains: list[str]) -> dict[str, Any]:
        c = Circuit()
        if exp_mode:
            il = c.from_tree(EML(lhs, Leaf(0)))
            ir = c.from_tree(EML(rhs, Leaf(0)))
        else:
            il = c.from_tree(lhs)
            ir = c.from_tree(rhs)
        checked = 0
        arb_ok = 0
        max_err = 0.0
        for env_mp in DP._domain_points(domains or ["generic"]):
            try:
                env_c = {1: complex(env_mp["x"]), 2: complex(env_mp["y"])}
                vals, _ = c.evaluate_ball(360, env=env_c)
                bl, br = vals[il], vals[ir]
                diff_b = bl - br
                rel = float(abs(complex(diff_b.real, diff_b.imag))
                            / max(1.0, abs(complex(bl.real, bl.imag)),
                                  abs(complex(br.real, br.imag))))
                max_err = max(max_err, rel)
                checked += 1
                if diff_b.contains(0):
                    arb_ok += 1
            except Exception:
                continue
        return {
            "passed": (checked >= 2) and (max_err < 1e-60) and (arb_ok >= 1),
            "points_checked": checked,
            "arb_zero_enclosures": arb_ok,
            "max_rel_err": max_err,
        }

    m2p_record = None
    if is_mod2pi:
        useless_m2p = unw["classification"] == "redundant_global" or (
            nov_cls["tier"] == "useless_global_cancellation" and unw["classification"] != "sector_log_cancellation"
        )
        m2p_status = (
            "pure_mod2pi_congruence" if not idn.alive
            else ("filtered_redundant_mod2pi" if useless_m2p else "verified_domain_and_mod2pi")
        )
        m2p_record = {
            "lhs_formula": lhs_str,
            "rhs_formula": rhs_str,
            "layer": layer,
            "macro_ops": macro_ops,
            "origin": task["origin"],
            "status": m2p_status,
            "eml_label": idn.label,
            "eml_holds": list(idn.holds),
            "eml_fails": list(idn.fails),
            "k_set": m2p["k_set"],
            "strata_k": m2p["strata_k"],
            "shifted_strata": m2p["shifted_strata"],
            "novelty_tier": nov_cls["tier"],
            "unwinding_kind": unw["classification"],
            "delta_k": unw["delta_k"],
            "lhs_tree_size": ltree,
            "rhs_tree_size": rtree,
            "exp_arb_108d": _arb_pair(True, ["generic"]),
        }

    if not idn.alive:
        return {"status": "rejected_judge", "mod2pi_record": m2p_record}

    useless_m2p = unw["classification"] == "redundant_global" or (
        nov_cls["tier"] == "useless_global_cancellation" and unw["classification"] != "sector_log_cancellation"
    )
    if useless_m2p:
        return {"status": "filtered_mod2pi", "mod2pi_record": m2p_record}

    if basis_rules is not None and max_sz <= 250:
        rb = ruler.Budget(iterations=3, nodes=1_200, seconds=0.35, work=15_000)
        is_der, _ = ruler.derivable(lhs, rhs, idn.holds, basis_rules, rb, pts)
        if is_der:
            return {"status": "derived_n6", "mod2pi_record": m2p_record}

    arb_res = _arb_pair(False, list(idn.holds))
    ident_record = {
        "lhs_formula": lhs_str,
        "rhs_formula": rhs_str,
        "layer": layer,
        "macro_ops": macro_ops,
        "origin": task["origin"],
        "domain_hint": task.get("domain_hint", idn.label),
        "eml_label": idn.label,
        "eml_holds": list(idn.holds),
        "eml_mod2pi": is_mod2pi,
        "mod2pi_k_set": m2p["k_set"] if is_mod2pi else [],
        "novelty_tier": nov_cls["tier"],
        "unwinding_kind": unw["classification"],
        "delta_k": unw["delta_k"],
        "lhs_dag_gates": ldag,
        "rhs_dag_gates": rdag,
        "lhs_tree_size": ltree,
        "rhs_tree_size": rtree,
        "compression_ratio": round((ltree + rtree) / max(1, macro_ops), 1),
        "arb_108d": arb_res,
    }
    return {"status": "verified", "identity_record": ident_record, "mod2pi_record": m2p_record}


def _cpu_worker_loop(worker_id: int, task_q: Any, result_q: Any, check_ruler: bool) -> None:
    pts = Points.default()
    basis_rules = DP.load_n6_basis() if check_ruler else None
    while True:
        task = task_q.get()
        if task is None:
            break
        try:
            res = _verify_one_candidate(task, pts, basis_rules)
            result_q.put(res)
        except Exception as exc:
            result_q.put({"status": "error", "error": str(exc)})


# ------------------------------------------------------------------ Batched GPU Layer & Neural Miner

class AsyncGpuMiner:
    """Runs high-throughput vectorized complex128 collision discovery on CUDA/CPU
    without blocking on verification workers."""

    def __init__(self, device: torch.device, max_layer: int = 4, bits: int = 28):
        self.dev = device
        self.max_layer = max_layer
        self.bits = bits
        px_np, py_np, self.slices = LDi._build_probe_grid()
        self.px = torch.as_tensor(px_np, dtype=torch.complex128, device=self.dev)
        self.py = torch.as_tensor(py_np, dtype=torch.complex128, device=self.dev)
        self.P = len(px_np)

        self.reps_vals_list: list[torch.Tensor] = []  # each tensor shape (k, P)
        self.reps_vals: torch.Tensor | None = None
        self.reps_exprs: list[LDi.MExpr] = []
        self.seen_expr: set[LDi.MExpr] = set()
        self.reps_map: dict[tuple[str, int], int] = {}
        self.exp_reps: dict[tuple[str, int], int] = {}
        self.seen_pairs: set[tuple[tuple, tuple]] = set()
        self.zero_mask: list[bool] = []
        self.one_mask: list[bool] = []
        self.terms_evaluated = 0

    def _sync_reps_tensor(self) -> torch.Tensor:
        if self.reps_vals_list:
            chunk = torch.cat(self.reps_vals_list, dim=0)
            self.reps_vals = chunk if self.reps_vals is None else torch.cat([self.reps_vals, chunk], dim=0)
            self.reps_vals_list.clear()
        assert self.reps_vals is not None
        return self.reps_vals

    def _batch_register(
        self,
        exprs: list[LDi.MExpr],
        vals: torch.Tensor,
        origin: str,
        *,
        require_xy: bool = False,
        only_new_pairs: bool = False,
    ) -> list[dict[str, Any]]:
        """Hash ``(B, P)`` complex128 tensor on GPU, detect exact & ``mod 2πi``
        collisions against existing classes, and return non-trivial candidate dicts."""
        B = len(exprs)
        if B == 0:
            return []
        self.terms_evaluated += B

        # Stratum finiteness & relative hashes on GPU
        strata = ("generic", "strip", "pos_real")
        fin_by_st: dict[str, np.ndarray] = {}
        keys_by_st: dict[str, np.ndarray] = {}
        exp_fin_by_st: dict[str, np.ndarray] = {}
        exp_keys_by_st: dict[str, np.ndarray] = {}

        with torch.no_grad():
            for st in strata:
                sl = self.slices[st]
                sub = vals[:, sl]
                fin = (torch.isfinite(sub.real) & torch.isfinite(sub.imag) & (sub.abs() < LDi.MACRO_MAX_ABS)).all(dim=1)
                fin_by_st[st] = fin.cpu().numpy()
                keys_by_st[st] = torch_value_keys(sub, bits=self.bits).cpu().numpy()

                safe_e = torch.where(sub.real.abs() < 60.0, sub, torch.full_like(sub, complex(float("nan"), 0.0)))
                ev = torch.exp(safe_e)
                efin = (torch.isfinite(ev.real) & torch.isfinite(ev.imag)).all(dim=1)
                exp_fin_by_st[st] = efin.cpu().numpy()
                exp_keys_by_st[st] = torch_value_keys(ev, bits=26).cpu().numpy()

        vals_cpu = vals.cpu().numpy()
        new_reps_idx: list[int] = []
        candidates: list[dict[str, Any]] = []
        base_idx = len(self.reps_exprs)

        for i, expr in enumerate(exprs):
            sigs: list[tuple[str, int]] = []
            for st in strata:
                if fin_by_st[st][i]:
                    sigs.append((st, int(keys_by_st[st][i])))
            if not sigs:
                continue

            hit_idx: int | None = None
            for sk in sigs:
                if sk in self.reps_map:
                    hit_idx = self.reps_map[sk]
                    break

            if hit_idx is not None:
                rhs_e = self.reps_exprs[hit_idx]
                lhs, rhs = (expr, rhs_e) if LDi.repr_key(expr) >= LDi.repr_key(rhs_e) else (rhs_e, expr)
                if require_xy:
                    lx, ly = LDi._vars_present(lhs)
                    rx, ry = LDi._vars_present(rhs)
                    if not ((lx and ly) or (rx and ry)):
                        continue
                if lhs != rhs and LDi.has_var_mexpr(lhs) and (LDi.has_transcendental(lhs) or LDi.has_transcendental(rhs)):
                    if not LDi._is_trivial_inverse_pair(lhs, rhs):
                        vr_np = self._sync_reps_tensor()[hit_idx].cpu().numpy() if hit_idx < base_idx else vals_cpu[hit_idx - base_idx]
                        vl_np = vals_cpu[i]
                        if lhs is not expr:
                            vl_np, vr_np = vr_np, vl_np
                        dom = LDi._quick_macro_filter(vl_np, vr_np, self.slices)
                        if dom is not None:
                            pk = (LDi.repr_key(lhs), LDi.repr_key(rhs))
                            if pk not in self.seen_pairs:
                                self.seen_pairs.add(pk)
                                candidates.append({
                                    "kind": "macro",
                                    "lhs_expr": lhs,
                                    "rhs_expr": rhs,
                                    "domain_hint": dom,
                                    "origin": origin,
                                })
                continue

            # Check exp(expr) collision -> mod 2πi candidate
            esigs = [(st, int(exp_keys_by_st[st][i])) for st in strata if exp_fin_by_st[st][i]]
            for esk in esigs:
                if esk in self.exp_reps:
                    ehit_idx = self.exp_reps[esk]
                    ehit_e = self.reps_exprs[ehit_idx]
                    lhs, rhs = (expr, ehit_e) if LDi.repr_key(expr) >= LDi.repr_key(ehit_e) else (ehit_e, expr)
                    if require_xy:
                        lx, ly = LDi._vars_present(lhs)
                        rx, ry = LDi._vars_present(rhs)
                        if not ((lx and ly) or (rx and ry)):
                            break
                    if lhs != rhs and LDi.has_var_mexpr(lhs) and (LDi.has_transcendental(lhs) or LDi.has_transcendental(rhs)):
                        if not LDi._is_trivial_inverse_pair(lhs, rhs):
                            pk = (LDi.repr_key(lhs), LDi.repr_key(rhs))
                            if pk not in self.seen_pairs:
                                vr_np = self._sync_reps_tensor()[ehit_idx].cpu().numpy() if ehit_idx < base_idx else vals_cpu[ehit_idx - base_idx]
                                vl_np = vals_cpu[i] if lhs is expr else vr_np
                                vr_chk = vr_np if lhs is expr else vals_cpu[i]
                                sl = self.slices[esk[0]]
                                d = vl_np[sl] - vr_chk[sl]
                                kv = np.round(d.imag / (2.0 * np.pi))
                                rem = np.abs(d - 2j * np.pi * kv) / np.maximum(1.0, np.abs(vr_chk[sl]))
                                if float(np.max(rem)) < 1e-8 and bool(set(int(x) for x in kv) - {0}):
                                    self.seen_pairs.add(pk)
                                    candidates.append({
                                        "kind": "macro",
                                        "lhs_expr": lhs,
                                        "rhs_expr": rhs,
                                        "domain_hint": esk[0],
                                        "origin": f"{origin}_mod2pi",
                                    })
                    break

            if only_new_pairs:
                continue

            rep_id = len(self.reps_exprs)
            self.reps_exprs.append(expr)
            new_reps_idx.append(i)
            vrow = vals_cpu[i]
            is_const = not LDi.has_var_mexpr(expr)
            self.zero_mask.append(bool(is_const and np.all(np.isfinite(vrow)) and np.max(np.abs(vrow)) < 1e-9))
            self.one_mask.append(bool(is_const and np.all(np.isfinite(vrow)) and np.max(np.abs(vrow - 1.0)) < 1e-9))
            for sk in sigs:
                self.reps_map[sk] = rep_id
            for esk in esigs:
                self.exp_reps.setdefault(esk, rep_id)

        if new_reps_idx:
            idx_t = torch.as_tensor(new_reps_idx, dtype=torch.long, device=self.dev)
            self.reps_vals_list.append(vals[idx_t])
        return candidates

    def seed_atoms_and_targeted(self) -> list[dict[str, Any]]:
        atom_names = ("1", "2", "i", "pi/2", "e", "x", "y")
        exprs = [LDi.mk(a) for a in atom_names]
        vals = torch.stack([
            torch.ones_like(self.px),
            torch.full_like(self.px, 2.0 + 0j),
            torch.full_like(self.px, 1j),
            torch.full_like(self.px, 0.5 * np.pi + 0j),
            torch.full_like(self.px, np.e + 0j),
            self.px,
            self.py,
        ])
        for e in exprs:
            self.seen_expr.add(e)
        cands = self._batch_register(exprs, vals, "atom")
        self._sync_reps_tensor()

        # Also evaluate & enqueue targeted multi-angle / Pythagorean / inverse closure on GPU
        x, y = LDi.mk("x"), LDi.mk("y")
        two_x, ix = LDi.mk("mul", LDi.mk("2"), x), LDi.mk("mul", LDi.mk("i"), x)
        xpy, xmy = LDi.mk("add", x, y), LDi.mk("sub", x, y)
        targeted = [
            LDi.mk("sub", LDi.mk("sq", LDi.mk("cosh", x)), LDi.mk("sq", LDi.mk("sinh", x))),
            LDi.mk("add", LDi.mk("cosh", x), LDi.mk("sinh", x)),
            LDi.mk("add", LDi.mk("sq", LDi.mk("sin", x)), LDi.mk("sq", LDi.mk("cos", x))),
            LDi.mk("sin", two_x),
            LDi.mk("mul", LDi.mk("2"), LDi.mk("mul", LDi.mk("sin", x), LDi.mk("cos", x))),
            LDi.mk("cos", two_x),
            LDi.mk("sub", LDi.mk("sq", LDi.mk("cos", x)), LDi.mk("sq", LDi.mk("sin", x))),
            LDi.mk("sinh", two_x),
            LDi.mk("mul", LDi.mk("2"), LDi.mk("mul", LDi.mk("sinh", x), LDi.mk("cosh", x))),
            LDi.mk("add", LDi.mk("cos", x), LDi.mk("mul", LDi.mk("i"), LDi.mk("sin", x))),
            LDi.mk("exp", ix),
            LDi.mk("sin", xpy),
            LDi.mk("add", LDi.mk("mul", LDi.mk("sin", x), LDi.mk("cos", y)), LDi.mk("mul", LDi.mk("cos", x), LDi.mk("sin", y))),
            LDi.mk("cosh", xmy),
            LDi.mk("sub", LDi.mk("mul", LDi.mk("cosh", x), LDi.mk("cosh", y)), LDi.mk("mul", LDi.mk("sinh", x), LDi.mk("sinh", y))),
        ]
        # Register targeted via numpy->torch batch cleanly
        t_new = [t for t in targeted if t not in self.seen_expr]
        if t_new:
            for t in t_new:
                self.seen_expr.add(t)
            px_np, py_np = self.px.cpu().numpy(), self.py.cpu().numpy()
            ec: dict[LDi.MExpr, np.ndarray] = {}
            t_vals = torch.as_tensor(np.stack([LDi.eval_mexpr_np(t, px_np, py_np, ec) for t in t_new]),
                                     dtype=torch.complex128, device=self.dev)
            cands.extend(self._batch_register(t_new, t_vals, "gpu_targeted"))
            self._sync_reps_tensor()
        return cands

    def expand_ops_level(
        self,
        cur_ops: int,
        *,
        allow_y: bool = False,
        max_parent_reps: int = 1200,
        batch_size: int = 4096,
    ) -> list[dict[str, Any]]:
        """Expand all unary + binary macro expressions of total cost ``cur_ops`` on GPU."""
        all_v = self._sync_reps_tensor()
        unary_pool = [nm for nm, lyr, _ in LDi.UNARY_SPECS if lyr <= self.max_layer]
        all_cands: list[dict[str, Any]] = []

        # 1. Batched unary expansions grouped by unary operator (maximally parallel on GPU)
        parent_ids = [
            i for i, e in enumerate(self.reps_exprs)
            if e.ops == cur_ops - 1 and (allow_y or not LDi._vars_present(e)[1])
        ][:max_parent_reps]

        if parent_ids:
            p_t = torch.as_tensor(parent_ids, dtype=torch.long, device=self.dev)
            p_vals = all_v[p_t]
            for un_op in unary_pool:
                batch_exprs: list[LDi.MExpr] = []
                batch_idx: list[int] = []
                for pos, pid in enumerate(parent_ids):
                    cand = LDi.mk(un_op, self.reps_exprs[pid])
                    if cand not in self.seen_expr:
                        self.seen_expr.add(cand)
                        batch_exprs.append(cand)
                        batch_idx.append(pos)
                if batch_exprs:
                    for lo in range(0, len(batch_exprs), batch_size):
                        hi = lo + batch_size
                        sub_idx = torch.as_tensor(batch_idx[lo:hi], dtype=torch.long, device=self.dev)
                        out_v = torch_eval_unary(un_op, p_vals[sub_idx])
                        all_cands.extend(self._batch_register(
                            batch_exprs[lo:hi], out_v, f"gpu_enum_ops{cur_ops}", require_xy=allow_y
                        ))

        # 2. Batched binary expansions grouped by binary operator
        all_v = self._sync_reps_tensor()
        snap_ids = [
            i for i, e in enumerate(self.reps_exprs)
            if e.ops <= cur_ops - 1 and (allow_y or not LDi._vars_present(e)[1])
        ][:max_parent_reps]
        by_ops: dict[int, list[int]] = {}
        for sid in snap_ids:
            by_ops.setdefault(self.reps_exprs[sid].ops, []).append(sid)

        for bin_op, _, _ in LDi.BINARY_SPECS:
            pair_a: list[int] = []
            pair_b: list[int] = []
            pair_e: list[LDi.MExpr] = []
            for a_ops, a_list in by_ops.items():
                b_ops = cur_ops - 1 - a_ops
                b_list = by_ops.get(b_ops, [])
                if not b_list:
                    continue
                for aid in a_list:
                    ea = self.reps_exprs[aid]
                    az, ao = self.zero_mask[aid], self.one_mask[aid]
                    ta = LDi.has_transcendental(ea)
                    for bid in b_list:
                        eb = self.reps_exprs[bid]
                        if bin_op in LDi.COMMUTATIVE_OPS and LDi.repr_key(ea) > LDi.repr_key(eb):
                            continue
                        if bin_op in ("sub", "div") and aid == bid:
                            continue
                        if cur_ops > 2 and not (ta or LDi.has_transcendental(eb)):
                            continue
                        bz, bo = self.zero_mask[bid], self.one_mask[bid]
                        if bin_op in ("add", "sub") and (az or bz):
                            continue
                        if bin_op == "mul" and (ao or bo or az or bz):
                            continue
                        if bin_op == "div" and (bo or az or bz):
                            continue
                        cand = LDi.mk(bin_op, ea, eb)
                        if cand not in self.seen_expr:
                            self.seen_expr.add(cand)
                            pair_a.append(aid)
                            pair_b.append(bid)
                            pair_e.append(cand)
                        if len(pair_e) >= batch_size * 4:
                            break
                    if len(pair_e) >= batch_size * 4:
                        break
            for lo in range(0, len(pair_e), batch_size):
                hi = lo + batch_size
                ia = torch.as_tensor(pair_a[lo:hi], dtype=torch.long, device=self.dev)
                ib = torch.as_tensor(pair_b[lo:hi], dtype=torch.long, device=self.dev)
                out_v = torch_eval_binary(bin_op, all_v[ia], all_v[ib])
                all_cands.extend(self._batch_register(
                    pair_e[lo:hi], out_v, f"gpu_enum_ops{cur_ops}", require_xy=allow_y
                ))
        self._sync_reps_tensor()
        # Prioritize broader-domain and lower-reciprocal non-redundant candidates first
        all_cands.sort(key=lambda c: (
            0 if c["lhs_expr"].op != "inv" and c["lhs_expr"].op != "div" else 1,
            0 if c["domain_hint"] == "generic" else (1 if c["domain_hint"] == "strip" else 2),
            -max(c["lhs_expr"].layer, c["rhs_expr"].layer),
            c["lhs_expr"].ops + c["rhs_expr"].ops,
        ))
        return all_cands

    def random_deep_walk_batch(self, seed: int, batch_size: int = 4096) -> list[dict[str, Any]]:
        """Sample deep cross-layer macro combinations on GPU without growing ``reps`` indefinitely."""
        all_v = self._sync_reps_tensor()
        n_reps = len(self.reps_exprs)
        rng = np.random.default_rng(seed)
        unary_pool = [nm for nm, lyr, _ in LDi.UNARY_SPECS if lyr <= self.max_layer]
        out_cands: list[dict[str, Any]] = []

        # Half binary mixes over random existing reps, half unary wraps on binary results
        bin_ops = [b for b, _, _ in LDi.BINARY_SPECS]
        ia_np = rng.integers(0, n_reps, size=batch_size)
        ib_np = rng.integers(0, n_reps, size=batch_size)
        for op_idx, bin_op in enumerate(bin_ops):
            sl = slice(op_idx * (batch_size // 4), (op_idx + 1) * (batch_size // 4))
            ia_s, ib_s = ia_np[sl], ib_np[sl]
            exprs = []
            keep_i = []
            for j, (aid, bid) in enumerate(zip(ia_s, ib_s)):
                if aid == bid and bin_op in ("sub", "div"):
                    continue
                cand = LDi.mk(bin_op, self.reps_exprs[int(aid)], self.reps_exprs[int(bid)])
                if cand.ops <= 10 and cand not in self.seen_expr:
                    self.seen_expr.add(cand)
                    exprs.append(cand)
                    keep_i.append(j)
            if exprs:
                ia_t = torch.as_tensor(ia_s[keep_i], dtype=torch.long, device=self.dev)
                ib_t = torch.as_tensor(ib_s[keep_i], dtype=torch.long, device=self.dev)
                vals = torch_eval_binary(bin_op, all_v[ia_t], all_v[ib_t])
                out_cands.extend(self._batch_register(exprs, vals, f"gpu_deep_seed{seed}", only_new_pairs=True))
                # Immediately apply random unary layer transform on those composite terms
                un_op = unary_pool[int(rng.integers(0, len(unary_pool)))]
                u_exprs = []
                u_idx = []
                for j, ce in enumerate(exprs):
                    ue = LDi.mk(un_op, ce)
                    if ue not in self.seen_expr:
                        self.seen_expr.add(ue)
                        u_exprs.append(ue)
                        u_idx.append(j)
                if u_exprs:
                    u_vals = torch_eval_unary(un_op, vals[torch.as_tensor(u_idx, dtype=torch.long, device=self.dev)])
                    out_cands.extend(self._batch_register(u_exprs, u_vals, f"gpu_deep_unary_seed{seed}", only_new_pairs=True))
        return out_cands


# ------------------------------------------------------------------ Async Orchestrator Loop

def _enqueue_batch(
    task_q: Any,
    batch: list[dict[str, Any]],
    submitted_formulas: set[tuple[str, str]],
) -> int:
    pushed = 0
    for item in batch:
        if item["kind"] == "macro":
            fk = (LDi.format_mexpr(item["lhs_expr"]), LDi.format_mexpr(item["rhs_expr"]))
        else:
            fk = (item["lhs_str"], item["rhs_str"])
        if fk in submitted_formulas or (fk[1], fk[0]) in submitted_formulas:
            continue
        submitted_formulas.add(fk)
        task_q.put(item)
        pushed += 1
    return pushed


def _write_json_atomic(path: Path, data: dict[str, Any]) -> None:
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, indent=2) + "\n")
    tmp.replace(path)


def run_async_discovery(
    *,
    duration_s: float = 3600.0,
    device: str | torch.device | None = "auto",
    workers: int | None = None,
    out_dir: Path | str = "/outputs",
    check_ruler: bool = True,
    enable_neural: bool = True,
    max_queue_backlog: int = 1500,
    heartbeat_interval_s: float = 5.0,
) -> dict[str, Any]:
    """Run asynchronous GPU mining + multi-process CPU verification for ``duration_s`` seconds."""
    t0 = time.time()
    dev = DP.resolve_device(device)
    gpu_name = torch.cuda.get_device_name(dev) if dev.type == "cuda" else "cpu"
    n_workers = workers or max(2, min(16, (os.cpu_count() or 4) - 2))
    out_path = Path(out_dir)
    out_path.mkdir(parents=True, exist_ok=True)
    stream_file = out_path / "identities_stream.jsonl"
    hb_file = out_path / "heartbeat.json"
    summary_file = out_path / "exp13_runpod_summary.json"

    ctx = mp_proc.get_context("spawn")
    task_q = ctx.Queue(maxsize=max_queue_backlog * 2)
    result_q = ctx.Queue()
    procs = [
        ctx.Process(target=_cpu_worker_loop, args=(i, task_q, result_q, check_ruler), daemon=True)
        for i in range(n_workers)
    ]
    for p in procs:
        p.start()

    miner = AsyncGpuMiner(dev, max_layer=4)
    submitted_formulas: set[tuple[str, str]] = set()
    verified_records: list[dict[str, Any]] = []
    mod2pi_records: list[dict[str, Any]] = []
    seen_verified: set[tuple[str, str]] = set()
    seen_mod2pi: set[tuple[str, str]] = set()
    counts = {"submitted": 0, "verified": 0, "arb_passed": 0, "rejected_judge": 0, "filtered_mod2pi": 0, "derived_n6": 0, "errors": 0}
    phase = "init"
    last_hb = 0.0
    last_ident_str = ""

    def _drain_results(block_timeout: float = 0.0) -> None:
        nonlocal last_ident_str
        while True:
            try:
                res = result_q.get(timeout=block_timeout) if block_timeout > 0 else result_q.get_nowait()
                block_timeout = 0.0
            except queue.Empty:
                break
            st = res.get("status")
            if st == "verified":
                ir = res["identity_record"]
                fk = (ir["lhs_formula"], ir["rhs_formula"])
                if fk not in seen_verified:
                    seen_verified.add(fk)
                    verified_records.append(ir)
                    counts["verified"] += 1
                    if ir["arb_108d"]["passed"]:
                        counts["arb_passed"] += 1
                    last_ident_str = f"[L{ir['layer']} {ir['eml_label']}] {ir['lhs_formula']} = {ir['rhs_formula']}"
                    with stream_file.open("a") as f:
                        f.write(json.dumps({"ts": round(time.time() - t0, 1), "type": "identity", **ir}) + "\n")
            elif st in ("rejected_judge", "filtered_mod2pi", "derived_n6"):
                counts[st] = counts.get(st, 0) + 1
            elif st == "error":
                counts["errors"] += 1

            m2p = res.get("mod2pi_record")
            if m2p is not None:
                mk_pair = (m2p["lhs_formula"], m2p["rhs_formula"])
                if mk_pair not in seen_mod2pi:
                    seen_mod2pi.add(mk_pair)
                    mod2pi_records.append(m2p)
                    with stream_file.open("a") as f:
                        f.write(json.dumps({"ts": round(time.time() - t0, 1), "type": "mod2pi", **m2p}) + "\n")

    def _emit_heartbeat(status: str = "running", force: bool = False) -> None:
        nonlocal last_hb
        now = time.time()
        if not force and (now - last_hb) < heartbeat_interval_s:
            return
        last_hb = now
        elapsed = now - t0
        comm = LDi.analyze_mod2pi_commonalities(mod2pi_records)
        hb = {
            "status": status,
            "device": str(dev),
            "gpu_name": gpu_name,
            "workers": n_workers,
            "elapsed_s": round(elapsed, 1),
            "remaining_s": round(max(0.0, duration_s - elapsed), 1),
            "phase": phase,
            "terms_evaluated": miner.terms_evaluated,
            "terms_per_sec": round(miner.terms_evaluated / max(0.1, elapsed), 1),
            "distinct_classes": len(miner.reps_exprs),
            "queue_backlog": task_q.qsize(),
            "counts": counts,
            "mod2pi_count": len(mod2pi_records),
            "mod2pi_k_site_counts": comm.get("k_site_counts", {}),
            "mod2pi_winding_spectrum": comm.get("winding_spectrum", {}),
            "last_verified": last_ident_str,
            "updated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(now)),
        }
        _write_json_atomic(hb_file, hb)
        print(
            f"[t={elapsed:6.1f}s | {phase:16s}] terms={miner.terms_evaluated:,} "
            f"({hb['terms_per_sec']:,.0f}/s) q={task_q.qsize():3d} | "
            f"verified={counts['verified']} (Arb108={counts['arb_passed']}) mod2pi={len(mod2pi_records)} | {last_ident_str[:70]}",
            flush=True,
        )

    def _submit_throttled(cands: list[dict[str, Any]]) -> None:
        for item in cands:
            while task_q.qsize() >= max_queue_backlog and (time.time() - t0) < duration_s:
                _drain_results(block_timeout=0.2)
                _emit_heartbeat("running")
            if (time.time() - t0) >= duration_s:
                break
            counts["submitted"] += _enqueue_batch(task_q, [item], submitted_formulas)

    try:
        # Step 1: Seed atoms + fast batched univariate/bivariate macro layer expansion
        phase = "macro_atoms"
        _submit_throttled(miner.seed_atoms_and_targeted())
        _emit_heartbeat("running", force=True)

        for ops_lvl in (1, 2, 3, 4):
            if (time.time() - t0) >= duration_s * 0.85:
                break
            phase = f"macro_uni_ops{ops_lvl}"
            cands_u = miner.expand_ops_level(ops_lvl, allow_y=False, max_parent_reps=1200)
            _submit_throttled(cands_u)
            _drain_results()
            _emit_heartbeat("running")

        for ops_lvl in (1, 2, 3):
            if (time.time() - t0) >= duration_s * 0.85:
                break
            phase = f"macro_bi_ops{ops_lvl}"
            cands_b = miner.expand_ops_level(ops_lvl, allow_y=True, max_parent_reps=700)
            _submit_throttled(cands_b)
            _drain_results()
            _emit_heartbeat("running")

        # Step 2: Continuous GPU loop alternating neural EML proposals + deep cross-layer tensor walks
        round_idx = 0
        while (time.time() - t0) < duration_s:
            round_idx += 1
            if enable_neural and (round_idx == 1 or task_q.qsize() > max_queue_backlog // 2):
                phase = f"gpu_neural_r{round_idx}"
                _emit_heartbeat("running")
                bi_props, _, _ = DP.propose_bivariate_identities_neural(
                    steps=400 if dev.type == "cuda" else 120,
                    n_samples=1000 if dev.type == "cuda" else 200,
                    max_size=7,
                    min_lhs=4,
                    seed=17 + round_idx,
                    device=dev,
                )
                n_tasks = [
                    {
                        "kind": "eml",
                        "lhs_node": l,
                        "rhs_node": r,
                        "lhs_str": pretty(l),
                        "rhs_str": pretty(r),
                        "origin": f"{src}_r{round_idx}",
                    }
                    for l, r, src in bi_props
                ]
                _submit_throttled(n_tasks)
                _drain_results()

            if (time.time() - t0) >= duration_s:
                break
            phase = f"gpu_deep_w{round_idx}"
            deep_cands = miner.random_deep_walk_batch(seed=1000 + round_idx, batch_size=4096 if dev.type == "cuda" else 1024)
            _submit_throttled(deep_cands)
            _drain_results(block_timeout=0.05)
            _emit_heartbeat("running")
    finally:
        # Flush unstarted backlog so shutdown sentinels reach workers cleanly without hanging Queue feeder threads
        phase = "draining_workers"
        while True:
            try:
                task_q.get_nowait()
            except queue.Empty:
                break
        for _ in procs:
            try:
                task_q.put(None, timeout=1.0)
            except Exception:
                pass
        drain_deadline = time.time() + 15.0
        while any(p.is_alive() for p in procs) and time.time() < drain_deadline:
            _drain_results(block_timeout=0.25)
            _emit_heartbeat("draining")
        _drain_results()
        for p in procs:
            if p.is_alive():
                p.terminate()
            p.join(timeout=2.0)
        task_q.cancel_join_thread()
        result_q.cancel_join_thread()
        task_q.close()
        result_q.close()

    commonalities = LDi.analyze_mod2pi_commonalities(mod2pi_records)
    _emit_heartbeat("completed", force=True)
    summary = {
        "status": "completed",
        "device": str(dev),
        "gpu_name": gpu_name,
        "elapsed_s": round(time.time() - t0, 1),
        "terms_evaluated": miner.terms_evaluated,
        "distinct_classes": len(miner.reps_exprs),
        "counts": counts,
        "verified_identities": verified_records,
        "mod2pi_identities": mod2pi_records,
        "mod2pi_commonalities": commonalities,
    }
    _write_json_atomic(summary_file, summary)
    return summary
