import Mathlib.Analysis.SpecialFunctions.Exp

open Filter Bornology
open scoped Topology

theorem poleCriterion (a : ℝ → ℂ) :
    Tendsto (fun t => Complex.exp (a t)) atTop (cobounded ℂ) ↔
    Tendsto (fun t => (a t).re) atTop atTop := by
  change Tendsto (Complex.exp ∘ a) atTop (cobounded ℂ) ↔
    Tendsto (Complex.re ∘ a) atTop atTop
  rw [← tendsto_comap_iff, Complex.comap_exp_cobounded, tendsto_comap_iff]

theorem zeroCriterion (a : ℝ → ℂ) :
    Tendsto (fun t => Complex.exp (a t)) atTop (𝓝 0) ↔
    Tendsto (fun t => (a t).re) atTop atBot :=
  Complex.tendsto_exp_nhds_zero_iff

theorem liftedResidue (t y : ℂ) (logT logY : ℂ)
    (ht : Complex.exp logT = t) (hy : Complex.exp logY = y) :
    Complex.exp (Complex.exp logT - logY) * y = Complex.exp t := by
  rw [ht, ← hy, ← Complex.exp_add, sub_add_cancel]
