import Mathlib.Tactic.Ring

/-!
# Universal Algebraic Proofs for All 13 Fast Bilinear Kernels

Proves all 13 depth-1 bilinear multiplication schemes in
`EML-based Products/eml-fast-bilinear/` universally over any commutative ring `R`
(clearing denominators via `div * ref_k = sum_r W_{r,k} * m_r`).
Zero unproven placeholders, zero custom axioms; checked purely by Lean 4's kernel via `ring`.
-/

namespace EML.BilinearKernels

variable {R : Type*} [CommRing R]

/-- Universal commutative-ring identity for `cl20_7mult` (7 mults, div=2). -/
theorem cl20_7mult_exact (a0 a1 a2 a3 b0 b1 b2 b3 : R) :
    let m0 : R := (2 * a0) * (2 * b0)
    let m1 : R := (a0 + a1 - a2 + a3) * (b0 + b2)
    let m2 : R := (a0 + a2) * (- b0 + b1 + b2 - b3)
    let m3 : R := (a0 - a2) * (- b0 + b1 - b2 + b3)
    let m4 : R := (a0 + a1 + a2 - a3) * (b0 - b2)
    let m5 : R := (- a0 + a1 - a2 + a3) * (b0 + b1 + b2 - b3)
    let m6 : R := (- a0 + a1 + a2 - a3) * (b0 + b1 - b2 + b3)
    (2 * (a0 * b0 + a1 * b1 + a2 * b2 - a3 * b3) = 2 * m0 - m1 + m2 + m3 - m4 + m5 + m6) ∧
    (2 * (a0 * b1 + a1 * b0 - a2 * b3 + a3 * b2) = m1 + m2 + m3 + m4) ∧
    (2 * (a0 * b2 + a1 * b3 + a2 * b0 - a3 * b1) = m1 - m2 + m3 - m4 - m5 + m6) ∧
    (2 * (a0 * b3 + a1 * b2 - a2 * b1 + a3 * b0) = m1 - m2 + m3 - m4) := by
  dsimp only; refine ⟨?_, ?_, ?_, ?_⟩ <;> ring

/-- Universal commutative-ring identity for `sym2_matmul_6mult` (6 mults, div=2). -/
theorem sym2_matmul_6mult_exact (a0 a1 a2 b0 b1 b2 : R) :
    let m0 : R := (a0 - a1) * (b0 - b1)
    let m1 : R := (a1 + a2) * (- b1 - b2)
    let m2 : R := (- a1 - a2) * (- b1 + b2)
    let m3 : R := (- a0 - a1) * (b0 - b1)
    let m4 : R := (a0 + a1) * (b0 + b1)
    let m5 : R := (a1 - a2) * (b1 - b2)
    (2 * (a0 * b0 + a1 * b1) = m0 + m4) ∧
    (2 * (a0 * b1 + a1 * b2) = - m2 + m3 + m4 - m5) ∧
    (2 * (a1 * b0 + a2 * b1) = - m0 - m1 + m2 - m3) ∧
    (2 * (a1 * b1 + a2 * b2) = - m1 + m5) := by
  dsimp only; refine ⟨?_, ?_, ?_, ?_⟩ <;> ring

/-- Universal commutative-ring identity for `so3_cross_5mult` (5 mults, div=1). -/
theorem so3_cross_5mult_exact (a0 a1 a2 b0 b1 b2 : R) :
    let m0 : R := (- a1 + a2) * (b0 + b2)
    let m1 : R := (a0 + a2) * (- b1 + b2)
    let m2 : R := (a0) * (b1)
    let m3 : R := (a1) * (- b0)
    let m4 : R := (a0 - a1 + a2) * (- b2)
    (a1 * b2 - a2 * b1 = m1 + m2 + m4) ∧
    (- a0 * b2 + a2 * b0 = m0 - m3 + m4) ∧
    (a0 * b1 - a1 * b0 = m2 + m3) := by
  dsimp only; refine ⟨?_, ?_, ?_⟩ <;> ring

/-- Universal commutative-ring identity for `winograd_f23_4mult` (4 mults, div=2). -/
theorem winograd_f23_4mult_exact (a0 a1 a2 b0 b1 b2 b3 : R) :
    let m0 : R := (2 * a2) * (b1 - b3)
    let m1 : R := (a0 + a1 + a2) * (- b1 - b2)
    let m2 : R := (- 2 * a0) * (b0 - b2)
    let m3 : R := (- a0 + a1 - a2) * (- b1 + b2)
    (2 * (a0 * b0 + a1 * b1 + a2 * b2) = - m1 - m2 - m3) ∧
    (2 * (a0 * b1 + a1 * b2 + a2 * b3) = - m0 - m1 + m3) := by
  dsimp only; refine ⟨?_, ?_⟩ <;> ring

/-- Universal commutative-ring identity for `winograd_f33_5mult` (5 mults, div=6). -/
theorem winograd_f33_5mult_exact (a0 a1 a2 b0 b1 b2 b3 b4 : R) :
    let m0 : R := (a0) * (6 * b0 - 3 * b1 - 6 * b2 + 3 * b3)
    let m1 : R := (a0 + a1 + a2) * (6 * b1 + 3 * b2 - 3 * b3)
    let m2 : R := (a0 - a1 + a2) * (- 2 * b1 + 3 * b2 - b3)
    let m3 : R := (a0 + 2 * a1 + 4 * a2) * (- b1 + b3)
    let m4 : R := (a2) * (12 * b1 - 6 * b2 - 12 * b3 + 6 * b4)
    (6 * (a0 * b0 + a1 * b1 + a2 * b2) = m0 + m1 + m2 + m3) ∧
    (6 * (a0 * b1 + a1 * b2 + a2 * b3) = m1 - m2 + 2 * m3) ∧
    (6 * (a0 * b2 + a1 * b3 + a2 * b4) = m1 + m2 + 4 * m3 + m4) := by
  dsimp only; refine ⟨?_, ?_, ?_⟩ <;> ring

/-- Universal commutative-ring identity for `rect232_matmul_11mult` (11 mults, div=1). -/
theorem rect232_matmul_11mult_exact (a0 a1 a2 a3 a4 a5 b0 b1 b2 b3 b4 b5 : R) :
    let m0 : R := (a1 + 2 * a4) * (b3)
    let m1 : R := (a4) * (b3)
    let m2 : R := (a3) * (b1 + b5)
    let m3 : R := (2 * a0 - a1 + a2 + 2 * a3 - a4 - a5) * (b2 - b3)
    let m4 : R := (a2) * (b0 + 2 * b2 - 2 * b3 + b4)
    let m5 : R := (a0 - a2) * (b0 + 2 * b2 - 2 * b3)
    let m6 : R := (a2 - a5) * (b2 - b3 - b4 + b5)
    let m7 : R := (a2 - a3) * (b0 + 2 * b2 - 2 * b3 + b5)
    let m8 : R := (a2 + 2 * a3 - a4 - a5) * (b2 - b3)
    let m9 : R := (a3 - a5) * (b5)
    let m10 : R := (a0 - a3) * (b0 - b1 + 2 * b2 - 2 * b3)
    (a0 * b0 + a1 * b2 + a2 * b4 = m0 - 2 * m1 - m3 + m4 + m5 + m8) ∧
    (a0 * b1 + a1 * b3 + a2 * b5 = m0 - 2 * m1 + m2 + m5 + m7 - m10) ∧
    (a3 * b0 + a4 * b2 + a5 * b4 = m1 + m4 + m6 - m7 - m8 - m9) ∧
    (a3 * b1 + a4 * b3 + a5 * b5 = m1 + m2 - m9) := by
  dsimp only; refine ⟨?_, ?_, ?_, ?_⟩ <;> ring

/-- Universal commutative-ring identity for `sym3_matmul_18mult` (18 mults, div=1). -/
theorem sym3_matmul_18mult_exact (a0 a1 a2 a3 a4 a5 b0 b1 b2 b3 b4 b5 : R) :
    let m0 : R := (a1 - a2 - a3 + a4) * (b1 - b4)
    let m1 : R := (a4) * (b3 + b4)
    let m2 : R := (a1 - a2) * (b1 - b4)
    let m3 : R := (a0 + 2 * a1 - a2 + 2 * a4 - 2 * a5) * (b1 + b2)
    let m4 : R := (a4 - a5) * (b1 - b2 - b4 + b5)
    let m5 : R := (a1 - a3 + a4) * (b1 + b3 + b4)
    let m6 : R := (a2 - 2 * a4 + a5) * (b1 + b2 - b4 - b5)
    let m7 : R := (a0 - 2 * a1 + a2 + a3 - a4) * (b1)
    let m8 : R := (a0 + a2) * (b0 - b2)
    let m9 : R := (a1 - a2 + a3 - a5) * (b1 - b4)
    let m10 : R := (a1) * (b0 - b2 - b3 - b4)
    let m11 : R := (a2) * (b0 + b1 - b4 - b5)
    let m12 : R := (a0 + a1 + a4 - a5) * (b1 + b2)
    let m13 : R := (2 * a0 + a1 + 2 * a2 + a4) * (b1 + b2)
    let m14 : R := (a4) * (b1 + b2 - b3 - 2 * b4 - b5)
    let m15 : R := (a0 - 2 * a1 + 2 * a2 + a3 - 2 * a4 + a5) * (b1)
    let m16 : R := (a1 - a2 - a3 + 2 * a4 - a5) * (b1 - 2 * b4)
    let m17 : R := (a1) * (b3 + b4)
    (a0 * b0 + a1 * b1 + a2 * b2 = - 2 * m0 + m1 - m3 - m4 + m6 + m8 - m11 + 2 * m12 + m14 - m15 + m16) ∧
    (a0 * b1 + a1 * b3 + a2 * b4 = 4 * m0 - 3 * m2 + 2 * m9 + m15 - m16 + m17) ∧
    (a0 * b2 + a1 * b4 + a2 * b5 = - 6 * m0 - m1 + 7 * m2 - m3 + m4 - m6 - 4 * m9 + 2 * m12 - m14 - m15 + m16) ∧
    (a1 * b0 + a3 * b1 + a4 * b2 = - 4 * m0 + 4 * m2 + 2 * m3 + m7 - 2 * m9 + m10 - 4 * m12 + m13 - m15 + m16 + m17) ∧
    (a1 * b1 + a3 * b3 + a4 * b4 = 7 * m0 + m1 - 7 * m2 - m5 - 2 * m7 + 4 * m9 + 2 * m15 - 2 * m16 + m17) ∧
    (a1 * b2 + a3 * b4 + a4 * b5 = - 3 * m0 - m1 + 3 * m2 + 2 * m3 + m7 - 2 * m9 - 4 * m12 + m13 - m14 - m15 + m16) ∧
    (a2 * b0 + a4 * b1 + a5 * b2 = - 2 * m0 - m1 + 4 * m2 + m3 + m4 - m6 + m7 - 2 * m9 + m11 - 3 * m12 + m13 - m14 - m15) ∧
    (a2 * b1 + a4 * b3 + a5 * b4 = m0 + m1 - 2 * m2 - m7 + m9 + m15) ∧
    (a2 * b2 + a4 * b4 + a5 * b5 = m0 - m1 - 2 * m2 + m3 - m4 + m7 + m9 - 3 * m12 + m13 - m14 - m15) := by
  dsimp only; refine ⟨?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_⟩ <;> ring

/-- Universal commutative-ring identity for `cl30_21mult` (21 mults, div=2). -/
theorem cl30_21mult_exact (a0 a1 a2 a3 a4 a5 a6 a7 b0 b1 b2 b3 b4 b5 b6 b7 : R) :
    let m0 : R := (2 * a0) * (2 * b0)
    let m1 : R := (2 * a7) * (2 * b7)
    let m2 : R := (2 * a0 + 2 * a7) * (2 * b0 + 2 * b7)
    let m3 : R := (a0 + a1 - a4 + a5) * (b0 + b4)
    let m4 : R := (a2 - a3 + a6 + a7) * (b3 + b7)
    let m5 : R := (a0 + a1 + a2 - a3 - a4 + a5 + a6 + a7) * (b0 + b3 + b4 + b7)
    let m6 : R := (a0 + a4) * (- b0 + b1 + b4 - b5)
    let m7 : R := (a3 + a7) * (- b2 + b3 + b6 - b7)
    let m8 : R := (a0 + a3 + a4 + a7) * (- b0 + b1 - b2 + b3 + b4 - b5 + b6 - b7)
    let m9 : R := (a0 - a4) * (- b0 + b1 - b4 + b5)
    let m10 : R := (- a3 + a7) * (b2 - b3 + b6 - b7)
    let m11 : R := (a0 - a3 - a4 + a7) * (- b0 + b1 + b2 - b3 - b4 + b5 + b6 - b7)
    let m12 : R := (a0 + a1 + a4 - a5) * (b0 - b4)
    let m13 : R := (- a2 + a3 + a6 + a7) * (- b3 + b7)
    let m14 : R := (a0 + a1 - a2 + a3 + a4 - a5 + a6 + a7) * (b0 - b3 - b4 + b7)
    let m15 : R := (- a0 + a1 - a4 + a5) * (b0 + b1 + b4 - b5)
    let m16 : R := (a2 - a3 + a6 - a7) * (- b2 + b3 + b6 + b7)
    let m17 : R := (- a0 + a1 + a2 - a3 - a4 + a5 + a6 - a7) * (b0 + b1 - b2 + b3 + b4 - b5 + b6 + b7)
    let m18 : R := (- a0 + a1 + a4 - a5) * (b0 + b1 - b4 + b5)
    let m19 : R := (- a2 + a3 + a6 - a7) * (b2 - b3 + b6 + b7)
    let m20 : R := (- a0 + a1 - a2 + a3 + a4 - a5 + a6 - a7) * (b0 + b1 + b2 - b3 - b4 + b5 + b6 + b7)
    (2 * (a0 * b0 + a1 * b1 + a2 * b2 - a3 * b3 + a4 * b4 - a5 * b5 - a6 * b6 - a7 * b7) = 2 * m0 - 2 * m1 - m3 + m4 + m6 - m7 + m9 - m10 - m12 + m13 + m15 - m16 + m18 - m19) ∧
    (2 * (a0 * b1 + a1 * b0 - a2 * b3 + a3 * b2 - a4 * b5 + a5 * b4 - a6 * b7 - a7 * b6) = m3 - m4 + m6 - m7 + m9 - m10 + m12 - m13) ∧
    (2 * (a0 * b2 + a1 * b3 + a2 * b0 - a3 * b1 - a4 * b6 + a5 * b7 + a6 * b4 + a7 * b5) = - m3 - m4 + m5 + m6 + m7 - m8 - m9 - m10 + m11 + m12 + m13 - m14) ∧
    (2 * (a0 * b3 + a1 * b2 - a2 * b1 + a3 * b0 + a4 * b7 - a5 * b6 + a6 * b5 + a7 * b4) = - m3 - m4 + m5 + m6 + m7 - m8 - m9 - m10 + m11 + m12 + m13 - m14 + m15 + m16 - m17 - m18 - m19 + m20) ∧
    (2 * (a0 * b4 + a1 * b5 + a2 * b6 - a3 * b7 + a4 * b0 - a5 * b1 - a6 * b2 - a7 * b3) = m3 - m4 - m6 + m7 + m9 - m10 - m12 + m13 - m15 + m16 + m18 - m19) ∧
    (2 * (a0 * b5 + a1 * b4 - a2 * b7 + a3 * b6 - a4 * b1 + a5 * b0 - a6 * b3 - a7 * b2) = m3 - m4 - m6 + m7 + m9 - m10 - m12 + m13) ∧
    (2 * (a0 * b6 + a1 * b7 + a2 * b4 - a3 * b5 - a4 * b2 + a5 * b3 + a6 * b0 + a7 * b1) = - m3 - m4 + m5 - m6 - m7 + m8 - m9 - m10 + m11 - m12 - m13 + m14) ∧
    (2 * (a0 * b7 + a1 * b6 - a2 * b5 + a3 * b4 + a4 * b3 - a5 * b2 + a6 * b1 + a7 * b0) = - 2 * m0 - 2 * m1 + 2 * m2 + m3 + m4 - m5 - m6 - m7 + m8 - m9 - m10 + m11 + m12 + m13 - m14 - m15 - m16 + m17 - m18 - m19 + m20) := by
  dsimp only; refine ⟨?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_⟩ <;> ring

/-- Universal commutative-ring identity for `dual_quat_24mult` (24 mults, div=2). -/
theorem dual_quat_24mult_exact (a0 a1 a2 a3 a4 a5 a6 a7 b0 b1 b2 b3 b4 b5 b6 b7 : R) :
    let m0 : R := (- a0 + a1) * (- b1 + b2)
    let m1 : R := (a0 + a1) * (b0 - b3)
    let m2 : R := (- a2 + a3) * (b1 + b2)
    let m3 : R := (- a1 + a2) * (b0 + b1)
    let m4 : R := (a2 + a3) * (b0 + b3)
    let m5 : R := (- a1 - a2) * (b2 - b3)
    let m6 : R := (a0 - a3) * (- b2 - b3)
    let m7 : R := (a0 + a3) * (- b0 + b1)
    let m8 : R := (- a0 + a1 - a4 + a5) * (- b1 + b2 - b5 + b6)
    let m9 : R := (a0 + a1 + a4 + a5) * (b0 - b3 + b4 - b7)
    let m10 : R := (- a2 + a3 - a6 + a7) * (b1 + b2 + b5 + b6)
    let m11 : R := (- a1 + a2 - a5 + a6) * (b0 + b1 + b4 + b5)
    let m12 : R := (a2 + a3 + a6 + a7) * (b0 + b3 + b4 + b7)
    let m13 : R := (- a1 - a2 - a5 - a6) * (b2 - b3 + b6 - b7)
    let m14 : R := (a0 - a3 + a4 - a7) * (- b2 - b3 - b6 - b7)
    let m15 : R := (a0 + a3 + a4 + a7) * (- b0 + b1 - b4 + b5)
    let m16 : R := (- a4 + a5) * (- b5 + b6)
    let m17 : R := (a4 + a5) * (b4 - b7)
    let m18 : R := (- a6 + a7) * (b5 + b6)
    let m19 : R := (- a5 + a6) * (b4 + b5)
    let m20 : R := (a6 + a7) * (b4 + b7)
    let m21 : R := (- a5 - a6) * (b6 - b7)
    let m22 : R := (a4 - a7) * (- b6 - b7)
    let m23 : R := (a4 + a7) * (- b4 + b5)
    (2 * (a0 * b0 - a1 * b1 - a2 * b2 - a3 * b3) = m0 + m1 + m2 + m3 - m4 + m5 - m6 - m7) ∧
    (2 * (a0 * b1 + a1 * b0 + a2 * b3 - a3 * b2) = m0 + m1 - m2 - m3 + m4 + m5 - m6 + m7) ∧
    (2 * (a0 * b2 - a1 * b3 + a2 * b0 + a3 * b1) = - m0 + m1 + m2 + m3 + m4 - m5 - m6 + m7) ∧
    (2 * (a0 * b3 + a1 * b2 - a2 * b1 + a3 * b0) = m0 - m1 + m2 - m3 + m4 - m5 - m6 - m7) ∧
    (2 * (a0 * b4 - a1 * b5 - a2 * b6 - a3 * b7 + a4 * b0 - a5 * b1 - a6 * b2 - a7 * b3) = - m0 - m1 - m2 - m3 + m4 - m5 + m6 + m7 + m8 + m9 + m10 + m11 - m12 + m13 - m14 - m15 - m16 - m17 - m18 - m19 + m20 - m21 + m22 + m23) ∧
    (2 * (a0 * b5 + a1 * b4 + a2 * b7 - a3 * b6 + a4 * b1 + a5 * b0 + a6 * b3 - a7 * b2) = - m0 - m1 + m2 + m3 - m4 - m5 + m6 - m7 + m8 + m9 - m10 - m11 + m12 + m13 - m14 + m15 - m16 - m17 + m18 + m19 - m20 - m21 + m22 - m23) ∧
    (2 * (a0 * b6 - a1 * b7 + a2 * b4 + a3 * b5 + a4 * b2 - a5 * b3 + a6 * b0 + a7 * b1) = m0 - m1 - m2 - m3 - m4 + m5 + m6 - m7 - m8 + m9 + m10 + m11 + m12 - m13 - m14 + m15 + m16 - m17 - m18 - m19 - m20 + m21 + m22 - m23) ∧
    (2 * (a0 * b7 + a1 * b6 - a2 * b5 + a3 * b4 + a4 * b3 + a5 * b2 - a6 * b1 + a7 * b0) = - m0 + m1 - m2 + m3 - m4 + m5 + m6 + m7 + m8 - m9 + m10 - m11 + m12 - m13 - m14 - m15 - m16 + m17 - m18 + m19 - m20 + m21 + m22 + m23) := by
  dsimp only; refine ⟨?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_⟩ <;> ring

/-- Universal commutative-ring identity for `cmat2_21mult` (21 mults, div=1). -/
theorem cmat2_21mult_exact (a0 a1 a2 a3 a4 a5 a6 a7 b0 b1 b2 b3 b4 b5 b6 b7 : R) :
    let m0 : R := (a0 + a6) * (b0 + b6)
    let m1 : R := (a1 + a7) * (b1 + b7)
    let m2 : R := (a0 + a1 + a6 + a7) * (b0 + b1 + b6 + b7)
    let m3 : R := (a4 + a6) * (b0)
    let m4 : R := (a5 + a7) * (b1)
    let m5 : R := (a4 + a5 + a6 + a7) * (b0 + b1)
    let m6 : R := (a0) * (b2 - b6)
    let m7 : R := (a1) * (b3 - b7)
    let m8 : R := (a0 + a1) * (b2 + b3 - b6 - b7)
    let m9 : R := (a6) * (- b0 + b4)
    let m10 : R := (a7) * (- b1 + b5)
    let m11 : R := (a6 + a7) * (- b0 - b1 + b4 + b5)
    let m12 : R := (a0 + a2) * (b6)
    let m13 : R := (a1 + a3) * (b7)
    let m14 : R := (a0 + a1 + a2 + a3) * (b6 + b7)
    let m15 : R := (- a0 + a4) * (b0 + b2)
    let m16 : R := (- a1 + a5) * (b1 + b3)
    let m17 : R := (- a0 - a1 + a4 + a5) * (b0 + b1 + b2 + b3)
    let m18 : R := (a2 - a6) * (b4 + b6)
    let m19 : R := (a3 - a7) * (b5 + b7)
    let m20 : R := (a2 + a3 - a6 - a7) * (b4 + b5 + b6 + b7)
    (a0 * b0 - a1 * b1 + a2 * b4 - a3 * b5 = m0 - m1 + m9 - m10 - m12 + m13 + m18 - m19) ∧
    (a0 * b1 + a1 * b0 + a2 * b5 + a3 * b4 = - m0 - m1 + m2 - m9 - m10 + m11 + m12 + m13 - m14 - m18 - m19 + m20) ∧
    (a0 * b2 - a1 * b3 + a2 * b6 - a3 * b7 = m6 - m7 + m12 - m13) ∧
    (a0 * b3 + a1 * b2 + a2 * b7 + a3 * b6 = - m6 - m7 + m8 - m12 - m13 + m14) ∧
    (a4 * b0 - a5 * b1 + a6 * b4 - a7 * b5 = m3 - m4 + m9 - m10) ∧
    (a4 * b1 + a5 * b0 + a6 * b5 + a7 * b4 = - m3 - m4 + m5 - m9 - m10 + m11) ∧
    (a4 * b2 - a5 * b3 + a6 * b6 - a7 * b7 = m0 - m1 - m3 + m4 + m6 - m7 + m15 - m16) ∧
    (a4 * b3 + a5 * b2 + a6 * b7 + a7 * b6 = - m0 - m1 + m2 + m3 + m4 - m5 - m6 - m7 + m8 - m15 - m16 + m17) := by
  dsimp only; refine ⟨?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_⟩ <;> ring

/-- Universal commutative-ring identity for `quat_8mult` (8 mults, div=2). -/
theorem quat_8mult_exact (a0 a1 a2 a3 b0 b1 b2 b3 : R) :
    let m0 : R := (- a0 + a1) * (- b1 + b2)
    let m1 : R := (a0 + a1) * (b0 - b3)
    let m2 : R := (- a2 + a3) * (b1 + b2)
    let m3 : R := (- a1 + a2) * (b0 + b1)
    let m4 : R := (a2 + a3) * (b0 + b3)
    let m5 : R := (- a1 - a2) * (b2 - b3)
    let m6 : R := (a0 - a3) * (- b2 - b3)
    let m7 : R := (a0 + a3) * (- b0 + b1)
    (2 * (a0 * b0 - a1 * b1 - a2 * b2 - a3 * b3) = m0 + m1 + m2 + m3 - m4 + m5 - m6 - m7) ∧
    (2 * (a0 * b1 + a1 * b0 + a2 * b3 - a3 * b2) = m0 + m1 - m2 - m3 + m4 + m5 - m6 + m7) ∧
    (2 * (a0 * b2 - a1 * b3 + a2 * b0 + a3 * b1) = - m0 + m1 + m2 + m3 + m4 - m5 - m6 + m7) ∧
    (2 * (a0 * b3 + a1 * b2 - a2 * b1 + a3 * b0) = m0 - m1 + m2 - m3 + m4 - m5 - m6 - m7) := by
  dsimp only; refine ⟨?_, ?_, ?_, ?_⟩ <;> ring

/-- Universal commutative-ring identity for `sym4_matmul_44mult` (44 mults, div=1). -/
theorem sym4_matmul_44mult_exact (a0 a1 a2 a3 a4 a5 a6 a7 a8 a9 b0 b1 b2 b3 b4 b5 b6 b7 b8 b9 : R) :
    let m0 : R := (a0 - 2 * a1 + a4 + a7 - 2 * a8 + a9) * (b1 + b8)
    let m1 : R := (a1 + a8) * (b0 + 3 * b1 + 2 * b4 + b7 + 3 * b8 + 2 * b9)
    let m2 : R := (a1 - a4 + a8 - a9) * (b1 + 2 * b4 + b8 + 2 * b9)
    let m3 : R := (a1 - a4 + a8 - a9) * (b4 + b9)
    let m4 : R := (a1 + a8) * (b1 + b4 + b8 + b9)
    let m5 : R := (a0 + a7) * (b0 + b1 + b7 + b8)
    let m6 : R := (a2 + a3 + a7 + a8) * (b0 + b1)
    let m7 : R := (a2 + a3 - a5 - a6 + a7 - a9) * (b1)
    let m8 : R := (a5 + 2 * a6 + a8 + 2 * a9) * (b1 + b4)
    let m9 : R := (a2 + a7) * (b0 + b1)
    let m10 : R := (a5 + a6 + a8 + a9) * (b1 + b4)
    let m11 : R := (a2 - a5 + a7 - a8) * (b1)
    let m12 : R := (a0 + a1) * (b3 - b8)
    let m13 : R := (a1 + a4) * (b6 - b9)
    let m14 : R := (a1) * (b2 - b3 - b5 + b6 - b7 + 2 * b8 - b9)
    let m15 : R := (a1 + a4) * (b5 - b6 - b8 + b9)
    let m16 : R := (a0 + a1) * (b2 + b3 - b7 - b8)
    let m17 : R := (a1) * (b2 - b5 - b7 + b8)
    let m18 : R := (a7 + a8) * (- b1 + b5)
    let m19 : R := (a8 + a9) * (- b4 + b6)
    let m20 : R := (a8) * (- b0 + 2 * b1 + b2 - b3 - b4 - b5 + b6)
    let m21 : R := (a8 + a9) * (- b1 + b3 + b4 - b6)
    let m22 : R := (a7 + a8) * (- b0 - b1 + b2 + b5)
    let m23 : R := (a8) * (- b0 + b1 + b2 - b3)
    let m24 : R := (a0 + a1 + a2 + a5) * (b7 + b8)
    let m25 : R := (a0 + a2 - a3 - a4 + a5 - a6) * (b8)
    let m26 : R := (a1 + a3 + 2 * a4 + 2 * a6) * (b8 + b9)
    let m27 : R := (a0 + a2) * (b7 + b8)
    let m28 : R := (a1 + a3 + a4 + a6) * (b8 + b9)
    let m29 : R := (a0 - a1 + a2 - a3) * (b8)
    let m30 : R := (- a0 + a2 - a4 + a6) * (b0 + b2 + b4 + b6)
    let m31 : R := (- a1 + a3 - a4 + a6) * (b0 + b2)
    let m32 : R := (- a0 + a2) * (b1 + b3 - b4 - b6)
    let m33 : R := (- a4 + a6) * (- b0 + b1 - b2 + b5)
    let m34 : R := (- a0 - a1 + a2 + a5) * (b4 + b6)
    let m35 : R := (a0 - a1 - a2 + a3) * (b0 + b1 + b2 + b3)
    let m36 : R := (- a1 + a4 + a5 - a6) * (b1 + b4 + b5 + b6)
    let m37 : R := (a2 + a6 - a7 - a9) * (b2 + b6 + b7 + b9)
    let m38 : R := (a5 + a6 - a8 - a9) * (b2 + b7)
    let m39 : R := (a2 - a7) * (b5 - b6 + b8 - b9)
    let m40 : R := (a6 - a9) * (- b2 + b3 - b7 + b8)
    let m41 : R := (a2 + a3 - a7 - a8) * (b6 + b9)
    let m42 : R := (- a2 + a5 + a7 - a8) * (b2 + b5 + b7 + b8)
    let m43 : R := (a3 - a6 - a8 + a9) * (b3 + b6 + b8 + b9)
    (a0 * b0 + a1 * b1 + a2 * b2 + a3 * b3 = - m0 - m2 + 2 * m3 + m5 - m18 + m22 - m23 - m27 + m29 + m37 + m40 - m41 + m43) ∧
    (a0 * b1 + a1 * b4 + a2 * b5 + a3 * b6 = m0 + m2 - 2 * m3 + m4 + m18 + m20 - m23 + m26 - 2 * m28 - m29 + m39 + m41) ∧
    (a0 * b2 + a1 * b5 + a2 * b7 + a3 * b8 = - m12 + m16 - m17 + m27 - m29) ∧
    (a0 * b3 + a1 * b6 + a2 * b8 + a3 * b9 = m12 + m14 - m17 - m26 + 2 * m28 + m29) ∧
    (a1 * b0 + a4 * b1 + a5 * b2 + a6 * b3 = m1 - m2 + 2 * m3 - 2 * m4 + m19 + m21 + m23 - m24 + m25 + m27 - m29 + m38 + m40) ∧
    (a1 * b1 + a4 * b4 + a5 * b5 + a6 * b6 = - m3 + m4 + m19 - m20 + m23 - m25 - m26 + m28 + m29 + m37 - m38 + m39 + m42) ∧
    (a1 * b2 + a4 * b5 + a5 * b7 + a6 * b8 = m13 + m15 + m17 + m24 - m25 - m27 + m29) ∧
    (a1 * b3 + a4 * b6 + a5 * b8 + a6 * b9 = m13 - m14 + m17 + m25 + m26 - m28 - m29) ∧
    (a2 * b0 + a5 * b1 + a7 * b2 + a8 * b3 = m9 - m11 - m18 + m22 - m23) ∧
    (a2 * b1 + a5 * b4 + a7 * b5 + a8 * b6 = - m8 + 2 * m10 + m11 + m18 + m20 - m23) ∧
    (a2 * b2 + a5 * b5 + a7 * b7 + a8 * b8 = - m0 - m2 + 2 * m3 + m5 - m9 + m11 - m12 + m16 - m17 + m30 + m33 - m34 + m36) ∧
    (a2 * b3 + a5 * b6 + a7 * b8 + a8 * b9 = m0 + m2 - 2 * m3 + m4 + m8 - 2 * m10 - m11 + m12 + m14 - m17 + m32 + m34) ∧
    (a3 * b0 + a6 * b1 + a8 * b2 + a9 * b3 = m6 - m7 - m9 + m11 + m19 + m21 + m23) ∧
    (a3 * b1 + a6 * b4 + a8 * b5 + a9 * b6 = m7 + m8 - m10 - m11 + m19 - m20 + m23) ∧
    (a3 * b2 + a6 * b5 + a8 * b7 + a9 * b8 = m1 - m2 + 2 * m3 - 2 * m4 - m6 + m7 + m9 - m11 + m13 + m15 + m17 + m31 + m33) ∧
    (a3 * b3 + a6 * b6 + a8 * b8 + a9 * b9 = - m3 + m4 - m7 - m8 + m10 + m11 + m13 - m14 + m17 + m30 - m31 + m32 + m35) := by
  dsimp only; refine ⟨?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_⟩ <;> ring

/-- Universal commutative-ring identity for `mat333_23mult` (23 mults, div=1). -/
theorem mat333_23mult_exact (a0 a1 a2 a3 a4 a5 a6 a7 a8 b0 b1 b2 b3 b4 b5 b6 b7 b8 : R) :
    let m0 : R := (a0 + a1 + a2 - a3 - a4 - a7 - a8) * (b4)
    let m1 : R := (a0 - a3) * (- b1 + b4)
    let m2 : R := (a4) * (- b0 + b1 + b3 - b4 - b5 - b6 + b8)
    let m3 : R := (- a0 + a3 + a4) * (b0 - b1 + b4)
    let m4 : R := (a3 + a4) * (- b0 + b1)
    let m5 : R := (a0) * (b0)
    let m6 : R := (- a0 + a6 + a7) * (b0 - b2 + b5)
    let m7 : R := (- a0 + a6) * (b2 - b5)
    let m8 : R := (a6 + a7) * (- b0 + b2)
    let m9 : R := (a0 + a1 + a2 - a4 - a5 - a6 - a7) * (b5)
    let m10 : R := (a7) * (- b0 + b2 + b3 - b4 - b5 - b6 + b7)
    let m11 : R := (- a2 + a7 + a8) * (b4 + b6 - b7)
    let m12 : R := (a2 - a8) * (b4 - b7)
    let m13 : R := (a2) * (b6)
    let m14 : R := (a7 + a8) * (- b6 + b7)
    let m15 : R := (- a2 + a4 + a5) * (b5 + b6 - b8)
    let m16 : R := (- a2 + a5) * (- b5 + b8)
    let m17 : R := (a4 + a5) * (- b6 + b8)
    let m18 : R := (a1) * (b3)
    let m19 : R := (a5) * (b7)
    let m20 : R := (a3) * (b2)
    let m21 : R := (a6) * (b1)
    let m22 : R := (a8) * (b8)
    (a0 * b0 + a1 * b3 + a2 * b6 = m5 + m13 + m18) ∧
    (a0 * b1 + a1 * b4 + a2 * b7 = m0 + m3 + m4 + m5 + m11 + m13 + m14) ∧
    (a0 * b2 + a1 * b5 + a2 * b8 = m5 + m6 + m8 + m9 + m13 + m15 + m17) ∧
    (a3 * b0 + a4 * b3 + a5 * b6 = m1 + m2 + m3 + m5 + m13 + m15 + m16) ∧
    (a3 * b1 + a4 * b4 + a5 * b7 = m1 + m3 + m4 + m5 + m19) ∧
    (a3 * b2 + a4 * b5 + a5 * b8 = m13 + m15 + m16 + m17 + m20) ∧
    (a6 * b0 + a7 * b3 + a8 * b6 = m5 + m6 + m7 + m10 + m11 + m12 + m13) ∧
    (a6 * b1 + a7 * b4 + a8 * b7 = m11 + m12 + m13 + m14 + m21) ∧
    (a6 * b2 + a7 * b5 + a8 * b8 = m5 + m6 + m7 + m8 + m22) := by
  dsimp only; refine ⟨?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_⟩ <;> ring

end EML.BilinearKernels

#print axioms EML.BilinearKernels.cl20_7mult_exact
#print axioms EML.BilinearKernels.sym2_matmul_6mult_exact
#print axioms EML.BilinearKernels.so3_cross_5mult_exact
#print axioms EML.BilinearKernels.winograd_f23_4mult_exact
#print axioms EML.BilinearKernels.winograd_f33_5mult_exact
#print axioms EML.BilinearKernels.rect232_matmul_11mult_exact
#print axioms EML.BilinearKernels.sym3_matmul_18mult_exact
#print axioms EML.BilinearKernels.cl30_21mult_exact
#print axioms EML.BilinearKernels.dual_quat_24mult_exact
#print axioms EML.BilinearKernels.cmat2_21mult_exact
#print axioms EML.BilinearKernels.quat_8mult_exact
#print axioms EML.BilinearKernels.sym4_matmul_44mult_exact
#print axioms EML.BilinearKernels.mat333_23mult_exact
