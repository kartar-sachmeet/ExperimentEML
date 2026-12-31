import EML.Covering

/-! Factored ("Scaled") Universal-Covering Algebra, Real-Shift Gauge Invariance,
and True Two-Sided Wall-Crossing Obstruction.

Extends `EML.Covering` (`Lifted := sheet w | flat z`) with the third sort:

  * `Scaled w r` — factored pair `(w, r) ∈ ℂ × ℂ` representing `exp(w) * r`,
    keeping the unwrapped spiral-staircase coordinate `w ∈ C̃*` alive *through*
    additive subtraction.

Main theorems proved here (zero `sorry`, zero warnings, standard axioms only):
  1. `scaled_real_gauge`: **Real-Shift Gauge Invariance** — for any real `t : ℝ`,
     `Scaled (w + t) (exp(-t) * r)` has the exact same `.proj` AND exact same `.log`
     (zero `2πi` shift, even on `(-∞, 0)`!), justifying overflow-free dominant-term
     evaluation of `Q ± Q` without changing the `w₁` branch.
  2. `re_one_sub_exp_pos` / `re_one_add_exp_pos`: **Right-Half-Plane Chamber Theorems** —
     whenever `w₂.re ≤ w₁.re` and `exp w₁ ≠ exp w₂` (resp. `exp w₁ + exp w₂ ≠ 0`),
     the normalized residual `1 - exp(w₂ - w₁)` (resp. `1 + exp(w₂ - w₁)`) has
     strictly positive real part (`r.re > 0`), avoiding `(-∞, 0]`.
  3. `emlScaled_exp_eq_subSheet`, `e007_family_scaled_indep`, and `e007_three_term_indep`:
     Bridge between `emlScaled` and `subSheet`, plus global `a`-independence for both
     the 2-term E-007 family and Claude's 3-term closed `subQ` family under Scaled semantics
     (explicitly a Scaled-semantics result, not an unguarded flat-plane result).
  4. `wall_crossing_no_constant_chart`: **True Two-Sided Wall-Crossing Obstruction** —
     computes the offset between left- and right-factored charts for BOTH `φ ∈ (0, 2π)`
     and `φ ∈ (-2π, 0)`, proving that **no** single constant shift `c : ℂ` on the right
     chart can match `L₁` across both sides of the singularity `w₂ = w₁` simultaneously
     (closing Claude's §4.1 convention critique).
  5. `log_not_of_proj` & `scaled_flat_transfer`: proves projection equality alone is NOT
     a congruence under `Log`, while `log`-equality is, and proves the exact transfer
     condition to flat `Complex.log` when `w.im + (Complex.log r).im ∈ (-π, π]`.
-/
namespace EML.CoveringScaled

open EML EML.Covering Complex

/-- Third sort: factored `Sheet × Flat` value `(w, r)` representing `exp(w) * r`. -/
structure Scaled where
  w : ℂ
  r : ℂ

namespace Scaled

/-- Covering projection `π(Scaled w r) = exp(w) * r`. -/
noncomputable def proj (q : Scaled) : ℂ :=
  Complex.exp q.w * q.r

/-- Factored logarithm: `w + Log_prin(r)`. Strictly holomorphic on the open right half-plane `q.r.re > 0`. -/
noncomputable def log (q : Scaled) : ℂ :=
  q.w + Complex.log q.r

/-- Promote a pure staircase `Sheet(w)` to `Scaled(w, 1)`. -/
def ofSheet (w : ℂ) : Scaled := ⟨w, 1⟩

/-- Exact multiplication in `Scaled`: adds spiral coordinates, multiplies residuals. -/
def mul (q₁ q₂ : Scaled) : Scaled := ⟨q₁.w + q₂.w, q₁.r * q₂.r⟩

/-- Exact division in `Scaled`: subtracts spiral coordinates, divides residuals. -/
noncomputable def div (q₁ q₂ : Scaled) : Scaled := ⟨q₁.w - q₂.w, q₁.r / q₂.r⟩

/-- Factored difference of two staircase values: `exp(w₁) - exp(w₂) = exp(w₁) * (1 - exp(w₂ - w₁))`. -/
noncomputable def subSheet (w₁ w₂ : ℂ) : Scaled :=
  ⟨w₁, 1 - Complex.exp (w₂ - w₁)⟩

/-- Factored sum of two staircase values: `exp(w₁) + exp(w₂) = exp(w₁) * (1 + exp(w₂ - w₁))`. -/
noncomputable def addSheet (w₁ w₂ : ℂ) : Scaled :=
  ⟨w₁, 1 + Complex.exp (w₂ - w₁)⟩

/-- Factored EML: `exp(a) - b = exp(a) * (1 - exp(-a) * b)`. -/
noncomputable def emlScaled (a b : ℂ) : Scaled :=
  ⟨a, 1 - Complex.exp (-a) * b⟩

/-- Closed `Q + Q` in the `q₁.w` chart: `exp(w₁) r₁ + exp(w₂) r₂ = exp(w₁) * (r₁ + exp(w₂ - w₁) r₂)`. -/
noncomputable def addQ (q₁ q₂ : Scaled) : Scaled :=
  ⟨q₁.w, q₁.r + Complex.exp (q₂.w - q₁.w) * q₂.r⟩

/-- Closed `Q - Q` in the `q₁.w` chart: `exp(w₁) r₁ - exp(w₂) r₂ = exp(w₁) * (r₁ - exp(w₂ - w₁) r₂)`. -/
noncomputable def subQ (q₁ q₂ : Scaled) : Scaled :=
  ⟨q₁.w, q₁.r - Complex.exp (q₂.w - q₁.w) * q₂.r⟩

/-- Purely real-shift gauge transform `(w, r) ↦ (w + t, exp(-t) * r)` for `t : ℝ`. -/
noncomputable def realShift (t : ℝ) (q : Scaled) : Scaled :=
  ⟨q.w + (t : ℂ), Complex.exp (-(t : ℂ)) * q.r⟩

/-- Overflow-safe dominant-term `Q - Q` using purely real shift `t = max 0 (q₂.w.re - q₁.w.re)`. -/
noncomputable def subQBalanced (q₁ q₂ : Scaled) : Scaled :=
  realShift (max 0 (q₂.w.re - q₁.w.re)) (subQ q₁ q₂)

@[simp] theorem proj_ofSheet (w : ℂ) : (ofSheet w).proj = Complex.exp w := by
  simp [ofSheet, proj]

@[simp] theorem log_ofSheet (w : ℂ) : (ofSheet w).log = w := by
  simp [ofSheet, log]

theorem emlScaled_exp_eq_subSheet (a w : ℂ) :
    emlScaled a (Complex.exp w) = subSheet a w := by
  simp only [emlScaled, subSheet, ← Complex.exp_add]
  congr 2
  ring_nf

theorem proj_mul (q₁ q₂ : Scaled) : (mul q₁ q₂).proj = q₁.proj * q₂.proj := by
  simp only [mul, proj, Complex.exp_add]
  ring

theorem proj_subSheet (w₁ w₂ : ℂ) :
    (subSheet w₁ w₂).proj = Complex.exp w₁ - Complex.exp w₂ := by
  simp only [subSheet, proj, mul_sub, mul_one, ← Complex.exp_add]
  congr 1
  ring_nf

theorem proj_addSheet (w₁ w₂ : ℂ) :
    (addSheet w₁ w₂).proj = Complex.exp w₁ + Complex.exp w₂ := by
  simp only [addSheet, proj, mul_add, mul_one, ← Complex.exp_add]
  congr 1
  ring_nf

theorem proj_emlScaled (a b : ℂ) :
    (emlScaled a b).proj = Complex.exp a - b := by
  simp only [emlScaled, proj, mul_sub, mul_one]
  rw [← mul_assoc, ← Complex.exp_add, add_neg_cancel, Complex.exp_zero, one_mul]

theorem proj_addQ (q₁ q₂ : Scaled) : (addQ q₁ q₂).proj = q₁.proj + q₂.proj := by
  simp only [addQ, proj, mul_add]
  congr 1
  rw [← mul_assoc, ← Complex.exp_add]
  congr 2
  ring_nf

theorem proj_subQ (q₁ q₂ : Scaled) : (subQ q₁ q₂).proj = q₁.proj - q₂.proj := by
  simp only [subQ, proj, mul_sub]
  congr 1
  rw [← mul_assoc, ← Complex.exp_add]
  congr 2
  ring_nf

/-! ## 1. Real-Shift Gauge Invariance (Justifies Overflow-Free Dominant Computation) -/

theorem proj_realShift (t : ℝ) (q : Scaled) : (realShift t q).proj = q.proj := by
  simp only [realShift, proj]
  rw [← mul_assoc, ← Complex.exp_add]
  have h : q.w + (t : ℂ) + -(t : ℂ) = q.w := by ring
  rw [h]

/-- Helper: multiplying `z ≠ 0` by a positive real `c > 0` adds `Real.log c` to `Complex.log z`
with **zero** branch jump, even on `(-∞, 0)`. -/
theorem complex_log_ofReal_pos_mul {c : ℝ} (hc : 0 < c) {z : ℂ} (hz : z ≠ 0) :
    Complex.log ((c : ℂ) * z) = (Real.log c : ℂ) + Complex.log z := by
  have hc0 : (c : ℂ) ≠ 0 := Complex.ofReal_ne_zero.mpr hc.ne'
  apply Complex.ext
  · simp only [Complex.log_re, Complex.add_re, Complex.ofReal_re, norm_mul,
      Complex.norm_real, Real.norm_of_nonneg hc.le]
    rw [Real.log_mul hc.ne' (norm_ne_zero_iff.mpr hz)]
  · simp only [Complex.log_im, Complex.add_im, Complex.ofReal_im, zero_add]
    exact Complex.arg_real_mul z hc

/-- **Real-Shift Gauge Invariance Theorem:**
Shifting `w ↦ w + t` and `r ↦ exp(-t) * r` for any real `t : ℝ` leaves BOTH `.proj`
and `.log` strictly invariant (zero `2πi` shift, even on the negative real axis!). -/
theorem log_realShift (t : ℝ) (q : Scaled) (hr : q.r ≠ 0) :
    (realShift t q).log = q.log := by
  simp only [realShift, log]
  have hpos : (0 : ℝ) < Real.exp (-t) := Real.exp_pos (-t)
  have hexp : Complex.exp (-(t : ℂ)) = ((Real.exp (-t) : ℝ) : ℂ) := by
    rw [Complex.ofReal_exp]; simp
  rw [hexp, complex_log_ofReal_pos_mul hpos hr, Real.log_exp]
  push_cast
  ring

theorem log_subQBalanced (q₁ q₂ : Scaled) (hr : (subQ q₁ q₂).r ≠ 0) :
    (subQBalanced q₁ q₂).log = (subQ q₁ q₂).log :=
  log_realShift _ _ hr

/-- Deck covariance of `Scaled.log`: climbing `k` floors shifts `log` by `+2πik` with no cut. -/
theorem log_deck (k : ℤ) (q : Scaled) :
    (⟨q.w + (k : ℂ) * (2 * Real.pi * I), q.r⟩ : Scaled).log =
      q.log + (k : ℂ) * (2 * Real.pi * I) := by
  simp only [log]
  ring

/-- Projection invariance of `Scaled` under deck shifts. -/
theorem proj_deck (k : ℤ) (q : Scaled) :
    (⟨q.w + (k : ℂ) * (2 * Real.pi * I), q.r⟩ : Scaled).proj = q.proj := by
  simp only [proj, Complex.exp_add, Complex.exp_int_mul_two_pi_mul_I, mul_one]

/-- Exponential recovers projection identically off `r = 0`. -/
theorem exp_log_eq_proj (q : Scaled) (hr : q.r ≠ 0) :
    Complex.exp q.log = q.proj := by
  simp only [log, proj, Complex.exp_add, Complex.exp_log hr]

/-! ## 2. Right-Half-Plane Tropical Chamber Theorems -/

/-- Helper: if `‖u‖ ≤ 1` and `u ≠ 1`, then `(1 - u).re > 0` strictly (disjoint from `(-∞, 0]`). -/
theorem re_one_sub_pos_of_norm_le_one {u : ℂ} (hnorm : ‖u‖ ≤ 1) (hne : u ≠ 1) :
    0 < (1 - u).re := by
  have hre_le : u.re ≤ 1 := (Complex.re_le_norm u).trans hnorm
  have hre_lt : u.re < 1 := by
    rcases lt_or_eq_of_le hre_le with hlt | heq
    · exact hlt
    · exfalso
      have hsq : u.re ^ 2 + u.im ^ 2 ≤ 1 := by
        have h1 : ‖u‖ ^ 2 ≤ 1 ^ 2 := by nlinarith [norm_nonneg u]
        rw [Complex.sq_norm, Complex.normSq_apply] at h1
        nlinarith
      have him : u.im = 0 := by nlinarith
      apply hne
      exact Complex.ext heq him
  simp only [Complex.sub_re, Complex.one_re]
  linarith

/-- **Right-Half-Plane Chamber Theorem (Subtraction):**
Whenever `w₂.re ≤ w₁.re` and `exp w₁ ≠ exp w₂`, the residual `1 - exp(w₂ - w₁)` lies
strictly in the open right half-plane `Re > 0` — completely disjoint from `(-∞, 0]`. -/
theorem re_one_sub_exp_pos {w₁ w₂ : ℂ} (hle : w₂.re ≤ w₁.re)
    (hne : Complex.exp w₁ ≠ Complex.exp w₂) :
    0 < (subSheet w₁ w₂).r.re := by
  apply re_one_sub_pos_of_norm_le_one
  · rw [Complex.norm_exp]
    have hsub : (w₂ - w₁).re ≤ 0 := by simp; linarith
    exact Real.exp_le_one_iff.mpr hsub
  · intro heq
    apply hne
    have h1 : Complex.exp w₂ = Complex.exp w₁ * Complex.exp (w₂ - w₁) := by
      rw [← Complex.exp_add]
      congr 1
      ring
    rw [heq, mul_one] at h1
    exact h1.symm

/-- **Right-Half-Plane Chamber Theorem (Addition / Complex LSE):**
Whenever `w₂.re ≤ w₁.re` and `exp w₁ + exp w₂ ≠ 0`, the residual `1 + exp(w₂ - w₁)` lies
strictly in the open right half-plane `Re > 0` — completely disjoint from `(-∞, 0]`. -/
theorem re_one_add_exp_pos {w₁ w₂ : ℂ} (hle : w₂.re ≤ w₁.re)
    (hne : Complex.exp w₁ + Complex.exp w₂ ≠ 0) :
    0 < (addSheet w₁ w₂).r.re := by
  have hrew : (1 : ℂ) + Complex.exp (w₂ - w₁) = 1 - (-Complex.exp (w₂ - w₁)) := by ring
  change 0 < (1 + Complex.exp (w₂ - w₁)).re
  rw [hrew]
  apply re_one_sub_pos_of_norm_le_one
  · rw [norm_neg, Complex.norm_exp]
    have hsub : (w₂ - w₁).re ≤ 0 := by simp; linarith
    exact Real.exp_le_one_iff.mpr hsub
  · intro heq
    apply hne
    have h2 : Complex.exp (w₂ - w₁) = -1 := by
      calc Complex.exp (w₂ - w₁) = -(-Complex.exp (w₂ - w₁)) := by ring
        _ = -1 := by rw [heq]
    have h1 : Complex.exp w₂ = Complex.exp w₁ * Complex.exp (w₂ - w₁) := by
      rw [← Complex.exp_add]
      congr 1
      ring
    rw [h2, mul_neg_one] at h1
    rw [h1, add_neg_cancel]

/-- Any point in the open right half-plane avoids the branch cut `(-∞, 0]` (`slitPlane`). -/
theorem mem_slitPlane_of_re_pos {z : ℂ} (hz : 0 < z.re) : z ∈ Complex.slitPlane :=
  Or.inl hz

/-! ## 3. Resolution of the 2-Term & 3-Term E-007 Families Under Scaled Semantics -/

/-- **2-Term E-007 Family under Scaled Semantics:**
Under `Scaled` factoring (`subSheet`), `exp(a) - Log_Q(subSheet (exp(a) - u.log) (exp(a) - v.log))`
reduces identically to `u.log - Complex.log (1 - exp(u.log - v.log))`, independent of `a : ℂ`
on every sheet. (This is a Scaled-semantics identity, not an unguarded flat-plane theorem.) -/
theorem e007_family_scaled_indep (a : ℂ) (u v : Lifted) :
    Complex.exp a -
      (subSheet (Complex.exp a - u.log) (Complex.exp a - v.log)).log =
      u.log - Complex.log (1 - Complex.exp (u.log - v.log)) := by
  simp only [subSheet, log]
  have hsub : Complex.exp a - v.log - (Complex.exp a - u.log) = u.log - v.log := by ring
  rw [hsub]
  ring

/-- **3-Term E-007 Family under Closed `subQ` (closes Claude W3):**
For `A = exp(a)`, `A - Log_Q(subQ (ofSheet (A - u.log)) (subSheet (A - v.log) A))`
is identically independent of `a : ℂ` on every sheet! -/
theorem e007_three_term_indep (a : ℂ) (u v : Lifted) :
    let A := Complex.exp a
    A - (subQ (ofSheet (A - u.log)) (subSheet (A - v.log) A)).log =
      u.log - Complex.log (1 - Complex.exp (u.log - v.log) * (1 - Complex.exp v.log)) := by
  intro A
  simp only [subQ, ofSheet, subSheet, log]
  have h1 : A - v.log - (A - u.log) = u.log - v.log := by ring
  have h2 : A - (A - v.log) = v.log := by ring
  rw [h1, h2]
  ring

/-! ## 4. True Two-Sided Wall-Crossing Obstruction (`φ > 0` vs `φ < 0`) -/

/-- Positive-angle wall offset: on `w₂ = w₁ + iφ` with `φ ∈ (0, 2π)`,
`w₂ + iπ + log(1 - e^{w₁ - w₂}) - L₁ = +2πi`. -/
theorem wall_crossing_pos (w₁ : ℂ) (φ : ℝ) (h0 : 0 < φ) (h2pi : φ < 2 * Real.pi) :
    let w₂ : ℂ := w₁ + (φ : ℂ) * I
    let L₁ : ℂ := (subSheet w₁ w₂).log
    let L₂ : ℂ := (w₂ + (Real.pi : ℂ) * I) + Complex.log (1 - Complex.exp (w₁ - w₂))
    L₂ - L₁ = 2 * Real.pi * I := by
  intro w₂ L₁ L₂
  have hsin_pos : 0 < Real.sin (φ / 2) :=
    Real.sin_pos_of_pos_of_lt_pi (by linarith) (by linarith)
  have hr_pos : (0 : ℝ) < 2 * Real.sin (φ / 2) := by linarith
  have h1 : (1 : ℂ) - Complex.exp ((φ : ℂ) * I) =
      Complex.exp ((Real.log (2 * Real.sin (φ / 2)) : ℂ) + (((φ / 2 - Real.pi / 2 : ℝ) : ℂ) * I)) := by
    rw [Complex.exp_add, ← Complex.ofReal_exp, Real.exp_log hr_pos]
    apply Complex.ext
    · simp only [Complex.sub_re, Complex.one_re, Complex.exp_ofReal_mul_I_re,
        Complex.mul_re, Complex.ofReal_re, Complex.ofReal_im, zero_mul, sub_zero]
      rw [Real.cos_sub_pi_div_two]
      have hdouble : Real.cos φ = 1 - 2 * Real.sin (φ / 2) ^ 2 := by
        have := Real.cos_two_mul' (φ / 2)
        have hsin2 := Real.sin_sq_add_cos_sq (φ / 2)
        have h2 : 2 * (φ / 2) = φ := by ring
        rw [h2] at this
        nlinarith
      linarith
    · simp only [Complex.sub_im, Complex.one_im, Complex.exp_ofReal_mul_I_im,
        Complex.mul_im, Complex.ofReal_re, Complex.ofReal_im, zero_mul, add_zero]
      rw [Real.sin_sub_pi_div_two]
      have hdouble : Real.sin φ = 2 * Real.sin (φ / 2) * Real.cos (φ / 2) := by
        have := Real.sin_two_mul (φ / 2)
        have h2 : 2 * (φ / 2) = φ := by ring
        rw [h2] at this
        exact this
      linarith
  have h2 : (1 : ℂ) - Complex.exp (-((φ : ℂ) * I)) =
      Complex.exp ((Real.log (2 * Real.sin (φ / 2)) : ℂ) + (((Real.pi / 2 - φ / 2 : ℝ) : ℂ) * I)) := by
    rw [Complex.exp_add, ← Complex.ofReal_exp, Real.exp_log hr_pos]
    have hneg : -((φ : ℂ) * I) = ((-φ : ℝ) : ℂ) * I := by push_cast; ring
    rw [hneg]
    apply Complex.ext
    · simp only [Complex.sub_re, Complex.one_re, Complex.exp_ofReal_mul_I_re,
        Complex.mul_re, Complex.ofReal_re, Complex.ofReal_im, zero_mul, sub_zero, Real.cos_neg]
      rw [Real.cos_pi_div_two_sub]
      have hdouble : Real.cos φ = 1 - 2 * Real.sin (φ / 2) ^ 2 := by
        have := Real.cos_two_mul' (φ / 2)
        have hsin2 := Real.sin_sq_add_cos_sq (φ / 2)
        have h2' : 2 * (φ / 2) = φ := by ring
        rw [h2'] at this
        nlinarith
      linarith
    · simp only [Complex.sub_im, Complex.one_im, Complex.exp_ofReal_mul_I_im,
        Complex.mul_im, Complex.ofReal_re, Complex.ofReal_im, zero_mul, add_zero, Real.sin_neg]
      rw [Real.sin_pi_div_two_sub]
      have hdouble : Real.sin φ = 2 * Real.sin (φ / 2) * Real.cos (φ / 2) := by
        have := Real.sin_two_mul (φ / 2)
        have h2' : 2 * (φ / 2) = φ := by ring
        rw [h2'] at this
        exact this
      linarith
  have hlog1 : Complex.log (1 - Complex.exp (w₂ - w₁)) =
      (Real.log (2 * Real.sin (φ / 2)) : ℂ) + (((φ / 2 - Real.pi / 2 : ℝ) : ℂ) * I) := by
    have hd : w₂ - w₁ = (φ : ℂ) * I := by simp [w₂]
    rw [hd, h1, Complex.log_exp]
    · simp only [Complex.add_im, Complex.ofReal_im, Complex.mul_im, Complex.ofReal_re,
        Complex.I_re, Complex.I_im, mul_one, mul_zero, add_zero, zero_add]
      linarith
    · simp only [Complex.add_im, Complex.ofReal_im, Complex.mul_im, Complex.ofReal_re,
        Complex.I_re, Complex.I_im, mul_one, mul_zero, add_zero, zero_add]
      linarith
  have hlog2 : Complex.log (1 - Complex.exp (w₁ - w₂)) =
      (Real.log (2 * Real.sin (φ / 2)) : ℂ) + (((Real.pi / 2 - φ / 2 : ℝ) : ℂ) * I) := by
    have hd : w₁ - w₂ = -((φ : ℂ) * I) := by simp [w₂]
    rw [hd, h2, Complex.log_exp]
    · simp only [Complex.add_im, Complex.ofReal_im, Complex.mul_im, Complex.ofReal_re,
        Complex.I_re, Complex.I_im, mul_one, mul_zero, add_zero, zero_add]
      linarith
    · simp only [Complex.add_im, Complex.ofReal_im, Complex.mul_im, Complex.ofReal_re,
        Complex.I_re, Complex.I_im, mul_one, mul_zero, add_zero, zero_add]
      linarith
  simp only [L₁, L₂, subSheet, log, hlog1, hlog2, w₂]
  push_cast
  ring

/-- Negative-angle wall offset: on `w₂ = w₁ + iφ` with `φ ∈ (-2π, 0)`,
the SAME right chart `w₂ + iπ + log(1 - e^{w₁ - w₂})` equals `L₁` identically (offset `0`)! -/
theorem wall_crossing_neg (w₁ : ℂ) (φ : ℝ) (hm2pi : -(2 * Real.pi) < φ) (h0 : φ < 0) :
    let w₂ : ℂ := w₁ + (φ : ℂ) * I
    let L₁ : ℂ := (subSheet w₁ w₂).log
    let L₂ : ℂ := (w₂ + (Real.pi : ℂ) * I) + Complex.log (1 - Complex.exp (w₁ - w₂))
    L₂ - L₁ = 0 := by
  intro w₂ L₁ L₂
  have hψ0 : 0 < -φ := by linarith
  have hψ2 : -φ < 2 * Real.pi := by linarith
  have hpos := wall_crossing_pos w₂ (-φ) hψ0 hψ2
  have hw1 : w₂ + ((-φ : ℝ) : ℂ) * I = w₁ := by
    simp only [w₂]
    push_cast
    ring
  simp only [hw1, subSheet, log] at hpos
  -- hpos states: (w₁ + iπ + log(1 - e^{w₂ - w₁})) - (w₂ + log(1 - e^{w₁ - w₂})) = 2πi
  -- Rearranging gives (w₂ + iπ + log(1 - e^{w₁ - w₂})) - (w₁ + log(1 - e^{w₂ - w₁})) = 0!
  simp only [L₁, L₂, subSheet, log]
  linear_combination -hpos

/-- **True Two-Sided Wall-Crossing Obstruction Theorem:**
No constant sign offset `c : ℂ` on the right-dominant chart `R_c(w₁, w₂) = w₂ + c + log(1 - e^{w₁ - w₂})`
can agree with the left-dominant chart `L₁(w₁, w₂) = (subSheet w₁ w₂).log` on BOTH sides
`φ ∈ (0, 2π)` and `φ ∈ (-2π, 0)` of the singularity `w₂ = w₁`!
Choosing `c = -iπ` eliminates the jump for `φ > 0` but creates a `-2πi` jump for `φ < 0`;
choosing `c = +iπ` eliminates the jump for `φ < 0` but creates a `+2πi` jump for `φ > 0`. -/
theorem wall_crossing_no_constant_chart (w₁ : ℂ) :
    ¬ ∃ c : ℂ,
      (∀ φ : ℝ, 0 < φ → φ < 2 * Real.pi →
        ((w₁ + (φ : ℂ) * I + c) + Complex.log (1 - Complex.exp (w₁ - (w₁ + (φ : ℂ) * I))))
          = (subSheet w₁ (w₁ + (φ : ℂ) * I)).log) ∧
      (∀ φ : ℝ, -(2 * Real.pi) < φ → φ < 0 →
        ((w₁ + (φ : ℂ) * I + c) + Complex.log (1 - Complex.exp (w₁ - (w₁ + (φ : ℂ) * I))))
          = (subSheet w₁ (w₁ + (φ : ℂ) * I)).log) := by
  rintro ⟨c, hpos_c, hneg_c⟩
  have hpi_pos : (0 : ℝ) < Real.pi := Real.pi_pos
  have hp := hpos_c Real.pi hpi_pos (by linarith)
  have hn := hneg_c (-Real.pi) (by linarith) (by linarith)
  have hwp := wall_crossing_pos w₁ Real.pi hpi_pos (by linarith)
  have hwn := wall_crossing_neg w₁ (-Real.pi) (by linarith) (by linarith)
  simp only at hwp hwn
  have hc1 : c = -((Real.pi : ℂ) * I) := by linear_combination hp - hwp
  have hc2 : c = (Real.pi : ℂ) * I := by linear_combination hn - hwn
  have h2pi : (2 : ℂ) * (Real.pi : ℂ) * I = 0 := by linear_combination hc1 - hc2
  have hne : (2 : ℂ) * (Real.pi : ℂ) * I ≠ 0 := by
    simp [Real.pi_ne_zero, Complex.I_ne_zero]
  exact hne h2pi

/-! ## 5. Congruence & Flat Transfer Theorems -/

/-- Projection equality does NOT imply `log` equality (Claude's C2 witness):
a law verified only on `.proj` is NOT a safe rewrite directly under `Log`. -/
theorem log_not_of_proj : ∃ p q : Scaled, p.proj = q.proj ∧ p.log ≠ q.log := by
  refine ⟨⟨0, 1⟩, ⟨2 * Real.pi * I, 1⟩, ?_, ?_⟩
  · simp [proj, Complex.exp_two_pi_mul_I]
  · simp [log, Real.pi_ne_zero, Complex.I_ne_zero]

/-- **Exact Flat Transfer Theorem for `Scaled`:**
Whenever `q.r ≠ 0` and the total unwrapped phase `q.log.im` lies in the principal strip
`(-π, π]`, `q.log` equals flat `Complex.log q.proj` on the nose. -/
theorem scaled_flat_transfer (q : Scaled) (hr : q.r ≠ 0)
    (hlo : -Real.pi < q.log.im) (hhi : q.log.im ≤ Real.pi) :
    q.log = Complex.log q.proj := by
  rw [← exp_log_eq_proj q hr, Complex.log_exp hlo hhi]

end Scaled
end EML.CoveringScaled
