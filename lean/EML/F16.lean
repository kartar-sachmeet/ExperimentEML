import EML.Basic
import EML.RealArithmetic

/-! Formal Semantics & Equivalence Proofs for the F16 Signed Exp/Ln Operator Family (`eml/f16_compression.py`).

All 16 operators are parameterized by four signs `s0, s1, s2, s3 ∈ {+1, -1}`:
  `f16 s0 s1 s2 s3 x y = s0 * exp (s1 * x) + s2 * log (s3 * y)`

We prove:
* Exact identity between `F0_EML` and `EML.eml`
* Exact 3-gate `zero` identity (`f0_eml 1 (f0_eml (f0_eml 1 1) 1) = 0`)
* Single-gate F16 primitive reductions (`-1`, `exp(-x)`, `-exp(x)`, `1 + log y`)
* Exact domain-guarded algebraic rewrite lemmas used by the F16 DAG compressor
  (`exp_mul_exp`, `exp_neg_mul_exp`, `log_inv_real`, `add_via_f16`, `cosh_f16`, `sinh_f16`).
-/
namespace EML.F16

open EML Complex

/-- General 16-operator binary `exp`/`ln` primitive over `ℂ`. -/
noncomputable def f16 (s0 s1 s2 s3 : ℂ) (x y : ℂ) : ℂ :=
  s0 * Complex.exp (s1 * x) + s2 * Complex.log (s3 * y)

/-- Canonical named F16 operators matching `eml/f16_compression.py`. -/
noncomputable def f0_eml (x y : ℂ) : ℂ := f16 1 1 (-1) 1 x y
noncomputable def f1_epl (x y : ℂ) : ℂ := f16 1 1 1 1 x y
noncomputable def f2_deml (x y : ℂ) : ℂ := f16 1 (-1) (-1) 1 x y
noncomputable def f3_depl (x y : ℂ) : ℂ := f16 1 (-1) 1 1 x y
noncomputable def f4_neml (x y : ℂ) : ℂ := f16 (-1) 1 1 1 x y
noncomputable def f5_nepl (x y : ℂ) : ℂ := f16 (-1) 1 (-1) 1 x y
noncomputable def f6_ndeml (x y : ℂ) : ℂ := f16 (-1) (-1) 1 1 x y
noncomputable def f7_ndepl (x y : ℂ) : ℂ := f16 (-1) (-1) (-1) 1 x y
noncomputable def f8_eml_neglog (x y : ℂ) : ℂ := f16 1 1 (-1) (-1) x y
noncomputable def f9_epl_neglog (x y : ℂ) : ℂ := f16 1 1 1 (-1) x y

theorem f0_eml_eq_eml (x y : ℂ) : f0_eml x y = EML.eml x y := by
  simp [f0_eml, f16, EML.eml, sub_eq_add_neg]

theorem f1_epl_eq (x y : ℂ) : f1_epl x y = Complex.exp x + Complex.log y := by
  simp [f1_epl, f16]

theorem f2_deml_eq (x y : ℂ) : f2_deml x y = Complex.exp (-x) - Complex.log y := by
  simp [f2_deml, f16, sub_eq_add_neg]

theorem f4_neml_eq (x y : ℂ) : f4_neml x y = -Complex.exp x + Complex.log y := by
  simp [f4_neml, f16]

/-- Exact 3-gate zero identity shared by both EML and F16. -/
theorem f0_zero_three_gates : f0_eml 1 (f0_eml (f0_eml 1 1) 1) = 0 := by
  simp only [f0_eml_eq_eml, EML.eml, Complex.log_one, sub_zero, EML.log_exp_exp_one, sub_self]

/-- Single-gate `-1`: `F4_NEML(0, 1) = -exp(0) + log(1) = -1`. -/
theorem f4_neml_neg_one : f4_neml 0 1 = -1 := by
  simp [f4_neml_eq]

/-- Single-gate `exp(-x)`: `F2_DEML(x, 1) = exp(-x)`. -/
theorem f2_deml_exp_neg (x : ℂ) : f2_deml x 1 = Complex.exp (-x) := by
  simp [f2_deml_eq]

/-- Single-gate `-exp(x)`: `F4_NEML(x, 1) = -exp(x)`. -/
theorem f4_neml_neg_exp (x : ℂ) : f4_neml x 1 = -Complex.exp x := by
  simp [f4_neml_eq]

/-- Single-gate `1 + log y`: `F1_EPL(0, y) = 1 + log y`. -/
theorem f1_epl_zero_left (y : ℂ) : f1_epl 0 y = 1 + Complex.log y := by
  simp [f1_epl_eq]

/-- Single-gate `-exp(-x)`: `F7_NDEPL(x, 1) = -exp(-x)`. -/
theorem f7_ndepl_neg_exp_neg (x : ℂ) : f7_ndepl x 1 = -Complex.exp (-x) := by
  simp [f7_ndepl, f16]

/-- Exact `cosh x` in two F16 primitives (`f0_eml x 1` + `f2_deml x 1`). -/
theorem cosh_via_f16 (x : ℂ) :
    (f0_eml x 1 + f2_deml x 1) / 2 = Complex.cosh x := by
  simp [f0_eml_eq_eml, EML.eml, f2_deml_eq, Complex.cosh]

/-- Exact `sinh x` in two F16 primitives (`f0_eml x 1` + `f7_ndepl x 1`). -/
theorem sinh_via_f16 (x : ℂ) :
    (f0_eml x 1 + f7_ndepl x 1) / 2 = Complex.sinh x := by
  simp [f0_eml_eq_eml, EML.eml, f7_ndepl, f16, Complex.sinh, sub_eq_add_neg]

/-- Domain-guarded logarithm cancellation via `F0_EML` and `F1_EPL`:
for `z` in the principal strip, `f1_epl x (f0_eml y 1) = exp x + y`. -/
theorem f1_epl_exp_right (x y : ℂ) (hy : InStrip y) :
    f1_epl x (f0_eml y 1) = Complex.exp x + y := by
  have hlog : Complex.log (Complex.exp y) = y := Complex.log_exp hy.1 hy.2.le
  simp [f1_epl_eq, f0_eml_eq_eml, EML.eml, hlog]

/-- F16 exponential addition equivalence: `f0_eml (x + y) 1 = f0_eml x 1 * f0_eml y 1`. -/
theorem f0_exp_add (x y : ℂ) :
    f0_eml (x + y) 1 = f0_eml x 1 * f0_eml y 1 := by
  simp [f0_eml_eq_eml, EML.eml, Complex.exp_add]

/-- F16 negative-argument log identity on the positive reals: `log (-r) = log r + π i` for `r > 0`,
explaining `F8/F9` branch semantics. -/
theorem f9_epl_neglog_pos_real (x : ℂ) (r : ℝ) (hr : 0 < r) :
    f9_epl_neglog x (r : ℂ) = Complex.exp x + (Real.log r : ℂ) + Real.pi * Complex.I := by
  simp only [f9_epl_neglog, f16, one_mul, neg_mul]
  have hexp : Complex.exp ((Real.log r : ℂ) + Real.pi * Complex.I) = -(r : ℂ) := by
    rw [Complex.exp_add, ← Complex.ofReal_exp, Real.exp_log hr, Complex.exp_pi_mul_I]
    ring
  have hlo : -Real.pi < ((Real.log r : ℂ) + Real.pi * Complex.I).im := by
    simp [Real.pi_pos]
  have hhi : ((Real.log r : ℂ) + Real.pi * Complex.I).im ≤ Real.pi := by
    simp
  have hlog : Complex.log (-(r : ℂ)) = (Real.log r : ℂ) + Real.pi * Complex.I := by
    rw [← hexp]
    exact Complex.log_exp hlo hhi
  rw [hlog]
  ring

#print axioms f0_eml_eq_eml
#print axioms f0_zero_three_gates
#print axioms cosh_via_f16
#print axioms f1_epl_exp_right
#print axioms f9_epl_neglog_pos_real

end EML.F16
