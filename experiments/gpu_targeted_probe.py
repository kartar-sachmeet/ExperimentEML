"""Targeted RTX 4090 probe for n=5, 6 exact Q_E < D speedups + Sym_3 (rank=20) & Toom-3."""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import torch

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from eml import bilinear_tensor_gpu as BTG, quantum_attention as QAT, unnamed_quantum_discovery as UQD


def _solve_n56_fast(tt, n: int, Q: int, dim: int, batch: int = 256, steps: int = 800, seed: int = 7) -> dict | None:
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    oracle_diag = torch.tensor(
        [[(-1.0 if ((x >> i) & 1) else 1.0) for i in range(n)] + [1.0] * (dim - n) for x in range(1 << n)],
        dtype=torch.float64,
        device=dev,
    )
    idx0 = [x for x in range(1 << n) if tt[x] == 0]
    idx1 = [x for x in range(1 << n) if tt[x] == 1]
    star = [(0, i) for i in range(1, dim)]
    pairs = [(i, j) for i in range(dim) for j in range(i + 1, dim)]
    n_p0, n_p1 = len(star), len(pairs)
    total_k = n_p0 + (Q - 1) * n_p1

    torch.manual_seed(seed)
    th = (torch.randn(batch, total_k, dtype=torch.float64, device=dev) * 1.1).requires_grad_(True)
    opt = torch.optim.Adam([th], lr=0.08)

    def _run(th_m):
        B = th_m.shape[0]
        e0 = torch.zeros((B, dim), dtype=torch.float64, device=dev)
        e0[:, 0] = 1.0
        p0 = UQD._apply_givens_batch(e0, th_m[:, :n_p0], star)
        st = p0.unsqueeze(1) * oracle_diag.unsqueeze(0)
        off = n_p0
        for _ in range(Q - 1):
            ang = th_m[:, off : off + n_p1].unsqueeze(1)
            off += n_p1
            st = UQD._apply_givens_batch(st, ang, pairs) * oracle_diag.unsqueeze(0)
        cross = torch.einsum("bxi,byi->bxy", st[:, idx0], st[:, idx1])
        return (cross ** 2).sum(dim=(1, 2)), cross.abs().amax(dim=(1, 2)), p0

    for step in range(steps):
        opt.zero_grad()
        lv, mips, _ = _run(th)
        lv.sum().backward()
        opt.step()
        if step == steps // 2:
            for g in opt.param_groups:
                g["lr"] = 0.02

    with torch.no_grad():
        lv, mips, p0 = _run(th)
        bidx = int(torch.argmin(lv).item())
        best_ip = float(mips[bidx].item())
        print(f"    adam best max_ip={best_ip:.3e} loss={float(lv[bidx]):.3e}", flush=True)

    # Polish best candidate with L-BFGS
    cand = th[bidx].detach().clone().requires_grad_(True)
    opt2 = torch.optim.LBFGS([cand], lr=0.9, max_iter=25, tolerance_grad=1e-13, tolerance_change=1e-15)
    for _ in range(6):
        def _cl():
            opt2.zero_grad()
            l = _run(cand.unsqueeze(0))[0][0]
            l.backward()
            return l
        opt2.step(_cl)
    with torch.no_grad():
        _, mips_f, p0_f = _run(cand.unsqueeze(0))
        ip_f = float(mips_f[0].item())
    print(f"    LBFGS polished max_ip={ip_f:.3e}", flush=True)
    if ip_f > 1e-6:
        return None
    return {
        "n_bits": n,
        "quantum_queries": Q,
        "hilbert_dim": dim,
        "max_cross_inner_product": ip_f,
        "psi0_amplitudes": [round(float(v), 5) for v in p0_f[0].detach().cpu().tolist()],
    }


def main() -> None:
    t0 = time.time()
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"=== Targeted RTX 4090 Probe on {dev} ===", flush=True)
    found_q = []
    # High-probability n=5 and n=6 predicates with composed / symmetric quantum speedups:
    cands = [
        # 5-bit: ((x0^x1) & (x2^x3)) ^ x4  (Q=3 or 4 < D=5)
        (5, lambda x: ((((x >> 0) ^ (x >> 1)) & 1) & (((x >> 2) ^ (x >> 3)) & 1)) ^ ((x >> 4) & 1), (3, 4)),
        # 5-bit: ((x0^x1) & x4) ^ ((x2^x3) & (1^x4)) -> 2-way multiplexed parity (Q=3 or 4 < D=5!)
        (5, lambda x: ((((x >> 0) ^ (x >> 1)) & 1) & ((x >> 4) & 1)) ^ ((((x >> 2) ^ (x >> 3)) & 1) & (1 ^ ((x >> 4) & 1))), (3, 4)),
        # 6-bit: ((x0^x1) & (x2^x3)) ^ (x4^x5) (Q=4 < D=6)
        (6, lambda x: ((((x >> 0) ^ (x >> 1)) & 1) & (((x >> 2) ^ (x >> 3)) & 1)) ^ (((x >> 4) ^ (x >> 5)) & 1), (4,)),
        # 6-bit: 3-bit Majority of 2-bit Parities MAJ_3(x0^x1, x2^x3, x4^x5) (D=6, Q=4!)
        (6, lambda x: (((((x >> 0) ^ (x >> 1)) & 1) + (((x >> 2) ^ (x >> 3)) & 1) + (((x >> 4) ^ (x >> 5)) & 1)) >= 2), (4, 5)),
    ]
    for idx, (n_b, fn, qs) in enumerate(cands):
        tt = tuple(int(fn(x)) & 1 for x in range(1 << n_b))
        D_cl = UQD.exact_classical_D(tt, n_b)
        anf = UQD.boolean_anf(tt, n_b)
        dim = 8 if n_b == 5 else 10
        for Q_try in qs:
            print(f"  Testing n={n_b} D={D_cl} Q={Q_try} ({anf[:45]})...", flush=True)
            sol = _solve_n56_fast(tt, n_b, Q_try, dim=dim, batch=192, steps=600, seed=55 + idx)
            if sol is not None:
                sol["classical_det_D"] = D_cl
                sol["speedup"] = round(D_cl / Q_try, 3)
                sol["anf"] = anf
                found_q.append(sol)
                break

    # Also test Sym_3 x Sym_3 at rank 20 with batch=4096, steps=2200
    print("\n  Testing Sym_3 x Sym_3 rank=20 on batch=4096...", flush=True)
    T_s3, na, nb, _ = BTG.build_sym3_matmul_tensor()
    res_s3 = BTG.search_bilinear_factorization(T_s3, rank=20, batch=4096, steps=2200, seed=99, max_denom=2, device=dev)
    s3_cert = None
    if res_s3 is not None:
        ui, vi, wi, div = res_s3
        s3_cert = BTG.certify_bilinear_scheme_arb(T_s3, ui, vi, wi, div, na, nb)
        print("  Sym_3 rank=20 PROVED!", s3_cert["arb_max_err"], flush=True)
    else:
        print("  Sym_3 rank=20 unsolved at div<=2", flush=True)

    out = {"n5_n6_found": found_q, "sym3_rank20": s3_cert, "seconds": round(time.time() - t0, 3)}
    p = ROOT / "experiments" / "exp19_targeted_probe.json"
    p.write_text(json.dumps(out, indent=2))
    print(f"Saved {p} in {out['seconds']}s", flush=True)


if __name__ == "__main__":
    main()
