import Mathlib.Analysis.SpecialFunctions.Log.Deriv
import Mathlib.Tactic

/-!
# Continuous Multiplication-Free EML Models & Pure-EML Autodiff Closure

Machine-checked real-analytic identities supporting continuous EML architectures:
1. Real EML operator `eml x y = exp x - log y` and pure-EML reverse-mode autodiff closure.
2. Symmetric softplus real-line decomposition and multiplication-free quarter-square algebra.
3. Continuous RTX Beer-Lambert positive-cone syzygy avoiding the `τ = 0` grazing-miss pole.
4. Continuous JEPA Itakura-Saito Bregman divergence non-negativity and unique zero.
5. Continuous Transformer Gaussian product exponent and causal exponential wavepacket calculus.
-/

namespace EML.ContinuousModels

noncomputable section

/-! ## 1. Real EML Operator & Primitive Identities -/

/-- Real-valued EML gate `eml(x, y) = exp(x) - log(y)`. -/
def eml (x y : ℝ) : ℝ := Real.exp x - Real.log y

theorem eml_one_right (x : ℝ) : eml x 1 = Real.exp x := by
  simp [eml]

theorem eml_neg_log_one {r : ℝ} (hr : 0 < r) : eml (-Real.log r) 1 = r⁻¹ := by
  rw [eml_one_right, Real.exp_neg, Real.exp_log hr]

/-! ## 2. Pure-EML Autodiff Closure -/

/-- Partial derivative of `eml` with respect to its left input `l` is `eml l 1`. -/
theorem hasDerivAt_eml_left (l r : ℝ) :
    HasDerivAt (fun l => eml l r) (eml l 1) l := by
  unfold eml
  rw [Real.log_one, sub_zero]
  simpa using (Real.hasDerivAt_exp l).sub_const (Real.log r)

/-- Partial derivative of `eml` with respect to its positive right input `r > 0`
is `-eml (-log r) 1 = -r⁻¹`. -/
theorem hasDerivAt_eml_right (l : ℝ) {r : ℝ} (hr : 0 < r) :
    HasDerivAt (fun r => eml l r) (-eml (-Real.log r) 1) r := by
  rw [eml_neg_log_one hr]
  unfold eml
  exact (Real.hasDerivAt_log hr.ne').const_sub (Real.exp l)

/-- Signed log-domain chain-rule identity eliminating raw multiplication on the left branch. -/
theorem signed_log_chain_left {adj p q : ℝ} (l : ℝ) (hp : 0 < p) (hq : 0 < q)
    (hadj : adj = p - q) :
    adj * Real.exp l = Real.exp (Real.log p + l) - Real.exp (Real.log q + l) := by
  rw [hadj, Real.exp_add, Real.exp_add, Real.exp_log hp, Real.exp_log hq]
  ring

/-- Signed log-domain chain-rule identity expressed purely through `eml(·, 1)` on both branches. -/
theorem signed_log_chain_right {adj p q r : ℝ} (hp : 0 < p) (hq : 0 < q) (hr : 0 < r)
    (hadj : adj = p - q) :
    adj * (-eml (-Real.log r) 1) =
      eml (Real.log q - Real.log r) 1 - eml (Real.log p - Real.log r) 1 := by
  rw [eml_neg_log_one hr, eml_one_right, eml_one_right, hadj,
      Real.exp_sub, Real.exp_sub, Real.exp_log hp, Real.exp_log hq, Real.exp_log hr]
  field_simp [hr.ne']

/-! ## 3. Symmetric Softplus & Multiplication-Free Quarter-Square Algebra -/

/-- Strictly positive softplus envelope `log(1 + exp(x))`. -/
def softplus (x : ℝ) : ℝ := Real.log (1 + Real.exp x)

/-- Softplus maps the entire real line into the open positive cone `(0, ∞)`. -/
theorem softplus_pos (x : ℝ) : 0 < softplus x := by
  unfold softplus
  apply Real.log_pos
  linarith [Real.exp_pos x]

/-- Exact real decomposition into a difference of two strictly positive softplus envelopes. -/
theorem softplus_decomp (x : ℝ) : softplus x - softplus (-x) = x := by
  unfold softplus
  have hpos1 : 0 < Real.exp x := Real.exp_pos x
  have hpos2 : 0 < 1 + Real.exp (-x) := by linarith [Real.exp_pos (-x)]
  have hfac : 1 + Real.exp x = Real.exp x * (1 + Real.exp (-x)) := by
    calc
      1 + Real.exp x = Real.exp (x + -x) + Real.exp x := by simp
      _ = Real.exp x * Real.exp (-x) + Real.exp x := by rw [Real.exp_add]
      _ = Real.exp x * (1 + Real.exp (-x)) := by ring
  rw [hfac, Real.log_mul hpos1.ne' hpos2.ne', Real.log_exp]
  ring

/-- Quarter-square inner-product identity eliminating binary `*` via unary squares. -/
theorem quarter_square_mul (x y : ℝ) : ((x + y) ^ 2 - x ^ 2 - y ^ 2) / 2 = x * y := by
  ring

/-- Positive-cone expansion of a signed square `x^2` when `x = p - q`. -/
theorem signed_diff_sq {x p q : ℝ} (h : x = p - q) :
    x ^ 2 = p ^ 2 + q ^ 2 - 2 * p * q := by
  rw [h]
  ring

/-! ## 4. Continuous RTX Beer-Lambert Positive-Cone Syzygy -/

/-- Beer-Lambert transmittance syzygy rewriting `T * (1 - exp(-τ))` without zero-crossing factors. -/
theorem beer_lambert_syzygy {T : ℝ} (hT : 0 < T) (τ : ℝ) :
    T * (1 - Real.exp (-τ)) = T - Real.exp (Real.log T - τ) := by
  rw [sub_eq_add_neg (Real.log T) τ, Real.exp_add, Real.exp_log hT]
  ring

/-- Global positive-cone safety of the Beer-Lambert syzygy operands, contrasted with the
grazing-miss zero `1 - exp(-0) = 0` that triggers a `log 0` pole in naive log-multiplication. -/
theorem beer_lambert_positive_cone {T : ℝ} (hT : 0 < T) (τ : ℝ) :
    0 < T ∧ 0 < Real.exp (-τ) ∧ (τ = 0 → 1 - Real.exp (-τ) = 0) := by
  refine ⟨hT, Real.exp_pos (-τ), ?_⟩
  intro hτ
  simp [hτ]

/-- Pure-EML form of the Beer-Lambert emission increment `T - eml(log T - τ, 1)`. -/
theorem beer_lambert_eml {T : ℝ} (hT : 0 < T) (τ : ℝ) :
    T * (1 - Real.exp (-τ)) = T - eml (Real.log T - τ) 1 := by
  rw [eml_one_right, beer_lambert_syzygy hT τ]

/-! ## 5. Continuous JEPA Itakura-Saito Bregman Divergence -/

/-- Log-ratio Itakura-Saito Bregman divergence `exp(u) - u - 1`. -/
def bregmanIS (u : ℝ) : ℝ := Real.exp u - u - 1

/-- Non-negativity of the Itakura-Saito Bregman divergence on all of `ℝ`. -/
theorem bregmanIS_nonneg (u : ℝ) : 0 ≤ bregmanIS u := by
  unfold bregmanIS
  linarith [Real.add_one_le_exp u]

/-- Zero divergence at zero log-ratio error (`u = 0`). -/
theorem bregmanIS_zero : bregmanIS 0 = 0 := by
  simp [bregmanIS]

/-- Exact characterization of the unique global minimum of `bregmanIS`. -/
theorem bregmanIS_eq_zero_iff (u : ℝ) : bregmanIS u = 0 ↔ u = 0 := by
  constructor
  · intro h
    by_contra hu
    have hlt : u + 1 < Real.exp u := Real.add_one_lt_exp hu
    unfold bregmanIS at h
    linarith
  · rintro rfl
    exact bregmanIS_zero

/-! ## 6. Continuous Transformer & Causal Wavepacket Overlap Identities -/

/-- Closed-form Gaussian product exponent identity (completing the square for continuous attention). -/
theorem gaussian_product_exponent {a b : ℝ} (ha : 0 < a) (hb : 0 < b) (t μ₁ μ₂ : ℝ) :
    a * (t - μ₁) ^ 2 + b * (t - μ₂) ^ 2 =
      (a + b) * (t - (a * μ₁ + b * μ₂) / (a + b)) ^ 2 +
        (a * b / (a + b)) * (μ₁ - μ₂) ^ 2 := by
  have hab : a + b ≠ 0 := by linarith
  field_simp [hab]
  ring

/-- Antiderivative for causal exponential wavepacket overlap integrals. -/
theorem hasDerivAt_causal_wavepacket {r : ℝ} (hr : r ≠ 0) (t : ℝ) :
    HasDerivAt (fun t => Real.exp (r * t) / r) (Real.exp (r * t)) t := by
  have hmul : HasDerivAt (fun t => r * t) r t := by
    simpa using (hasDerivAt_id t).const_mul r
  have hexp : HasDerivAt (fun t => Real.exp (r * t)) (Real.exp (r * t) * r) t :=
    hmul.exp
  convert hexp.div_const r using 1
  field_simp [hr]

end
end EML.ContinuousModels
