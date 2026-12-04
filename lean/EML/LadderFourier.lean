import EML.Ladder
import Mathlib.Analysis.Fourier.ZMod
import Mathlib.Analysis.SpecialFunctions.Gaussian.FourierTransform

/-! # Rung 8: the Fourier transform

The Fourier transform maps functions to functions, so it is not one EML tree;
it acts on trees.  Two certified instances:

* **Discrete.** On `ℤ/2`, Mathlib's `ZMod.dft` of the sample `(x, y)` is
  `(x + y, x - y)`: the total addition and subtraction trees of rung 1, for
  every real `x, y`.
* **Continuous.** The EML tree `G(x) = exp(-π x²)` is a fixed point of
  Mathlib's Fourier integral `Real.fourierIntegral`:
  `𝓕[x ↦ G(x)](ξ) = G(ξ)`.  `G` is undefined at `x = 0`, `x = e^e` and
  `πx² = e` (gadget guards), a finite set, so the integral does not see it.

No tree-to-tree Fourier transform exists in general: the transform of an
elementary function is usually not elementary (Liouville), and equality of
the results is undecidable (Richardson).  Certified transform pairs, like this
one, are what the language can hold. -/

namespace EML.LadderFourier

open EML EML.Arithmetic EML.Compact EML.Ladder MeasureTheory

/-! ## Discrete Fourier transform on `ℤ/2` -/

theorem stdAddChar_neg_one : (ZMod.stdAddChar (-(1 * 1) : ZMod 2) : ℂ) = -1 := by
  have h : (-(1 * 1) : ZMod 2) = ((-1 : ℤ) : ZMod 2) := by decide
  rw [h, ZMod.stdAddChar_coe]
  push_cast
  rw [show 2 * (Real.pi : ℂ) * Complex.I * -1 / 2 = -(Real.pi * Complex.I) by ring,
    Complex.exp_neg, Complex.exp_pi_mul_I]
  norm_num

/-- `DFT₂(x, y) = (x + y, x - y)` for every real `x, y`, as EML trees. -/
theorem dft_two (env : Env) (x y : ℝ) (hx : env 0 = x) (hy : env 1 = y) :
    (addTotalTree xTree yTree).eval env = ZMod.dft (N := 2) (![(x : ℂ), (y : ℂ)] : ZMod 2 → ℂ) 0 ∧
      (subTotalTree xTree yTree).eval env = ZMod.dft (N := 2) (![(x : ℂ), (y : ℂ)] : ZMod 2 → ℂ) 1 := by
  have huniv : (Finset.univ : Finset (ZMod 2)) = {0, 1} := by decide
  have h01 : (0 : ZMod 2) ≠ 1 := by decide
  refine ⟨?_, ?_⟩
  · rw [(add_xy_total env x y hx hy).2, ZMod.dft_apply_zero, huniv, Finset.sum_pair h01]
    rfl
  · rw [(sub_xy_total env x y hx hy).2, ZMod.dft_apply, huniv, Finset.sum_pair h01,
      stdAddChar_neg_one]
    simp only [zero_mul, neg_zero, AddChar.map_zero_eq_one, one_smul, smul_eq_mul]
    show (x : ℂ) - y = 1 * x + -1 * y
    ring

/-! ## The Gaussian is its own Fourier transform -/

/-- `G(x) = exp(-π x²) = 1 / exp(π · x²)`. -/
def gaussTree : Tree := expNegTree (mulTree piCompactTree (squareTree xTree))

private theorem pi_lt_ee : Real.pi < Real.exp (Real.exp 1) := by
  have h1 := Real.pi_lt_d2
  have h2 := Real.add_one_le_exp (Real.exp 1)
  have h3 : (2.7 : ℝ) < Real.exp 1 := by have := Real.exp_one_gt_d9; norm_num at this ⊢; linarith
  linarith

theorem gauss_spec (x : ℝ) (h0 : x ≠ 0) (he : x ≠ Real.exp (Real.exp 1))
    (hq : Real.pi * x ^ 2 ≠ Real.exp 1) :
    gaussTree.Defined (fun _ => (x : ℂ)) ∧
      gaussTree.eval (fun _ => (x : ℂ)) = Complex.exp (-Real.pi * 1 * (x : ℂ) ^ 2) := by
  set env : Env := fun _ => (x : ℂ)
  have ex : xTree.eval env = x := rfl
  have hee : Complex.exp (Complex.exp 1) = ((Real.exp (Real.exp 1) : ℝ) : ℂ) := by
    rw [← Complex.ofReal_one, ← Complex.ofReal_exp, ← Complex.ofReal_exp]
  have hx0 : xTree.eval env ≠ 0 := by rw [ex]; exact_mod_cast h0
  have hxg : Complex.exp 1 - Complex.log (xTree.eval env) ≠ 0 :=
    guard_of_ne (by rw [ex, hee]; exact_mod_cast he)
  have hsq := squareTree_eval xTree env hx0 hxg
  have hsqd : (squareTree xTree).Defined env := mulTree_defined _ _ env trivial trivial hx0 hx0 hxg
  have hsq0 : (squareTree xTree).eval env ≠ 0 := by
    rw [hsq, ex]; exact pow_ne_zero 2 (by exact_mod_cast h0)
  obtain ⟨hpd, hp⟩ := pi_forty_eight env
  have hp0 : piCompactTree.eval env ≠ 0 := by rw [hp]; exact_mod_cast Real.pi_ne_zero
  have hpg : Complex.exp 1 - Complex.log (piCompactTree.eval env) ≠ 0 := by
    rw [hp]; refine guard_of_ne (ne_ee_of_norm_lt ?_)
    rw [Complex.norm_real, Real.norm_eq_abs, abs_of_pos Real.pi_pos]; exact pi_lt_ee
  have hm : (mulTree piCompactTree (squareTree xTree)).eval env = ((Real.pi * x ^ 2 : ℝ) : ℂ) := by
    rw [mulTree_eval _ _ env hp0 hsq0 hpg, hp, hsq, ex]; push_cast; ring
  have hmd := mulTree_defined _ _ env hpd hsqd hp0 hsq0 hpg
  have hg : Complex.exp 1 - Complex.log (Complex.exp ((mulTree piCompactTree
      (squareTree xTree)).eval env)) ≠ 0 := by
    rw [hm, ← Complex.ofReal_exp, log_ofReal_exp, show Complex.exp 1 = ((Real.exp 1 : ℝ) : ℂ) by
      rw [← Complex.ofReal_one, ← Complex.ofReal_exp]]
    exact_mod_cast sub_ne_zero.mpr (Ne.symm hq)
  refine ⟨expNegTree_defined _ env hmd hg, ?_⟩
  rw [gaussTree, expNegTree_eval _ env hg, hm]
  push_cast; ring_nf

/-- `𝓕[exp(-π x²)] = exp(-π ξ²)`, with both sides EML trees. -/
theorem gauss_fourier_fixed (ξ : ℝ) (h0 : ξ ≠ 0) (he : ξ ≠ Real.exp (Real.exp 1))
    (hq : Real.pi * ξ ^ 2 ≠ Real.exp 1) :
    Real.fourierIntegral (fun x : ℝ => gaussTree.eval (fun _ => (x : ℂ))) ξ =
      gaussTree.eval (fun _ => (ξ : ℂ)) := by
  set r := Real.sqrt (Real.exp 1 / Real.pi)
  have hnull : volume ({0, Real.exp (Real.exp 1), r, -r} : Set ℝ) = 0 :=
    Set.Finite.measure_zero (Set.toFinite _) volume
  have hae : (fun x : ℝ => gaussTree.eval (fun _ => (x : ℂ))) =ᵐ[volume]
      (fun x : ℝ => Complex.exp (-Real.pi * 1 * (x : ℂ) ^ 2)) := by
    filter_upwards [measure_zero_iff_ae_nmem.mp hnull] with x hx
    simp only [Set.mem_insert_iff, Set.mem_singleton_iff, not_or] at hx
    refine (gauss_spec x hx.1 hx.2.1 (fun h => ?_)).2
    have hx2 : x ^ 2 = Real.exp 1 / Real.pi := by
      field_simp; linarith [h]
    have habs : |x| = r := by rw [← Real.sqrt_sq_eq_abs, hx2]
    rcases (abs_eq (Real.sqrt_nonneg _)).mp habs with h' | h'
    · exact hx.2.2.1 h'
    · exact hx.2.2.2 h'
  have hF : Real.fourierIntegral (fun x : ℝ => gaussTree.eval (fun _ => (x : ℂ))) ξ =
      Real.fourierIntegral (fun x : ℝ => Complex.exp (-Real.pi * 1 * (x : ℂ) ^ 2)) ξ := by
    rw [Real.fourierIntegral_real_eq, Real.fourierIntegral_real_eq]
    exact integral_congr_ae (hae.mono fun x hx => by simp only [hx])
  rw [hF, fourierIntegral_gaussian_pi (b := 1) (by simp), (gauss_spec ξ h0 he hq).2]
  simp

end EML.LadderFourier
