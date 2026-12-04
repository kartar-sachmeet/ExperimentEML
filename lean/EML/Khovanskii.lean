import EML.Basic
import Mathlib.Analysis.Calculus.LocalExtr.Rolle
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Basic
import Mathlib.Analysis.SpecialFunctions.ExpDeriv
import Mathlib.Data.Finset.Sort

/-! Constructive Rolle-Chain & Khovanskii Fewnomial Zero-Count Theorems (`eml/khovanskii.py`).

Formalizes the deductive core behind `eml/khovanskii.py`:
* `rolle_zero_count_step`: On any open interval `(a, b)`, if every finite subset of zeros of
  `deriv f` has cardinality `≤ k`, then every finite subset of zeros of `f` has cardinality `≤ k + 1`.
* `rolle_iterated_zero_bound`: Induction over `m` Rolle steps: if `deriv^[m] f` has no zeros on `(a, b)`,
  then `f` has at most `m` zeros on `(a, b)`, so verifying `f = 0` at `m + 1` distinct points
  forces `f` to vanish identically if non-vanishing elsewhere (contrapositive: `m + 1` zeros contradicts `≤ m`).
* `exp_linear_at_most_one_zero`: `x ↦ c₁ * exp (c₂ * x) + c₃` (`c₁ ≠ 0, c₂ ≠ 0`) has at most `1` zero on ℝ.
* `sin_infinite_zeros_barrier`: Formal witness of the Infinite-Zeros Barrier (`ERRATA.md` E-004):
  `Real.sin` has arbitrarily large finite zero sets on `ℝ`, so global few-point certification fails without
  domain restriction or complex unit-circle periodization.
-/
namespace EML.Khovanskii

open Real Set

/-- Explicit 1D Khovanskii-Gabrielov bound matching `eml/khovanskii.py::khovanskii_1d_zero_bound`. -/
def khovanskii1DBound (r alpha beta : ℕ) : ℕ :=
  if beta = 0 then 0
  else if r = 0 then beta
  else 2 ^ (r * (r - 1) / 2) * beta * (alpha + beta - 1) ^ r

theorem khovanskii1DBound_r1_alpha2_beta2 : khovanskii1DBound 1 2 2 = 6 := by
  decide

/-- Core Rolle zero-counting step on an open interval `(a, b)`.
If every finite zero-set of `deriv f` in `Ioo a b` has size `≤ k`, then every finite zero-set of `f`
in `Ioo a b` has size `≤ k + 1`. -/
theorem rolle_zero_count_step {a b : ℝ} {f : ℝ → ℝ} {k : ℕ}
    (hf : Differentiable ℝ f)
    (hderiv : ∀ t : Finset ℝ, (∀ x ∈ t, x ∈ Ioo a b ∧ deriv f x = 0) → t.card ≤ k)
    (s : Finset ℝ) (hs : ∀ x ∈ s, x ∈ Ioo a b ∧ f x = 0) :
    s.card ≤ k + 1 := by
  by_cases hle : s.card ≤ 1
  · omega
  have hge2 : 2 ≤ s.card := by omega
  let l : List ℝ := s.sort (· ≤ ·)
  have hlen : l.length = s.card := Finset.length_sort (· ≤ ·)
  have hsorted : l.Sorted (· < ·) := s.sort_sorted_lt
  have hmem : ∀ x, x ∈ l ↔ x ∈ s := fun x => Finset.mem_sort (· ≤ ·)
  let n : ℕ := s.card - 1
  have hn : n + 1 = s.card := by omega
  -- Between consecutive sorted roots l[i] < l[i+1], Rolle's theorem gives a root c i of deriv f
  have hpair : ∀ i : Fin n, ∃ c ∈ Ioo (l[i.1]'(by omega)) (l[i.1 + 1]'(by omega)), deriv f c = 0 := by
    intro i
    have hi1 : i.1 < l.length := by omega
    have hi2 : i.1 + 1 < l.length := by omega
    have hlt : l[i.1] < l[i.1 + 1] := hsorted.rel_get_of_lt (Fin.mk_lt_mk.mpr (Nat.lt_succ_self i.1))
    have hm1 : l[i.1] ∈ s := (hmem _).mp (List.getElem_mem hi1)
    have hm2 : l[i.1 + 1] ∈ s := (hmem _).mp (List.getElem_mem hi2)
    have hcont : ContinuousOn f (Icc l[i.1] l[i.1 + 1]) := hf.continuous.continuousOn
    have hfeq : f l[i.1] = f l[i.1 + 1] := by rw [(hs _ hm1).2, (hs _ hm2).2]
    exact exists_deriv_eq_zero hlt hcont hfeq
  choose c hc_ioo hc_zero using hpair
  let t : Finset ℝ := Finset.univ.image c
  have hc_inj : Function.Injective c := by
    intro i j hij
    rcases lt_trichotomy i j with hlt | rfl | hlt
    · have hci_lt : c i < l[i.1 + 1] := (hc_ioo i).2
      have hlj_lt : l[j.1] < c j := (hc_ioo j).1
      have hle_mid : l[i.1 + 1] ≤ l[j.1] := by
        have h1 : i.1 + 1 ≤ j.1 := hlt
        rcases eq_or_lt_of_le h1 with heq | hlt2
        · simp [heq]
        · exact (hsorted.rel_get_of_lt (Fin.mk_lt_mk.mpr hlt2)).le
      linarith
    · rfl
    · have hcj_lt : c j < l[j.1 + 1] := (hc_ioo j).2
      have hli_lt : l[i.1] < c i := (hc_ioo i).1
      have hle_mid : l[j.1 + 1] ≤ l[i.1] := by
        have h1 : j.1 + 1 ≤ i.1 := hlt
        rcases eq_or_lt_of_le h1 with heq | hlt2
        · simp [heq]
        · exact (hsorted.rel_get_of_lt (Fin.mk_lt_mk.mpr hlt2)).le
      linarith
  have ht_card : t.card = n := by
    rw [Finset.card_image_of_injective _ hc_inj, Finset.card_fin]
  have ht_sub : ∀ x ∈ t, x ∈ Ioo a b ∧ deriv f x = 0 := by
    intro x hx
    rcases Finset.mem_image.mp hx with ⟨i, _, rfl⟩
    have hi1 : i.1 < l.length := by omega
    have hi2 : i.1 + 1 < l.length := by omega
    have hm1 := (hs _ ((hmem _).mp (List.getElem_mem hi1))).1
    have hm2 := (hs _ ((hmem _).mp (List.getElem_mem hi2))).1
    refine ⟨⟨lt_trans hm1.1 (hc_ioo i).1, lt_trans (hc_ioo i).2 hm2.2⟩, hc_zero i⟩
  have htk : t.card ≤ k := hderiv t ht_sub
  omega

/-- Iterated Rolle bound: if `deriv^[m] f` has no zeros on `(a, b)`, then `f` has at most `m` zeros on `(a, b)`. -/
theorem rolle_iterated_zero_bound {a b : ℝ} :
    ∀ (m : ℕ) (f : ℝ → ℝ),
      (∀ j < m, Differentiable ℝ (deriv^[j] f)) →
      (∀ x ∈ Ioo a b, deriv^[m] f x ≠ 0) →
      ∀ s : Finset ℝ, (∀ x ∈ s, x ∈ Ioo a b ∧ f x = 0) → s.card ≤ m := by
  intro m
  induction m with
  | zero =>
    intro f _ hno s hs
    by_contra hpos
    have hne : s.Nonempty := Finset.card_pos.mp (by omega)
    rcases hne with ⟨x, hx⟩
    exact hno x (hs x hx).1 (hs x hx).2
  | succ m ih =>
    intro f hdiff hno s hs
    apply rolle_zero_count_step (hdiff 0 (Nat.zero_lt_succ m)) _ s hs
    intro t ht
    refine ih (deriv f) (fun j hj => ?_) (fun x hx => ?_) t ht
    · simpa [Function.iterate_succ_apply] using hdiff (j + 1) (Nat.succ_lt_succ hj)
    · simpa [Function.iterate_succ_apply] using hno x hx

/-- Integrating-factor root preservation (Pfaffian reduction step): multiplying by `exp (g x)`
does not change the zero set. -/
theorem pfaffian_exp_factor_roots (f g : ℝ → ℝ) (x : ℝ) :
    f x * Real.exp (g x) = 0 ↔ f x = 0 := by
  simp [Real.exp_ne_zero]

/-- Elementary Pfaffian zero bound: `c₁ * exp (c₂ * x) + c₃` (`c₁ ≠ 0, c₂ ≠ 0`) has at most `1` zero on `(a, b)`. -/
theorem exp_linear_at_most_one_zero {a b c₁ c₂ c₃ : ℝ} (hc1 : c₁ ≠ 0) (hc2 : c₂ ≠ 0)
    (s : Finset ℝ) (hs : ∀ x ∈ s, x ∈ Ioo a b ∧ c₁ * Real.exp (c₂ * x) + c₃ = 0) :
    s.card ≤ 1 := by
  let f : ℝ → ℝ := fun x => c₁ * Real.exp (c₂ * x) + c₃
  have hdiff : Differentiable ℝ f :=
    ((differentiable_id.const_mul c₂).exp.const_mul c₁).add (differentiable_const c₃)
  have hderiv_eq : ∀ x, deriv f x = c₁ * c₂ * Real.exp (c₂ * x) := by
    intro x
    have hd : HasDerivAt f (c₁ * (Real.exp (c₂ * x) * c₂)) x := by
      have h1 : HasDerivAt (fun t => c₂ * t) c₂ x := by simpa using (hasDerivAt_id x).const_mul c₂
      have h2 := (h1.exp.const_mul c₁).add_const c₃
      exact h2
    rw [hd.deriv]
    ring
  apply rolle_zero_count_step hdiff _ s hs
  intro t ht
  by_contra hpos
  rcases Finset.card_pos.mp (by omega : 0 < t.card) with ⟨x, hx⟩
  have hz : deriv f x = 0 := (ht x hx).2
  rw [hderiv_eq] at hz
  exact mul_ne_zero (mul_ne_zero hc1 hc2) (Real.exp_ne_zero _) hz

/-- Formal witness of the Infinite-Zeros Barrier (`ERRATA.md` E-004):
`Real.sin` has arbitrarily large finite zero sets on `ℝ`, so global fewnomial zero-counting
without domain restriction cannot certify periodic trigonometric identities. -/
theorem sin_infinite_zeros_barrier (N : ℕ) :
    ∃ s : Finset ℝ, s.card = N ∧ ∀ x ∈ s, Real.sin x = 0 := by
  let f : ℕ → ℝ := fun k => (k : ℝ) * Real.pi
  have hinj : Function.Injective f := by
    intro i j hij
    have : (i : ℝ) = (j : ℝ) := mul_right_cancel₀ Real.pi_ne_zero hij
    exact Nat.cast_injective this
  refine ⟨(Finset.range N).image f, ?_, ?_⟩
  · rw [Finset.card_image_of_injective _ hinj, Finset.card_range]
  · intro x hx
    rcases Finset.mem_image.mp hx with ⟨k, _, rfl⟩
    exact Real.sin_nat_mul_pi k

#print axioms rolle_zero_count_step
#print axioms rolle_iterated_zero_bound
#print axioms exp_linear_at_most_one_zero
#print axioms sin_infinite_zeros_barrier

end EML.Khovanskii
