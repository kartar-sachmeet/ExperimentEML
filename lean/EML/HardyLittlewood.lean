import Mathlib.NumberTheory.PrimeCounting
import Mathlib.Data.Nat.ModEq
import Mathlib.Data.Finset.Card
import Mathlib.Data.Finset.Image
import Mathlib.Data.Set.Finite.Basic
import Mathlib.Order.Interval.Finset.Nat
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.IntervalCases

/-! # Hardy–Littlewood Conjectures & the Hensley–Richards Incompatibility Theorem

Formal Lean 4 verification (zero `sorry`, standard axioms only) of the structural
incompatibility between the First and Second Hardy–Littlewood Conjectures
(Hensley–Richards 1973, Richards 1974):

* `Admissible H`: a finite set `H : Finset ℕ` misses at least one residue class
  modulo every prime `p`.
* `HL1` (First Hardy–Littlewood / Prime `k`-tuples Conjecture): every admissible
  `H` has infinitely many prime-producing shifts `n` (`∀ h ∈ H, Nat.Prime (n + h)`).
* `HL2` (Second Hardy–Littlewood Conjecture): for all `x, y ≥ 2`,
  `π (x + y) ≤ π x + π y`.
* `hl1_and_hl2_incompatible_of_dense_admissible`: if there exists an admissible
  `H ⊆ Finset.Ico 1 (x + 1)` with `2 ≤ x` and `π x < H.card`, then `HL1 → ¬ HL2`
  (and in fact `HL1` implies infinitely many `y ≥ 2` violating `HL2` at `x`).
* `hl1_and_hl2_incompatible_of_dense_admissible_Icc0`: the equivalent diameter form
  for `H ⊆ Finset.Icc 0 d` with `1 ≤ d` and `π (d + 1) < H.card`.
* Supporting theorems: equivalence of residue-avoidance and cardinality definitions of
  admissibility, pigeonhole reduction to primes `p ≤ H.card`, translation invariance,
  subset closure, necessity of admissibility (`prime_constellation_inadmissible_finite`),
  and explicit admissibility/inadmissibility certificates for twin primes `{0, 2}`,
  prime triples `{0, 2, 6}`, `{0, 4, 6}`, prime quadruples `{0, 2, 6, 8}`,
  prime sextuples `{0, 4, 6, 10, 12, 16}`, and `{0, 2, 4}`.
-/

namespace EML.HardyLittlewood

open Finset
open scoped Nat.Prime

-- =============================================================================
-- SECTION 1: ADMISSIBILITY DEFINITIONS & STRUCTURAL LEMMAS
-- =============================================================================

/-- A finite set `H ⊆ ℕ` is *admissible* if for every prime `p`, `H` fails to
cover all residue classes modulo `p`. -/
def Admissible (H : Finset ℕ) : Prop :=
  ∀ p : ℕ, Nat.Prime p → ∃ r < p, ∀ h ∈ H, h % p ≠ r

/-- The First Hardy–Littlewood Conjecture (prime `k`-tuples conjecture):
every admissible `H` has arbitrarily large prime-producing shifts `n`. -/
def HL1 : Prop :=
  ∀ H : Finset ℕ, Admissible H → ∀ N : ℕ, ∃ n ≥ N, ∀ h ∈ H, Nat.Prime (n + h)

/-- The Second Hardy–Littlewood Conjecture (subadditivity of `π`):
for all `x, y ≥ 2`, `π (x + y) ≤ π x + π y`. -/
def HL2 : Prop :=
  ∀ x y : ℕ, 2 ≤ x → 2 ≤ y → π (x + y) ≤ π x + π y

/-- `HL1` is equivalent to the set-theoretic infinitude of prime shifts for every
admissible `H`. -/
theorem hl1_iff_infinite :
    HL1 ↔ ∀ H : Finset ℕ, Admissible H → Set.Infinite {n : ℕ | ∀ h ∈ H, Nat.Prime (n + h)} := by
  constructor
  · intro hHL1 H hAdm hFin
    obtain ⟨M, hM⟩ := hFin.bddAbove
    obtain ⟨n, hn, hprime⟩ := hHL1 H hAdm (M + 1)
    have hle : n ≤ M := hM hprime
    omega
  · intro hInf H hAdm N
    by_contra hnone
    push_neg at hnone
    have hsub : {n : ℕ | ∀ h ∈ H, Nat.Prime (n + h)} ⊆ Set.Iio N := by
      intro n hn
      by_contra hge
      simp only [Set.mem_Iio, not_lt] at hge
      obtain ⟨h, hh, hnp⟩ := hnone n hge
      exact hnp (hn h hh)
    exact hInf H hAdm ((Set.finite_Iio N).subset hsub)

/-- For any prime `p`, `H` misses a residue class mod `p` iff the image of `H`
under `(· % p)` has cardinality strictly less than `p`. -/
theorem misses_residue_iff_card_mod_lt (H : Finset ℕ) {p : ℕ} (hp : Nat.Prime p) :
    (∃ r < p, ∀ h ∈ H, h % p ≠ r) ↔ (H.image (· % p)).card < p := by
  have hsub : H.image (· % p) ⊆ Finset.range p := by
    intro y hy
    rcases mem_image.mp hy with ⟨h, _, rfl⟩
    exact mem_range.mpr (Nat.mod_lt h hp.pos)
  constructor
  · rintro ⟨r, hr, hmiss⟩
    have hss : H.image (· % p) ⊂ Finset.range p := by
      rw [Finset.ssubset_iff_of_subset hsub]
      refine ⟨r, mem_range.mpr hr, ?_⟩
      intro hmem
      rcases mem_image.mp hmem with ⟨h, hh, heq⟩
      exact hmiss h hh heq
    have hlt := Finset.card_lt_card hss
    simpa [Finset.card_range] using hlt
  · intro hlt
    have hns : ¬ (Finset.range p ⊆ H.image (· % p)) := by
      intro hle
      have hc := Finset.card_le_card hle
      rw [Finset.card_range] at hc
      omega
    obtain ⟨r, hr_mem, hr_nmem⟩ := Finset.not_subset.mp hns
    refine ⟨r, mem_range.mp hr_mem, ?_⟩
    intro h hh heq
    exact hr_nmem (mem_image.mpr ⟨h, hh, heq⟩)

/-- Equivalent cardinality characterization of admissibility. -/
theorem admissible_iff_card_mod_lt (H : Finset ℕ) :
    Admissible H ↔ ∀ p : ℕ, Nat.Prime p → (H.image (· % p)).card < p := by
  constructor <;> intro h p hp
  · exact (misses_residue_iff_card_mod_lt H hp).mp (h p hp)
  · exact (misses_residue_iff_card_mod_lt H hp).mpr (h p hp)

/-- Pigeonhole principle for primes `p > H.card`: `H` automatically misses a
residue class modulo any prime strictly larger than `H.card`. -/
theorem misses_residue_of_card_lt_prime (H : Finset ℕ) {p : ℕ}
    (hp : Nat.Prime p) (hlt : H.card < p) :
    ∃ r < p, ∀ h ∈ H, h % p ≠ r := by
  rw [misses_residue_iff_card_mod_lt H hp]
  exact lt_of_le_of_lt Finset.card_image_le hlt

/-- Finite-check reduction: to verify `Admissible H`, it suffices to check
primes `p ≤ H.card`. This formally justifies exhaustive finite admissibility
verification for explicit `k`-tuples. -/
theorem admissible_iff_bounded_primes (H : Finset ℕ) :
    Admissible H ↔ ∀ p ≤ H.card, Nat.Prime p → ∃ r < p, ∀ h ∈ H, h % p ≠ r := by
  constructor
  · intro hAdm p _ hp
    exact hAdm p hp
  · intro hBnd p hp
    by_cases hle : p ≤ H.card
    · exact hBnd p hle hp
    · exact misses_residue_of_card_lt_prime H hp (Nat.lt_of_not_le hle)

/-- Admissibility is closed under taking subsets. -/
theorem admissible_of_subset {H₁ H₂ : Finset ℕ} (hsub : H₁ ⊆ H₂) (hAdm : Admissible H₂) :
    Admissible H₁ := by
  intro p hp
  obtain ⟨r, hr, hmiss⟩ := hAdm p hp
  exact ⟨r, hr, fun h hh => hmiss h (hsub hh)⟩

/-- Admissibility is invariant under translation `h ↦ h + c`. -/
theorem admissible_shift (H : Finset ℕ) (c : ℕ) (hAdm : Admissible H) :
    Admissible (H.image (· + c)) := by
  intro p hp
  obtain ⟨r, hr, hmiss⟩ := hAdm p hp
  refine ⟨(r + c) % p, Nat.mod_lt _ hp.pos, ?_⟩
  intro y hy heq
  rcases mem_image.mp hy with ⟨h, hh, rfl⟩
  have hmod : h + c ≡ r + c [MOD p] := heq
  have hmod' : h ≡ r [MOD p] := Nat.ModEq.add_right_cancel' c hmod
  have hr_mod : r % p = r := Nat.mod_eq_of_lt hr
  exact hmiss h hh (by simpa [Nat.ModEq, hr_mod] using hmod')

/-- Any set of primes strictly greater than its own cardinality is admissible
(missing residue `0 mod p` for `p ≤ H.card`, and by pigeonhole for `p > H.card`). -/
theorem admissible_of_all_primes_gt_card (H : Finset ℕ)
    (hH : ∀ h ∈ H, Nat.Prime h ∧ H.card < h) : Admissible H := by
  rw [admissible_iff_bounded_primes]
  intro p hp_le hp
  refine ⟨0, hp.pos, ?_⟩
  intro h hh hmod0
  have hdvd : p ∣ h := Nat.dvd_of_mod_eq_zero hmod0
  obtain ⟨hh_prime, hh_gt⟩ := hH h hh
  have heq : p = h := (Nat.prime_dvd_prime_iff_eq hp hh_prime).mp hdvd
  omega

/-- Necessity of admissibility in `HL1`: if `H` is NOT admissible, then only
finitely many `n : ℕ` can satisfy `∀ h ∈ H, Nat.Prime (n + h)` (in fact every
such `n` is bounded by the obstructing prime `p`). -/
theorem prime_constellation_inadmissible_finite (H : Finset ℕ) (hNotAdm : ¬ Admissible H) :
    Set.Finite {n : ℕ | ∀ h ∈ H, Nat.Prime (n + h)} := by
  unfold Admissible at hNotAdm
  push_neg at hNotAdm
  obtain ⟨p, hp, hcov⟩ := hNotAdm
  have hsub : {n : ℕ | ∀ h ∈ H, Nat.Prime (n + h)} ⊆ Set.Iic p := by
    intro n hn
    let r : ℕ := (p - n % p) % p
    have hr_lt : r < p := Nat.mod_lt _ hp.pos
    obtain ⟨h, hh, hmod⟩ := hcov r hr_lt
    have hdvd : p ∣ n + h := by
      apply Nat.dvd_of_mod_eq_zero
      have hnm : n % p < p := Nat.mod_lt n hp.pos
      calc
        (n + h) % p = (n % p + h % p) % p := Nat.add_mod n h p
        _ = (n % p + (p - n % p) % p) % p := by rw [hmod]
        _ = (n % p + (p - n % p)) % p := by simp [Nat.add_mod]
        _ = p % p := by rw [Nat.add_sub_of_le (le_of_lt hnm)]
        _ = 0 := Nat.mod_self p
    have hprime_nh : Nat.Prime (n + h) := hn h hh
    have heq : p = n + h := (Nat.prime_dvd_prime_iff_eq hp hprime_nh).mp hdvd
    change n ≤ p
    omega
  exact (Set.finite_Iic p).subset hsub

-- =============================================================================
-- SECTION 2: CONCRETE ADMISSIBILITY CERTIFICATES
-- =============================================================================

/-- The empty constellation is admissible. -/
theorem admissible_empty : Admissible (∅ : Finset ℕ) := by
  intro p hp
  exact ⟨0, hp.pos, fun _ h => by simp at h⟩

/-- Every singleton `{a}` is admissible. -/
theorem admissible_singleton (a : ℕ) : Admissible ({a} : Finset ℕ) := by
  rw [admissible_iff_bounded_primes]
  intro p hp_le hp
  have h2 : 2 ≤ p := hp.two_le
  simp only [Finset.card_singleton] at hp_le
  omega

/-- Twin-prime pattern `{0, 2}` is admissible. -/
theorem admissible_twin : Admissible ({0, 2} : Finset ℕ) := by
  rw [admissible_iff_bounded_primes]
  intro p hp_le hp
  have hcard : ({0, 2} : Finset ℕ).card = 2 := by decide
  rw [hcard] at hp_le
  have hp2 : p = 2 := le_antisymm hp_le hp.two_le
  subst hp2
  refine ⟨1, by omega, ?_⟩
  intro h hh
  simp only [mem_insert, mem_singleton] at hh
  rcases hh with rfl | rfl <;> omega

/-- Prime-triple pattern `{0, 2, 6}` is admissible. -/
theorem admissible_prime_triple : Admissible ({0, 2, 6} : Finset ℕ) := by
  rw [admissible_iff_bounded_primes]
  intro p hp_le hp
  have hcard : ({0, 2, 6} : Finset ℕ).card = 3 := by decide
  rw [hcard] at hp_le
  have h2 : 2 ≤ p := hp.two_le
  interval_cases p
  · refine ⟨1, by omega, ?_⟩
    intro h hh; simp only [mem_insert, mem_singleton] at hh
    rcases hh with rfl | rfl | rfl <;> omega
  · refine ⟨1, by omega, ?_⟩
    intro h hh; simp only [mem_insert, mem_singleton] at hh
    rcases hh with rfl | rfl | rfl <;> omega

/-- Prime-triple pattern `{0, 4, 6}` is admissible. -/
theorem admissible_prime_triple_alt : Admissible ({0, 4, 6} : Finset ℕ) := by
  rw [admissible_iff_bounded_primes]
  intro p hp_le hp
  have hcard : ({0, 4, 6} : Finset ℕ).card = 3 := by decide
  rw [hcard] at hp_le
  have h2 : 2 ≤ p := hp.two_le
  interval_cases p
  · refine ⟨1, by omega, ?_⟩
    intro h hh; simp only [mem_insert, mem_singleton] at hh
    rcases hh with rfl | rfl | rfl <;> omega
  · refine ⟨2, by omega, ?_⟩
    intro h hh; simp only [mem_insert, mem_singleton] at hh
    rcases hh with rfl | rfl | rfl <;> omega

/-- Prime-quadruple pattern `{0, 2, 6, 8}` is admissible. -/
theorem admissible_prime_quadruple : Admissible ({0, 2, 6, 8} : Finset ℕ) := by
  rw [admissible_iff_bounded_primes]
  intro p hp_le hp
  have hcard : ({0, 2, 6, 8} : Finset ℕ).card = 4 := by decide
  rw [hcard] at hp_le
  have h2 : 2 ≤ p := hp.two_le
  interval_cases p
  · refine ⟨1, by omega, ?_⟩
    intro h hh; simp only [mem_insert, mem_singleton] at hh
    rcases hh with rfl | rfl | rfl | rfl <;> omega
  · refine ⟨1, by omega, ?_⟩
    intro h hh; simp only [mem_insert, mem_singleton] at hh
    rcases hh with rfl | rfl | rfl | rfl <;> omega
  · exact absurd hp (by decide)

/-- Prime-sextuple pattern `{0, 4, 6, 10, 12, 16}` is admissible. -/
theorem admissible_prime_sextuple : Admissible ({0, 4, 6, 10, 12, 16} : Finset ℕ) := by
  rw [admissible_iff_bounded_primes]
  intro p hp_le hp
  have hcard : ({0, 4, 6, 10, 12, 16} : Finset ℕ).card = 6 := by decide
  rw [hcard] at hp_le
  have h2 : 2 ≤ p := hp.two_le
  interval_cases p
  · refine ⟨1, by omega, ?_⟩
    intro h hh; simp only [mem_insert, mem_singleton] at hh
    rcases hh with rfl | rfl | rfl | rfl | rfl | rfl <;> omega
  · refine ⟨2, by omega, ?_⟩
    intro h hh; simp only [mem_insert, mem_singleton] at hh
    rcases hh with rfl | rfl | rfl | rfl | rfl | rfl <;> omega
  · exact absurd hp (by decide)
  · refine ⟨3, by omega, ?_⟩
    intro h hh; simp only [mem_insert, mem_singleton] at hh
    rcases hh with rfl | rfl | rfl | rfl | rfl | rfl <;> omega
  · exact absurd hp (by decide)

/-- `{0, 2, 4}` is NOT admissible because it covers all three residue classes
`0, 2, 1 (mod 3)`. -/
theorem not_admissible_0_2_4 : ¬ Admissible ({0, 2, 4} : Finset ℕ) := by
  intro hAdm
  obtain ⟨r, hr, hmiss⟩ := hAdm 3 (by decide)
  interval_cases r
  · exact hmiss 0 (by decide) (by omega)
  · exact hmiss 4 (by decide) (by omega)
  · exact hmiss 2 (by decide) (by omega)

/-- Consequently, `{0, 2, 4}` produces only finitely many prime triples
(in fact only `n = 3`, giving `(3, 5, 7)`). -/
theorem finite_prime_triples_0_2_4 :
    Set.Finite {n : ℕ | ∀ h ∈ ({0, 2, 4} : Finset ℕ), Nat.Prime (n + h)} :=
  prime_constellation_inadmissible_finite {0, 2, 4} not_admissible_0_2_4

-- =============================================================================
-- SECTION 3: PRIME COUNTING INTERVAL DECOMPOSITION & COUNTING BOUNDS
-- =============================================================================

/-- Exact decomposition of `π (n + x)` into `π n` plus the number of primes
in the half-open interval `[n + 1, n + x + 1)` (equivalently `(n, n + x]`). -/
theorem primeCounting_add_eq (n x : ℕ) :
    π (n + x) = π n + ((Finset.Ico (n + 1) (n + x + 1)).filter Nat.Prime).card := by
  simp only [Nat.primeCounting, Nat.primeCounting', Nat.count_eq_card_filter_range]
  have hunion :
      Finset.range (n + x + 1) = Finset.range (n + 1) ∪ Finset.Ico (n + 1) (n + x + 1) := by
    ext k
    simp only [mem_range, mem_union, mem_Ico]
    omega
  have hdisj : Disjoint (Finset.range (n + 1)) (Finset.Ico (n + 1) (n + x + 1)) := by
    rw [Finset.disjoint_left]
    intro k hk1 hk2
    rw [mem_range] at hk1
    rw [mem_Ico] at hk2
    omega
  rw [hunion, Finset.filter_union, Finset.card_union_of_disjoint]
  exact Finset.disjoint_filter_filter hdisj

/-- Counting bound: if `H ⊆ [1, x + 1)` and `n + h` is prime for every `h ∈ H`,
then `π n + H.card ≤ π (n + x)` (equivalently `H.card ≤ π (n + x) - π n`). -/
theorem card_le_primeCounting_sub_of_shifted_primes {n x : ℕ} {H : Finset ℕ}
    (hsub : H ⊆ Finset.Ico 1 (x + 1)) (hprime : ∀ h ∈ H, Nat.Prime (n + h)) :
    π n + H.card ≤ π (n + x) := by
  rw [primeCounting_add_eq n x]
  apply Nat.add_le_add_left
  have himg_sub : H.image (n + ·) ⊆ (Finset.Ico (n + 1) (n + x + 1)).filter Nat.Prime := by
    intro y hy
    rcases mem_image.mp hy with ⟨h, hh, rfl⟩
    have hmem := mem_Ico.mp (hsub hh)
    exact mem_filter.mpr ⟨mem_Ico.mpr ⟨by omega, by omega⟩, hprime h hh⟩
  have hcard_eq : (H.image (n + ·)).card = H.card :=
    Finset.card_image_of_injective H (add_right_injective n)
  calc
    H.card = (H.image (n + ·)).card := hcard_eq.symm
    _ ≤ ((Finset.Ico (n + 1) (n + x + 1)).filter Nat.Prime).card := Finset.card_le_card himg_sub

/-- Subtraction form of the shifted-constellation counting bound. -/
theorem card_le_primeCounting_diff_of_shifted_primes {n x : ℕ} {H : Finset ℕ}
    (hsub : H ⊆ Finset.Ico 1 (x + 1)) (hprime : ∀ h ∈ H, Nat.Prime (n + h)) :
    H.card ≤ π (n + x) - π n := by
  have h := card_le_primeCounting_sub_of_shifted_primes hsub hprime
  omega

/-- Diameter `[0, d]` form of the counting bound: if `H ⊆ [0, d]`, `1 ≤ n`, and
`n + h` is prime for all `h ∈ H`, then `π (n - 1) + H.card ≤ π ((n - 1) + (d + 1))`. -/
theorem card_le_primeCounting_sub_of_shifted_primes_Icc0 {n d : ℕ} {H : Finset ℕ}
    (hn : 1 ≤ n) (hsub : H ⊆ Finset.Icc 0 d) (hprime : ∀ h ∈ H, Nat.Prime (n + h)) :
    π (n - 1) + H.card ≤ π ((n - 1) + (d + 1)) := by
  let H' : Finset ℕ := H.image (· + 1)
  have hsub' : H' ⊆ Finset.Ico 1 (d + 1 + 1) := by
    intro y hy
    rcases mem_image.mp hy with ⟨h, hh, rfl⟩
    have hmem := mem_Icc.mp (hsub hh)
    exact mem_Ico.mpr ⟨by omega, by omega⟩
  have hprime' : ∀ y ∈ H', Nat.Prime ((n - 1) + y) := by
    intro y hy
    rcases mem_image.mp hy with ⟨h, hh, rfl⟩
    have heq : (n - 1) + (h + 1) = n + h := by omega
    rw [heq]
    exact hprime h hh
  have hcard' : H'.card = H.card :=
    Finset.card_image_of_injective H (add_left_injective 1)
  have hbound := card_le_primeCounting_sub_of_shifted_primes hsub' hprime'
  simpa [hcard'] using hbound

-- =============================================================================
-- SECTION 4: HENSLEY–RICHARDS INCOMPATIBILITY THEOREM (HL1 → ¬ HL2)
-- =============================================================================

/-- **Hensley–Richards Incompatibility Theorem (Infinitely Many Violations Form):**
If there exists an admissible `H ⊆ Finset.Ico 1 (x + 1)` with `2 ≤ x` and
`π x < H.card`, then `HL1` implies that for every `N : ℕ` there exists `y ≥ N`
with `2 ≤ y` and `π x + π y < π (x + y)`. -/
theorem hl1_implies_infinitely_many_hl2_violations_of_dense_admissible
    {x : ℕ} {H : Finset ℕ}
    (hsub : H ⊆ Finset.Ico 1 (x + 1))
    (hAdm : Admissible H)
    (hdense : π x < H.card)
    (hHL1 : HL1) :
    ∀ N : ℕ, ∃ y ≥ N, 2 ≤ y ∧ π x + π y < π (x + y) := by
  intro N
  obtain ⟨y, hy_ge, hprime⟩ := hHL1 H hAdm (max N 2)
  have hyN : N ≤ y := le_trans (le_max_left N 2) hy_ge
  have hy2 : 2 ≤ y := le_trans (le_max_right N 2) hy_ge
  have hcnt : π y + H.card ≤ π (y + x) :=
    card_le_primeCounting_sub_of_shifted_primes hsub hprime
  refine ⟨y, hyN, hy2, ?_⟩
  rw [Nat.add_comm x y]
  omega

/-- **Hensley–Richards Incompatibility Theorem (`HL1 → ¬ HL2`, Interval Form):**
If there exists an admissible `H ⊆ Finset.Ico 1 (x + 1)` with `2 ≤ x` and
`π x < H.card`, then the First Hardy–Littlewood Conjecture contradicts the
Second Hardy–Littlewood Conjecture. -/
theorem hl1_and_hl2_incompatible_of_dense_admissible
    {x : ℕ} {H : Finset ℕ}
    (hx : 2 ≤ x)
    (hsub : H ⊆ Finset.Ico 1 (x + 1))
    (hAdm : Admissible H)
    (hdense : π x < H.card) :
    HL1 → ¬ HL2 := by
  intro hHL1 hHL2
  obtain ⟨y, _, hy2, hviol⟩ :=
    hl1_implies_infinitely_many_hl2_violations_of_dense_admissible hsub hAdm hdense hHL1 2
  have hle : π (x + y) ≤ π x + π y := hHL2 x y hx hy2
  omega

/-- **Hensley–Richards Incompatibility Theorem (Diameter `[0, d]` Form):**
If there exists an admissible `H ⊆ Finset.Icc 0 d` with `1 ≤ d` and
`π (d + 1) < H.card` (for example Engelsma's `k = 447` tuple in `[0, 3158]`
where `d + 1 = 3159` and `π 3159 = 446 < 447`), then `HL1 → ¬ HL2`. -/
theorem hl1_and_hl2_incompatible_of_dense_admissible_Icc0
    {d : ℕ} {H : Finset ℕ}
    (hd : 1 ≤ d)
    (hsub : H ⊆ Finset.Icc 0 d)
    (hAdm : Admissible H)
    (hdense : π (d + 1) < H.card) :
    HL1 → ¬ HL2 := by
  let H' : Finset ℕ := H.image (· + 1)
  have hsub' : H' ⊆ Finset.Ico 1 (d + 1 + 1) := by
    intro y hy
    rcases mem_image.mp hy with ⟨h, hh, rfl⟩
    have hmem := mem_Icc.mp (hsub hh)
    exact mem_Ico.mpr ⟨by omega, by omega⟩
  have hAdm' : Admissible H' := admissible_shift H 1 hAdm
  have hcard' : H'.card = H.card :=
    Finset.card_image_of_injective H (add_left_injective 1)
  have hdense' : π (d + 1) < H'.card := by simpa [hcard'] using hdense
  exact hl1_and_hl2_incompatible_of_dense_admissible (by omega) hsub' hAdm' hdense'

/-- Symmetric form: under the existence of a dense admissible tuple, `HL1` and
`HL2` cannot both hold (`¬ (HL1 ∧ HL2)`). -/
theorem not_hl1_and_hl2_of_dense_admissible
    {x : ℕ} {H : Finset ℕ}
    (hx : 2 ≤ x)
    (hsub : H ⊆ Finset.Ico 1 (x + 1))
    (hAdm : Admissible H)
    (hdense : π x < H.card) :
    ¬ (HL1 ∧ HL2) := by
  rintro ⟨h1, h2⟩
  exact hl1_and_hl2_incompatible_of_dense_admissible hx hsub hAdm hdense h1 h2

end EML.HardyLittlewood
