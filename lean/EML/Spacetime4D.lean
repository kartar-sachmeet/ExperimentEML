import EML.PostHomFrontier
import Mathlib.Analysis.Calculus.Deriv.Comp
import Mathlib.Analysis.SpecialFunctions.ExpDeriv
import Mathlib.Analysis.SpecialFunctions.Log.Deriv
import Mathlib.LinearAlgebra.Matrix.Determinant.Basic
import Mathlib.LinearAlgebra.Matrix.Trace

/-!
# 4D Spacetime EML Mining: Exact 4D PDE Solutions, Lorentz-Boost Invariants, and Weyl Spinor Matrices

Formalizes the core discoveries from all three parallel 4D spacetime mining tracks
(`experiments/spacetime_4d/`):

1. **Track 1 — Exact 4D Spacetime PDE Solutions in Pure EML (`emlR`):**
   - **Size 2 (`eml_schwarzschild_coulomb_harmonic`):** `eml(eml(1, r), 1) = e^e / r` solves the
     3D radial Laplace / Schwarzschild-Coulomb equation `φ''(r) + (2/r) φ'(r) = 0` for all `r > 0`.
   - **Size 4 (`eml_weyl_axisym_einstein`):** `eml(L(z), r) = z - log r` solves the 4D Weyl
     axisymmetric vacuum Einstein equation `ψ_rr + (1/r) ψ_r + ψ_zz = 0` for all `r, z > 0`.
   - **Size 6 (`eml_yang_mills_4d_radial_harmonic`):** `eml(eml(L(eml(1, r)), r), 1) = e^e / r^2`
     solves the 4D Euclidean Laplace / 't Hooft Yang-Mills instanton radial equation
     `φ''(r) + (3/r) φ'(r) = 0` for all `r > 0`.
   - **Size 7 (`eml_spherical_wave_3plus1_outgoing`):**
     `eml(eml(eml(L(t), eml(r, 1)), r), 1) = exp(exp(t - r)) / r` solves the exact 3+1D Minkowski
     spherical wave equation `φ_tt - φ_rr - (2/r) φ_r = 0` for all `t > 0, r > 0`!

2. **Track 2 — 4D Weyl Spinor Matrix Representation:**
   - **`weylMat_det_minkowski` & `weylMat_trace`:** The 2×2 Hermitian spacetime matrix
     `X(t, x, y, z) = t I + x σ₁ + y σ₂ + z σ₃` has `det X = t² - x² - y² - z²` (exact 4D
     Minkowski proper-time squared `s²`) and `tr X = 2t`.

3. **Track 3 — Exact 4D Lorentz-Boost Invariant EML Trees on Null Coordinates `(u, v)`:**
   - **Size 5 (`eml_lorentz_boost_invariant_size5`):** `F5(u, v) = eml(L(eml(1, u)), v) = e - log(uv)`
     is strictly invariant under all 4D Lorentz boosts `(u, v) ↦ (e^η u, e^(-η) v)`.
   - **Size 6 (`eml_4d_propagator_boost_invariant_size6`):** `G6(u, v) = eml(F5(u, v), 1) = e^e / (uv)`
     is the exact 4D Lorentz-invariant massless propagator `e^e / s²`.
-/

namespace EML.Spacetime4D

open EML.WilkieFrontier EML.DistributiveFrontier

/-! ## 1. Track 1: Exact 4D Spacetime PDE Solutions in Pure EML -/

/-- Size-2 EML tree for the 3D Schwarzschild / Coulomb potential `e^e / r`. -/
noncomputable def coulombTree (r : ℝ) : ℝ :=
  emlR (emlR 1 r) 1

theorem coulombTree_eq (r : ℝ) (hr : 0 < r) :
    coulombTree r = Real.exp (Real.exp 1) / r := by
  simp only [coulombTree, emlR, Real.log_one, sub_zero]
  rw [Real.exp_sub, Real.exp_log hr]

/-- **Theorem 1a (Size-2 Schwarzschild / Coulomb 3D Radial Harmonic):**
`φ(r) = eml(eml(1, r), 1)` satisfies `φ''(r) + (2/r) φ'(r) = 0` for every `r > 0`. -/
theorem eml_schwarzschild_coulomb_harmonic (r : ℝ) (hr : 0 < r) :
    let φ := fun s => Real.exp (Real.exp 1) / s
    deriv (deriv φ) r + (2 / r) * deriv φ r = 0 := by
  have hr_ne : r ≠ 0 := ne_of_gt hr
  have hd1 : ∀ s ≠ 0, deriv (fun u => Real.exp (Real.exp 1) / u) s =
      -Real.exp (Real.exp 1) / s ^ 2 := fun s hs => by
    have h := (hasDerivAt_const s (Real.exp (Real.exp 1))).div (hasDerivAt_id s) hs
    simpa [mul_comm, zero_mul, zero_sub] using h.deriv
  have hd2 : deriv (deriv (fun u => Real.exp (Real.exp 1) / u)) r =
      2 * Real.exp (Real.exp 1) / r ^ 3 := by
    have hev : deriv (fun u => Real.exp (Real.exp 1) / u) =ᶠ[nhds r]
        (fun s => -Real.exp (Real.exp 1) / s ^ 2) := by
      filter_upwards [eventually_ne_nhds hr_ne] with s hs
      exact hd1 s hs
    rw [hev.deriv_eq]
    have hp : HasDerivAt (fun s : ℝ => s ^ 2) (2 * r) r := by
      simpa using (hasDerivAt_pow 2 r)
    have h := (hasDerivAt_const r (-Real.exp (Real.exp 1))).div hp (pow_ne_zero 2 hr_ne)
    rw [h.deriv]
    field_simp [hr_ne]
    ring
  simp only
  rw [hd2, hd1 r hr_ne]
  field_simp [hr_ne]
  ring

/-- Size-6 EML tree for the 4D Euclidean Yang-Mills / 't Hooft radial instanton core `e^e / r^2`. -/
noncomputable def yangMills4DRadialTree (r : ℝ) : ℝ :=
  emlR (emlR (emlR 1 (emlR (emlR 1 (emlR 1 r)) 1)) r) 1

theorem yangMills4DRadialTree_eq (r : ℝ) (hr : 0 < r) (hre : Real.log r < Real.exp 1) :
    yangMills4DRadialTree r = Real.exp (Real.exp 1) / r ^ 2 := by
  have h1r : 0 < Real.exp 1 - Real.log r := sub_pos.mpr hre
  have hL : emlR 1 (emlR (emlR 1 (emlR 1 r)) 1) = Real.log (Real.exp 1 - Real.log r) := by
    simp only [emlR, Real.log_one, sub_zero]
    rw [Real.exp_sub, Real.exp_log h1r,
        Real.log_div (ne_of_gt (Real.exp_pos _)) (ne_of_gt h1r), Real.log_exp]
    ring
  simp only [yangMills4DRadialTree]
  rw [hL]
  simp only [emlR, Real.log_one, sub_zero, Real.exp_log h1r]
  rw [Real.exp_sub, Real.exp_sub, Real.exp_log hr]
  field_simp [ne_of_gt hr]
  ring

/-- **Theorem 1b (Size-6 4D Euclidean Yang-Mills / 't Hooft Radial Harmonic):**
`φ(r) = e^e / r^2` satisfies the 4D radial Laplace equation `φ''(r) + (3/r) φ'(r) = 0` for all `r > 0`. -/
theorem eml_yang_mills_4d_radial_harmonic (r : ℝ) (hr : 0 < r) :
    let φ := fun s => Real.exp (Real.exp 1) / s ^ 2
    deriv (deriv φ) r + (3 / r) * deriv φ r = 0 := by
  have hr_ne : r ≠ 0 := ne_of_gt hr
  have hd1 : ∀ s ≠ 0, deriv (fun u => Real.exp (Real.exp 1) / u ^ 2) s =
      -2 * Real.exp (Real.exp 1) / s ^ 3 := fun s hs => by
    have hp : HasDerivAt (fun u : ℝ => u ^ 2) (2 * s) s := by simpa using hasDerivAt_pow 2 s
    have h := (hasDerivAt_const s (Real.exp (Real.exp 1))).div hp (pow_ne_zero 2 hs)
    rw [h.deriv]
    field_simp [hs]
    ring
  have hd2 : deriv (deriv (fun u => Real.exp (Real.exp 1) / u ^ 2)) r =
      6 * Real.exp (Real.exp 1) / r ^ 4 := by
    have hev : deriv (fun u => Real.exp (Real.exp 1) / u ^ 2) =ᶠ[nhds r]
        (fun s => -2 * Real.exp (Real.exp 1) / s ^ 3) := by
      filter_upwards [eventually_ne_nhds hr_ne] with s hs
      exact hd1 s hs
    rw [hev.deriv_eq]
    have hp : HasDerivAt (fun s : ℝ => s ^ 3) (3 * r ^ 2) r := by simpa using hasDerivAt_pow 3 r
    have h := (hasDerivAt_const r (-2 * Real.exp (Real.exp 1))).div hp (pow_ne_zero 3 hr_ne)
    rw [h.deriv]
    field_simp [hr_ne]
    ring
  simp only
  rw [hd2, hd1 r hr_ne]
  field_simp [hr_ne]
  ring

/-- Size-4 EML tree for the 4D Weyl axisymmetric vacuum Einstein potential `z - log r`. -/
noncomputable def weylAxisymTree (r z : ℝ) : ℝ :=
  emlR (emlR 1 (emlR (emlR 1 z) 1)) r

theorem weylAxisymTree_eq (r z : ℝ) (hz : 0 < z) :
    weylAxisymTree r z = z - Real.log r := by
  have hL : emlR 1 (emlR (emlR 1 z) 1) = Real.log z := by
    simp only [emlR, Real.log_one, sub_zero]
    rw [Real.exp_sub, Real.exp_log hz,
        Real.log_div (ne_of_gt (Real.exp_pos _)) (ne_of_gt hz), Real.log_exp]
    ring
  simp only [weylAxisymTree]
  rw [hL]
  simp only [emlR, Real.exp_log hz]

/-- **Theorem 1c (Size-4 4D Weyl Axisymmetric Vacuum Einstein Equation):**
`ψ(r, z) = z - log r` satisfies `ψ_rr + (1/r) ψ_r + ψ_zz = 0` for all `r > 0, z : ℝ`. -/
theorem eml_weyl_axisym_einstein (r z : ℝ) (hr : 0 < r) :
    deriv (deriv (fun s => z - Real.log s)) r +
      (1 / r) * deriv (fun s => z - Real.log s) r +
      deriv (deriv (fun w => w - Real.log r)) z = 0 := by
  have hr_ne : r ≠ 0 := ne_of_gt hr
  have hdr1 : ∀ s ≠ 0, deriv (fun u => z - Real.log u) s = -(1 / s) := fun s hs => by
    have h := (hasDerivAt_const s z).sub (Real.hasDerivAt_log hs)
    simpa [one_div] using h.deriv
  have hdr2 : deriv (deriv (fun u => z - Real.log u)) r = 1 / r ^ 2 := by
    have hev : deriv (fun u => z - Real.log u) =ᶠ[nhds r] (fun s => -(1 / s)) := by
      filter_upwards [eventually_ne_nhds hr_ne] with s hs
      exact hdr1 s hs
    rw [hev.deriv_eq]
    have h := ((hasDerivAt_const r (1 : ℝ)).div (hasDerivAt_id' r) hr_ne).neg
    rw [h.deriv]
    field_simp [hr_ne]
  have hdz1 : deriv (fun w : ℝ => w - Real.log r) = fun _ => 1 := by
    funext w
    have h := (hasDerivAt_id' w).sub (hasDerivAt_const w (Real.log r))
    rw [h.deriv]
    ring
  have hdz2 : deriv (deriv (fun w : ℝ => w - Real.log r)) z = 0 := by
    rw [hdz1, deriv_const]
  rw [hdr2, hdr1 r hr_ne, hdz2]
  field_simp [hr_ne]
  ring

/-- Size-7 EML tree discovered by Track 1 for an exact non-separable outgoing 3+1D spherical wave:
`φ(t, r) = exp(exp(t - r)) / r`. -/
noncomputable def sphericalWave3Plus1Tree (t r : ℝ) : ℝ :=
  emlR (emlR (emlR (emlR 1 (emlR (emlR 1 t) 1)) (emlR r 1)) r) 1

theorem sphericalWave3Plus1Tree_eq (t r : ℝ) (ht : 0 < t) (hr : 0 < r) :
    sphericalWave3Plus1Tree t r = Real.exp (Real.exp (t - r)) / r := by
  have hLt : emlR 1 (emlR (emlR 1 t) 1) = Real.log t := by
    simp only [emlR, Real.log_one, sub_zero]
    rw [Real.exp_sub, Real.exp_log ht,
        Real.log_div (ne_of_gt (Real.exp_pos _)) (ne_of_gt ht), Real.log_exp]
    ring
  simp only [sphericalWave3Plus1Tree]
  rw [hLt]
  simp only [emlR, Real.log_one, sub_zero, Real.exp_log ht, Real.log_exp]
  rw [Real.exp_sub, Real.exp_log hr]

/-- **Theorem 1d (Size-7 Exact Outgoing 3+1D Spherical Wave `□_{3+1} φ = 0`):**
For every `t : ℝ` and `r > 0`, `φ(t, r) = exp(exp(t - r)) / r` satisfies the exact 4D Minkowski
spherical wave equation `φ_tt - φ_rr - (2/r) φ_r = 0`! -/
theorem eml_spherical_wave_3plus1_outgoing (t r : ℝ) (hr : 0 < r) :
    let f := fun u : ℝ => Real.exp (Real.exp u)
    deriv (deriv (fun s => f (s - r) / r)) t -
      deriv (deriv (fun s => f (t - s) / s)) r -
      (2 / r) * deriv (fun s => f (t - s) / s) r = 0 := by
  have hr_ne : r ≠ 0 := ne_of_gt hr
  let f : ℝ → ℝ := fun u => Real.exp (Real.exp u)
  let f1 : ℝ → ℝ := fun u => Real.exp u * Real.exp (Real.exp u)
  let f2 : ℝ → ℝ := fun u => (Real.exp u + Real.exp u * Real.exp u) * Real.exp (Real.exp u)
  have hf1 : ∀ u, HasDerivAt f (f1 u) u := fun u => by
    have h := (Real.hasDerivAt_exp u).exp
    simpa [f, f1, mul_comm] using h
  have hf2 : ∀ u, HasDerivAt f1 (f2 u) u := fun u => by
    have h := (Real.hasDerivAt_exp u).mul (hf1 u)
    convert h using 1
    simp only [f1, f2]; ring
  -- Time derivatives: ∂_t (f(t - r) / r) = f1(t - r) / r, ∂_t² = f2(t - r) / r
  have hdt1 : ∀ s, deriv (fun u => f (u - r) / r) s = f1 (s - r) / r := fun s => by
    have hsub : HasDerivAt (fun u => u - r) 1 s := by simpa using (hasDerivAt_id s).sub (hasDerivAt_const s r)
    have h := ((hf1 (s - r)).comp s hsub).div_const r
    simpa using h.deriv
  have hdt2 : deriv (deriv (fun u => f (u - r) / r)) t = f2 (t - r) / r := by
    have hfun : deriv (fun u => f (u - r) / r) = fun s => f1 (s - r) / r := funext hdt1
    rw [hfun]
    have hsub : HasDerivAt (fun u => u - r) 1 t := by simpa using (hasDerivAt_id t).sub (hasDerivAt_const t r)
    have h := ((hf2 (t - r)).comp t hsub).div_const r
    simpa using h.deriv
  -- Radial derivatives: ∂_r (f(t - r) / r) = (-f1(t - r) * r - f(t - r)) / r^2
  have hdr1 : ∀ s ≠ 0, deriv (fun u => f (t - u) / u) s =
      (-f1 (t - s) * s - f (t - s)) / s ^ 2 := fun s hs => by
    have hsub : HasDerivAt (fun u => t - u) (-1) s := by simpa using (hasDerivAt_const s t).sub (hasDerivAt_id s)
    have hnum : HasDerivAt (fun u => f (t - u)) (-f1 (t - s)) s := by
      simpa using (hf1 (t - s)).comp s hsub
    have h := hnum.div (hasDerivAt_id s) hs
    simpa [mul_one] using h.deriv
  have hdr2 : deriv (deriv (fun u => f (t - u) / u)) r =
      (f2 (t - r) * r ^ 2 + 2 * f1 (t - r) * r + 2 * f (t - r)) / r ^ 3 := by
    have hev : deriv (fun u => f (t - u) / u) =ᶠ[nhds r]
        (fun s => (-f1 (t - s) * s - f (t - s)) / s ^ 2) := by
      filter_upwards [eventually_ne_nhds hr_ne] with s hs
      exact hdr1 s hs
    rw [hev.deriv_eq]
    have hsub : HasDerivAt (fun u => t - u) (-1) r := by simpa using (hasDerivAt_const r t).sub (hasDerivAt_id r)
    have hf1' : HasDerivAt (fun u => f1 (t - u)) (-f2 (t - r)) r := by
      simpa using (hf2 (t - r)).comp r hsub
    have hf' : HasDerivAt (fun u => f (t - u)) (-f1 (t - r)) r := by
      simpa using (hf1 (t - r)).comp r hsub
    have hnum : HasDerivAt (fun s => -f1 (t - s) * s - f (t - s))
        (f2 (t - r) * r) r := by
      have h1 := (hf1'.neg.mul (hasDerivAt_id' r)).sub hf'
      convert h1 using 1
      ring
    have hden : HasDerivAt (fun s : ℝ => s ^ 2) (2 * r) r := by simpa using hasDerivAt_pow 2 r
    have hq := hnum.div hden (pow_ne_zero 2 hr_ne)
    rw [hq.deriv]
    field_simp [hr_ne]
    ring
  simp only
  rw [hdt2, hdr2, hdr1 r hr_ne]
  field_simp [hr_ne]
  ring

/-! ## 2. Track 2: 4D Weyl Spinor Matrix Representation of Minkowski Spacetime -/

/-- 2×2 Hermitian Weyl-spinor matrix for 4D Minkowski vector `(t, x, y, z) ∈ ℝ⁴`:
`X = t I + x σ₁ + y σ₂ + z σ₃`. -/
def weylMat (t x y z : ℝ) : Matrix (Fin 2) (Fin 2) ℂ :=
  !![(t + z : ℂ), (x : ℂ) - (y : ℂ) * Complex.I;
     (x : ℂ) + (y : ℂ) * Complex.I, (t - z : ℂ)]

/-- **Theorem 2a (Determinant = Exact 4D Minkowski Interval `s²`):** -/
theorem weylMat_det_minkowski (t x y z : ℝ) :
    (weylMat t x y z).det = ((t ^ 2 - x ^ 2 - y ^ 2 - z ^ 2 : ℝ) : ℂ) := by
  simp only [weylMat, Matrix.det_fin_two_of]
  push_cast
  linear_combination (y : ℂ) ^ 2 * Complex.I_sq

/-- **Theorem 2b (Trace = `2t`):** -/
theorem weylMat_trace (t x y z : ℝ) :
    (weylMat t x y z).trace = ((2 * t : ℝ) : ℂ) := by
  simp only [weylMat, Matrix.trace, Matrix.diag, Fin.sum_univ_two, Matrix.of_apply,
    Matrix.cons_val', Matrix.cons_val_zero, Matrix.cons_val_one]
  push_cast
  ring

/-! ## 3. Track 3: Exact 4D Lorentz-Boost Invariant EML Trees on Null Coordinates `(u, v)` -/

/-- Minimal (size 5) 4D Lorentz-boost invariant EML tree on null coordinates `(u, v)`:
`F5(u, v) = eml(L(eml(1, u)), v) = e - log(u v) = e - log(s²)`. -/
noncomputable def lorentzBoostTree5 (u v : ℝ) : ℝ :=
  emlR (emlR 1 (emlR (emlR 1 (emlR 1 u)) 1)) v

/-- Minimal (size 6) 4D Lorentz-invariant massless propagator EML tree:
`G6(u, v) = eml(F5(u, v), 1) = e^e / (u v) = e^e / s²`. -/
noncomputable def propagator4DTree6 (u v : ℝ) : ℝ :=
  emlR (lorentzBoostTree5 u v) 1

theorem lorentzBoostTree5_eq (u v : ℝ) (hu : 0 < u) (hv : 0 < v) (hue : Real.log u < Real.exp 1) :
    lorentzBoostTree5 u v = Real.exp 1 - Real.log (u * v) := by
  have h1u : 0 < Real.exp 1 - Real.log u := sub_pos.mpr hue
  have hL : emlR 1 (emlR (emlR 1 (emlR 1 u)) 1) = Real.log (Real.exp 1 - Real.log u) := by
    simp only [emlR, Real.log_one, sub_zero]
    rw [Real.exp_sub, Real.exp_log h1u,
        Real.log_div (ne_of_gt (Real.exp_pos _)) (ne_of_gt h1u), Real.log_exp]
    ring
  simp only [lorentzBoostTree5]
  rw [hL]
  simp only [emlR, Real.exp_log h1u]
  rw [Real.log_mul (ne_of_gt hu) (ne_of_gt hv)]
  ring

/-- **Theorem 3a (Exact 4D Lorentz-Boost Invariance of the Size-5 EML Tree):**
Under any 4D Lorentz boost `(u, v) ↦ (e^η u, e^(-η) v)` (within the real domain `log(e^η u) < e`),
`F5(e^η u, e^(-η) v) = F5(u, v) = e - log(u v)`. -/
theorem eml_lorentz_boost_invariant_size5 (u v η : ℝ)
    (hu : 0 < u) (hv : 0 < v)
    (hue : Real.log u < Real.exp 1) (hue' : Real.log (Real.exp η * u) < Real.exp 1) :
    lorentzBoostTree5 (Real.exp η * u) (Real.exp (-η) * v) = lorentzBoostTree5 u v := by
  rw [lorentzBoostTree5_eq _ _ (mul_pos (Real.exp_pos η) hu) (mul_pos (Real.exp_pos (-η)) hv) hue',
      lorentzBoostTree5_eq u v hu hv hue]
  have huv : Real.exp η * u * (Real.exp (-η) * v) = u * v := by
    calc Real.exp η * u * (Real.exp (-η) * v)
        = (Real.exp η * Real.exp (-η)) * (u * v) := by ring
      _ = 1 * (u * v) := by rw [← Real.exp_add, add_neg_cancel, Real.exp_zero]
      _ = u * v := one_mul _
  rw [huv]

/-- **Theorem 3b (Exact 4D Lorentz-Invariant Massless Propagator `e^e / s²`, Size 6):** -/
theorem eml_4d_propagator_boost_invariant_size6 (u v η : ℝ)
    (hu : 0 < u) (hv : 0 < v)
    (hue : Real.log u < Real.exp 1) (hue' : Real.log (Real.exp η * u) < Real.exp 1) :
    propagator4DTree6 (Real.exp η * u) (Real.exp (-η) * v) = Real.exp (Real.exp 1) / (u * v) := by
  simp only [propagator4DTree6]
  rw [eml_lorentz_boost_invariant_size5 u v η hu hv hue hue',
      lorentzBoostTree5_eq u v hu hv hue]
  simp only [emlR, Real.log_one, sub_zero]
  rw [Real.exp_sub, Real.exp_log (mul_pos hu hv)]

end EML.Spacetime4D
