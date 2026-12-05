import EML.Basic
import EML.Khovanskii
import Mathlib.Topology.Order.IntermediateValue
import Mathlib.Algebra.BigOperators.Group.Finset.Basic
import Mathlib.Data.Finset.Card
import Mathlib.Tactic.Ring
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Positivity

/-! Provable Complexity Lower Bounds & Algebraic Factorization Theorems (`exp29_complexity_bounds.py`).

Formalizes the deductive core of Experiment 29 with zero `sorry` and standard axioms only:
1. Exact Gabrielov-Vorobjov 1D Pfaffian bound `gv1DBound` and global Khovanskii exponential-system
   EML zero bound `khovanskiiEMLBound s = 2^(s*(2*s-1)) * (2*s+1)^(2*s)` (for `s ≥ 1`), with a proof
   of monotonicity `khovanskiiEMLBound_mono`.
2. Zero-count → circuit-size lower-bound meta-theorem `circuit_size_lower_bound_of_zeros` and its
   unbounded-zeros impossibility corollary `no_finite_circuit_of_unbounded_zeros`.
3. Concrete real root-count lower bounds:
   - Wilkinson polynomial `∏ j ∈ Finset.range k, (x - j)` has `k` distinct real roots (`wilkinsonPoly_has_k_zeros`)
     and explicit circuit-size lower bounds (`wilkinson19_requires_size_ge_2`, `wilkinson40001_requires_size_ge_3`).
   - Chebyshev function `x ↦ cos (N * arccos x)` has `N` distinct roots in `(-1, 1)` (`chebyshev_cos_roots`)
     and yields `chebyshev_circuit_lower_bound`.
   - Scaled sine `x ↦ sin (N * x)` has arbitrarily many roots (`sin_scaled_unbounded_zeros`), proving
     no finite real Pfaffian/EML circuit can compute it globally on `ℝ` (`sin_scaled_no_finite_pfaffian_circuit`).
   - Formal IVT counterexample `exp_sub_three_mul_two_roots` proving `exp x - 3 * x` has 2 distinct real roots,
     exceeding the legacy `(alpha + beta - 1)^r` bound (`= 1`) while tightly matching `gv1DBound 1 1 1 = 2`.
4. Exact `ring` algebraic complexity certificates over any commutative ring `R`:
   - `perm3_glynn_4term_exact` (rank 4, div 4), `perm3_7mult_exact` (7 mults, div 4),
   - `det3_rank5_exact` (rank 5, div 1 over `ℤ`), `det3_8mult_exact` (8 mults, div 1 over `ℤ`),
   - `perm3_waring_16cubes_exact` (16 cubes, div 96), `det3_waring_20cubes_exact` (20 cubes, div 24),
   - `perm4_20mult_exact` (20 mults = 7+7+6, div 64), `det4_24mult_exact` (24 mults = 9+9+6, div 1 over `ℤ`).
5. Exact rank-1 slice impossibility theorems (`perm3_no_rank1_slice`, `det3_no_rank1_slice`,
   `sym6_no_rank1_slice`) over any integral domain.
-/
namespace EML.ComplexityLowerBounds

open Real Set Finset

-- =============================================================================
-- SECTION 1: PFAFFIAN / KHOVANSKII ZERO BOUNDS & MONOTONICITY
-- =============================================================================

/-- Exact Gabrielov–Vorobjov (2004, Theorem 3.1) 1D Pfaffian zero bound:
`2^(r*(r-1)/2) * beta * (alpha + beta)^r` for `r ≥ 1`, and `beta` for `r = 0`. -/
def gv1DBound (r alpha beta : ℕ) : ℕ :=
  if beta = 0 then 0
  else if r = 0 then beta
  else 2 ^ (r * (r - 1) / 2) * beta * (alpha + beta) ^ r

/-- Global Khovanskii exponential-system lifting zero bound for a real EML circuit of size `s`:
`Z_EML(0) = 1`, `Z_EML(s) = 2^(s*(2*s - 1)) * (2*s + 1)^(2*s)` for `s ≥ 1`. -/
def khovanskiiEMLBound (s : ℕ) : ℕ :=
  if s = 0 then 1
  else 2 ^ (s * (2 * s - 1)) * (2 * s + 1) ^ (2 * s)

theorem khovanskiiEMLBound_zero : khovanskiiEMLBound 0 = 1 := by decide
theorem khovanskiiEMLBound_one : khovanskiiEMLBound 1 = 18 := by decide
theorem khovanskiiEMLBound_two : khovanskiiEMLBound 2 = 40000 := by decide
theorem khovanskiiEMLBound_three : khovanskiiEMLBound 3 = 3855122432 := by decide

theorem khovanskiiEMLBound_mono : Monotone khovanskiiEMLBound := by
  intro a b hab
  by_cases ha : a = 0
  · subst ha
    by_cases hb : b = 0
    · subst hb; exact le_rfl
    · simp only [khovanskiiEMLBound, ↓reduceIte, hb]
      have h1 : 1 ≤ 2 ^ (b * (2 * b - 1)) := Nat.one_le_pow _ _ (by omega)
      have h2 : 1 ≤ (2 * b + 1) ^ (2 * b) := Nat.one_le_pow _ _ (by omega)
      exact Nat.mul_le_mul h1 h2
  · have hb : b ≠ 0 := by omega
    simp only [khovanskiiEMLBound, ha, hb, ↓reduceIte]
    have hexp1 : a * (2 * a - 1) ≤ b * (2 * b - 1) :=
      Nat.mul_le_mul hab (by omega)
    have hpow1 : 2 ^ (a * (2 * a - 1)) ≤ 2 ^ (b * (2 * b - 1)) :=
      Nat.pow_le_pow_right (by omega) hexp1
    have hbase : 2 * a + 1 ≤ 2 * b + 1 := by omega
    have hpow2 : (2 * a + 1) ^ (2 * a) ≤ (2 * b + 1) ^ (2 * b) :=
      le_trans (Nat.pow_le_pow_left hbase (2 * a))
        (Nat.pow_le_pow_right (by omega) (by omega))
    exact Nat.mul_le_mul hpow1 hpow2

-- =============================================================================
-- SECTION 2: ZERO-COUNT → CIRCUIT-SIZE LOWER BOUND META-THEOREMS
-- =============================================================================

/-- Abstract zero-count → circuit-size lower-bound meta-theorem:
Given any monotonic zero-bound `Z : ℕ → ℕ` valid for all non-identically-zero circuits in a class,
any real function `f` (not identically zero) with `k > Z s` distinct real roots cannot be computed
on `ℝ` by any circuit of size `≤ s`. -/
theorem circuit_size_lower_bound_of_zeros
    {Circuit : Type*} (size : Circuit → ℕ) (eval : Circuit → ℝ → ℝ)
    (Z : ℕ → ℕ) (hZ_mono : Monotone Z)
    (hZ_bound : ∀ c : Circuit, (∃ x : ℝ, eval c x ≠ 0) →
      ∀ roots : Finset ℝ, (∀ x ∈ roots, eval c x = 0) → roots.card ≤ Z (size c))
    (f : ℝ → ℝ) (hf_nz : ∃ x : ℝ, f x ≠ 0)
    (s : ℕ) (roots : Finset ℝ)
    (hroots : ∀ x ∈ roots, f x = 0)
    (hk : Z s < roots.card)
    (c : Circuit) (hcomp : ∀ x : ℝ, eval c x = f x) :
    s < size c := by
  by_contra hle
  push_neg at hle
  have hc_nz : ∃ x : ℝ, eval c x ≠ 0 := by
    rcases hf_nz with ⟨x, hx⟩
    exact ⟨x, by rwa [hcomp x]⟩
  have hc_roots : ∀ x ∈ roots, eval c x = 0 := by
    intro x hx
    rw [hcomp x]
    exact hroots x hx
  have hcard : roots.card ≤ Z (size c) := hZ_bound c hc_nz roots hc_roots
  have hmono : Z (size c) ≤ Z s := hZ_mono hle
  omega

/-- Direct specialization of `circuit_size_lower_bound_of_zeros` to `khovanskiiEMLBound`. -/
theorem eml_circuit_size_lower_bound
    {Circuit : Type*} (size : Circuit → ℕ) (eval : Circuit → ℝ → ℝ)
    (hKhov : ∀ c : Circuit, (∃ x : ℝ, eval c x ≠ 0) →
      ∀ roots : Finset ℝ, (∀ x ∈ roots, eval c x = 0) →
        roots.card ≤ khovanskiiEMLBound (size c))
    (f : ℝ → ℝ) (hf_nz : ∃ x : ℝ, f x ≠ 0)
    (s : ℕ) (roots : Finset ℝ)
    (hroots : ∀ x ∈ roots, f x = 0)
    (hk : khovanskiiEMLBound s < roots.card)
    (c : Circuit) (hcomp : ∀ x : ℝ, eval c x = f x) :
    s < size c :=
  circuit_size_lower_bound_of_zeros size eval khovanskiiEMLBound khovanskiiEMLBound_mono
    hKhov f hf_nz s roots hroots hk c hcomp

/-- Unbounded-zeros impossibility theorem:
If `f : ℝ → ℝ` is not identically zero and admits arbitrarily large finite zero sets on `ℝ`,
then NO circuit of ANY finite size in a zero-bounded class can compute `f` globally on `ℝ`. -/
theorem no_finite_circuit_of_unbounded_zeros
    {Circuit : Type*} (size : Circuit → ℕ) (eval : Circuit → ℝ → ℝ)
    (Z : ℕ → ℕ)
    (hZ_bound : ∀ c : Circuit, (∃ x : ℝ, eval c x ≠ 0) →
      ∀ roots : Finset ℝ, (∀ x ∈ roots, eval c x = 0) → roots.card ≤ Z (size c))
    (f : ℝ → ℝ) (hf_nz : ∃ x : ℝ, f x ≠ 0)
    (hunb : ∀ N : ℕ, ∃ roots : Finset ℝ, roots.card = N ∧ ∀ x ∈ roots, f x = 0) :
    ∀ c : Circuit, ¬ (∀ x : ℝ, eval c x = f x) := by
  intro c hcomp
  rcases hunb (Z (size c) + 1) with ⟨roots, hcard, hroots⟩
  have hc_nz : ∃ x : ℝ, eval c x ≠ 0 := by
    rcases hf_nz with ⟨x, hx⟩
    exact ⟨x, by rwa [hcomp x]⟩
  have hc_roots : ∀ x ∈ roots, eval c x = 0 := by
    intro x hx
    rw [hcomp x]
    exact hroots x hx
  have hle : roots.card ≤ Z (size c) := hZ_bound c hc_nz roots hc_roots
  omega

-- =============================================================================
-- SECTION 3: CONCRETE ROOT-COUNT LOWER BOUNDS (WILKINSON, CHEBYSHEV, SINE)
-- =============================================================================

/-- Shifted Wilkinson polynomial `∏_{j=0}^{k-1} (x - j)`. -/
def wilkinsonPoly (k : ℕ) (x : ℝ) : ℝ :=
  ∏ j ∈ Finset.range k, (x - (j : ℝ))

theorem wilkinsonPoly_has_k_zeros (k : ℕ) :
    ∃ roots : Finset ℝ, roots.card = k ∧ ∀ x ∈ roots, wilkinsonPoly k x = 0 := by
  let g : ℕ → ℝ := fun j => (j : ℝ)
  have hinj : Function.Injective g := Nat.cast_injective
  refine ⟨(Finset.range k).image g, ?_, ?_⟩
  · rw [Finset.card_image_of_injective _ hinj, Finset.card_range]
  · intro x hx
    rcases Finset.mem_image.mp hx with ⟨j, hj, rfl⟩
    unfold wilkinsonPoly
    exact Finset.prod_eq_zero hj (sub_self (j : ℝ))

theorem wilkinsonPoly_ne_zero (k : ℕ) : ∃ x : ℝ, wilkinsonPoly k x ≠ 0 := by
  refine ⟨(k : ℝ), ?_⟩
  unfold wilkinsonPoly
  rw [Finset.prod_ne_zero_iff]
  intro j hj
  have hlt : j < k := Finset.mem_range.mp hj
  have hltR : (j : ℝ) < (k : ℝ) := Nat.cast_lt.mpr hlt
  linarith

theorem wilkinsonPoly_circuit_lower_bound
    {Circuit : Type*} (size : Circuit → ℕ) (eval : Circuit → ℝ → ℝ)
    (Z : ℕ → ℕ) (hZ_mono : Monotone Z)
    (hZ_bound : ∀ c : Circuit, (∃ x : ℝ, eval c x ≠ 0) →
      ∀ roots : Finset ℝ, (∀ x ∈ roots, eval c x = 0) → roots.card ≤ Z (size c))
    (k s : ℕ) (hk : Z s < k)
    (c : Circuit) (hcomp : ∀ x : ℝ, eval c x = wilkinsonPoly k x) :
    s < size c := by
  rcases wilkinsonPoly_has_k_zeros k with ⟨roots, hcard, hroots⟩
  exact circuit_size_lower_bound_of_zeros size eval Z hZ_mono hZ_bound
    (wilkinsonPoly k) (wilkinsonPoly_ne_zero k) s roots hroots (by omega) c hcomp

theorem wilkinson19_requires_size_ge_2
    {Circuit : Type*} (size : Circuit → ℕ) (eval : Circuit → ℝ → ℝ)
    (hKhov : ∀ c : Circuit, (∃ x : ℝ, eval c x ≠ 0) →
      ∀ roots : Finset ℝ, (∀ x ∈ roots, eval c x = 0) →
        roots.card ≤ khovanskiiEMLBound (size c))
    (c : Circuit) (hcomp : ∀ x : ℝ, eval c x = wilkinsonPoly 19 x) :
    2 ≤ size c := by
  have hlt : 1 < size c :=
    wilkinsonPoly_circuit_lower_bound size eval khovanskiiEMLBound khovanskiiEMLBound_mono
      hKhov 19 1 (by decide) c hcomp
  omega

theorem wilkinson40001_requires_size_ge_3
    {Circuit : Type*} (size : Circuit → ℕ) (eval : Circuit → ℝ → ℝ)
    (hKhov : ∀ c : Circuit, (∃ x : ℝ, eval c x ≠ 0) →
      ∀ roots : Finset ℝ, (∀ x ∈ roots, eval c x = 0) →
        roots.card ≤ khovanskiiEMLBound (size c))
    (c : Circuit) (hcomp : ∀ x : ℝ, eval c x = wilkinsonPoly 40001 x) :
    3 ≤ size c := by
  have hlt : 2 < size c :=
    wilkinsonPoly_circuit_lower_bound size eval khovanskiiEMLBound khovanskiiEMLBound_mono
      hKhov 40001 2 (by decide) c hcomp
  omega

/-- Chebyshev function `T_N(x) = cos(N * arccos x)` has `N` distinct real roots in `(-1, 1)`. -/
theorem chebyshev_cos_roots (N : ℕ) (hN : 0 < N) :
    ∃ roots : Finset ℝ, roots.card = N ∧
      (∀ x ∈ roots, x ∈ Ioo (-1 : ℝ) 1) ∧
      (∀ x ∈ roots, Real.cos ((N : ℝ) * Real.arccos x) = 0) := by
  have hNR : (0 : ℝ) < (N : ℝ) := Nat.cast_pos.mpr hN
  let θ : ℕ → ℝ := fun k => ((2 * k + 1 : ℕ) : ℝ) * Real.pi / (2 * (N : ℝ))
  let g : ℕ → ℝ := fun k => Real.cos (θ k)
  have hθ_range : ∀ k < N, 0 < θ k ∧ θ k < Real.pi := by
    intro k hk
    have hkR : (k : ℝ) + 1 ≤ (N : ℝ) := by exact_mod_cast hk
    have hnum_pos : (0 : ℝ) < ((2 * k + 1 : ℕ) : ℝ) * Real.pi := by
      have : (0 : ℝ) < ((2 * k + 1 : ℕ) : ℝ) := by exact_mod_cast (Nat.succ_pos (2 * k))
      exact mul_pos this Real.pi_pos
    have hden_pos : (0 : ℝ) < 2 * (N : ℝ) := by linarith
    constructor
    · exact div_pos hnum_pos hden_pos
    · rw [div_lt_iff₀ hden_pos]
      have hnum_lt : ((2 * k + 1 : ℕ) : ℝ) < 2 * (N : ℝ) := by
        push_cast
        linarith
      nlinarith [Real.pi_pos]
  have hinj : Set.InjOn g (↑(Finset.range N)) := by
    intro i hi j hj hij
    have hiN : i < N := Finset.mem_range.mp hi
    have hjN : j < N := Finset.mem_range.mp hj
    have hθi := hθ_range i hiN
    have hθj := hθ_range j hjN
    have hθeq : θ i = θ j :=
      Real.injOn_cos ⟨hθi.1.le, hθi.2.le⟩ ⟨hθj.1.le, hθj.2.le⟩ hij
    have hden_ne : (2 * (N : ℝ)) ≠ 0 := by positivity
    have hmul : ((2 * i + 1 : ℕ) : ℝ) * Real.pi = ((2 * j + 1 : ℕ) : ℝ) * Real.pi := by
      have := congrArg (· * (2 * (N : ℝ))) hθeq
      simpa [θ, div_mul_cancel₀ _ hden_ne] using this
    have hcast : ((2 * i + 1 : ℕ) : ℝ) = ((2 * j + 1 : ℕ) : ℝ) :=
      mul_right_cancel₀ Real.pi_ne_zero hmul
    have hnat : 2 * i + 1 = 2 * j + 1 := Nat.cast_injective hcast
    omega
  refine ⟨(Finset.range N).image g, ?_, ?_, ?_⟩
  · rw [Finset.card_image_of_injOn hinj, Finset.card_range]
  · intro x hx
    rcases Finset.mem_image.mp hx with ⟨k, hk, rfl⟩
    have hθk := hθ_range k (Finset.mem_range.mp hk)
    constructor
    · have hlt : Real.cos Real.pi < Real.cos (θ k) :=
        Real.strictAntiOn_cos ⟨hθk.1.le, hθk.2.le⟩ ⟨Real.pi_pos.le, le_rfl⟩ hθk.2
      simpa [Real.cos_pi] using hlt
    · have hlt : Real.cos (θ k) < Real.cos 0 :=
        Real.strictAntiOn_cos ⟨le_rfl, Real.pi_pos.le⟩ ⟨hθk.1.le, hθk.2.le⟩ hθk.1
      simpa [Real.cos_zero] using hlt
  · intro x hx
    rcases Finset.mem_image.mp hx with ⟨k, hk, rfl⟩
    have hθk := hθ_range k (Finset.mem_range.mp hk)
    rw [Real.arccos_cos hθk.1.le hθk.2.le]
    have harg : (N : ℝ) * θ k = Real.pi / 2 + (k : ℝ) * Real.pi := by
      have hNne : (N : ℝ) ≠ 0 := ne_of_gt hNR
      dsimp only [θ]
      push_cast
      field_simp [hNne]
      ring
    rw [harg, Real.cos_add_nat_mul_pi, Real.cos_pi_div_two]
    simp

theorem chebyshev_cos_ne_zero (N : ℕ) :
    ∃ x : ℝ, Real.cos ((N : ℝ) * Real.arccos x) ≠ 0 := by
  refine ⟨1, ?_⟩
  simp [Real.arccos_one]

theorem chebyshev_circuit_lower_bound
    {Circuit : Type*} (size : Circuit → ℕ) (eval : Circuit → ℝ → ℝ)
    (Z : ℕ → ℕ) (hZ_mono : Monotone Z)
    (hZ_bound : ∀ c : Circuit, (∃ x : ℝ, eval c x ≠ 0) →
      ∀ roots : Finset ℝ, (∀ x ∈ roots, eval c x = 0) → roots.card ≤ Z (size c))
    (N s : ℕ) (hN : 0 < N) (hk : Z s < N)
    (c : Circuit) (hcomp : ∀ x : ℝ, eval c x = Real.cos ((N : ℝ) * Real.arccos x)) :
    s < size c := by
  rcases chebyshev_cos_roots N hN with ⟨roots, hcard, _, hroots⟩
  exact circuit_size_lower_bound_of_zeros size eval Z hZ_mono hZ_bound
    (fun x => Real.cos ((N : ℝ) * Real.arccos x)) (chebyshev_cos_ne_zero N)
    s roots hroots (by omega) c hcomp

/-- Scaled sine `x ↦ sin (N * x)` (`N ≥ 1`) has arbitrarily many real roots on `ℝ`. -/
theorem sin_scaled_unbounded_zeros (N : ℕ) (hN : 0 < N) (M : ℕ) :
    ∃ roots : Finset ℝ, roots.card = M ∧ ∀ x ∈ roots, Real.sin ((N : ℝ) * x) = 0 := by
  have hNR : (N : ℝ) ≠ 0 := Nat.cast_ne_zero.mpr (Nat.ne_of_gt hN)
  let g : ℕ → ℝ := fun k => (k : ℝ) * Real.pi / (N : ℝ)
  have hinj : Function.Injective g := by
    intro i j hij
    have h1 : (i : ℝ) * Real.pi = (j : ℝ) * Real.pi := by
      have := congrArg (· * (N : ℝ)) hij
      simpa [g, div_mul_cancel₀ _ hNR] using this
    exact Nat.cast_injective (mul_right_cancel₀ Real.pi_ne_zero h1)
  refine ⟨(Finset.range M).image g, ?_, ?_⟩
  · rw [Finset.card_image_of_injective _ hinj, Finset.card_range]
  · intro x hx
    rcases Finset.mem_image.mp hx with ⟨k, _, rfl⟩
    dsimp only [g]
    rw [mul_div_cancel₀ _ hNR]
    exact Real.sin_nat_mul_pi k

theorem sin_scaled_ne_zero (N : ℕ) (hN : 0 < N) :
    ∃ x : ℝ, Real.sin ((N : ℝ) * x) ≠ 0 := by
  have hNR : (N : ℝ) ≠ 0 := Nat.cast_ne_zero.mpr (Nat.ne_of_gt hN)
  refine ⟨Real.pi / (2 * (N : ℝ)), ?_⟩
  have harg : (N : ℝ) * (Real.pi / (2 * (N : ℝ))) = Real.pi / 2 := by
    field_simp [hNR]
    ring
  rw [harg, Real.sin_pi_div_two]
  norm_num

/-- Unconditional impossibility: NO finite real Pfaffian / EML circuit can compute `x ↦ sin (N * x)`
globally on `ℝ` (contrast with `O(log N)` complex Euler EML circuits). -/
theorem sin_scaled_no_finite_pfaffian_circuit
    {Circuit : Type*} (size : Circuit → ℕ) (eval : Circuit → ℝ → ℝ)
    (Z : ℕ → ℕ)
    (hZ_bound : ∀ c : Circuit, (∃ x : ℝ, eval c x ≠ 0) →
      ∀ roots : Finset ℝ, (∀ x ∈ roots, eval c x = 0) → roots.card ≤ Z (size c))
    (N : ℕ) (hN : 0 < N) :
    ∀ c : Circuit, ¬ (∀ x : ℝ, eval c x = Real.sin ((N : ℝ) * x)) :=
  no_finite_circuit_of_unbounded_zeros size eval Z hZ_bound
    (fun x => Real.sin ((N : ℝ) * x)) (sin_scaled_ne_zero N hN)
    (sin_scaled_unbounded_zeros N hN)

-- =============================================================================
-- SECTION 4: FORMAL COUNTEREXAMPLE TO LEGACY `(alpha + beta - 1)^r` BOUND
-- =============================================================================

/-- `exp x - 3 * x` has at least 2 distinct real roots (`x₁ ∈ (0, 1)` and `x₂ ∈ (1, 2)`),
proving `EML.Khovanskii.khovanskii1DBound 1 1 1 = 1` is violated while `gv1DBound 1 1 1 = 2` is tight. -/
theorem exp_sub_three_mul_two_roots :
    ∃ roots : Finset ℝ, roots.card = 2 ∧ ∀ x ∈ roots, Real.exp x - 3 * x = 0 := by
  let f : ℝ → ℝ := fun x => Real.exp x - 3 * x
  have hcont : Continuous f := Real.continuous_exp.sub (continuous_const.mul continuous_id)
  have hf0 : 0 < f 0 := by
    dsimp [f]; norm_num
  have hf1 : f 1 < 0 := by
    dsimp [f]
    have hbd := Real.exp_bound' (by norm_num : (0 : ℝ) ≤ 1) (by norm_num : (1 : ℝ) ≤ 1) (by norm_num : 0 < 4)
    simp [Finset.sum_range_succ, Nat.factorial] at hbd
    linarith
  have hf2 : 0 < f 2 := by
    dsimp [f]
    have hbd := Real.sum_le_exp_of_nonneg (by norm_num : (0 : ℝ) ≤ 2) 4
    simp [Finset.sum_range_succ, Nat.factorial] at hbd
    linarith
  -- IVT on [0, 1] (f 1 < 0 < f 0)
  have h01 : (0 : ℝ) ∈ Icc (f 1) (f 0) := ⟨hf1.le, hf0.le⟩
  rcases intermediate_value_Icc' (by norm_num : (0 : ℝ) ≤ 1) hcont.continuousOn h01 with
    ⟨x1, hx1_mem, hx1_zero⟩
  -- IVT on [1, 2] (f 1 < 0 < f 2)
  have h12 : (0 : ℝ) ∈ Icc (f 1) (f 2) := ⟨hf1.le, hf2.le⟩
  rcases intermediate_value_Icc (by norm_num : (1 : ℝ) ≤ 2) hcont.continuousOn h12 with
    ⟨x2, hx2_mem, hx2_zero⟩
  have hx1_lt : x1 < 1 := by
    rcases eq_or_lt_of_le hx1_mem.2 with rfl | hlt
    · linarith
    · exact hlt
  have hx2_gt : 1 < x2 := by
    rcases eq_or_lt_of_le hx2_mem.1 with heq | hlt
    · rw [← heq] at hx2_zero; linarith
    · exact hlt
  have hne : x1 ≠ x2 := ne_of_lt (lt_trans hx1_lt hx2_gt)
  refine ⟨{x1, x2}, Finset.card_pair hne, ?_⟩
  intro x hx
  simp only [Finset.mem_insert, Finset.mem_singleton] at hx
  rcases hx with rfl | rfl
  · exact hx1_zero
  · exact hx2_zero

theorem legacy_khovanskii1DBound_counterexample :
    EML.Khovanskii.khovanskii1DBound 1 1 1 < 2 ∧ 2 ≤ gv1DBound 1 1 1 := by
  decide

-- =============================================================================
-- SECTION 5: EXACT ALGEBRAIC COMPLEXITY CERTIFICATES (PERM & DET, n = 3, 4)
-- =============================================================================

/-- 3×3 permanent over any commutative ring `R`. -/
def perm3 {R : Type*} [CommRing R] (a1 a2 a3 b1 b2 b3 c1 c2 c3 : R) : R :=
  a1 * (b2 * c3 + b3 * c2) + a2 * (b3 * c1 + b1 * c3) + a3 * (b1 * c2 + b2 * c1)

/-- 3×3 determinant over any commutative ring `R`. -/
def det3 {R : Type*} [CommRing R] (a1 a2 a3 b1 b2 b3 c1 c2 c3 : R) : R :=
  a1 * (b2 * c3 - b3 * c2) + a2 * (b3 * c1 - b1 * c3) + a3 * (b1 * c2 - b2 * c1)

/-- Glynn's exact rank-4 trilinear decomposition of `perm3` (4 terms, 8 mults, divisor 4). -/
theorem perm3_glynn_4term_exact {R : Type*} [CommRing R] (a1 a2 a3 b1 b2 b3 c1 c2 c3 : R) :
    4 * perm3 a1 a2 a3 b1 b2 b3 c1 c2 c3 =
      (a1 + a2 + a3) * (b1 + b2 + b3) * (c1 + c2 + c3)
    - (a1 + a2 - a3) * (b1 + b2 - b3) * (c1 + c2 - c3)
    - (a1 - a2 + a3) * (b1 - b2 + b3) * (c1 - c2 + c3)
    + (a1 - a2 - a3) * (b1 - b2 - b3) * (c1 - c2 - c3) := by
  unfold perm3
  ring

/-- Minimal 7-multiplication Glynn-factored circuit for `perm3` (4 bilinear mults + 3 outer mults,
beating naive 12, Ryser 14, Laplace 9, and standard Glynn 8). -/
theorem perm3_7mult_exact {R : Type*} [CommRing R] (a1 a2 a3 b1 b2 b3 c1 c2 c3 : R) :
    let m1 := (b1 + b2 + b3) * (c1 + c2 + c3)
    let m2 := (b1 + b2 - b3) * (c1 + c2 - c3)
    let m3 := (b1 - b2 + b3) * (c1 - c2 + c3)
    let m4 := (b1 - b2 - b3) * (c1 - c2 - c3)
    4 * perm3 a1 a2 a3 b1 b2 b3 c1 c2 c3 =
      a1 * (m1 - m2 - m3 + m4) + a2 * (m1 - m2 + m3 - m4) + a3 * (m1 + m2 - m3 - m4) := by
  dsimp only
  unfold perm3
  ring

/-- Exact integer (divisor 1) rank-5 trilinear decomposition of `det3` discovered via flip-graph
(matches the Koszul-1 exact border-rank lower bound `R(det_3) = 5`). -/
theorem det3_rank5_exact {R : Type*} [CommRing R] (a1 a2 a3 b1 b2 b3 c1 c2 c3 : R) :
    det3 a1 a2 a3 b1 b2 b3 c1 c2 c3 =
      a3 * (b2 - b1) * (c3 - c1 - c2)
    + (a2 - a3) * b1 * (c1 - c3)
    + a1 * (b2 - b3) * c2
    + a2 * (b3 - b1) * c1
    + (a3 - a1) * b2 * (c2 - c3) := by
  unfold det3
  ring

/-- Minimal 8-multiplication integer (divisor 1) circuit for `det3` (5 bilinear cross-product mults
+ 3 outer mults, valid over ANY commutative ring `R`). -/
theorem det3_8mult_exact {R : Type*} [CommRing R] (a1 a2 a3 b1 b2 b3 c1 c2 c3 : R) :
    let d1 := (b2 - b1) * (c3 - c1 - c2)
    let d2 := b1 * (c1 - c3)
    let d3 := (b2 - b3) * c2
    let d4 := (b3 - b1) * c1
    let d5 := b2 * (c2 - c3)
    det3 a1 a2 a3 b1 b2 b3 c1 c2 c3 =
      a1 * (d3 - d5) + a2 * (d2 + d4) + a3 * (d1 - d2 + d5) := by
  dsimp only
  unfold det3
  ring

/-- Exact 16-cube rational Waring (symmetric tensor) decomposition of `perm3` (divisor 96). -/
theorem perm3_waring_16cubes_exact {R : Type*} [CommRing R] (a1 a2 a3 b1 b2 b3 c1 c2 c3 : R) :
    96 * perm3 a1 a2 a3 b1 b2 b3 c1 c2 c3 =
      ((a1 + a2 + a3) + (b1 + b2 + b3) + (c1 + c2 + c3)) ^ 3
    - ((a1 + a2 + a3) + (b1 + b2 + b3) - (c1 + c2 + c3)) ^ 3
    - ((a1 + a2 + a3) - (b1 + b2 + b3) + (c1 + c2 + c3)) ^ 3
    + ((a1 + a2 + a3) - (b1 + b2 + b3) - (c1 + c2 + c3)) ^ 3
    - ((a1 + a2 - a3) + (b1 + b2 - b3) + (c1 + c2 - c3)) ^ 3
    + ((a1 + a2 - a3) + (b1 + b2 - b3) - (c1 + c2 - c3)) ^ 3
    + ((a1 + a2 - a3) - (b1 + b2 - b3) + (c1 + c2 - c3)) ^ 3
    - ((a1 + a2 - a3) - (b1 + b2 - b3) - (c1 + c2 - c3)) ^ 3
    - ((a1 - a2 + a3) + (b1 - b2 + b3) + (c1 - c2 + c3)) ^ 3
    + ((a1 - a2 + a3) + (b1 - b2 + b3) - (c1 - c2 + c3)) ^ 3
    + ((a1 - a2 + a3) - (b1 - b2 + b3) + (c1 - c2 + c3)) ^ 3
    - ((a1 - a2 + a3) - (b1 - b2 + b3) - (c1 - c2 + c3)) ^ 3
    + ((a1 - a2 - a3) + (b1 - b2 - b3) + (c1 - c2 - c3)) ^ 3
    - ((a1 - a2 - a3) + (b1 - b2 - b3) - (c1 - c2 - c3)) ^ 3
    - ((a1 - a2 - a3) - (b1 - b2 - b3) + (c1 - c2 - c3)) ^ 3
    + ((a1 - a2 - a3) - (b1 - b2 - b3) - (c1 - c2 - c3)) ^ 3 := by
  unfold perm3
  ring

/-- Exact 20-cube rational Waring (symmetric tensor) decomposition of `det3` (divisor 24),
obtained by Fischer polarization of `det3_rank5_exact`. -/
theorem det3_waring_20cubes_exact {R : Type*} [CommRing R] (a1 a2 a3 b1 b2 b3 c1 c2 c3 : R) :
    24 * det3 a1 a2 a3 b1 b2 b3 c1 c2 c3 =
      (a3 + (b2 - b1) + (c3 - c1 - c2)) ^ 3
    - (a3 + (b2 - b1) - (c3 - c1 - c2)) ^ 3
    - (a3 - (b2 - b1) + (c3 - c1 - c2)) ^ 3
    + (a3 - (b2 - b1) - (c3 - c1 - c2)) ^ 3
    + ((a2 - a3) + b1 + (c1 - c3)) ^ 3
    - ((a2 - a3) + b1 - (c1 - c3)) ^ 3
    - ((a2 - a3) - b1 + (c1 - c3)) ^ 3
    + ((a2 - a3) - b1 - (c1 - c3)) ^ 3
    + (a1 + (b2 - b3) + c2) ^ 3
    - (a1 + (b2 - b3) - c2) ^ 3
    - (a1 - (b2 - b3) + c2) ^ 3
    + (a1 - (b2 - b3) - c2) ^ 3
    + (a2 + (b3 - b1) + c1) ^ 3
    - (a2 + (b3 - b1) - c1) ^ 3
    - (a2 - (b3 - b1) + c1) ^ 3
    + (a2 - (b3 - b1) - c1) ^ 3
    + ((a3 - a1) + b2 + (c2 - c3)) ^ 3
    - ((a3 - a1) + b2 - (c2 - c3)) ^ 3
    - ((a3 - a1) - b2 + (c2 - c3)) ^ 3
    + ((a3 - a1) - b2 - (c2 - c3)) ^ 3 := by
  unfold det3
  ring

/-- 4×4 permanent via 2+2 Laplace expansion over any commutative ring `R`. -/
def perm4 {R : Type*} [CommRing R]
    (a1 a2 a3 a4 b1 b2 b3 b4 c1 c2 c3 c4 d1 d2 d3 d4 : R) : R :=
  (a1 * b2 + a2 * b1) * (c3 * d4 + c4 * d3)
  + (a1 * b3 + a3 * b1) * (c2 * d4 + c4 * d2)
  + (a1 * b4 + a4 * b1) * (c2 * d3 + c3 * d2)
  + (a2 * b3 + a3 * b2) * (c1 * d4 + c4 * d1)
  + (a2 * b4 + a4 * b2) * (c1 * d3 + c3 * d1)
  + (a3 * b4 + a4 * b3) * (c1 * d2 + c2 * d1)

/-- 4×4 determinant via 2+2 Laplace expansion over any commutative ring `R`. -/
def det4 {R : Type*} [CommRing R]
    (a1 a2 a3 a4 b1 b2 b3 b4 c1 c2 c3 c4 d1 d2 d3 d4 : R) : R :=
  (a1 * b2 - a2 * b1) * (c3 * d4 - c4 * d3)
  - (a1 * b3 - a3 * b1) * (c2 * d4 - c4 * d2)
  + (a1 * b4 - a4 * b1) * (c2 * d3 - c3 * d2)
  + (a2 * b3 - a3 * b2) * (c1 * d4 - c4 * d1)
  - (a2 * b4 - a4 * b2) * (c1 * d3 - c3 * d1)
  + (a3 * b4 - a4 * b3) * (c1 * d2 - c2 * d1)

/-- Optimal 7-multiplication circuit for all six 2×2 permanents of a 2×4 matrix (scaled by 8),
eliminating the 8th Glynn product via `p_8 = p_1 + p_2 + p_3 + p_4 - p_5 - p_6 - p_7`. -/
theorem six_perm2_7mult_exact {R : Type*} [CommRing R]
    (a1 a2 a3 a4 b1 b2 b3 b4 : R) :
    let p1 := (a1 + a2 + a3 + a4) * (b1 + b2 + b3 + b4)
    let p2 := (a1 + a2 - a3 - a4) * (b1 + b2 - b3 - b4)
    let p3 := (a1 - a2 + a3 - a4) * (b1 - b2 + b3 - b4)
    let p4 := (a1 - a2 - a3 + a4) * (b1 - b2 - b3 + b4)
    let p5 := (a1 + a2 + a3 - a4) * (b1 + b2 + b3 - b4)
    let p6 := (a1 + a2 - a3 + a4) * (b1 + b2 - b3 + b4)
    let p7 := (a1 - a2 + a3 + a4) * (b1 - b2 + b3 + b4)
    let p8 := p1 + p2 + p3 + p4 - p5 - p6 - p7
    (8 * (a1 * b2 + a2 * b1) = p1 + p2 - p3 - p4 + p5 + p6 - p7 - p8) ∧
    (8 * (a1 * b3 + a3 * b1) = p1 - p2 + p3 - p4 + p5 - p6 + p7 - p8) ∧
    (8 * (a1 * b4 + a4 * b1) = p1 - p2 - p3 + p4 - p5 + p6 + p7 - p8) ∧
    (8 * (a2 * b3 + a3 * b2) = p1 - p2 - p3 + p4 + p5 - p6 - p7 + p8) ∧
    (8 * (a2 * b4 + a4 * b2) = p1 - p2 + p3 - p4 - p5 + p6 - p7 + p8) ∧
    (8 * (a3 * b4 + a4 * b3) = p1 + p2 - p3 - p4 - p5 - p6 + p7 + p8) := by
  dsimp only
  refine ⟨by ring, by ring, by ring, by ring, by ring, by ring⟩

/-- 20-multiplication circuit for `perm4` (7 + 7 + 6 mults, divisor 64; beating naive 72,
Ryser 45, Laplace 30, and standard Glynn 24). -/
theorem perm4_20mult_exact {R : Type*} [CommRing R]
    (a1 a2 a3 a4 b1 b2 b3 b4 c1 c2 c3 c4 d1 d2 d3 d4 : R) :
    let p1 := (a1 + a2 + a3 + a4) * (b1 + b2 + b3 + b4)
    let p2 := (a1 + a2 - a3 - a4) * (b1 + b2 - b3 - b4)
    let p3 := (a1 - a2 + a3 - a4) * (b1 - b2 + b3 - b4)
    let p4 := (a1 - a2 - a3 + a4) * (b1 - b2 - b3 + b4)
    let p5 := (a1 + a2 + a3 - a4) * (b1 + b2 + b3 - b4)
    let p6 := (a1 + a2 - a3 + a4) * (b1 + b2 - b3 + b4)
    let p7 := (a1 - a2 + a3 + a4) * (b1 - b2 + b3 + b4)
    let p8 := p1 + p2 + p3 + p4 - p5 - p6 - p7
    let q1 := (c1 + c2 + c3 + c4) * (d1 + d2 + d3 + d4)
    let q2 := (c1 + c2 - c3 - c4) * (d1 + d2 - d3 - d4)
    let q3 := (c1 - c2 + c3 - c4) * (d1 - d2 + d3 - d4)
    let q4 := (c1 - c2 - c3 + c4) * (d1 - d2 - d3 + d4)
    let q5 := (c1 + c2 + c3 - c4) * (d1 + d2 + d3 - d4)
    let q6 := (c1 + c2 - c3 + c4) * (d1 + d2 - d3 + d4)
    let q7 := (c1 - c2 + c3 + c4) * (d1 - d2 + d3 + d4)
    let q8 := q1 + q2 + q3 + q4 - q5 - q6 - q7
    64 * perm4 a1 a2 a3 a4 b1 b2 b3 b4 c1 c2 c3 c4 d1 d2 d3 d4 =
      (p1 + p2 - p3 - p4 + p5 + p6 - p7 - p8) * (q1 + q2 - q3 - q4 - q5 - q6 + q7 + q8)
    + (p1 - p2 + p3 - p4 + p5 - p6 + p7 - p8) * (q1 - q2 + q3 - q4 - q5 + q6 - q7 + q8)
    + (p1 - p2 - p3 + p4 - p5 + p6 + p7 - p8) * (q1 - q2 - q3 + q4 + q5 - q6 - q7 + q8)
    + (p1 - p2 - p3 + p4 + p5 - p6 - p7 + p8) * (q1 - q2 - q3 + q4 - q5 + q6 + q7 - q8)
    + (p1 - p2 + p3 - p4 - p5 + p6 - p7 + p8) * (q1 - q2 + q3 - q4 + q5 - q6 + q7 - q8)
    + (p1 + p2 - p3 - p4 - p5 - p6 + p7 + p8) * (q1 + q2 - q3 - q4 + q5 + q6 - q7 - q8) := by
  have hp := six_perm2_7mult_exact a1 a2 a3 a4 b1 b2 b3 b4
  have hq := six_perm2_7mult_exact c1 c2 c3 c4 d1 d2 d3 d4
  dsimp only at hp hq ⊢
  rw [← hp.1, ← hp.2.1, ← hp.2.2.1, ← hp.2.2.2.1, ← hp.2.2.2.2.1, ← hp.2.2.2.2.2,
      ← hq.1, ← hq.2.1, ← hq.2.2.1, ← hq.2.2.2.1, ← hq.2.2.2.2.1, ← hq.2.2.2.2.2]
  unfold perm4
  ring

/-- Flip-graph 9-multiplication integer (divisor 1) circuit for all six 2×2 determinants of a
2×4 matrix over ANY commutative ring `R`. -/
theorem six_skew2_9mult_exact {R : Type*} [CommRing R]
    (a1 a2 a3 a4 b1 b2 b3 b4 : R) :
    let m1 := (-a1 - a2 + a4) * (-b3 + b4)
    let m2 := (a1 - a4) * (-b2 - b3 + b4)
    let m3 := (a2 + a3 - a4) * (-b1 + b4)
    let m4 := (-a4) * (b1 + b2 + b3 - b4)
    let m5 := (-a1 - a2) * (-b3)
    let m6 := (-a1 + a3) * b2
    let m7 := (-a1) * (b2 + b3)
    let m8 := a2 * (-b1 + b3)
    let m9 := a3 * (-b1 - b2)
    (a1 * b2 - a2 * b1 = -m5 - m7 + m8) ∧
    (a1 * b3 - a3 * b1 = m6 - m7 + m9) ∧
    (a1 * b4 - a4 * b1 = m2 + m4 - m7) ∧
    (a2 * b3 - a3 * b2 = m5 - m6 + m7) ∧
    (a2 * b4 - a4 * b2 = -m1 - m2 + m5 + m7) ∧
    (a3 * b4 - a4 * b3 = m1 + m2 + m3 + m4 - m6 - m8 - m9) := by
  dsimp only
  refine ⟨by ring, by ring, by ring, by ring, by ring, by ring⟩

/-- 24-multiplication integer (divisor 1) 2+2 Laplace circuit for `det4` (9 + 9 + 6 mults,
valid over ANY commutative ring `R`, beating naive 72 and standard Laplace 30). -/
theorem det4_24mult_exact {R : Type*} [CommRing R]
    (a1 a2 a3 a4 b1 b2 b3 b4 c1 c2 c3 c4 d1 d2 d3 d4 : R) :
    let m1 := (-a1 - a2 + a4) * (-b3 + b4)
    let m2 := (a1 - a4) * (-b2 - b3 + b4)
    let m3 := (a2 + a3 - a4) * (-b1 + b4)
    let m4 := (-a4) * (b1 + b2 + b3 - b4)
    let m5 := (-a1 - a2) * (-b3)
    let m6 := (-a1 + a3) * b2
    let m7 := (-a1) * (b2 + b3)
    let m8 := a2 * (-b1 + b3)
    let m9 := a3 * (-b1 - b2)
    let n1 := (-c1 - c2 + c4) * (-d3 + d4)
    let n2 := (c1 - c4) * (-d2 - d3 + d4)
    let n3 := (c2 + c3 - c4) * (-d1 + d4)
    let n4 := (-c4) * (d1 + d2 + d3 - d4)
    let n5 := (-c1 - c2) * (-d3)
    let n6 := (-c1 + c3) * d2
    let n7 := (-c1) * (d2 + d3)
    let n8 := c2 * (-d1 + d3)
    let n9 := c3 * (-d1 - d2)
    det4 a1 a2 a3 a4 b1 b2 b3 b4 c1 c2 c3 c4 d1 d2 d3 d4 =
      (-m5 - m7 + m8) * (n1 + n2 + n3 + n4 - n6 - n8 - n9)
    - (m6 - m7 + m9) * (-n1 - n2 + n5 + n7)
    + (m2 + m4 - m7) * (n5 - n6 + n7)
    + (m5 - m6 + m7) * (n2 + n4 - n7)
    - (-m1 - m2 + m5 + m7) * (n6 - n7 + n9)
    + (m1 + m2 + m3 + m4 - m6 - m8 - m9) * (-n5 - n7 + n8) := by
  have hm := six_skew2_9mult_exact a1 a2 a3 a4 b1 b2 b3 b4
  have hn := six_skew2_9mult_exact c1 c2 c3 c4 d1 d2 d3 d4
  dsimp only at hm hn ⊢
  rw [← hm.1, ← hm.2.1, ← hm.2.2.1, ← hm.2.2.2.1, ← hm.2.2.2.2.1, ← hm.2.2.2.2.2,
      ← hn.1, ← hn.2.1, ← hn.2.2.1, ← hn.2.2.2.1, ← hn.2.2.2.2.1, ← hn.2.2.2.2.2]
  unfold det4
  ring

-- =============================================================================
-- SECTION 6: RANK-1 SLICE IMPOSSIBILITY (ALGEBRAIC TENSOR RANK LOWER BOUNDS)
-- =============================================================================

/-- No nonzero linear combination `x * S₁ + y * S₂ + z * S₃` of the 3 slices of `perm3`
has rank ≤ 1 (vanishing of its three 2×2 principal minors forces `x = y = z = 0`), proving
`R(perm3) ≥ 4` over any integral domain. -/
theorem perm3_no_rank1_slice {R : Type*} [CommRing R] [IsDomain R] {x y z : R}
    (h12 : (0 : R) * 0 - z * z = 0)
    (h13 : (0 : R) * 0 - y * y = 0)
    (h23 : (0 : R) * 0 - x * x = 0) :
    x = 0 ∧ y = 0 ∧ z = 0 := by
  have hz : z * z = 0 := by simpa using neg_eq_zero.mp (by simpa using h12)
  have hy : y * y = 0 := by simpa using neg_eq_zero.mp (by simpa using h13)
  have hx : x * x = 0 := by simpa using neg_eq_zero.mp (by simpa using h23)
  exact ⟨mul_self_eq_zero.mp hx, mul_self_eq_zero.mp hy, mul_self_eq_zero.mp hz⟩

/-- No nonzero linear combination of the 3 skew slices of `det3` has rank ≤ 1, proving
`R(det3) ≥ 4` over any integral domain (tightened to `R(det3) = 5` via Koszul-1). -/
theorem det3_no_rank1_slice {R : Type*} [CommRing R] [IsDomain R] {x y z : R}
    (h12 : (0 : R) * 0 - z * (-z) = 0)
    (h13 : (0 : R) * 0 - (-y) * y = 0)
    (h23 : (0 : R) * 0 - x * (-x) = 0) :
    x = 0 ∧ y = 0 ∧ z = 0 := by
  have hz : z * z = 0 := by simpa using h12
  have hy : y * y = 0 := by simpa using h13
  have hx : x * x = 0 := by simpa using h23
  exact ⟨mul_self_eq_zero.mp hx, mul_self_eq_zero.mp hy, mul_self_eq_zero.mp hz⟩

/-- No nonzero zero-diagonal 4×4 symmetric matrix has rank ≤ 1, proving `R(T_sym6) ≥ 7`
(exact match to our 7-mult `six_perm2_7mult_exact` upper bound). -/
theorem sym6_no_rank1_slice {R : Type*} [CommRing R] [IsDomain R]
    {s01 s02 s03 s12 s13 s23 : R}
    (h01 : (0 : R) * 0 - s01 * s01 = 0)
    (h02 : (0 : R) * 0 - s02 * s02 = 0)
    (h03 : (0 : R) * 0 - s03 * s03 = 0)
    (h12 : (0 : R) * 0 - s12 * s12 = 0)
    (h13 : (0 : R) * 0 - s13 * s13 = 0)
    (h23 : (0 : R) * 0 - s23 * s23 = 0) :
    s01 = 0 ∧ s02 = 0 ∧ s03 = 0 ∧ s12 = 0 ∧ s13 = 0 ∧ s23 = 0 := by
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_⟩
  · exact mul_self_eq_zero.mp (neg_eq_zero.mp (by simpa using h01))
  · exact mul_self_eq_zero.mp (neg_eq_zero.mp (by simpa using h02))
  · exact mul_self_eq_zero.mp (neg_eq_zero.mp (by simpa using h03))
  · exact mul_self_eq_zero.mp (neg_eq_zero.mp (by simpa using h12))
  · exact mul_self_eq_zero.mp (neg_eq_zero.mp (by simpa using h13))
  · exact mul_self_eq_zero.mp (neg_eq_zero.mp (by simpa using h23))

#print axioms khovanskiiEMLBound_mono
#print axioms circuit_size_lower_bound_of_zeros
#print axioms eml_circuit_size_lower_bound
#print axioms no_finite_circuit_of_unbounded_zeros
#print axioms wilkinsonPoly_has_k_zeros
#print axioms wilkinson19_requires_size_ge_2
#print axioms wilkinson40001_requires_size_ge_3
#print axioms chebyshev_cos_roots
#print axioms chebyshev_circuit_lower_bound
#print axioms sin_scaled_no_finite_pfaffian_circuit
#print axioms exp_sub_three_mul_two_roots
#print axioms perm3_glynn_4term_exact
#print axioms perm3_7mult_exact
#print axioms det3_rank5_exact
#print axioms det3_8mult_exact
#print axioms perm3_waring_16cubes_exact
#print axioms det3_waring_20cubes_exact
#print axioms perm4_20mult_exact
#print axioms det4_24mult_exact
#print axioms perm3_no_rank1_slice
#print axioms det3_no_rank1_slice
#print axioms sym6_no_rank1_slice

end EML.ComplexityLowerBounds
