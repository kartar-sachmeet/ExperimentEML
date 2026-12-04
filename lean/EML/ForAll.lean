import Mathlib.Analysis.SpecialFunctions.Trigonometric.Basic
import Mathlib.Analysis.SpecialFunctions.Complex.Log

/-! # Where "for all" lives in EML

An EML tree is a term; it has no quantifier node.  The universal quantifier
enters one level up, in the **identity judgement**: `T₁ = T₂` as a law means
`∀ x, T₁(x) = T₂(x)` (Exp 8 mines exactly these sentences).  This file shows
that this one judgement already carries every `∀` over the integers, so a
single EML identity can state a Π₁ sentence of arithmetic:

* `int_forall_iff_real`: `∀ n ∈ ℤᵏ, P(n) ≠ 0` iff
  `∀ x ∈ ℝᵏ, P(x)² + Σ sin²(π xᵢ) ≠ 0` (Richardson's device: `sin(π x) = 0`
  exactly at the integers);
* `ne_zero_iff_exp_log`: `z ≠ 0` iff `exp(log z) = z` (Mathlib's `log 0 = 0`,
  so `exp(log 0) = 1`): "never zero" is an equation;
* `pi1_iff_identity`: together, `∀ n ∈ ℤᵏ, P(n) ≠ 0` iff the identity
  `exp(log G(x)) = G(x)` holds for every real `x`, with
  `G(x) = P(x)² + Σ sin²(π xᵢ)`.

`exp`, `log`, `sin`, `π`, `+`, `×` are all EML circuits (certified gadgets in
`Ladder`, `Compact`, `Transformer`).  Davis, Matiyasevich and Robinson (1976)
showed that the Riemann hypothesis is equivalent to the unsolvability of one
explicit Diophantine equation, so RH is one such identity; that polynomial is
not written out here.  The same device is why equality of EML trees is
undecidable (Richardson 1968): deciding these identities decides Π₁
arithmetic.  It also explains the probe problem of Exp 8: a false identity of
this shape fails only at integer points, a set of measure zero that random
probes miss almost surely. -/

namespace EML.ForAll

open Real

theorem sin_pi_mul_eq_zero_iff (x : ℝ) : Real.sin (π * x) = 0 ↔ ∃ n : ℤ, (n : ℝ) = x := by
  rw [Real.sin_eq_zero_iff]
  constructor
  · rintro ⟨n, hn⟩
    exact ⟨n, mul_left_cancel₀ Real.pi_ne_zero (by rw [← hn]; ring)⟩
  · rintro ⟨n, rfl⟩
    exact ⟨n, by ring⟩

/-- Integer quantifier as a real one. -/
theorem int_forall_iff_real {k : ℕ} (P : (Fin k → ℝ) → ℝ) :
    (∀ n : Fin k → ℤ, P (fun i => (n i : ℝ)) ≠ 0) ↔
      ∀ x : Fin k → ℝ, P x ^ 2 + ∑ i, Real.sin (π * x i) ^ 2 ≠ 0 := by
  constructor
  · intro h x hx
    have h1 : 0 ≤ ∑ i, Real.sin (π * x i) ^ 2 := Finset.sum_nonneg fun i _ => sq_nonneg _
    have h2 : 0 ≤ P x ^ 2 := sq_nonneg _
    have hS : ∑ i, Real.sin (π * x i) ^ 2 = 0 := by linarith
    have hP : P x = 0 := (pow_eq_zero_iff two_ne_zero).1 (by linarith)
    have hi : ∀ i, ∃ n : ℤ, (n : ℝ) = x i := fun i =>
      (sin_pi_mul_eq_zero_iff (x i)).1 ((pow_eq_zero_iff two_ne_zero).1
        ((Finset.sum_eq_zero_iff_of_nonneg (fun j _ => sq_nonneg _)).1 hS i (Finset.mem_univ _)))
    choose n hn using hi
    exact h n (by rw [show (fun i => (n i : ℝ)) = x from funext hn]; exact hP)
  · intro h n hn
    apply h (fun i => (n i : ℝ))
    rw [hn]
    simp only [ne_eq, OfNat.ofNat_ne_zero, not_false_eq_true, zero_pow, zero_add]
    exact Finset.sum_eq_zero fun i _ => by
      rw [show π * (n i : ℝ) = (n i : ℝ) * π by ring, Real.sin_int_mul_pi]; ring

/-- "Never zero" as an equation. -/
theorem ne_zero_iff_exp_log (z : ℂ) : z ≠ 0 ↔ Complex.exp (Complex.log z) = z := by
  constructor
  · exact Complex.exp_log
  · intro h hz
    rw [hz, Complex.log_zero, Complex.exp_zero] at h
    exact one_ne_zero h

/-- **A Π₁ sentence is one identity.** -/
theorem pi1_iff_identity {k : ℕ} (P : (Fin k → ℝ) → ℝ) :
    (∀ n : Fin k → ℤ, P (fun i => (n i : ℝ)) ≠ 0) ↔
      ∀ x : Fin k → ℝ,
        Complex.exp (Complex.log ((P x ^ 2 + ∑ i, Real.sin (π * x i) ^ 2 : ℝ) : ℂ)) =
          ((P x ^ 2 + ∑ i, Real.sin (π * x i) ^ 2 : ℝ) : ℂ) := by
  rw [int_forall_iff_real]
  refine forall_congr' fun x => ?_
  rw [← ne_zero_iff_exp_log, ne_eq, ne_eq, Complex.ofReal_eq_zero]

/-- An example: no integer squares to 2. -/
example : ∀ x : Fin 1 → ℝ,
    Complex.exp (Complex.log (((x 0 ^ 2 - 2) ^ 2 + ∑ i, Real.sin (π * x i) ^ 2 : ℝ) : ℂ)) =
      (((x 0 ^ 2 - 2) ^ 2 + ∑ i, Real.sin (π * x i) ^ 2 : ℝ) : ℂ) := by
  have := (pi1_iff_identity (k := 1) (fun x => x 0 ^ 2 - 2)).1
  apply this
  intro n hn
  simp only at hn
  have h' : (n 0) ^ 2 = 2 := by exact_mod_cast (show ((n 0 : ℝ)) ^ 2 = 2 by linarith)
  rcases (show n 0 ≤ -2 ∨ (-1 ≤ n 0 ∧ n 0 ≤ 1) ∨ 2 ≤ n 0 by omega) with h | h | h <;> nlinarith

#print axioms pi1_iff_identity

end EML.ForAll
