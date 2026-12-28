# `eml-fast-bilinear` Pre-Porting Kill-Test Plan

**21 December 2026 update.** P1 completed both Lean identities as reference-library work. The original rule below records the pre-porting decision. Both commercial gates remain open. The local Cargo cache lacked Arkworks dependencies, so this run produced no prover timing.

**Original rule:** Do **NOT** spend engineering time finishing the 2 remaining Lean proofs (`cmat2_21mult`, `quat_8mult`) or porting kernels to Plonky3 / Halo2 / Verilog-CSE until BOTH gates below pass.

---

## Gate 1 — Literature Novelty & Count Audit (Desk Check, `<= 2` Hours)
Compare all 13 kernels in `eml-fast-bilinear` against best published bilinear/commutative multiplication counts:
- `cl30_21mult` (21 mults) vs Strassen 7 × Gauss 3 = 21.
- `cmat2_21mult` (21 mults) vs Strassen 7 × Gauss 3 = 21.
- `quat_8mult` (8 mults) vs Howell–Lafon (1975) = 8.
- `winograd_f23_4mult` / `f33_5mult` vs textbook Winograd.
- `mat333_23mult` (23 mults, Laderman 1976) vs **Makarov (1986) 22 mults in the commutative ring setting** (which Circom/Arkworks/Verilog all use!).
- `sym3_matmul_18mult`, `sym4_matmul_44mult`, `dual_quat_24mult`, `rect232_matmul_11mult`, `so3_cross_5mult`, `sym2_matmul_6mult`, `cl20_7mult` vs published tensor-rank records.

**Outcome:** Clearly classify every kernel as `TEXTBOOK_KNOWN` vs `SUBOPTIMAL_COMMUTATIVE` vs `NOVEL_RECORD` before any external pitch.

---

## Gate 2 — Real Customer Prover / FPGA Bottleneck Profile (Before Any Porting)
Obtain **one** real end-to-end prover profile (Circom/Arkworks/Plonky3/Halo2) or real FPGA synthesis target where a bilinear kernel from this catalog is actually invoked:
- Measure the **exact fraction $f_{\text{op}}$ of end-to-end prover time / constraint count (or FPGA area)** spent inside that bilinear operation.
- Compute Amdahl's ceiling: $\text{max\_speedup} = \frac{1}{(1 - f_{\text{op}}) + f_{\text{op}} \cdot (r_{\text{fast}} / r_{\text{ref}})}$.
- **Single Frozen Kill Threshold:** If the end-to-end speedup ceiling on the target workload is **`< 1.10×`** (`< 9.09%` end-to-end runtime / constraint / area reduction — e.g., when the bilinear op is `< 2%` of total runtime), **park `eml-fast-bilinear` as an educational/reference library** and do not port further.
