import Mathlib.Algebra.BigOperators.Field
import Mathlib.Algebra.BigOperators.Fin
import Mathlib.Algebra.BigOperators.Group.Finset.Basic
import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Data.Finset.Card
import Mathlib.Data.Fintype.BigOperators
import Mathlib.Data.Fintype.Perm
import Mathlib.Data.Rat.Defs
import Mathlib.Data.Real.Basic
import Mathlib.Order.Filter.AtTopBot.Basic
import Mathlib.Topology.Algebra.Order.Field
import Mathlib.Topology.Instances.Real.Lemmas
import Mathlib.Tactic.Ring
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.FinCases

/-!
# The 4/3 Integrality Gap Conjecture for the Held–Karp Relaxation of Symmetric TSP

Formalizes the deductive core of Experiment 30 (`experiments/exp30_tsp_held_karp_43.py`)
with **zero `sorry`** and **standard axioms only** (`propext`, `Classical.choice`, `Quot.sound`).
-/

namespace EML.HeldKarp43

open Finset BigOperators

-- =============================================================================
-- SECTION 1: HELD–KARP POLYTOPE, WEAK DUALITY, AND DECOMPOSITION META-THEOREMS
-- =============================================================================

/-- A symmetric rational metric on a vertex type `V`. -/
structure IsMetric {V : Type*} (c : V → V → ℚ) : Prop where
  nonneg : ∀ u v, 0 ≤ c u v
  self_zero : ∀ u, c u u = 0
  symm : ∀ u v, c u v = c v u
  triangle : ∀ u v w, c u w ≤ c u v + c v w

/-- Symmetric LP objective `(1/2) * ∑ u, ∑ v, c u v * x u v`. -/
def hkCost {V : Type*} [Fintype V] (c x : V → V → ℚ) : ℚ :=
  (1 / 2 : ℚ) * ∑ u : V, ∑ v : V, c u v * x u v

/-- Weight of `x` crossing the cut `(S, Sᶜ)`. -/
def cutWeight {V : Type*} [Fintype V] [DecidableEq V] (x : V → V → ℚ) (S : Finset V) : ℚ :=
  ∑ u ∈ S, ∑ v ∈ Sᶜ, x u v

/-- Feasibility in the Held–Karp Subtour Elimination Polytope `SEP(V)`. -/
structure IsHKFeasible {V : Type*} [Fintype V] [DecidableEq V] (x : V → V → ℚ) : Prop where
  symm : ∀ u v, x u v = x v u
  diag_zero : ∀ u, x u u = 0
  nonneg : ∀ u v, 0 ≤ x u v
  le_one : ∀ u v, x u v ≤ 1
  deg_two : ∀ u, ∑ v : V, x u v = 2
  subtour : ∀ S : Finset V, S.Nonempty → S ≠ Finset.univ → 2 ≤ cutWeight x S

/-- Dual feasibility for the Held–Karp LP (vertex potentials `y` and subtour-cut duals `z ≥ 0`). -/
structure IsHKDualFeasible {V : Type*} [Fintype V] [DecidableEq V]
    (c : V → V → ℚ) (y : V → ℚ) (z : Finset V → ℚ) : Prop where
  z_nonneg : ∀ S, 0 ≤ z S
  z_proper : ∀ S, S = ∅ ∨ S = Finset.univ → z S = 0
  edge_bound : ∀ u v, u ≠ v →
    y u + y v + ∑ S : Finset V, (if (u ∈ S) ≠ (v ∈ S) then z S else 0) ≤ c u v

/-- Held–Karp dual objective `2 * ∑ y_u + 2 * ∑ z_S`. -/
def hkDualObj {V : Type*} [Fintype V] (y : V → ℚ) (z : Finset V → ℚ) : ℚ :=
  2 * ∑ u : V, y u + 2 * ∑ S : Finset V, z S

lemma hkCost_add_right {V : Type*} [Fintype V] (c x₁ x₂ : V → V → ℚ) :
    hkCost c (fun u v => x₁ u v + x₂ u v) = hkCost c x₁ + hkCost c x₂ := by
  unfold hkCost
  have h : ∀ u : V, ∑ v : V, c u v * (x₁ u v + x₂ u v) =
      (∑ v : V, c u v * x₁ u v) + (∑ v : V, c u v * x₂ u v) := fun u => by
    simp_rw [mul_add, Finset.sum_add_distrib]
  simp_rw [h, Finset.sum_add_distrib]
  ring

lemma cutWeight_add {V : Type*} [Fintype V] [DecidableEq V]
    (x₁ x₂ : V → V → ℚ) (S : Finset V) :
    cutWeight (fun u v => x₁ u v + x₂ u v) S = cutWeight x₁ S + cutWeight x₂ S := by
  unfold cutWeight
  simp_rw [Finset.sum_add_distrib]

lemma cutWeight_compl {V : Type*} [Fintype V] [DecidableEq V]
    (x : V → V → ℚ) (hsym : ∀ u v, x u v = x v u) (S : Finset V) :
    cutWeight x Sᶜ = cutWeight x S := by
  unfold cutWeight
  rw [compl_compl, Finset.sum_comm]
  refine Finset.sum_congr rfl fun u _ => Finset.sum_congr rfl fun v _ => hsym v u

lemma double_sum_cut_indicator {V : Type*} [Fintype V] [DecidableEq V]
    (x : V → V → ℚ) (hsym : ∀ u v, x u v = x v u) (S : Finset V) :
    ∑ u : V, ∑ v : V, (if (u ∈ S) ≠ (v ∈ S) then x u v else 0) = 2 * cutWeight x S := by
  have split_u : ∀ f : V → ℚ, ∑ u : V, f u = (∑ u ∈ S, f u) + (∑ u ∈ Sᶜ, f u) := fun f => by
    rw [← Finset.sum_union disjoint_compl_right, Finset.union_compl]
  rw [split_u]
  have h1 : ∑ u ∈ S, ∑ v : V, (if (u ∈ S) ≠ (v ∈ S) then x u v else 0) = cutWeight x S := by
    refine Finset.sum_congr rfl fun u hu => ?_
    rw [split_u]
    have ha : ∑ v ∈ S, (if (u ∈ S) ≠ (v ∈ S) then x u v else 0) = 0 :=
      Finset.sum_eq_zero fun v hv => by simp [hu, hv]
    have hb : ∑ v ∈ Sᶜ, (if (u ∈ S) ≠ (v ∈ S) then x u v else 0) = ∑ v ∈ Sᶜ, x u v :=
      Finset.sum_congr rfl fun v hv => by
        have hvn : v ∉ S := Finset.mem_compl.mp hv
        simp [hu, hvn]
    rw [ha, zero_add, hb]
  have h2 : ∑ u ∈ Sᶜ, ∑ v : V, (if (u ∈ S) ≠ (v ∈ S) then x u v else 0) = cutWeight x Sᶜ := by
    refine Finset.sum_congr rfl fun u hu => ?_
    have hun : u ∉ S := Finset.mem_compl.mp hu
    rw [split_u]
    have ha : ∑ v ∈ S, (if (u ∈ S) ≠ (v ∈ S) then x u v else 0) = ∑ v ∈ S, x u v :=
      Finset.sum_congr rfl fun v hv => by simp [hun, hv]
    have hb : ∑ v ∈ Sᶜ, (if (u ∈ S) ≠ (v ∈ S) then x u v else 0) = 0 :=
      Finset.sum_eq_zero fun v hv => by
        have hvn : v ∉ S := Finset.mem_compl.mp hv
        simp [hun, hvn]
    rw [ha, hb, add_zero]
    simp only [compl_compl]
  rw [h1, h2, cutWeight_compl x hsym S]
  ring

/-- **General Held–Karp LP Weak Duality Theorem**:
Any dual feasible `(y, z)` lower-bounds the Held–Karp cost of every primal feasible `x`. -/
theorem hk_weak_duality {V : Type*} [Fintype V] [DecidableEq V]
    (c x : V → V → ℚ) (y : V → ℚ) (z : Finset V → ℚ)
    (hx : IsHKFeasible x) (hd : IsHKDualFeasible c y z) :
    hkDualObj y z ≤ hkCost c x := by
  unfold hkDualObj hkCost
  have hpair : ∀ u v : V,
      (y u + y v + ∑ S : Finset V, (if (u ∈ S) ≠ (v ∈ S) then z S else 0)) * x u v
        ≤ c u v * x u v := by
    intro u v
    by_cases huv : u = v
    · subst huv
      simp [hx.diag_zero u]
    · exact mul_le_mul_of_nonneg_right (hd.edge_bound u v huv) (hx.nonneg u v)
  have hsum :
      ∑ u : V, ∑ v : V,
        (y u + y v + ∑ S : Finset V, (if (u ∈ S) ≠ (v ∈ S) then z S else 0)) * x u v
      ≤ ∑ u : V, ∑ v : V, c u v * x u v :=
    Finset.sum_le_sum fun u _ => Finset.sum_le_sum fun v _ => hpair u v
  have hlhs_y1 : ∑ u : V, ∑ v : V, y u * x u v = 2 * ∑ u : V, y u := by
    calc ∑ u : V, ∑ v : V, y u * x u v
        = ∑ u : V, y u * ∑ v : V, x u v := by simp_rw [← Finset.mul_sum]
      _ = ∑ u : V, y u * 2 := by simp_rw [hx.deg_two]
      _ = 2 * ∑ u : V, y u := by rw [Finset.mul_sum]; refine Finset.sum_congr rfl fun u _ => by ring
  have hlhs_y2 : ∑ u : V, ∑ v : V, y v * x u v = 2 * ∑ v : V, y v := by
    rw [Finset.sum_comm]
    calc ∑ v : V, ∑ u : V, y v * x u v
        = ∑ v : V, y v * ∑ u : V, x v u := by
            refine Finset.sum_congr rfl fun v _ => ?_
            rw [Finset.mul_sum]
            exact Finset.sum_congr rfl fun u _ => by rw [hx.symm u v]
      _ = ∑ v : V, y v * 2 := by simp_rw [hx.deg_two]
      _ = 2 * ∑ v : V, y v := by rw [Finset.mul_sum]; refine Finset.sum_congr rfl fun v _ => by ring
  have hlhs_z :
      ∑ u : V, ∑ v : V, (∑ S : Finset V, (if (u ∈ S) ≠ (v ∈ S) then z S else 0)) * x u v
        = ∑ S : Finset V, z S * (2 * cutWeight x S) := by
    have hstep1 : ∀ u v : V,
        (∑ S : Finset V, (if (u ∈ S) ≠ (v ∈ S) then z S else 0)) * x u v =
          ∑ S : Finset V, z S * (if (u ∈ S) ≠ (v ∈ S) then x u v else 0) := fun u v => by
      rw [Finset.sum_mul]
      refine Finset.sum_congr rfl fun S _ => ?_
      split_ifs <;> ring
    simp_rw [hstep1]
    have hswap : ∀ u : V,
        ∑ v : V, ∑ S : Finset V, z S * (if (u ∈ S) ≠ (v ∈ S) then x u v else 0) =
          ∑ S : Finset V, ∑ v : V, z S * (if (u ∈ S) ≠ (v ∈ S) then x u v else 0) := fun u =>
      Finset.sum_comm
    calc ∑ u : V, ∑ v : V, ∑ S : Finset V, z S * (if (u ∈ S) ≠ (v ∈ S) then x u v else 0)
        = ∑ u : V, ∑ S : Finset V, ∑ v : V, z S * (if (u ∈ S) ≠ (v ∈ S) then x u v else 0) := by
            simp_rw [hswap]
      _ = ∑ S : Finset V, ∑ u : V, ∑ v : V, z S * (if (u ∈ S) ≠ (v ∈ S) then x u v else 0) :=
            Finset.sum_comm
      _ = ∑ S : Finset V, z S * ∑ u : V, ∑ v : V, (if (u ∈ S) ≠ (v ∈ S) then x u v else 0) := by
            refine Finset.sum_congr rfl fun S _ => ?_
            simp_rw [← Finset.mul_sum]
      _ = ∑ S : Finset V, z S * (2 * cutWeight x S) := by
            refine Finset.sum_congr rfl fun S _ => ?_
            rw [double_sum_cut_indicator x hx.symm S]
  have hcut_ge : 4 * ∑ S : Finset V, z S ≤ ∑ S : Finset V, z S * (2 * cutWeight x S) := by
    rw [Finset.mul_sum]
    refine Finset.sum_le_sum fun S _ => ?_
    by_cases hemp : S = ∅ ∨ S = Finset.univ
    · rw [hd.z_proper S hemp]; ring_nf; exact le_rfl
    · push_neg at hemp
      have hne : S.Nonempty := Finset.nonempty_iff_ne_empty.mpr hemp.1
      have h2 : 2 ≤ cutWeight x S := hx.subtour S hne hemp.2
      nlinarith [hd.z_nonneg S]
  have hexpand :
      ∑ u : V, ∑ v : V,
        (y u + y v + ∑ S : Finset V, (if (u ∈ S) ≠ (v ∈ S) then z S else 0)) * x u v
      = (∑ u : V, ∑ v : V, y u * x u v) + (∑ u : V, ∑ v : V, y v * x u v) +
        ∑ u : V, ∑ v : V, (∑ S : Finset V, (if (u ∈ S) ≠ (v ∈ S) then z S else 0)) * x u v := by
    have ha : ∀ u v : V,
        (y u + y v + ∑ S : Finset V, (if (u ∈ S) ≠ (v ∈ S) then z S else 0)) * x u v =
          (y u * x u v + y v * x u v) +
            (∑ S : Finset V, (if (u ∈ S) ≠ (v ∈ S) then z S else 0)) * x u v := fun u v => by ring
    simp_rw [ha, Finset.sum_add_distrib]
  rw [hexpand, hlhs_y1, hlhs_y2, hlhs_z] at hsum
  linarith

/-- Cyclic successor on `Fin n` (wrapping modulo `n`). -/
def tourNext {n : ℕ} [NeZero n] (i : Fin n) : Fin n :=
  ⟨(i.val + 1) % n, Nat.mod_lt _ (NeZero.pos n)⟩

/-- Cost of a Hamiltonian cycle `π : Fin n ≃ V` under edge cost `c`. -/
def tourCost {V : Type*} {n : ℕ} [NeZero n] (c : V → V → ℚ) (π : Fin n ≃ V) : ℚ :=
  ∑ i : Fin n, c (π i) (π (tourNext i))

/-- **Convex-Combination-of-Tours Averaging Principle**:
If a probability distribution `λ` over tours `π_i` has expected cost `≤ B`,
then some tour in the family has cost `≤ B`. -/
theorem convex_comb_tours_bound {V ι : Type*} [Fintype ι] {n : ℕ} [NeZero n]
    (c : V → V → ℚ) (tours : ι → (Fin n ≃ V)) (lam : ι → ℚ) (B : ℚ)
    (hlam_nonneg : ∀ i, 0 ≤ lam i)
    (hlam_sum : ∑ i : ι, lam i = 1)
    (hbound : ∑ i : ι, lam i * tourCost c (tours i) ≤ B) :
    ∃ i : ι, tourCost c (tours i) ≤ B := by
  by_contra h
  push_neg at h
  have hgt : B < ∑ i : ι, lam i * tourCost c (tours i) := by
    have hne : ∃ i : ι, 0 < lam i := by
      by_contra hall
      push_neg at hall
      have h0 : ∑ i : ι, lam i ≤ 0 := Finset.sum_nonpos fun i _ => hall i
      linarith
    rcases hne with ⟨i₀, hi₀⟩
    have hsum_gt : ∑ i : ι, lam i * B < ∑ i : ι, lam i * tourCost c (tours i) :=
      Finset.sum_lt_sum
        (fun i _ => mul_le_mul_of_nonneg_left (le_of_lt (h i)) (hlam_nonneg i))
        ⟨i₀, Finset.mem_univ i₀, mul_lt_mul_of_pos_left (h i₀) hi₀⟩
    rw [← Finset.sum_mul, hlam_sum, one_mul] at hsum_gt
    exact hsum_gt
  linarith

/-- **Abstract Spanning-Tree + T-Join (`β`-Parity-Correction) Decomposition**:
Given a distribution `μ` over spanning trees `T_i` with `E[cost(T_i)] ≤ α * HK` and
parity-correction `O(T_i)`-joins with `E[cost(J_i)] ≤ β * HK`, shortcutting each Eulerian
multigraph `T_i ∪ J_i` yields a Hamiltonian cycle of cost `≤ (α + β) * HK`. -/
theorem beta_parity_correction_bound {V ι : Type*} [Fintype V] [Fintype ι] {n : ℕ} [NeZero n]
    (c x : V → V → ℚ) (mu treeCost joinCost : ι → ℚ) (tours : ι → (Fin n ≃ V))
    (alpha beta : ℚ)
    (hmu_nonneg : ∀ i, 0 ≤ mu i)
    (hmu_sum : ∑ i : ι, mu i = 1)
    (htree : ∑ i : ι, mu i * treeCost i ≤ alpha * hkCost c x)
    (hjoin : ∑ i : ι, mu i * joinCost i ≤ beta * hkCost c x)
    (hshortcut : ∀ i, tourCost c (tours i) ≤ treeCost i + joinCost i) :
    ∃ i : ι, tourCost c (tours i) ≤ (alpha + beta) * hkCost c x := by
  refine convex_comb_tours_bound c tours mu ((alpha + beta) * hkCost c x) hmu_nonneg hmu_sum ?_
  calc ∑ i : ι, mu i * tourCost c (tours i)
      ≤ ∑ i : ι, mu i * (treeCost i + joinCost i) :=
        Finset.sum_le_sum fun i _ => mul_le_mul_of_nonneg_left (hshortcut i) (hmu_nonneg i)
    _ = (∑ i : ι, mu i * treeCost i) + (∑ i : ι, mu i * joinCost i) := by
        simp_rw [mul_add, Finset.sum_add_distrib]
    _ ≤ alpha * hkCost c x + beta * hkCost c x := add_le_add htree hjoin
    _ = (alpha + beta) * hkCost c x := by ring

/-- **Wolsey–Christofides `3/2` Decomposition Theorem** (`α = 1`, `β = 1/2`). -/
theorem wolsey_christofides_3_2_decomposition {V ι : Type*} [Fintype V] [Fintype ι]
    {n : ℕ} [NeZero n]
    (c x : V → V → ℚ) (mu treeCost joinCost : ι → ℚ) (tours : ι → (Fin n ≃ V))
    (hmu_nonneg : ∀ i, 0 ≤ mu i)
    (hmu_sum : ∑ i : ι, mu i = 1)
    (htree : ∑ i : ι, mu i * treeCost i ≤ hkCost c x)
    (hjoin : ∑ i : ι, mu i * joinCost i ≤ (1 / 2 : ℚ) * hkCost c x)
    (hshortcut : ∀ i, tourCost c (tours i) ≤ treeCost i + joinCost i) :
    ∃ i : ι, tourCost c (tours i) ≤ (3 / 2 : ℚ) * hkCost c x := by
  have h := beta_parity_correction_bound c x mu treeCost joinCost tours 1 (1 / 2)
    hmu_nonneg hmu_sum (by simpa using htree) hjoin hshortcut
  rw [show (1 : ℚ) + 1 / 2 = 3 / 2 by norm_num] at h
  exact h

/-- **Boyd–Carr `4/3` Parity-Correction Criterion** (`α = 1`, `β = 1/3`). -/
theorem beta_parity_correction_4_3 {V ι : Type*} [Fintype V] [Fintype ι]
    {n : ℕ} [NeZero n]
    (c x : V → V → ℚ) (mu treeCost joinCost : ι → ℚ) (tours : ι → (Fin n ≃ V))
    (hmu_nonneg : ∀ i, 0 ≤ mu i)
    (hmu_sum : ∑ i : ι, mu i = 1)
    (htree : ∑ i : ι, mu i * treeCost i ≤ hkCost c x)
    (hjoin : ∑ i : ι, mu i * joinCost i ≤ (1 / 3 : ℚ) * hkCost c x)
    (hshortcut : ∀ i, tourCost c (tours i) ≤ treeCost i + joinCost i) :
    ∃ i : ι, tourCost c (tours i) ≤ (4 / 3 : ℚ) * hkCost c x := by
  have h := beta_parity_correction_bound c x mu treeCost joinCost tours 1 (1 / 3)
    hmu_nonneg hmu_sum (by simpa using htree) hjoin hshortcut
  rw [show (1 : ℚ) + 1 / 3 = 4 / 3 by norm_num] at h
  exact h

-- =============================================================================
-- SECTION 2: EXACT LOWER-BOUND FAMILY G_k (n = 3k + 2, ALL k ≥ 1)
-- =============================================================================

/-- Vertex type of the canonical 3-parallel-path graph `G_k` (`3k + 2` vertices):
two poles `poleU`, `poleV` and 3 internally disjoint paths of `k` internal vertices each. -/
inductive VertexGk (k : ℕ) where
  | poleU : VertexGk k
  | poleV : VertexGk k
  | mid (p : Fin 3) (i : Fin k) : VertexGk k
  deriving DecidableEq, Repr

/-- Equivalence `VertexGk k ≃ Option (Option (Fin 3 × Fin k))` giving `Fintype`. -/
def vertexGkEquivOption (k : ℕ) : VertexGk k ≃ Option (Option (Fin 3 × Fin k)) where
  toFun
    | .poleU => none
    | .poleV => some none
    | .mid p i => some (some (p, i))
  invFun
    | none => .poleU
    | some none => .poleV
    | some (some (p, i)) => .mid p i
  left_inv v := by cases v <;> rfl
  right_inv x := by rcases x with _ | _ | ⟨p, i⟩ <;> rfl

instance instFintypeVertexGk (k : ℕ) : Fintype (VertexGk k) :=
  Fintype.ofEquiv _ (vertexGkEquivOption k).symm

lemma card_vertexGk (k : ℕ) : Fintype.card (VertexGk k) = 3 * k + 2 := by
  rw [Fintype.card_congr (vertexGkEquivOption k)]
  simp only [Fintype.card_option, Fintype.card_prod, Fintype.card_fin]

lemma sum_vertexGk {α : Type*} [AddCommMonoid α] (k : ℕ) (f : VertexGk k → α) :
    ∑ v : VertexGk k, f v = f .poleU + f .poleV + ∑ p : Fin 3, ∑ i : Fin k, f (.mid p i) := by
  rw [Fintype.sum_equiv (vertexGkEquivOption k) _ (fun x => f ((vertexGkEquivOption k).symm x))
    (fun v => by simp)]
  simp only [Fintype.sum_option, Fintype.sum_prod_type]
  change f .poleU + (f .poleV + ∑ p : Fin 3, ∑ i : Fin k, f (.mid p i)) = _
  rw [add_assoc]

/-- Exact closed-form natural-number shortest-path distance on `G_k`. -/
def distGkNat (k : ℕ) : VertexGk k → VertexGk k → ℕ
  | .poleU, .poleU => 0
  | .poleV, .poleV => 0
  | .poleU, .poleV => k + 1
  | .poleV, .poleU => k + 1
  | .poleU, .mid _ i => i.val + 1
  | .mid _ i, .poleU => i.val + 1
  | .poleV, .mid _ i => k - i.val
  | .mid _ i, .poleV => k - i.val
  | .mid p i, .mid q j =>
      if p = q then (i.val - j.val) + (j.val - i.val)
      else min ((i.val + 1) + (j.val + 1)) ((k - i.val) + (k - j.val))

/-- Rational shortest-path metric `distGk k` on `G_k`. -/
def distGk (k : ℕ) (a b : VertexGk k) : ℚ := (distGkNat k a b : ℚ)

lemma distGkNat_self (k : ℕ) (a : VertexGk k) : distGkNat k a a = 0 := by
  cases a with
  | poleU => rfl
  | poleV => rfl
  | mid p i => simp [distGkNat]

lemma distGkNat_symm (k : ℕ) (a b : VertexGk k) : distGkNat k a b = distGkNat k b a := by
  cases a <;> cases b <;> simp only [distGkNat]
  rename_i p i q j
  by_cases h : p = q
  · subst h; simp only [ite_true]; omega
  · have h' : q ≠ p := Ne.symm h
    simp only [h, h', ite_false]; omega

lemma distGkNat_triangle (k : ℕ) (a b c : VertexGk k) :
    distGkNat k a c ≤ distGkNat k a b + distGkNat k b c := by
  cases a with
  | poleU =>
    cases b with
    | poleU => simp [distGkNat]
    | poleV =>
      cases c with
      | poleU => simp [distGkNat]
      | poleV => simp [distGkNat]
      | mid q j => simp only [distGkNat]; have := j.isLt; omega
    | mid p i =>
      cases c with
      | poleU => simp [distGkNat]
      | poleV => simp only [distGkNat]; have := i.isLt; omega
      | mid q j =>
        simp only [distGkNat]
        have hi := i.isLt; have hj := j.isLt
        by_cases h : p = q <;> simp only [h, ite_true, ite_false] <;> omega
  | poleV =>
    cases b with
    | poleU =>
      cases c with
      | poleU => simp [distGkNat]
      | poleV => simp [distGkNat]
      | mid q j => simp only [distGkNat]; have := j.isLt; omega
    | poleV => simp [distGkNat]
    | mid p i =>
      cases c with
      | poleU => simp only [distGkNat]; have := i.isLt; omega
      | poleV => simp [distGkNat]
      | mid q j =>
        simp only [distGkNat]
        have hi := i.isLt; have hj := j.isLt
        by_cases h : p = q <;> simp only [h, ite_true, ite_false] <;> omega
  | mid p i =>
    cases b with
    | poleU =>
      cases c with
      | poleU => simp [distGkNat]
      | poleV => simp only [distGkNat]; have := i.isLt; omega
      | mid q j =>
        simp only [distGkNat]
        have hi := i.isLt; have hj := j.isLt
        by_cases h : p = q <;> simp only [h, ite_true, ite_false] <;> omega
    | poleV =>
      cases c with
      | poleU => simp only [distGkNat]; have := i.isLt; omega
      | poleV => simp [distGkNat]
      | mid q j =>
        simp only [distGkNat]
        have hi := i.isLt; have hj := j.isLt
        by_cases h : p = q <;> simp only [h, ite_true, ite_false] <;> omega
    | mid r l =>
      cases c with
      | poleU =>
        simp only [distGkNat]
        have hi := i.isLt; have hl := l.isLt
        by_cases h : p = r <;> simp only [h, ite_true, ite_false] <;> omega
      | poleV =>
        simp only [distGkNat]
        have hi := i.isLt; have hl := l.isLt
        by_cases h : p = r <;> simp only [h, ite_true, ite_false] <;> omega
      | mid q j =>
        simp only [distGkNat]
        have hi := i.isLt; have hl := l.isLt; have hj := j.isLt
        by_cases hpr : p = r <;> by_cases hrq : r = q
        · subst hpr; subst hrq; simp only [ite_true]; omega
        · subst hpr; simp only [hrq, ite_true, ite_false]; omega
        · subst hrq; simp only [hpr, ite_true, ite_false]; omega
        · by_cases hpq : p = q
          · subst hpq; simp only [hpr, Ne.symm hpr, ite_true, ite_false]; omega
          · simp only [hpq, hpr, hrq, ite_false]; omega

/-- `distGk k` is a genuine symmetric metric on `VertexGk k` for all `k`. -/
theorem distGk_isMetric (k : ℕ) : IsMetric (distGk k) where
  nonneg _ _ := Nat.cast_nonneg _
  self_zero a := by simp [distGk, distGkNat_self]
  symm a b := by simp [distGk, distGkNat_symm]
  triangle a b c := by
    unfold distGk
    exact_mod_cast distGkNat_triangle k a b c

-- -----------------------------------------------------------------------------
-- 2.1 Explicit Held–Karp Primal Solution `xGk k` (Unified via 3 Additive Layers)
-- -----------------------------------------------------------------------------

/-- Pole-`u` gadget layer: `2/3` on `(poleU, mid p 0)` and `1/6` on `(mid p 0, mid q 0)` (`p ≠ q`). -/
def xU (k : ℕ) : VertexGk k → VertexGk k → ℚ
  | .poleU, .mid _ i => if i.val = 0 then 2 / 3 else 0
  | .mid _ i, .poleU => if i.val = 0 then 2 / 3 else 0
  | .mid p i, .mid q j => if i.val = 0 ∧ j.val = 0 ∧ p ≠ q then 1 / 6 else 0
  | _, _ => 0

/-- Pole-`v` gadget layer: `2/3` on `(poleV, mid p (k-1))` and `1/6` on `(mid p (k-1), mid q (k-1))`. -/
def xV (k : ℕ) : VertexGk k → VertexGk k → ℚ
  | .poleV, .mid _ i => if i.val + 1 = k then 2 / 3 else 0
  | .mid _ i, .poleV => if i.val + 1 = k then 2 / 3 else 0
  | .mid p i, .mid q j => if i.val + 1 = k ∧ j.val + 1 = k ∧ p ≠ q then 1 / 6 else 0
  | _, _ => 0

/-- Internal path layer: `1` on consecutive vertices `(mid p i, mid p j)` with `|i - j| = 1`. -/
def xPath (k : ℕ) : VertexGk k → VertexGk k → ℚ
  | .mid p i, .mid q j => if p = q ∧ (i.val + 1 = j.val ∨ j.val + 1 = i.val) then 1 else 0
  | _, _ => 0

/-- Canonical optimal Held–Karp primal solution on `G_k` (`k ≥ 1`). -/
def xGk (k : ℕ) (a b : VertexGk k) : ℚ :=
  xU k a b + xV k a b + xPath k a b

lemma xU_symm (k : ℕ) (a b : VertexGk k) : xU k a b = xU k b a := by
  cases a <;> cases b <;> simp only [xU]
  rename_i p i q j
  by_cases h : i.val = 0 ∧ j.val = 0 ∧ p ≠ q
  · have h' : j.val = 0 ∧ i.val = 0 ∧ q ≠ p := ⟨h.2.1, h.1, Ne.symm h.2.2⟩
    simp [h, h']
  · have h' : ¬(j.val = 0 ∧ i.val = 0 ∧ q ≠ p) := fun ⟨hj, hi, hqp⟩ => h ⟨hi, hj, Ne.symm hqp⟩
    simp [h, h']

lemma xV_symm (k : ℕ) (a b : VertexGk k) : xV k a b = xV k b a := by
  cases a <;> cases b <;> simp only [xV]
  rename_i p i q j
  by_cases h : i.val + 1 = k ∧ j.val + 1 = k ∧ p ≠ q
  · have h' : j.val + 1 = k ∧ i.val + 1 = k ∧ q ≠ p := ⟨h.2.1, h.1, Ne.symm h.2.2⟩
    simp [h, h']
  · have h' : ¬(j.val + 1 = k ∧ i.val + 1 = k ∧ q ≠ p) :=
      fun ⟨hj, hi, hqp⟩ => h ⟨hi, hj, Ne.symm hqp⟩
    simp [h, h']

lemma xPath_symm (k : ℕ) (a b : VertexGk k) : xPath k a b = xPath k b a := by
  cases a <;> cases b <;> simp only [xPath]
  rename_i p i q j
  by_cases h1 : p = q ∧ (i.val + 1 = j.val ∨ j.val + 1 = i.val)
  · have h2 : q = p ∧ (j.val + 1 = i.val ∨ i.val + 1 = j.val) := ⟨h1.1.symm, h1.2.symm⟩
    rw [if_pos h1, if_pos h2]
  · have h2 : ¬(q = p ∧ (j.val + 1 = i.val ∨ i.val + 1 = j.val)) :=
      fun ⟨a, b⟩ => h1 ⟨a.symm, b.symm⟩
    rw [if_neg h1, if_neg h2]

lemma xGk_symm (k : ℕ) (a b : VertexGk k) : xGk k a b = xGk k b a := by
  unfold xGk; rw [xU_symm, xV_symm, xPath_symm]

lemma xGk_diag_zero (k : ℕ) (a : VertexGk k) : xGk k a a = 0 := by
  cases a with
  | poleU => simp [xGk, xU, xV, xPath]
  | poleV => simp [xGk, xU, xV, xPath]
  | mid p i => simp [xGk, xU, xV, xPath]

lemma xU_nonneg (k : ℕ) (a b : VertexGk k) : 0 ≤ xU k a b := by
  cases a <;> cases b <;> simp only [xU] <;> (try split_ifs) <;> norm_num

lemma xV_nonneg (k : ℕ) (a b : VertexGk k) : 0 ≤ xV k a b := by
  cases a <;> cases b <;> simp only [xV] <;> (try split_ifs) <;> norm_num

lemma xPath_nonneg (k : ℕ) (a b : VertexGk k) : 0 ≤ xPath k a b := by
  cases a <;> cases b <;> simp only [xPath] <;> (try split_ifs) <;> norm_num

lemma xGk_nonneg (k : ℕ) (a b : VertexGk k) : 0 ≤ xGk k a b := by
  unfold xGk; linarith [xU_nonneg k a b, xV_nonneg k a b, xPath_nonneg k a b]

lemma xGk_le_one (k : ℕ) (a b : VertexGk k) : xGk k a b ≤ 1 := by
  cases a <;> cases b <;> simp only [xGk, xU, xV, xPath]
  · norm_num
  · norm_num
  · split_ifs <;> norm_num
  · norm_num
  · norm_num
  · split_ifs <;> norm_num
  · split_ifs <;> norm_num
  · split_ifs <;> norm_num
  · rename_i p i q j
    by_cases hpq : p = q
    · subst hpq; simp only [ne_eq, not_true_eq_false, and_false, ite_false, ite_true, true_and]
      split_ifs <;> norm_num
    · simp only [hpq, false_and, ite_false, ne_eq, not_false_eq_true, and_true]
      split_ifs <;> norm_num

lemma sum_fin_eq_zero {k : ℕ} (hk : 1 ≤ k) (c : ℚ) :
    ∑ i : Fin k, (if i.val = 0 then c else 0) = c := by
  have h0 : (⟨0, by omega⟩ : Fin k) ∈ Finset.univ := Finset.mem_univ _
  rw [Finset.sum_eq_single ⟨0, by omega⟩]
  · simp
  · intro b _ hb
    have : b.val ≠ 0 := fun h => hb (Fin.ext h)
    simp [this]
  · intro h; exact absurd h0 h

lemma sum_fin_eq_last {k : ℕ} (hk : 1 ≤ k) (c : ℚ) :
    ∑ i : Fin k, (if i.val + 1 = k then c else 0) = c := by
  have hl : (⟨k - 1, by omega⟩ : Fin k) ∈ Finset.univ := Finset.mem_univ _
  rw [Finset.sum_eq_single ⟨k - 1, by omega⟩]
  · simp; omega
  · intro b _ hb
    have : b.val + 1 ≠ k := fun h => hb (Fin.ext (by simp; omega))
    simp [this]
  · intro h; exact absurd hl h

lemma sum_fin3_ne (p : Fin 3) (c : ℚ) :
    ∑ q : Fin 3, (if p ≠ q then c else 0) = 2 * c := by
  fin_cases p <;> simp [Fin.sum_univ_three] <;> ring

lemma xGk_deg_two {k : ℕ} (hk : 1 ≤ k) (a : VertexGk k) : ∑ b : VertexGk k, xGk k a b = 2 := by
  rw [sum_vertexGk]
  cases a with
  | poleU =>
    simp only [xGk, xU, xV, xPath, add_zero, zero_add]
    simp_rw [sum_fin_eq_zero hk]
    simp [Fin.sum_univ_three]; norm_num
  | poleV =>
    simp only [xGk, xU, xV, xPath, add_zero, zero_add]
    simp_rw [sum_fin_eq_last hk]
    simp [Fin.sum_univ_three]; norm_num
  | mid p i =>
    have hsplit :
        (xGk k (.mid p i) .poleU + xGk k (.mid p i) .poleV +
          ∑ q : Fin 3, ∑ j : Fin k, xGk k (.mid p i) (.mid q j)) =
        (xU k (.mid p i) .poleU + ∑ q : Fin 3, ∑ j : Fin k, xU k (.mid p i) (.mid q j)) +
        (xV k (.mid p i) .poleV + ∑ q : Fin 3, ∑ j : Fin k, xV k (.mid p i) (.mid q j)) +
        (∑ q : Fin 3, ∑ j : Fin k, xPath k (.mid p i) (.mid q j)) := by
      simp only [xGk, xU, xV, xPath, Finset.sum_add_distrib]
      ring
    rw [hsplit]
    have hdegU : xU k (.mid p i) .poleU +
        ∑ q : Fin 3, ∑ j : Fin k, xU k (.mid p i) (.mid q j) =
        if i.val = 0 then 1 else 0 := by
      by_cases hi : i.val = 0
      · simp only [xU, hi, true_and, ite_true]
        have h1 : ∀ q : Fin 3,
            ∑ j : Fin k, (if j.val = 0 ∧ p ≠ q then (1 / 6 : ℚ) else 0) =
              if p ≠ q then 1 / 6 else 0 := fun q => by
          by_cases hpq : p ≠ q
          · rw [if_pos hpq]
            have heq : ∀ j : Fin k, (if j.val = 0 ∧ p ≠ q then (1 / 6 : ℚ) else 0) =
                (if j.val = 0 then (1 / 6 : ℚ) else 0) := fun j => by simp [hpq]
            simp_rw [heq]; exact sum_fin_eq_zero hk _
          · simp [hpq]
        simp_rw [h1, sum_fin3_ne]
        norm_num
      · simp [xU, hi]
    have hdegV : xV k (.mid p i) .poleV +
        ∑ q : Fin 3, ∑ j : Fin k, xV k (.mid p i) (.mid q j) =
        if i.val + 1 = k then 1 else 0 := by
      by_cases hi : i.val + 1 = k
      · simp only [xV, hi, true_and, ite_true]
        have h1 : ∀ q : Fin 3,
            ∑ j : Fin k, (if j.val + 1 = k ∧ p ≠ q then (1 / 6 : ℚ) else 0) =
              if p ≠ q then 1 / 6 else 0 := fun q => by
          by_cases hpq : p ≠ q
          · rw [if_pos hpq]
            have heq : ∀ j : Fin k, (if j.val + 1 = k ∧ p ≠ q then (1 / 6 : ℚ) else 0) =
                (if j.val + 1 = k then (1 / 6 : ℚ) else 0) := fun j => by simp [hpq]
            simp_rw [heq]; exact sum_fin_eq_last hk _
          · simp [hpq]
        simp_rw [h1, sum_fin3_ne]
        norm_num
      · simp [xV, hi]
    have hdegP : ∑ q : Fin 3, ∑ j : Fin k, xPath k (.mid p i) (.mid q j) =
        (if 0 < i.val then (1 : ℚ) else 0) + (if i.val + 1 < k then 1 else 0) := by
      simp only [xPath]
      rw [Finset.sum_eq_single p]
      · simp only [true_and]
        have hdisj : ∀ j : Fin k,
            (if i.val + 1 = j.val ∨ j.val + 1 = i.val then (1 : ℚ) else 0) =
              (if j.val + 1 = i.val then 1 else 0) + (if i.val + 1 = j.val then 1 else 0) := by
          intro j
          by_cases h1 : j.val + 1 = i.val <;> by_cases h2 : i.val + 1 = j.val
          · omega
          · simp [h1, h2]
          · simp [h1, h2]
          · simp [h1, h2]
        simp_rw [hdisj, Finset.sum_add_distrib]
        congr 1
        · by_cases h0 : 0 < i.val
          · rw [Finset.sum_eq_single ⟨i.val - 1, by omega⟩]
            · simp [h0]; omega
            · intro j _ hj; have : j.val + 1 ≠ i.val := fun h => hj (Fin.ext (by simp; omega)); simp [this]
            · intro h; exact absurd (Finset.mem_univ _) h
          · simp only [h0, ite_false]
            exact Finset.sum_eq_zero fun j _ => by
              have : j.val + 1 ≠ i.val := by omega
              simp [this]
        · by_cases hk' : i.val + 1 < k
          · rw [Finset.sum_eq_single ⟨i.val + 1, hk'⟩]
            · simp [hk']
            · intro j _ hj; have : i.val + 1 ≠ j.val := fun h => hj (Fin.ext (by simp; omega)); simp [this]
            · intro h; exact absurd (Finset.mem_univ _) h
          · simp only [hk', ite_false]
            exact Finset.sum_eq_zero fun j _ => by
              have := j.isLt
              have : i.val + 1 ≠ j.val := by omega
              simp [this]
      · intro q _ hqp
        exact Finset.sum_eq_zero fun j _ => by simp [Ne.symm hqp]
      · intro h; exact absurd (Finset.mem_univ p) h
    rw [hdegU, hdegV, hdegP]
    have hi := i.isLt
    by_cases h1 : i.val = 0 <;> by_cases h2 : i.val + 1 = k
    · have h3 : ¬(0 < i.val) := by omega
      have h4 : ¬(i.val + 1 < k) := by omega
      rw [if_pos h1, if_pos h2, if_neg h3, if_neg h4]; norm_num
    · have h3 : ¬(0 < i.val) := by omega
      have h4 : i.val + 1 < k := by omega
      rw [if_pos h1, if_neg h2, if_neg h3, if_pos h4]; norm_num
    · have h3 : 0 < i.val := by omega
      have h4 : ¬(i.val + 1 < k) := by omega
      rw [if_neg h1, if_pos h2, if_pos h3, if_neg h4]; norm_num
    · have h3 : 0 < i.val := by omega
      have h4 : i.val + 1 < k := by omega
      rw [if_neg h1, if_neg h2, if_pos h3, if_pos h4]; norm_num

/-- Local cut value of a 4-vertex gadget `{pole, w0, w1, w2}` (`pole ∉ S`). -/
def gadgetVal (b0 b1 b2 : Bool) : ℚ :=
  match b0, b1, b2 with
  | false, false, false => 0
  | true, false, false => 1
  | false, true, false => 1
  | false, false, true => 1
  | true, true, false => 5 / 3
  | true, false, true => 5 / 3
  | false, true, true => 5 / 3
  | true, true, true => 2

lemma cutWeight_xU_eq {k : ℕ} (hk : 1 ≤ k) (S : Finset (VertexGk k))
    (hu : VertexGk.poleU ∉ S) :
    cutWeight (xU k) S =
      gadgetVal
        (decide (VertexGk.mid 0 ⟨0, by omega⟩ ∈ S))
        (decide (VertexGk.mid 1 ⟨0, by omega⟩ ∈ S))
        (decide (VertexGk.mid 2 ⟨0, by omega⟩ ∈ S)) := by
  let w : Fin 3 → VertexGk k := fun p => .mid p ⟨0, by omega⟩
  have hcut : cutWeight (xU k) S =
      (1 / 2 : ℚ) * ∑ a : VertexGk k, ∑ b : VertexGk k,
        (if (a ∈ S) ≠ (b ∈ S) then xU k a b else 0) := by
    rw [double_sum_cut_indicator (xU k) (xU_symm k) S]; ring
  rw [hcut]
  have heval : ∀ a : VertexGk k,
      ∑ b : VertexGk k, (if (a ∈ S) ≠ (b ∈ S) then xU k a b else 0) =
      match a with
      | .poleU => ∑ p : Fin 3, if w p ∈ S then (2 / 3 : ℚ) else 0
      | .poleV => 0
      | .mid p i =>
          if i.val = 0 then
            (if VertexGk.mid p i ∈ S then (2 / 3 : ℚ) else 0) +
            ∑ q : Fin 3, if p ≠ q ∧ ((VertexGk.mid p i ∈ S) ≠ (w q ∈ S))
              then (1 / 6 : ℚ) else 0
          else 0 := by
    intro a
    rw [sum_vertexGk]
    cases a with
    | poleU =>
      simp only [xU, ite_self, add_zero, zero_add, hu]
      refine Finset.sum_congr rfl fun p _ => ?_
      rw [Finset.sum_eq_single ⟨0, by omega⟩]
      · simp [w]
      · intro j _ hj; have : j.val ≠ 0 := fun h => hj (Fin.ext h); simp [this]
      · intro h; exact absurd (Finset.mem_univ _) h
    | poleV => simp [xU]
    | mid p i =>
      by_cases hi : i.val = 0
      · simp only [xU, hi, ite_true, ite_self, add_zero, hu, ne_eq, true_and]
        have h1 : (if ¬(VertexGk.mid p i ∈ S) = False then (2 / 3 : ℚ) else 0) =
            if VertexGk.mid p i ∈ S then (2 / 3 : ℚ) else 0 := by
          by_cases hmem : VertexGk.mid p i ∈ S <;> simp [hmem]
        rw [h1]
        refine congrArg ((if VertexGk.mid p i ∈ S then (2 / 3 : ℚ) else 0) + ·) ?_
        refine Finset.sum_congr rfl fun q _ => ?_
        rw [Finset.sum_eq_single ⟨0, by omega⟩]
        · by_cases h1 : (VertexGk.mid p i ∈ S) ≠ (w q ∈ S) <;>
            by_cases h2 : p ≠ q <;> simp [w, h1, h2]
        · intro j _ hj; have : j.val ≠ 0 := fun h => hj (Fin.ext h); simp [this]
        · intro h; exact absurd (Finset.mem_univ _) h
      · simp [xU, hi]
  simp_rw [heval]
  rw [sum_vertexGk]
  have hmid : ∀ p : Fin 3,
      ∑ i : Fin k,
        (if i.val = 0 then
          (if VertexGk.mid p i ∈ S then (2 / 3 : ℚ) else 0) +
          ∑ q : Fin 3, if p ≠ q ∧ ((VertexGk.mid p i ∈ S) ≠ (w q ∈ S))
            then (1 / 6 : ℚ) else 0
        else 0) =
      (if w p ∈ S then (2 / 3 : ℚ) else 0) +
      ∑ q : Fin 3, if p ≠ q ∧ ((w p ∈ S) ≠ (w q ∈ S)) then (1 / 6 : ℚ) else 0 := fun p => by
    rw [Finset.sum_eq_single ⟨0, by omega⟩]
    · simp [w]
    · intro j _ hj; have : j.val ≠ 0 := fun h => hj (Fin.ext h); simp [this]
    · intro h; exact absurd (Finset.mem_univ _) h
  simp_rw [hmid]
  simp only [add_zero, Fin.sum_univ_three, w]
  by_cases h0 : VertexGk.mid 0 ⟨0, by omega⟩ ∈ S <;>
    by_cases h1 : VertexGk.mid 1 ⟨0, by omega⟩ ∈ S <;>
    by_cases h2 : VertexGk.mid 2 ⟨0, by omega⟩ ∈ S <;>
    simp [gadgetVal, h0, h1, h2] <;> norm_num

lemma cutWeight_xV_eq_not_mem {k : ℕ} (hk : 1 ≤ k) (S : Finset (VertexGk k))
    (hv : VertexGk.poleV ∉ S) :
    cutWeight (xV k) S =
      gadgetVal
        (decide (VertexGk.mid 0 ⟨k - 1, by omega⟩ ∈ S))
        (decide (VertexGk.mid 1 ⟨k - 1, by omega⟩ ∈ S))
        (decide (VertexGk.mid 2 ⟨k - 1, by omega⟩ ∈ S)) := by
  let w : Fin 3 → VertexGk k := fun p => .mid p ⟨k - 1, by omega⟩
  have hcut : cutWeight (xV k) S =
      (1 / 2 : ℚ) * ∑ a : VertexGk k, ∑ b : VertexGk k,
        (if (a ∈ S) ≠ (b ∈ S) then xV k a b else 0) := by
    rw [double_sum_cut_indicator (xV k) (xV_symm k) S]; ring
  rw [hcut]
  have heval : ∀ a : VertexGk k,
      ∑ b : VertexGk k, (if (a ∈ S) ≠ (b ∈ S) then xV k a b else 0) =
      match a with
      | .poleU => 0
      | .poleV => ∑ p : Fin 3, if w p ∈ S then (2 / 3 : ℚ) else 0
      | .mid p i =>
          if i.val + 1 = k then
            (if VertexGk.mid p i ∈ S then (2 / 3 : ℚ) else 0) +
            ∑ q : Fin 3, if p ≠ q ∧ ((VertexGk.mid p i ∈ S) ≠ (w q ∈ S))
              then (1 / 6 : ℚ) else 0
          else 0 := by
    intro a
    rw [sum_vertexGk]
    cases a with
    | poleU => simp [xV]
    | poleV =>
      simp only [xV, ite_self, add_zero, zero_add, hv]
      refine Finset.sum_congr rfl fun p _ => ?_
      rw [Finset.sum_eq_single ⟨k - 1, by omega⟩]
      · have hkm : (⟨k - 1, by omega⟩ : Fin k).val + 1 = k := by simp; omega
        simp [w, hkm]
      · intro j _ hj; have : j.val + 1 ≠ k := fun h => hj (Fin.ext (by simp; omega)); simp [this]
      · intro h; exact absurd (Finset.mem_univ _) h
    | mid p i =>
      by_cases hi : i.val + 1 = k
      · simp only [xV, hi, ite_true, ite_self, zero_add, hv, ne_eq, true_and]
        have h1 : (if ¬(VertexGk.mid p i ∈ S) = False then (2 / 3 : ℚ) else 0) =
            if VertexGk.mid p i ∈ S then (2 / 3 : ℚ) else 0 := by
          by_cases hmem : VertexGk.mid p i ∈ S <;> simp [hmem]
        rw [h1]
        refine congrArg ((if VertexGk.mid p i ∈ S then (2 / 3 : ℚ) else 0) + ·) ?_
        refine Finset.sum_congr rfl fun q _ => ?_
        rw [Finset.sum_eq_single ⟨k - 1, by omega⟩]
        · have hkm : (⟨k - 1, by omega⟩ : Fin k).val + 1 = k := by simp; omega
          by_cases h1 : (VertexGk.mid p i ∈ S) ≠ (w q ∈ S) <;>
            by_cases h2 : p ≠ q <;> simp [w, hkm, h1, h2]
        · intro j _ hj; have : j.val + 1 ≠ k := fun h => hj (Fin.ext (by simp; omega)); simp [this]
        · intro h; exact absurd (Finset.mem_univ _) h
      · simp [xV, hi]
  simp_rw [heval]
  rw [sum_vertexGk]
  have hmid : ∀ p : Fin 3,
      ∑ i : Fin k,
        (if i.val + 1 = k then
          (if VertexGk.mid p i ∈ S then (2 / 3 : ℚ) else 0) +
          ∑ q : Fin 3, if p ≠ q ∧ ((VertexGk.mid p i ∈ S) ≠ (w q ∈ S))
            then (1 / 6 : ℚ) else 0
        else 0) =
      (if w p ∈ S then (2 / 3 : ℚ) else 0) +
      ∑ q : Fin 3, if p ≠ q ∧ ((w p ∈ S) ≠ (w q ∈ S)) then (1 / 6 : ℚ) else 0 := fun p => by
    rw [Finset.sum_eq_single ⟨k - 1, by omega⟩]
    · have hkm : (⟨k - 1, by omega⟩ : Fin k).val + 1 = k := by simp; omega
      simp [w, hkm]
    · intro j _ hj; have : j.val + 1 ≠ k := fun h => hj (Fin.ext (by simp; omega)); simp [this]
    · intro h; exact absurd (Finset.mem_univ _) h
  simp_rw [hmid]
  simp only [zero_add, Fin.sum_univ_three, w]
  by_cases h0 : VertexGk.mid 0 ⟨k - 1, by omega⟩ ∈ S <;>
    by_cases h1 : VertexGk.mid 1 ⟨k - 1, by omega⟩ ∈ S <;>
    by_cases h2 : VertexGk.mid 2 ⟨k - 1, by omega⟩ ∈ S <;>
    simp [gadgetVal, h0, h1, h2] <;> norm_num

lemma cutWeight_xV_eq_mem {k : ℕ} (hk : 1 ≤ k) (S : Finset (VertexGk k))
    (hv : VertexGk.poleV ∈ S) :
    cutWeight (xV k) S =
      gadgetVal
        (decide (VertexGk.mid 0 ⟨k - 1, by omega⟩ ∉ S))
        (decide (VertexGk.mid 1 ⟨k - 1, by omega⟩ ∉ S))
        (decide (VertexGk.mid 2 ⟨k - 1, by omega⟩ ∉ S)) := by
  rw [← cutWeight_compl (xV k) (xV_symm k) S]
  have hvc : VertexGk.poleV ∉ Sᶜ := by simp [hv]
  rw [cutWeight_xV_eq_not_mem hk Sᶜ hvc]
  simp

/-- Number of consecutive internal-path edges on path `p` crossing `S`. -/
def pathCrossTerm (k : ℕ) (S : Finset (VertexGk k)) (p : Fin 3) (j : Fin k) : ℚ :=
  if h : j.val + 1 < k then
    if (VertexGk.mid p j ∈ S) ≠ (VertexGk.mid p ⟨j.val + 1, h⟩ ∈ S) then 1 else 0
  else 0

def pathCrossCount (k : ℕ) (S : Finset (VertexGk k)) (p : Fin 3) : ℚ :=
  ∑ j : Fin k, pathCrossTerm k S p j

lemma pathCrossTerm_nonneg (k : ℕ) (S : Finset (VertexGk k)) (p : Fin 3) (j : Fin k) :
    0 ≤ pathCrossTerm k S p j := by
  unfold pathCrossTerm; split_ifs <;> norm_num

lemma pathCrossCount_nonneg (k : ℕ) (S : Finset (VertexGk k)) (p : Fin 3) :
    0 ≤ pathCrossCount k S p :=
  Finset.sum_nonneg fun j _ => pathCrossTerm_nonneg k S p j

lemma exists_pathCross_between {k : ℕ} (S : Finset (VertexGk k)) (p : Fin 3) :
    ∀ d a b (ha : a < k) (hb : b < k), b = a + d →
      (VertexGk.mid p ⟨a, ha⟩ ∈ S) ≠ (VertexGk.mid p ⟨b, hb⟩ ∈ S) →
      ∃ j : Fin k, a ≤ j.val ∧ j.val < b ∧ pathCrossTerm k S p j = 1
  | 0, a, b, ha, hb, hba, hne => by
      have : a = b := by omega
      subst this; exact absurd rfl hne
  | d + 1, a, b, ha, hb, hba, hne => by
      have ha1 : a + 1 < k := by omega
      by_cases hstep : (VertexGk.mid p ⟨a, ha⟩ ∈ S) ≠ (VertexGk.mid p ⟨a + 1, ha1⟩ ∈ S)
      · refine ⟨⟨a, ha⟩, le_rfl, by simp; omega, ?_⟩
        simp [pathCrossTerm, ha1, hstep]
      · push_neg at hstep
        have hne' : (VertexGk.mid p ⟨a + 1, ha1⟩ ∈ S) ≠ (VertexGk.mid p ⟨b, hb⟩ ∈ S) := by
          rw [← hstep]; exact hne
        rcases exists_pathCross_between S p d (a + 1) b ha1 hb (by omega) hne' with
          ⟨j, hj1, hj2, hjt⟩
        exact ⟨j, by omega, hj2, hjt⟩

lemma pathCrossCount_ge_one_of_ne {k : ℕ} (hk : 1 ≤ k) (S : Finset (VertexGk k)) (p : Fin 3)
    (hne : (VertexGk.mid p ⟨0, by omega⟩ ∈ S) ≠ (VertexGk.mid p ⟨k - 1, by omega⟩ ∈ S)) :
    1 ≤ pathCrossCount k S p := by
  rcases exists_pathCross_between S p (k - 1) 0 (k - 1) (by omega) (by omega) (by omega) hne with
    ⟨j, _, _, hjt⟩
  calc (1 : ℚ) = pathCrossTerm k S p j := hjt.symm
    _ ≤ ∑ i : Fin k, pathCrossTerm k S p i :=
        Finset.single_le_sum (fun i _ => pathCrossTerm_nonneg k S p i) (Finset.mem_univ j)

lemma pathCrossCount_ge_two_of_mid {k : ℕ} (hk : 1 ≤ k) (S : Finset (VertexGk k)) (p : Fin 3)
    (m : Fin k)
    (h0 : VertexGk.mid p ⟨0, by omega⟩ ∉ S)
    (hm : VertexGk.mid p m ∈ S)
    (hlast : VertexGk.mid p ⟨k - 1, by omega⟩ ∉ S) :
    2 ≤ pathCrossCount k S p := by
  have hm0 : 0 < m.val := by
    by_contra h
    have : m = ⟨0, by omega⟩ := Fin.ext (by simp; omega)
    rw [this] at hm; exact h0 hm
  have hml : m.val < k - 1 := by
    have := m.isLt
    by_contra h
    have : m = ⟨k - 1, by omega⟩ := Fin.ext (by simp; omega)
    rw [this] at hm; exact hlast hm
  have hne1 : (VertexGk.mid p ⟨0, by omega⟩ ∈ S) ≠ (VertexGk.mid p m ∈ S) := by simp [h0, hm]
  have hne2 : (VertexGk.mid p m ∈ S) ≠ (VertexGk.mid p ⟨k - 1, by omega⟩ ∈ S) := by simp [hm, hlast]
  rcases exists_pathCross_between S p m.val 0 m.val (by omega) m.isLt (by omega) hne1 with
    ⟨j₁, _, hj1_lt, ht1⟩
  rcases exists_pathCross_between S p (k - 1 - m.val) m.val (k - 1) m.isLt (by omega) (by omega) hne2 with
    ⟨j₂, hj2_ge, _, ht2⟩
  have hjne : j₁ ≠ j₂ := fun h => by subst h; omega
  have hsub : ({j₁, j₂} : Finset (Fin k)) ⊆ Finset.univ := Finset.subset_univ _
  calc (2 : ℚ) = pathCrossTerm k S p j₁ + pathCrossTerm k S p j₂ := by rw [ht1, ht2]; norm_num
    _ = ∑ i ∈ ({j₁, j₂} : Finset (Fin k)), pathCrossTerm k S p i := by
        rw [Finset.sum_pair hjne]
    _ ≤ ∑ i : Fin k, pathCrossTerm k S p i :=
        Finset.sum_le_sum_of_subset_of_nonneg hsub fun i _ _ => pathCrossTerm_nonneg k S p i

lemma cutWeight_xPath_eq (k : ℕ) (S : Finset (VertexGk k)) :
    cutWeight (xPath k) S = ∑ p : Fin 3, pathCrossCount k S p := by
  have hcut : cutWeight (xPath k) S =
      (1 / 2 : ℚ) * ∑ a : VertexGk k, ∑ b : VertexGk k,
        (if (a ∈ S) ≠ (b ∈ S) then xPath k a b else 0) := by
    rw [double_sum_cut_indicator (xPath k) (xPath_symm k) S]; ring
  rw [hcut]
  have hsum : ∑ a : VertexGk k, ∑ b : VertexGk k,
      (if (a ∈ S) ≠ (b ∈ S) then xPath k a b else 0) =
      2 * ∑ p : Fin 3, pathCrossCount k S p := by
    rw [sum_vertexGk]
    have hu : ∑ b : VertexGk k, (if (VertexGk.poleU ∈ S) ≠ (b ∈ S) then xPath k .poleU b else 0) = 0 :=
      Finset.sum_eq_zero fun b _ => by simp [xPath]
    have hv : ∑ b : VertexGk k, (if (VertexGk.poleV ∈ S) ≠ (b ∈ S) then xPath k .poleV b else 0) = 0 :=
      Finset.sum_eq_zero fun b _ => by simp [xPath]
    rw [hu, hv, zero_add, zero_add, Finset.mul_sum]
    refine Finset.sum_congr rfl fun p _ => ?_
    have hinner : ∀ i : Fin k,
        ∑ b : VertexGk k, (if (VertexGk.mid p i ∈ S) ≠ (b ∈ S) then xPath k (.mid p i) b else 0) =
        (∑ j : Fin k, if j.val + 1 = i.val ∧ ((VertexGk.mid p i ∈ S) ≠ (VertexGk.mid p j ∈ S))
          then (1 : ℚ) else 0) +
        (∑ j : Fin k, if i.val + 1 = j.val ∧ ((VertexGk.mid p i ∈ S) ≠ (VertexGk.mid p j ∈ S))
          then (1 : ℚ) else 0) := by
      intro i
      rw [sum_vertexGk]
      simp only [xPath, ite_self, add_zero, zero_add]
      rw [Finset.sum_eq_single p]
      · simp only [true_and]
        rw [← Finset.sum_add_distrib]
        refine Finset.sum_congr rfl fun j _ => ?_
        by_cases h1 : j.val + 1 = i.val <;> by_cases h2 : i.val + 1 = j.val
        · omega
        · by_cases hs : (VertexGk.mid p i ∈ S) ≠ (VertexGk.mid p j ∈ S) <;> simp [h1, h2, hs]
        · by_cases hs : (VertexGk.mid p i ∈ S) ≠ (VertexGk.mid p j ∈ S) <;> simp [h1, h2, hs]
        · simp [h1, h2]
      · intro q _ hqp
        exact Finset.sum_eq_zero fun j _ => by simp [Ne.symm hqp]
      · intro h; exact absurd (Finset.mem_univ p) h
    simp_rw [hinner, Finset.sum_add_distrib]
    have hsum_dir : ∀ (swap : Bool),
        (∑ j : Fin k, ∑ i : Fin k,
          if j.val + 1 = i.val ∧ ((VertexGk.mid p j ∈ S) ≠ (VertexGk.mid p i ∈ S))
          then (1 : ℚ) else 0) = pathCrossCount k S p := fun _ => by
      unfold pathCrossCount
      refine Finset.sum_congr rfl fun j _ => ?_
      unfold pathCrossTerm
      by_cases h : j.val + 1 < k
      · simp only [h, dif_pos]
        rw [Finset.sum_eq_single ⟨j.val + 1, h⟩]
        · simp
        · intro i _ hi
          have : j.val + 1 ≠ i.val := fun heq => hi (Fin.ext heq.symm)
          simp [this]
        · intro hm; exact absurd (Finset.mem_univ _) hm
      · simp only [h, dif_neg, not_false_eq_true]
        exact Finset.sum_eq_zero fun i _ => by
          have := i.isLt
          have : j.val + 1 ≠ i.val := by omega
          simp [this]
    have h1 :
        (∑ i : Fin k, ∑ j : Fin k,
          if j.val + 1 = i.val ∧ ((VertexGk.mid p i ∈ S) ≠ (VertexGk.mid p j ∈ S))
          then (1 : ℚ) else 0) = pathCrossCount k S p := by
      rw [Finset.sum_comm]
      have heq : ∀ j i : Fin k,
          ((VertexGk.mid p i ∈ S) ≠ (VertexGk.mid p j ∈ S)) ↔
            ((VertexGk.mid p j ∈ S) ≠ (VertexGk.mid p i ∈ S)) := fun _ _ => ne_comm
      simp_rw [heq]
      exact hsum_dir true
    have h2 :
        (∑ i : Fin k, ∑ j : Fin k,
          if i.val + 1 = j.val ∧ ((VertexGk.mid p i ∈ S) ≠ (VertexGk.mid p j ∈ S))
          then (1 : ℚ) else 0) = pathCrossCount k S p :=
      hsum_dir false
    rw [h1, h2]; ring
  rw [hsum]; ring

/-- Finite Boolean case check for the `u ∉ S, v ∈ S` cut bound. -/
lemma gadget_bound_opp (s0 s1 s2 t0 t1 t2 : Bool) :
    2 ≤ gadgetVal s0 s1 s2 + gadgetVal (!t0) (!t1) (!t2) +
      (if s0 ≠ t0 then (1 : ℚ) else 0) + (if s1 ≠ t1 then 1 else 0) +
      (if s2 ≠ t2 then 1 else 0) := by
  cases s0 <;> cases s1 <;> cases s2 <;> cases t0 <;> cases t1 <;> cases t2 <;>
    simp [gadgetVal] <;> norm_num

/-- Finite Boolean case check for the `u ∉ S, v ∉ S` cut bound when at least one endpoint is in `S`. -/
lemma gadget_bound_same (s0 s1 s2 t0 t1 t2 : Bool)
    (hnonempty : s0 || s1 || s2 || t0 || t1 || t2 = true) :
    2 ≤ gadgetVal s0 s1 s2 + gadgetVal t0 t1 t2 +
      (if s0 ≠ t0 then (1 : ℚ) else 0) + (if s1 ≠ t1 then 1 else 0) +
      (if s2 ≠ t2 then 1 else 0) := by
  cases s0 <;> cases s1 <;> cases s2 <;> cases t0 <;> cases t1 <;> cases t2 <;>
    simp_all [gadgetVal] <;> norm_num

lemma xGk_subtour {k : ℕ} (hk : 1 ≤ k) (S : Finset (VertexGk k))
    (hne : S.Nonempty) (hproper : S ≠ Finset.univ) :
    2 ≤ cutWeight (xGk k) S := by
  -- WLOG `poleU ∉ S` by complement symmetry
  suffices hmain : ∀ T : Finset (VertexGk k), T.Nonempty → VertexGk.poleU ∉ T →
      2 ≤ cutWeight (xGk k) T by
    by_cases hu : VertexGk.poleU ∈ S
    · rw [← cutWeight_compl (xGk k) (xGk_symm k) S]
      have hne' : Sᶜ.Nonempty := by
        rw [Finset.nonempty_iff_ne_empty]
        intro h; apply hproper
        ext v; simp only [Finset.mem_univ, iff_true]
        by_contra hvn
        have : v ∈ Sᶜ := Finset.mem_compl.mpr hvn
        rw [h] at this; exact Finset.not_mem_empty v this
      exact hmain Sᶜ hne' (by simp [hu])
    · exact hmain S hne hu
  intro T hTne hu
  have hdecomp : cutWeight (xGk k) T =
      cutWeight (xU k) T + cutWeight (xV k) T + cutWeight (xPath k) T := by
    unfold xGk
    rw [cutWeight_add, cutWeight_add]
  rw [hdecomp, cutWeight_xU_eq hk T hu, cutWeight_xPath_eq k T]
  let s : Fin 3 → Bool := fun p => decide (VertexGk.mid p ⟨0, by omega⟩ ∈ T)
  let t : Fin 3 → Bool := fun p => decide (VertexGk.mid p ⟨k - 1, by omega⟩ ∈ T)
  have hpc_ge : ∀ p : Fin 3, (if s p ≠ t p then (1 : ℚ) else 0) ≤ pathCrossCount k T p := by
    intro p
    by_cases hst : s p ≠ t p
    · rw [if_pos hst]
      have hne_p : (VertexGk.mid p ⟨0, by omega⟩ ∈ T) ≠ (VertexGk.mid p ⟨k - 1, by omega⟩ ∈ T) := by
        intro heq; apply hst; simp [s, t, heq]
      exact pathCrossCount_ge_one_of_ne hk T p hne_p
    · rw [if_neg hst]
      exact pathCrossCount_nonneg k T p
  have hsum_pc : (if s 0 ≠ t 0 then (1 : ℚ) else 0) + (if s 1 ≠ t 1 then 1 else 0) +
      (if s 2 ≠ t 2 then 1 else 0) ≤ ∑ p : Fin 3, pathCrossCount k T p := by
    rw [Fin.sum_univ_three]
    linarith [hpc_ge 0, hpc_ge 1, hpc_ge 2]
  by_cases hv : VertexGk.poleV ∈ T
  · rw [cutWeight_xV_eq_mem hk T hv]
    have hnot : ∀ p : Fin 3, decide (VertexGk.mid p ⟨k - 1, by omega⟩ ∉ T) = !(t p) := fun p => by
      simp [t]
    simp_rw [hnot]
    have hgb := gadget_bound_opp (s 0) (s 1) (s 2) (t 0) (t 1) (t 2)
    linarith
  · rw [cutWeight_xV_eq_not_mem hk T hv]
    by_cases hany : s 0 || s 1 || s 2 || t 0 || t 1 || t 2 = true
    · have hgb := gadget_bound_same (s 0) (s 1) (s 2) (t 0) (t 1) (t 2) hany
      linarith
    · -- All 6 path endpoints are outside T; since T is nonempty and poleU, poleV ∉ T,
      -- some interior vertex `mid p m ∈ T` gives `pathCrossCount k T p ≥ 2`!
      have hall : s 0 = false ∧ s 1 = false ∧ s 2 = false ∧
          t 0 = false ∧ t 1 = false ∧ t 2 = false := by
        revert hany; cases s 0 <;> cases s 1 <;> cases s 2 <;>
          cases t 0 <;> cases t 1 <;> cases t 2 <;> simp
      rcases hTne with ⟨v, hvT⟩
      cases v with
      | poleU => exact absurd hvT hu
      | poleV => exact absurd hvT hv
      | mid p m =>
        have hs_p : VertexGk.mid p ⟨0, by omega⟩ ∉ T := by
          fin_cases p
          · exact of_decide_eq_false hall.1
          · exact of_decide_eq_false hall.2.1
          · exact of_decide_eq_false hall.2.2.1
        have ht_p : VertexGk.mid p ⟨k - 1, by omega⟩ ∉ T := by
          fin_cases p
          · exact of_decide_eq_false hall.2.2.2.1
          · exact of_decide_eq_false hall.2.2.2.2.1
          · exact of_decide_eq_false hall.2.2.2.2.2
        have h2 : 2 ≤ pathCrossCount k T p := pathCrossCount_ge_two_of_mid hk T p m hs_p hvT ht_p
        have hsum2 : 2 ≤ ∑ q : Fin 3, pathCrossCount k T q :=
          le_trans h2 (Finset.single_le_sum (fun q _ => pathCrossCount_nonneg k T q) (Finset.mem_univ p))
        have hg1 : gadgetVal (s 0) (s 1) (s 2) = 0 := by
          rw [hall.1, hall.2.1, hall.2.2.1]; rfl
        have hg2 : gadgetVal (t 0) (t 1) (t 2) = 0 := by
          rw [hall.2.2.2.1, hall.2.2.2.2.1, hall.2.2.2.2.2]; rfl
        linarith

/-- **Primal Feasibility Theorem**: `xGk k` lies in the Held–Karp polytope `SEP(G_k)` for all `k ≥ 1`. -/
theorem xGk_isHKFeasible {k : ℕ} (hk : 1 ≤ k) : IsHKFeasible (xGk k) where
  symm := xGk_symm k
  diag_zero := xGk_diag_zero k
  nonneg := xGk_nonneg k
  le_one := xGk_le_one k
  deg_two := xGk_deg_two hk
  subtour := xGk_subtour hk

-- Exact cost of `xGk k` under any symmetric cost `c` (used for both `distGk` and `xGk_all_metrics_4_3`!)

lemma hkCost_xU_general {k : ℕ} (hk : 1 ≤ k) (c : VertexGk k → VertexGk k → ℚ)
    (hsym : ∀ a b, c a b = c b a) :
    hkCost c (xU k) =
      (2 / 3 : ℚ) * (∑ p : Fin 3, c .poleU (.mid p ⟨0, by omega⟩)) +
      (1 / 6 : ℚ) * (c (.mid 0 ⟨0, by omega⟩) (.mid 1 ⟨0, by omega⟩) +
                     c (.mid 0 ⟨0, by omega⟩) (.mid 2 ⟨0, by omega⟩) +
                     c (.mid 1 ⟨0, by omega⟩) (.mid 2 ⟨0, by omega⟩)) := by
  unfold hkCost
  rw [sum_vertexGk]
  have hu : ∑ b : VertexGk k, c .poleU b * xU k .poleU b =
      (2 / 3 : ℚ) * ∑ p : Fin 3, c .poleU (.mid p ⟨0, by omega⟩) := by
    rw [sum_vertexGk]
    simp only [xU, mul_zero, add_zero, zero_add]
    rw [Finset.mul_sum]
    refine Finset.sum_congr rfl fun p _ => ?_
    rw [Finset.sum_eq_single ⟨0, by omega⟩]
    · simp; ring
    · intro j _ hj; have : j.val ≠ 0 := fun h => hj (Fin.ext h); simp [this]
    · intro h; exact absurd (Finset.mem_univ _) h
  have hv : ∑ b : VertexGk k, c .poleV b * xU k .poleV b = 0 :=
    Finset.sum_eq_zero fun b _ => by simp [xU]
  have hmid : ∀ p : Fin 3,
      ∑ i : Fin k, ∑ b : VertexGk k, c (.mid p i) b * xU k (.mid p i) b =
      (2 / 3 : ℚ) * c .poleU (.mid p ⟨0, by omega⟩) +
      (1 / 6 : ℚ) * ∑ q : Fin 3, if p ≠ q then
        c (.mid p ⟨0, by omega⟩) (.mid q ⟨0, by omega⟩) else 0 := fun p => by
    rw [Finset.sum_eq_single ⟨0, by omega⟩]
    · rw [sum_vertexGk]
      simp only [xU, ite_true, mul_zero, add_zero, true_and]
      rw [hsym (.mid p ⟨0, by omega⟩) .poleU]
      have htri : ∑ q : Fin 3, ∑ j : Fin k,
          c (.mid p ⟨0, by omega⟩) (.mid q j) * (if j.val = 0 ∧ p ≠ q then (1 / 6 : ℚ) else 0) =
          (1 / 6 : ℚ) * ∑ q : Fin 3, if p ≠ q then
            c (.mid p ⟨0, by omega⟩) (.mid q ⟨0, by omega⟩) else 0 := by
        rw [Finset.mul_sum]
        refine Finset.sum_congr rfl fun q _ => ?_
        rw [Finset.sum_eq_single ⟨0, by omega⟩]
        · by_cases hpq : p ≠ q <;> (simp [hpq]; try ring)
        · intro j _ hj; have : j.val ≠ 0 := fun h => hj (Fin.ext h); simp [this]
        · intro h; exact absurd (Finset.mem_univ _) h
      rw [htri]; ring
    · intro i _ hi
      have hni : i.val ≠ 0 := fun h => hi (Fin.ext h)
      exact Finset.sum_eq_zero fun b _ => by cases b <;> simp [xU, hni]
    · intro h; exact absurd (Finset.mem_univ _) h
  rw [hu, hv, add_zero]
  simp_rw [hmid]
  simp only [Fin.sum_univ_three]
  have h10 := hsym (.mid 1 ⟨0, by omega⟩) (.mid 0 ⟨0, by omega⟩)
  have h20 := hsym (.mid 2 ⟨0, by omega⟩) (.mid 0 ⟨0, by omega⟩)
  have h21 := hsym (.mid 2 ⟨0, by omega⟩) (.mid 1 ⟨0, by omega⟩)
  simp only [ne_eq, Fin.isValue, Fin.reduceEq, not_false_eq_true, not_true_eq_false, ite_true,
    ite_false, add_zero, zero_add]
  rw [h10, h20, h21]
  ring

lemma hkCost_xV_general {k : ℕ} (hk : 1 ≤ k) (c : VertexGk k → VertexGk k → ℚ)
    (hsym : ∀ a b, c a b = c b a) :
    hkCost c (xV k) =
      (2 / 3 : ℚ) * (∑ p : Fin 3, c .poleV (.mid p ⟨k - 1, by omega⟩)) +
      (1 / 6 : ℚ) * (c (.mid 0 ⟨k - 1, by omega⟩) (.mid 1 ⟨k - 1, by omega⟩) +
                     c (.mid 0 ⟨k - 1, by omega⟩) (.mid 2 ⟨k - 1, by omega⟩) +
                     c (.mid 1 ⟨k - 1, by omega⟩) (.mid 2 ⟨k - 1, by omega⟩)) := by
  unfold hkCost
  rw [sum_vertexGk]
  have hkm : (⟨k - 1, by omega⟩ : Fin k).val + 1 = k := by simp; omega
  have hu : ∑ b : VertexGk k, c .poleU b * xV k .poleU b = 0 :=
    Finset.sum_eq_zero fun b _ => by simp [xV]
  have hv : ∑ b : VertexGk k, c .poleV b * xV k .poleV b =
      (2 / 3 : ℚ) * ∑ p : Fin 3, c .poleV (.mid p ⟨k - 1, by omega⟩) := by
    rw [sum_vertexGk]
    simp only [xV, mul_zero, add_zero, zero_add]
    rw [Finset.mul_sum]
    refine Finset.sum_congr rfl fun p _ => ?_
    rw [Finset.sum_eq_single ⟨k - 1, by omega⟩]
    · simp [hkm]; ring
    · intro j _ hj; have : j.val + 1 ≠ k := fun h => hj (Fin.ext (by omega)); simp [this]
    · intro h; exact absurd (Finset.mem_univ _) h
  have hmid : ∀ p : Fin 3,
      ∑ i : Fin k, ∑ b : VertexGk k, c (.mid p i) b * xV k (.mid p i) b =
      (2 / 3 : ℚ) * c .poleV (.mid p ⟨k - 1, by omega⟩) +
      (1 / 6 : ℚ) * ∑ q : Fin 3, if p ≠ q then
        c (.mid p ⟨k - 1, by omega⟩) (.mid q ⟨k - 1, by omega⟩) else 0 := fun p => by
    rw [Finset.sum_eq_single ⟨k - 1, by omega⟩]
    · rw [sum_vertexGk]
      simp only [xV, hkm, ite_true, mul_zero, zero_add, true_and]
      rw [hsym (.mid p ⟨k - 1, by omega⟩) .poleV]
      have htri : ∑ q : Fin 3, ∑ j : Fin k,
          c (.mid p ⟨k - 1, by omega⟩) (.mid q j) * (if j.val + 1 = k ∧ p ≠ q then (1 / 6 : ℚ) else 0) =
          (1 / 6 : ℚ) * ∑ q : Fin 3, if p ≠ q then
            c (.mid p ⟨k - 1, by omega⟩) (.mid q ⟨k - 1, by omega⟩) else 0 := by
        rw [Finset.mul_sum]
        refine Finset.sum_congr rfl fun q _ => ?_
        rw [Finset.sum_eq_single ⟨k - 1, by omega⟩]
        · by_cases hpq : p ≠ q <;> (simp [hkm, hpq]; try ring)
        · intro j _ hj; have : j.val + 1 ≠ k := fun h => hj (Fin.ext (by omega)); simp [this]
        · intro h; exact absurd (Finset.mem_univ _) h
      rw [htri]; ring
    · intro i _ hi
      have hni : i.val + 1 ≠ k := fun h => hi (Fin.ext (by omega))
      exact Finset.sum_eq_zero fun b _ => by cases b <;> simp [xV, hni]
    · intro h; exact absurd (Finset.mem_univ _) h
  rw [hu, hv, zero_add]
  simp_rw [hmid]
  simp only [Fin.sum_univ_three]
  have h10 := hsym (.mid 1 ⟨k - 1, by omega⟩) (.mid 0 ⟨k - 1, by omega⟩)
  have h20 := hsym (.mid 2 ⟨k - 1, by omega⟩) (.mid 0 ⟨k - 1, by omega⟩)
  have h21 := hsym (.mid 2 ⟨k - 1, by omega⟩) (.mid 1 ⟨k - 1, by omega⟩)
  simp only [ne_eq, Fin.isValue, Fin.reduceEq, not_false_eq_true, not_true_eq_false, ite_true,
    ite_false, add_zero, zero_add]
  rw [h10, h20, h21]
  ring

/-- Total internal edge cost of path `p` under symmetric cost `c`. -/
def pathEdgeCost {k : ℕ} (c : VertexGk k → VertexGk k → ℚ) (p : Fin 3) : ℚ :=
  ∑ j : Fin k, if h : j.val + 1 < k then c (.mid p j) (.mid p ⟨j.val + 1, h⟩) else 0

lemma hkCost_xPath_general {k : ℕ} (c : VertexGk k → VertexGk k → ℚ)
    (hsym : ∀ a b, c a b = c b a) :
    hkCost c (xPath k) = ∑ p : Fin 3, pathEdgeCost c p := by
  unfold hkCost
  have hsum : ∑ a : VertexGk k, ∑ b : VertexGk k, c a b * xPath k a b =
      2 * ∑ p : Fin 3, pathEdgeCost c p := by
    rw [sum_vertexGk]
    have hu : ∑ b : VertexGk k, c .poleU b * xPath k .poleU b = 0 :=
      Finset.sum_eq_zero fun b _ => by simp [xPath]
    have hv : ∑ b : VertexGk k, c .poleV b * xPath k .poleV b = 0 :=
      Finset.sum_eq_zero fun b _ => by simp [xPath]
    rw [hu, hv, zero_add, zero_add, Finset.mul_sum]
    refine Finset.sum_congr rfl fun p _ => ?_
    have hinner : ∀ i : Fin k,
        ∑ b : VertexGk k, c (.mid p i) b * xPath k (.mid p i) b =
        (∑ j : Fin k, if j.val + 1 = i.val then c (.mid p j) (.mid p i) else 0) +
        (∑ j : Fin k, if i.val + 1 = j.val then c (.mid p i) (.mid p j) else 0) := by
      intro i
      rw [sum_vertexGk]
      simp only [xPath, mul_zero, add_zero, zero_add]
      rw [Finset.sum_eq_single p]
      · simp only [true_and]
        rw [← Finset.sum_add_distrib]
        refine Finset.sum_congr rfl fun j _ => ?_
        by_cases h1 : j.val + 1 = i.val <;> by_cases h2 : i.val + 1 = j.val
        · omega
        · simp [h1, h2, hsym (.mid p i) (.mid p j)]
        · simp [h1, h2]
        · simp [h1, h2]
      · intro q _ hqp
        exact Finset.sum_eq_zero fun j _ => by simp [Ne.symm hqp]
      · intro h; exact absurd (Finset.mem_univ p) h
    simp_rw [hinner, Finset.sum_add_distrib]
    have heq : (∑ j : Fin k, ∑ i : Fin k, if j.val + 1 = i.val then c (.mid p j) (.mid p i) else 0) =
        pathEdgeCost c p := by
      unfold pathEdgeCost
      refine Finset.sum_congr rfl fun j _ => ?_
      by_cases h : j.val + 1 < k
      · simp only [h, dif_pos]
        rw [Finset.sum_eq_single ⟨j.val + 1, h⟩]
        · simp
        · intro i _ hi
          have : j.val + 1 ≠ i.val := fun he => hi (Fin.ext (by simp; omega))
          simp [this]
        · intro hm; exact absurd (Finset.mem_univ _) hm
      · simp only [h, dif_neg, not_false_eq_true]
        exact Finset.sum_eq_zero fun i _ => by
          have := i.isLt
          have hne : j.val + 1 ≠ i.val := by omega
          exact if_neg hne
    have h1 : (∑ i : Fin k, ∑ j : Fin k, if j.val + 1 = i.val then c (.mid p j) (.mid p i) else 0) =
        pathEdgeCost c p := by
      rw [Finset.sum_comm]; exact heq
    rw [h1, heq]; ring
  rw [hsum]; ring

/-- **Exact Primal Cost on `G_k`**: `hkCost (distGk k) (xGk k) = 3 * k + 3` for all `k ≥ 1`. -/
theorem hkCost_xGk_eq {k : ℕ} (hk : 1 ≤ k) :
    hkCost (distGk k) (xGk k) = 3 * (k : ℚ) + 3 := by
  unfold xGk
  rw [hkCost_add_right, hkCost_add_right]
  have hsym := (distGk_isMetric k).symm
  rw [hkCost_xU_general hk (distGk k) hsym,
      hkCost_xV_general hk (distGk k) hsym,
      hkCost_xPath_general (distGk k) hsym]
  have hU : (2 / 3 : ℚ) * (∑ p : Fin 3, distGk k .poleU (.mid p ⟨0, by omega⟩)) +
      (1 / 6 : ℚ) * (distGk k (.mid 0 ⟨0, by omega⟩) (.mid 1 ⟨0, by omega⟩) +
                     distGk k (.mid 0 ⟨0, by omega⟩) (.mid 2 ⟨0, by omega⟩) +
                     distGk k (.mid 1 ⟨0, by omega⟩) (.mid 2 ⟨0, by omega⟩)) = 3 := by
    have hd1 : ∀ p : Fin 3, distGk k .poleU (.mid p ⟨0, by omega⟩) = 1 := fun p => by
      simp [distGk, distGkNat]
    have hd2 : ∀ p q : Fin 3, p ≠ q →
        distGk k (.mid p ⟨0, by omega⟩) (.mid q ⟨0, by omega⟩) = 2 := fun p q hpq => by
      simp only [distGk, distGkNat, hpq, ite_false]
      have : min (0 + 1 + (0 + 1)) (k - 0 + (k - 0)) = 2 := by omega
      rw [this]; norm_num
    simp_rw [hd1]
    rw [hd2 0 1 (by decide), hd2 0 2 (by decide), hd2 1 2 (by decide)]
    simp [Fin.sum_univ_three]; norm_num
  have hV : (2 / 3 : ℚ) * (∑ p : Fin 3, distGk k .poleV (.mid p ⟨k - 1, by omega⟩)) +
      (1 / 6 : ℚ) * (distGk k (.mid 0 ⟨k - 1, by omega⟩) (.mid 1 ⟨k - 1, by omega⟩) +
                     distGk k (.mid 0 ⟨k - 1, by omega⟩) (.mid 2 ⟨k - 1, by omega⟩) +
                     distGk k (.mid 1 ⟨k - 1, by omega⟩) (.mid 2 ⟨k - 1, by omega⟩)) = 3 := by
    have hd1 : ∀ p : Fin 3, distGk k .poleV (.mid p ⟨k - 1, by omega⟩) = 1 := fun p => by
      simp only [distGk, distGkNat]
      have : k - (k - 1) = 1 := by omega
      rw [this]; norm_num
    have hd2 : ∀ p q : Fin 3, p ≠ q →
        distGk k (.mid p ⟨k - 1, by omega⟩) (.mid q ⟨k - 1, by omega⟩) = 2 := fun p q hpq => by
      simp only [distGk, distGkNat, hpq, ite_false]
      have : min ((k - 1 + 1) + (k - 1 + 1)) ((k - (k - 1)) + (k - (k - 1))) = 2 := by omega
      rw [this]; norm_num
    simp_rw [hd1]
    rw [hd2 0 1 (by decide), hd2 0 2 (by decide), hd2 1 2 (by decide)]
    simp [Fin.sum_univ_three]; norm_num
  have hP : ∀ p : Fin 3, pathEdgeCost (distGk k) p = (k : ℚ) - 1 := fun p => by
    unfold pathEdgeCost
    have hterm : ∀ j : Fin k,
        (if h : j.val + 1 < k then distGk k (.mid p j) (.mid p ⟨j.val + 1, h⟩) else 0) =
        if j.val + 1 = k then 0 else 1 := fun j => by
      have hj := j.isLt
      by_cases h : j.val + 1 < k
      · have hne : j.val + 1 ≠ k := by omega
        simp only [h, dif_pos, hne, ite_false, distGk, distGkNat, ite_true]
        have : (j.val - (j.val + 1)) + ((j.val + 1) - j.val) = 1 := by omega
        rw [this]; norm_num
      · have heq : j.val + 1 = k := by omega
        simp [h, heq]
    simp_rw [hterm]
    have hsum1 : ∑ j : Fin k, (if j.val + 1 = k then (0 : ℚ) else 1) =
        (∑ _ : Fin k, (1 : ℚ)) - (∑ j : Fin k, if j.val + 1 = k then (1 : ℚ) else 0) := by
      rw [← Finset.sum_sub_distrib]
      refine Finset.sum_congr rfl fun j _ => by split_ifs <;> ring
    rw [hsum1, sum_fin_eq_last hk]
    simp
  rw [hU, hV]
  simp_rw [hP]
  simp [Fin.sum_univ_three]
  ring

-- -----------------------------------------------------------------------------
-- 2.2 Explicit Dual Subtour-Cut Certificate `(yGk k, zGk k)` Proving `HK(G_k) = 3k + 3`
-- -----------------------------------------------------------------------------

/-- Path-interior cut `S_p = {mid p i | i : Fin k}`. -/
def pathCutGk (k : ℕ) (p : Fin 3) : Finset (VertexGk k) :=
  Finset.univ.image (VertexGk.mid p)

lemma mem_pathCutGk (k : ℕ) (p : Fin 3) (v : VertexGk k) :
    v ∈ pathCutGk k p ↔ ∃ i : Fin k, v = .mid p i := by
  simp only [pathCutGk, Finset.mem_image, Finset.mem_univ, true_and]
  exact ⟨fun ⟨i, h⟩ => ⟨i, h.symm⟩, fun ⟨i, h⟩ => ⟨i, h.symm⟩⟩

lemma pathCutGk_inj {k : ℕ} (hk : 1 ≤ k) : Function.Injective (pathCutGk k) := by
  intro p q h
  have hm : VertexGk.mid p ⟨0, by omega⟩ ∈ pathCutGk k p :=
    (mem_pathCutGk k p _).mpr ⟨⟨0, by omega⟩, rfl⟩
  rw [h, mem_pathCutGk] at hm
  rcases hm with ⟨_, heq⟩
  cases heq; rfl

lemma pathCutGk_proper {k : ℕ} (hk : 1 ≤ k) (p : Fin 3) :
    pathCutGk k p ≠ ∅ ∧ pathCutGk k p ≠ Finset.univ := by
  constructor
  · intro h
    have hm : VertexGk.mid p ⟨0, by omega⟩ ∈ pathCutGk k p :=
      (mem_pathCutGk k p _).mpr ⟨⟨0, by omega⟩, rfl⟩
    rw [h] at hm; exact Finset.not_mem_empty _ hm
  · intro h
    have hu : VertexGk.poleU ∈ pathCutGk k p := by rw [h]; exact Finset.mem_univ _
    rw [mem_pathCutGk] at hu
    rcases hu with ⟨_, heq⟩; cases heq

/-- Explicit dual vertex potentials: `y_u = y_v = 0`, `y_w = 1/2` on internal vertices. -/
def yGk (k : ℕ) : VertexGk k → ℚ
  | .poleU => 0
  | .poleV => 0
  | .mid _ _ => 1 / 2

/-- Explicit dual subtour-cut variables: `z(S_p) = 1/2` for each of the 3 path interiors `S_p`. -/
def zGk (k : ℕ) (S : Finset (VertexGk k)) : ℚ :=
  if S = pathCutGk k 0 ∨ S = pathCutGk k 1 ∨ S = pathCutGk k 2 then 1 / 2 else 0

/-- **Dual Feasibility Theorem**: `(yGk k, zGk k)` is dual feasible for `(G_k, distGk k)`. -/
theorem dualGk_isHKDualFeasible {k : ℕ} (hk : 1 ≤ k) :
    IsHKDualFeasible (distGk k) (yGk k) (zGk k) where
  z_nonneg S := by unfold zGk; split_ifs <;> norm_num
  z_proper S hS := by
    unfold zGk
    have hne : ∀ p : Fin 3, S ≠ pathCutGk k p := fun p heq => by
      subst heq
      rcases hS with h1 | h2
      · exact (pathCutGk_proper hk p).1 h1
      · exact (pathCutGk_proper hk p).2 h2
    simp [hne 0, hne 1, hne 2]
  edge_bound a b hab := by
    let T : Finset (Finset (VertexGk k)) := {pathCutGk k 0, pathCutGk k 1, pathCutGk k 2}
    have hsum_z :
        ∑ S : Finset (VertexGk k), (if (a ∈ S) ≠ (b ∈ S) then zGk k S else 0) =
        ∑ p : Fin 3, (if (a ∈ pathCutGk k p) ≠ (b ∈ pathCutGk k p) then (1 / 2 : ℚ) else 0) := by
      have hsupp : ∑ S : Finset (VertexGk k), (if (a ∈ S) ≠ (b ∈ S) then zGk k S else 0) =
          ∑ S ∈ T, (if (a ∈ S) ≠ (b ∈ S) then (1 / 2 : ℚ) else 0) := by
        rw [← Finset.sum_subset (Finset.subset_univ T)]
        · refine Finset.sum_congr rfl fun S hS => ?_
          have hmem : S = pathCutGk k 0 ∨ S = pathCutGk k 1 ∨ S = pathCutGk k 2 := by
            simpa [T] using hS
          simp [zGk, hmem]
        · intro S _ hSn
          have hmem : ¬(S = pathCutGk k 0 ∨ S = pathCutGk k 1 ∨ S = pathCutGk k 2) := by
            simpa [T] using hSn
          simp [zGk, hmem]
      rw [hsupp]
      have h01 : pathCutGk k 0 ≠ pathCutGk k 1 := fun h => by
        have := pathCutGk_inj hk h; exact absurd this (by decide)
      have h02 : pathCutGk k 0 ≠ pathCutGk k 2 := fun h => by
        have := pathCutGk_inj hk h; exact absurd this (by decide)
      have h12 : pathCutGk k 1 ≠ pathCutGk k 2 := fun h => by
        have := pathCutGk_inj hk h; exact absurd this (by decide)
      simp only [T, Finset.sum_insert, Finset.mem_insert, Finset.mem_singleton, h01, h02, h12,
        or_self, not_false_eq_true, Finset.sum_singleton, Fin.sum_univ_three]
      ring
    rw [hsum_z]
    have hmem_u : ∀ p : Fin 3, VertexGk.poleU ∉ pathCutGk k p := fun p h => by
      rw [mem_pathCutGk] at h; rcases h with ⟨_, heq⟩; cases heq
    have hmem_v : ∀ p : Fin 3, VertexGk.poleV ∉ pathCutGk k p := fun p h => by
      rw [mem_pathCutGk] at h; rcases h with ⟨_, heq⟩; cases heq
    have hmem_m : ∀ p q : Fin 3, ∀ i : Fin k, VertexGk.mid p i ∈ pathCutGk k q ↔ p = q :=
      fun p q i => by
        rw [mem_pathCutGk]; constructor
        · rintro ⟨_, heq⟩; cases heq; rfl
        · rintro rfl; exact ⟨i, rfl⟩
    cases a with
    | poleU =>
      cases b with
      | poleU => exact absurd rfl hab
      | poleV =>
        simp only [yGk, hmem_u, hmem_v, ne_eq, not_true_eq_false, ite_false, Finset.sum_const_zero,
          add_zero, distGk, distGkNat]
        positivity
      | mid q j =>
        have h1 : ∑ p : Fin 3,
            (if (VertexGk.poleU ∈ pathCutGk k p) ≠ (VertexGk.mid q j ∈ pathCutGk k p)
              then (1 / 2 : ℚ) else 0) = 1 / 2 := by
          rw [Finset.sum_eq_single q]
          · simp [hmem_u, hmem_m]
          · intro p _ hpq; simp [hmem_u, hmem_m, Ne.symm hpq]
          · intro h; exact absurd (Finset.mem_univ q) h
        rw [h1]
        simp only [yGk, distGk, distGkNat]
        have : (1 : ℚ) ≤ ((j.val + 1 : ℕ) : ℚ) := by exact_mod_cast Nat.succ_pos j.val
        linarith
    | poleV =>
      cases b with
      | poleU =>
        simp only [yGk, hmem_u, hmem_v, ne_eq, not_true_eq_false, ite_false, Finset.sum_const_zero,
          add_zero, distGk, distGkNat]
        positivity
      | poleV => exact absurd rfl hab
      | mid q j =>
        have h1 : ∑ p : Fin 3,
            (if (VertexGk.poleV ∈ pathCutGk k p) ≠ (VertexGk.mid q j ∈ pathCutGk k p)
              then (1 / 2 : ℚ) else 0) = 1 / 2 := by
          rw [Finset.sum_eq_single q]
          · simp [hmem_v, hmem_m]
          · intro p _ hpq; simp [hmem_v, hmem_m, Ne.symm hpq]
          · intro h; exact absurd (Finset.mem_univ q) h
        rw [h1]
        simp only [yGk, distGk, distGkNat]
        have hj := j.isLt
        have : (1 : ℚ) ≤ ((k - j.val : ℕ) : ℚ) := by exact_mod_cast (show 1 ≤ k - j.val by omega)
        linarith
    | mid p i =>
      cases b with
      | poleU =>
        have h1 : ∑ r : Fin 3,
            (if (VertexGk.mid p i ∈ pathCutGk k r) ≠ (VertexGk.poleU ∈ pathCutGk k r)
              then (1 / 2 : ℚ) else 0) = 1 / 2 := by
          rw [Finset.sum_eq_single p]
          · simp [hmem_u, hmem_m]
          · intro r _ hrp; simp [hmem_u, hmem_m, Ne.symm hrp]
          · intro h; exact absurd (Finset.mem_univ p) h
        rw [h1]
        simp only [yGk, distGk, distGkNat]
        have : (1 : ℚ) ≤ ((i.val + 1 : ℕ) : ℚ) := by exact_mod_cast Nat.succ_pos i.val
        linarith
      | poleV =>
        have h1 : ∑ r : Fin 3,
            (if (VertexGk.mid p i ∈ pathCutGk k r) ≠ (VertexGk.poleV ∈ pathCutGk k r)
              then (1 / 2 : ℚ) else 0) = 1 / 2 := by
          rw [Finset.sum_eq_single p]
          · simp [hmem_v, hmem_m]
          · intro r _ hrp; simp [hmem_v, hmem_m, Ne.symm hrp]
          · intro h; exact absurd (Finset.mem_univ p) h
        rw [h1]
        simp only [yGk, distGk, distGkNat]
        have hi := i.isLt
        have : (1 : ℚ) ≤ ((k - i.val : ℕ) : ℚ) := by exact_mod_cast (show 1 ≤ k - i.val by omega)
        linarith
      | mid q j =>
        by_cases hpq : p = q
        · subst hpq
          have hij : i.val ≠ j.val := fun h => hab (by congr; exact Fin.ext h)
          have h0 : ∑ r : Fin 3,
              (if (VertexGk.mid p i ∈ pathCutGk k r) ≠ (VertexGk.mid p j ∈ pathCutGk k r)
                then (1 / 2 : ℚ) else 0) = 0 :=
            Finset.sum_eq_zero fun r _ => by simp [hmem_m]
          rw [h0]
          simp only [yGk, distGk, distGkNat, ite_true]
          have : (1 : ℚ) ≤ (((i.val - j.val) + (j.val - i.val) : ℕ) : ℚ) := by
            exact_mod_cast (show 1 ≤ (i.val - j.val) + (j.val - i.val) by omega)
          linarith
        · have h2 : ∑ r : Fin 3,
              (if (VertexGk.mid p i ∈ pathCutGk k r) ≠ (VertexGk.mid q j ∈ pathCutGk k r)
                then (1 / 2 : ℚ) else 0) = 1 := by
            simp_rw [hmem_m]
            fin_cases p <;> fin_cases q <;> simp_all [Fin.sum_univ_three] <;> norm_num
          rw [h2]
          simp only [yGk, distGk, distGkNat, hpq, ite_false]
          have hi := i.isLt; have hj := j.isLt
          have hge2 : 2 ≤ min ((i.val + 1) + (j.val + 1)) ((k - i.val) + (k - j.val)) := by omega
          have : (2 : ℚ) ≤ ((min ((i.val + 1) + (j.val + 1)) ((k - i.val) + (k - j.val)) : ℕ) : ℚ) := by
            exact_mod_cast hge2
          linarith

/-- **Exact Dual Value on `G_k`**: `hkDualObj (yGk k) (zGk k) = 3 * k + 3` for all `k ≥ 1`. -/
theorem hkDualObj_Gk_eq {k : ℕ} (hk : 1 ≤ k) :
    hkDualObj (yGk k) (zGk k) = 3 * (k : ℚ) + 3 := by
  unfold hkDualObj
  have hy : ∑ v : VertexGk k, yGk k v = (3 / 2 : ℚ) * (k : ℚ) := by
    rw [sum_vertexGk]
    simp [yGk, Fin.sum_univ_three]
    ring
  have hz : ∑ S : Finset (VertexGk k), zGk k S = 3 / 2 := by
    let T : Finset (Finset (VertexGk k)) := {pathCutGk k 0, pathCutGk k 1, pathCutGk k 2}
    have hsupp : ∑ S : Finset (VertexGk k), zGk k S = ∑ _ ∈ T, (1 / 2 : ℚ) := by
      rw [← Finset.sum_subset (Finset.subset_univ T)]
      · refine Finset.sum_congr rfl fun S hS => ?_
        have hmem : S = pathCutGk k 0 ∨ S = pathCutGk k 1 ∨ S = pathCutGk k 2 := by
          simpa [T] using hS
        simp [zGk, hmem]
      · intro S _ hSn
        have hmem : ¬(S = pathCutGk k 0 ∨ S = pathCutGk k 1 ∨ S = pathCutGk k 2) := by
          simpa [T] using hSn
        simp [zGk, hmem]
    rw [hsupp]
    have h01 : pathCutGk k 0 ≠ pathCutGk k 1 := fun h => absurd (pathCutGk_inj hk h) (by decide)
    have h02 : pathCutGk k 0 ≠ pathCutGk k 2 := fun h => absurd (pathCutGk_inj hk h) (by decide)
    have h12 : pathCutGk k 1 ≠ pathCutGk k 2 := fun h => absurd (pathCutGk_inj hk h) (by decide)
    simp only [T, Finset.sum_insert, Finset.mem_insert, Finset.mem_singleton, h01, h02, h12,
      or_self, not_false_eq_true, Finset.sum_singleton]
    norm_num
  rw [hy, hz]; ring

/-- **Exact Held–Karp LP Optimum Theorem for `G_k`** (all `k ≥ 1`):
Every Held–Karp feasible `x` has cost `≥ 3k + 3`, and `xGk k` achieves exact equality `3k + 3`. -/
theorem hk_Gk_exact {k : ℕ} (hk : 1 ≤ k) :
    (∀ x : VertexGk k → VertexGk k → ℚ, IsHKFeasible x → 3 * (k : ℚ) + 3 ≤ hkCost (distGk k) x) ∧
    (IsHKFeasible (xGk k) ∧ hkCost (distGk k) (xGk k) = 3 * (k : ℚ) + 3) := by
  refine ⟨fun x hx => ?_, xGk_isHKFeasible hk, hkCost_xGk_eq hk⟩
  calc 3 * (k : ℚ) + 3 = hkDualObj (yGk k) (zGk k) := (hkDualObj_Gk_eq hk).symm
    _ ≤ hkCost (distGk k) x := hk_weak_duality (distGk k) x (yGk k) (zGk k) hx (dualGk_isHKDualFeasible hk)

-- -----------------------------------------------------------------------------
-- 2.3 Exact Optimal TSP Tour Length `OPT(G_k) = 4k + 2` for ALL `k ≥ 1`
-- -----------------------------------------------------------------------------

/-- Explicit Hamiltonian cycle on `G_k` achieving cost `4k + 2`:
`poleU → mid 0 0 → ... → mid 0 (k-1) → poleV → mid 1 (k-1) → ... → mid 1 0 → mid 2 0 → ... → mid 2 (k-1) → poleU`. -/
def tourGkFun (k : ℕ) (t : Fin (3 * k + 2)) : VertexGk k :=
  if h0 : t.val = 0 then .poleU
  else if h1 : t.val ≤ k then .mid 0 ⟨t.val - 1, by omega⟩
  else if h2 : t.val = k + 1 then .poleV
  else if h3 : t.val ≤ 2 * k + 1 then .mid 1 ⟨2 * k + 1 - t.val, by omega⟩
  else .mid 2 ⟨t.val - (2 * k + 2), by omega⟩

def tourGkInv (k : ℕ) : VertexGk k → Fin (3 * k + 2)
  | .poleU => ⟨0, by omega⟩
  | .poleV => ⟨k + 1, by omega⟩
  | .mid p i =>
      if p = 0 then ⟨i.val + 1, by have := i.isLt; omega⟩
      else if p = 1 then ⟨2 * k + 1 - i.val, by have := i.isLt; omega⟩
      else ⟨2 * k + 2 + i.val, by have := i.isLt; omega⟩

def tourGk (k : ℕ) : Fin (3 * k + 2) ≃ VertexGk k where
  toFun := tourGkFun k
  invFun := tourGkInv k
  left_inv t := by
    have ht := t.isLt
    unfold tourGkFun
    split_ifs with h0 h1 h2 h3
    · apply Fin.ext; simp [tourGkInv, h0]
    · apply Fin.ext; simp [tourGkInv]; omega
    · apply Fin.ext; simp [tourGkInv, h2]
    · apply Fin.ext; simp [tourGkInv]; omega
    · apply Fin.ext; simp [tourGkInv]; omega
  right_inv v := by
    cases v with
    | poleU => simp [tourGkInv, tourGkFun]
    | poleV => simp [tourGkInv, tourGkFun]
    | mid p i =>
      have hi := i.isLt
      fin_cases p
      · simp only [tourGkInv, ite_true, tourGkFun]
        have h1 : ¬(i.val + 1 = 0) := by omega
        have h2 : i.val + 1 ≤ k := by omega
        simp [h1, h2]
      · simp only [tourGkInv, Fin.isValue, Fin.reduceEq, ite_false, ite_true, tourGkFun]
        have h1 : ¬(2 * k + 1 - i.val = 0) := by omega
        have h2 : ¬(2 * k + 1 - i.val ≤ k) := by omega
        have h3 : ¬(2 * k + 1 - i.val = k + 1) := by omega
        have h4 : 2 * k + 1 - i.val ≤ 2 * k + 1 := by omega
        simp [h1, h2, h3, h4]
        apply Fin.ext; simp; omega
      · simp only [tourGkInv, Fin.isValue, Fin.reduceEq, ite_false, tourGkFun]
        have h1 : ¬(2 * k + 2 + i.val = 0) := by omega
        have h2 : ¬(2 * k + 2 + i.val ≤ k) := by omega
        have h3 : ¬(2 * k + 2 + i.val = k + 1) := by omega
        have h4 : ¬(2 * k + 2 + i.val ≤ 2 * k + 1) := by omega
        simp [h1, h2, h3, h4]

/-- **Upper Bound on `OPT(G_k)`**: `tourGk k` has exact cost `4k + 2` for all `k ≥ 1`. -/
theorem tourGk_cost_eq {k : ℕ} (hk : 1 ≤ k) :
    tourCost (distGk k) (tourGk k) = 4 * (k : ℚ) + 2 := by
  unfold tourCost
  have hstep : ∀ t : Fin (3 * k + 2),
      distGk k (tourGk k t) (tourGk k (tourNext t)) =
      if t.val = 2 * k + 1 then (2 : ℚ)
      else if t.val = 3 * k + 1 then (k : ℚ)
      else 1 := by
    intro t
    have ht := t.isLt
    change distGk k (tourGkFun k t) (tourGkFun k ⟨(t.val + 1) % (3 * k + 2), _⟩) = _
    by_cases hlast : t.val = 3 * k + 1
    · have hmod : (t.val + 1) % (3 * k + 2) = 0 := by rw [hlast]; simp
      have hne : t.val ≠ 2 * k + 1 := by omega
      rw [if_neg hne, if_pos hlast]
      have h1 : ¬(t.val = 0) := by omega
      have h2 : ¬(t.val ≤ k) := by omega
      have h3 : ¬(t.val = k + 1) := by omega
      have h4 : ¬(t.val ≤ 2 * k + 1) := by omega
      simp only [tourGkFun, hmod, h1, h2, h3, h4, dite_true, dite_false, distGk, distGkNat]
      have : t.val - (2 * k + 2) + 1 = k := by omega
      rw [this]
    · have hmod : (t.val + 1) % (3 * k + 2) = t.val + 1 := Nat.mod_eq_of_lt (by omega)
      by_cases c0 : t.val = 0
      · have c21 : t.val ≠ 2 * k + 1 := by omega
        rw [if_neg c21, if_neg hlast]
        have h1' : ¬(t.val + 1 = 0) := by omega
        have h2' : t.val + 1 ≤ k := by omega
        have ht1 : tourGkFun k t = .poleU := by simp [tourGkFun, c0]
        have ht2 : tourGkFun k ⟨(t.val + 1) % (3 * k + 2), Nat.mod_lt _ (by omega)⟩ =
            .mid 0 ⟨0, by omega⟩ := by
          unfold tourGkFun
          simp only [hmod, h1', h2', dite_false, dite_true]
          congr 1; apply Fin.ext; simp [c0]
        rw [ht1, ht2]; simp [distGk, distGkNat]
      · by_cases c1 : t.val < k
        · have c21 : t.val ≠ 2 * k + 1 := by omega
          rw [if_neg c21, if_neg hlast]
          have h1 : t.val ≤ k := by omega
          have h1' : ¬(t.val + 1 = 0) := by omega
          have h2' : t.val + 1 ≤ k := by omega
          simp only [tourGkFun, c0, h1, hmod, h1', h2', dite_false, dite_true,
            distGk, distGkNat, ite_true]
          have : (t.val - 1 - (t.val + 1 - 1)) + ((t.val + 1 - 1) - (t.val - 1)) = 1 := by omega
          rw [this]; norm_num
        · by_cases c2 : t.val = k
          · have c21 : t.val ≠ 2 * k + 1 := by omega
            rw [if_neg c21, if_neg hlast]
            have h1 : t.val ≤ k := by omega
            have h1' : ¬(t.val + 1 = 0) := by omega
            have h2' : ¬(t.val + 1 ≤ k) := by omega
            have h3' : t.val + 1 = k + 1 := by omega
            have ht1 : tourGkFun k t = .mid 0 ⟨k - 1, by omega⟩ := by
              unfold tourGkFun; simp only [c0, h1, dite_false, dite_true]
              congr 1; apply Fin.ext; simp [c2]
            have ht2 : tourGkFun k ⟨(t.val + 1) % (3 * k + 2), Nat.mod_lt _ (by omega)⟩ = .poleV := by
              have hm : (t.val + 1) % (3 * k + 2) = k + 1 := by rw [hmod]; omega
              unfold tourGkFun
              rw [dif_neg (by simp [hm]), dif_neg (by simp [hm]), dif_pos (by simp [hm])]
            rw [ht1, ht2]
            simp only [distGk, distGkNat]
            have : k - (k - 1) = 1 := by omega
            rw [this]; norm_num
          · by_cases c3 : t.val = k + 1
            · have c21 : t.val ≠ 2 * k + 1 := by omega
              rw [if_neg c21, if_neg hlast]
              have h1 : ¬(t.val ≤ k) := by omega
              have h1' : ¬(t.val + 1 = 0) := by omega
              have h2' : ¬(t.val + 1 ≤ k) := by omega
              have h3' : ¬(t.val + 1 = k + 1) := by omega
              have h4' : t.val + 1 ≤ 2 * k + 1 := by omega
              have ht1 : tourGkFun k t = .poleV := by
                unfold tourGkFun; rw [dif_neg c0, dif_neg h1, dif_pos c3]
              have ht2 : tourGkFun k ⟨(t.val + 1) % (3 * k + 2), Nat.mod_lt _ (by omega)⟩ =
                  .mid 1 ⟨k - 1, by omega⟩ := by
                unfold tourGkFun; simp only [hmod, h1', h2', h3', h4', dite_false, dite_true]
                congr 1; apply Fin.ext; simp; omega
              rw [ht1, ht2]
              simp only [distGk, distGkNat]
              have : k - (k - 1) = 1 := by omega
              rw [this]; norm_num
            · by_cases c4 : t.val < 2 * k + 1
              · have c21 : t.val ≠ 2 * k + 1 := by omega
                rw [if_neg c21, if_neg hlast]
                have h1 : ¬(t.val ≤ k) := by omega
                have h2 : ¬(t.val = k + 1) := by omega
                have h3 : t.val ≤ 2 * k + 1 := by omega
                have h1' : ¬(t.val + 1 = 0) := by omega
                have h2' : ¬(t.val + 1 ≤ k) := by omega
                have h3' : ¬(t.val + 1 = k + 1) := by omega
                have h4' : t.val + 1 ≤ 2 * k + 1 := by omega
                simp only [tourGkFun, c0, h1, h2, h3, hmod, h1', h2', h3', h4',
                  dite_false, dite_true, distGk, distGkNat, ite_true]
                have : (2 * k + 1 - t.val - (2 * k + 1 - (t.val + 1))) +
                    (2 * k + 1 - (t.val + 1) - (2 * k + 1 - t.val)) = 1 := by omega
                rw [this]; norm_num
              · by_cases c5 : t.val = 2 * k + 1
                · rw [if_pos c5]
                  have h1 : ¬(t.val ≤ k) := by omega
                  have h2 : ¬(t.val = k + 1) := by omega
                  have h3 : t.val ≤ 2 * k + 1 := by omega
                  have h1' : ¬(t.val + 1 = 0) := by omega
                  have h2' : ¬(t.val + 1 ≤ k) := by omega
                  have h3' : ¬(t.val + 1 = k + 1) := by omega
                  have h4' : ¬(t.val + 1 ≤ 2 * k + 1) := by omega
                  simp only [tourGkFun, c0, h1, h2, h3, hmod, h1', h2', h3', h4',
                    dite_false, dite_true, distGk, distGkNat, Fin.isValue, Fin.reduceEq, ite_false]
                  have : min ((2 * k + 1 - t.val + 1) + (t.val + 1 - (2 * k + 2) + 1))
                      ((k - (2 * k + 1 - t.val)) + (k - (t.val + 1 - (2 * k + 2)))) = 2 := by
                    omega
                  rw [this]; norm_num
                · rw [if_neg c5, if_neg hlast]
                  have h1 : ¬(t.val ≤ k) := by omega
                  have h2 : ¬(t.val = k + 1) := by omega
                  have h3 : ¬(t.val ≤ 2 * k + 1) := by omega
                  have h1' : ¬(t.val + 1 = 0) := by omega
                  have h2' : ¬(t.val + 1 ≤ k) := by omega
                  have h3' : ¬(t.val + 1 = k + 1) := by omega
                  have h4' : ¬(t.val + 1 ≤ 2 * k + 1) := by omega
                  simp only [tourGkFun, c0, h1, h2, h3, hmod, h1', h2', h3', h4',
                    dite_false, distGk, distGkNat, ite_true]
                  have : (t.val - (2 * k + 2) - (t.val + 1 - (2 * k + 2))) +
                      (t.val + 1 - (2 * k + 2) - (t.val - (2 * k + 2))) = 1 := by omega
                  rw [this]; norm_num
  simp_rw [hstep]
  have hrewrite : ∀ t : Fin (3 * k + 2),
      (if t.val = 2 * k + 1 then (2 : ℚ) else if t.val = 3 * k + 1 then (k : ℚ) else 1) =
      1 + (if t.val = 2 * k + 1 then (1 : ℚ) else 0) +
        (if t.val = 3 * k + 1 then ((k : ℚ) - 1) else 0) := fun t => by
    by_cases h1 : t.val = 2 * k + 1
    · have h2 : t.val ≠ 3 * k + 1 := by omega
      rw [if_pos h1, if_pos h1, if_neg h2]; norm_num
    · by_cases h2 : t.val = 3 * k + 1
      · rw [if_neg h1, if_pos h2, if_neg h1, if_pos h2]; ring
      · rw [if_neg h1, if_neg h2, if_neg h1, if_neg h2]; ring
  simp_rw [hrewrite, Finset.sum_add_distrib]
  have s1 : ∑ t : Fin (3 * k + 2), (if t.val = 2 * k + 1 then (1 : ℚ) else 0) = 1 := by
    rw [Finset.sum_eq_single ⟨2 * k + 1, by omega⟩]
    · simp
    · intro b _ hb; have : b.val ≠ 2 * k + 1 := fun h => hb (Fin.ext h); simp [this]
    · intro h; exact absurd (Finset.mem_univ _) h
  have s2 : ∑ t : Fin (3 * k + 2), (if t.val = 3 * k + 1 then ((k : ℚ) - 1) else 0) = (k : ℚ) - 1 := by
    rw [Finset.sum_eq_single ⟨3 * k + 1, by omega⟩]
    · simp
    · intro b _ hb; have : b.val ≠ 3 * k + 1 := fun h => hb (Fin.ext h); simp [this]
    · intro h; exact absurd (Finset.mem_univ _) h
  rw [s1, s2]
  simp
  ring

-- Shortest-path unfolding & parity/cut lower bound `OPT(G_k) ≥ 4k + 2` for EVERY tour `π`!

/-- Edge type of `G_k`: `(p, r)` is the `r`-th edge on path `p`, connecting position `r` to `r + 1`. -/
abbrev EdgeGk (k : ℕ) := Fin 3 × Fin (k + 1)

/-- Vertex at position `pos ∈ 0..k+1` along path `p`. -/
def pathPos (k : ℕ) (p : Fin 3) (pos : ℕ) : VertexGk k :=
  if h0 : pos = 0 then .poleU
  else if h : pos ≤ k then .mid p ⟨pos - 1, by omega⟩
  else .poleV

/-- Edge `(p, r)` endpoints are `pathPos k p r.val` and `pathPos k p (r.val + 1)`. -/
def edgeEnd0 (k : ℕ) (e : EdgeGk k) : VertexGk k := pathPos k e.1 e.2.val
def edgeEnd1 (k : ℕ) (e : EdgeGk k) : VertexGk k := pathPos k e.1 (e.2.val + 1)

/-- Indicator of a path segment `[lo, hi)` along path `p`. -/
def pathSeg (k : ℕ) (p : Fin 3) (lo hi : ℕ) (e : EdgeGk k) : ℕ :=
  if e.1 = p ∧ lo ≤ e.2.val ∧ e.2.val < hi then 1 else 0

/-- Explicit shortest-path edge multiplicity vector in `G_k` between any `a, b : VertexGk k`. -/
def spathGk (k : ℕ) : VertexGk k → VertexGk k → EdgeGk k → ℕ
  | .poleU, .poleU => fun _ => 0
  | .poleV, .poleV => fun _ => 0
  | .poleU, .poleV => pathSeg k 0 0 (k + 1)
  | .poleV, .poleU => pathSeg k 0 0 (k + 1)
  | .poleU, .mid p i => pathSeg k p 0 (i.val + 1)
  | .mid p i, .poleU => pathSeg k p 0 (i.val + 1)
  | .poleV, .mid p i => pathSeg k p (i.val + 1) (k + 1)
  | .mid p i, .poleV => pathSeg k p (i.val + 1) (k + 1)
  | .mid p i, .mid q j =>
      if p = q then
        pathSeg k p (min (i.val + 1) (j.val + 1)) (max (i.val + 1) (j.val + 1))
      else if (i.val + 1) + (j.val + 1) ≤ (k - i.val) + (k - j.val) then
        fun e => pathSeg k p 0 (i.val + 1) e + pathSeg k q 0 (j.val + 1) e
      else
        fun e => pathSeg k p (i.val + 1) (k + 1) e + pathSeg k q (j.val + 1) (k + 1) e

lemma sum_pathSeg (k : ℕ) (p : Fin 3) (lo hi : ℕ) (hle : lo ≤ hi) (hhi : hi ≤ k + 1) :
    ∑ e : EdgeGk k, pathSeg k p lo hi e = hi - lo := by
  rw [Fintype.sum_prod_type]
  rw [Finset.sum_eq_single p]
  · simp only [pathSeg, true_and]
    have hcard : (Finset.univ.filter fun r : Fin (k + 1) => lo ≤ r.val ∧ r.val < hi).card = hi - lo := by
      let f : Fin (hi - lo) → Fin (k + 1) := fun t => ⟨lo + t.val, by omega⟩
      have hbi : Finset.univ.filter (fun r : Fin (k + 1) => lo ≤ r.val ∧ r.val < hi) =
          Finset.univ.image f := by
        ext r; simp only [Finset.mem_filter, Finset.mem_univ, true_and, Finset.mem_image, f]
        constructor
        · rintro ⟨h1, h2⟩
          exact ⟨⟨r.val - lo, by omega⟩, Fin.ext (by simp; omega)⟩
        · rintro ⟨t, rfl⟩; simp; omega
      rw [hbi, Finset.card_image_of_injective]
      · simp
      · intro a b hab; apply Fin.ext
        have := congrArg Fin.val hab; simp [f] at this; omega
    rw [← Finset.sum_filter, Finset.sum_const, smul_eq_mul, mul_one, hcard]
  · intro q _ hqp
    exact Finset.sum_eq_zero fun r _ => by simp [pathSeg, hqp]
  · intro h; exact absurd (Finset.mem_univ p) h

lemma sum_spathGk (k : ℕ) (a b : VertexGk k) :
    ∑ e : EdgeGk k, spathGk k a b e = distGkNat k a b := by
  cases a with
  | poleU =>
    cases b with
    | poleU => simp [spathGk, distGkNat]
    | poleV =>
      simpa [spathGk, distGkNat] using sum_pathSeg k 0 0 (k + 1) (Nat.zero_le _) le_rfl
    | mid q j =>
      have hj := j.isLt
      simpa [spathGk, distGkNat] using sum_pathSeg k q 0 (j.val + 1) (Nat.zero_le _) (by omega)
  | poleV =>
    cases b with
    | poleU =>
      simpa [spathGk, distGkNat] using sum_pathSeg k 0 0 (k + 1) (Nat.zero_le _) le_rfl
    | poleV => simp [spathGk, distGkNat]
    | mid q j =>
      have hj := j.isLt
      have h := sum_pathSeg k q (j.val + 1) (k + 1) (by omega) le_rfl
      simp only [spathGk, distGkNat]; omega
  | mid p i =>
    have hi := i.isLt
    cases b with
    | poleU =>
      simpa [spathGk, distGkNat] using sum_pathSeg k p 0 (i.val + 1) (Nat.zero_le _) (by omega)
    | poleV =>
      have h := sum_pathSeg k p (i.val + 1) (k + 1) (by omega) le_rfl
      simp only [spathGk, distGkNat]; omega
    | mid q j =>
      have hj := j.isLt
      by_cases hpq : p = q
      · subst hpq
        simp only [spathGk, distGkNat, ite_true]
        have h := sum_pathSeg k p (min (i.val + 1) (j.val + 1)) (max (i.val + 1) (j.val + 1))
          (min_le_max) (by omega)
        omega
      · simp only [spathGk, distGkNat, hpq, ite_false]
        split_ifs with hle
        · rw [Finset.sum_add_distrib,
              sum_pathSeg k p 0 (i.val + 1) (Nat.zero_le _) (by omega),
              sum_pathSeg k q 0 (j.val + 1) (Nat.zero_le _) (by omega)]
          omega
        · rw [Finset.sum_add_distrib,
              sum_pathSeg k p (i.val + 1) (k + 1) (by omega) le_rfl,
              sum_pathSeg k q (j.val + 1) (k + 1) (by omega) le_rfl]
          omega

/-- Degree of an edge-multiplicity vector `m : EdgeGk k → ℕ` at vertex `w`. -/
def edgeDeg (k : ℕ) (m : EdgeGk k → ℕ) (w : VertexGk k) : ℕ :=
  ∑ e : EdgeGk k, if edgeEnd0 k e = w ∨ edgeEnd1 k e = w then m e else 0

/-- Cut weight of an edge-multiplicity vector `m : EdgeGk k → ℕ` across `S`. -/
def edgeCut (k : ℕ) (m : EdgeGk k → ℕ) (S : Finset (VertexGk k)) : ℕ :=
  ∑ e : EdgeGk k, if (edgeEnd0 k e ∈ S) ≠ (edgeEnd1 k e ∈ S) then m e else 0

lemma edgeDeg_add (k : ℕ) (m₁ m₂ : EdgeGk k → ℕ) (w : VertexGk k) :
    edgeDeg k (fun e => m₁ e + m₂ e) w = edgeDeg k m₁ w + edgeDeg k m₂ w := by
  unfold edgeDeg
  rw [← Finset.sum_add_distrib]
  refine Finset.sum_congr rfl fun e _ => by split_ifs <;> simp

lemma edgeCut_add (k : ℕ) (m₁ m₂ : EdgeGk k → ℕ) (S : Finset (VertexGk k)) :
    edgeCut k (fun e => m₁ e + m₂ e) S = edgeCut k m₁ S + edgeCut k m₂ S := by
  unfold edgeCut
  rw [← Finset.sum_add_distrib]
  refine Finset.sum_congr rfl fun e _ => by split_ifs <;> simp

lemma edgeDeg_pathSeg_mod2 (k : ℕ) (p : Fin 3) (lo hi : ℕ) (hle : lo ≤ hi) (hhi : hi ≤ k + 1)
    (w : VertexGk k) :
    edgeDeg k (pathSeg k p lo hi) w % 2 =
      ((if w = pathPos k p lo then 1 else 0) + (if w = pathPos k p hi then 1 else 0)) % 2 := by
  unfold edgeDeg
  rw [Fintype.sum_prod_type]
  rw [Finset.sum_eq_single p]
  · -- Only edges on path `p` have nonzero `pathSeg`
    have hval : ∀ r : Fin (k + 1),
        (if edgeEnd0 k (p, r) = w ∨ edgeEnd1 k (p, r) = w then pathSeg k p lo hi (p, r) else 0) =
        (if edgeEnd0 k (p, r) = w ∧ lo ≤ r.val ∧ r.val < hi then 1 else 0) +
        (if edgeEnd1 k (p, r) = w ∧ lo ≤ r.val ∧ r.val < hi then 1 else 0) := by
      intro r
      have hne : edgeEnd0 k (p, r) ≠ edgeEnd1 k (p, r) := by
        unfold edgeEnd0 edgeEnd1 pathPos
        have hr := r.isLt
        by_cases h0 : r.val = 0
        · simp [h0]
          by_cases hk1 : 1 ≤ k
          · simp [hk1]
          · simp [hk1]
        · by_cases h1 : r.val ≤ k
          · by_cases h2 : r.val + 1 ≤ k
            · simp [h0, h1, h2]
              omega
            · simp [h0, h1, h2]
          · omega
      unfold pathSeg
      by_cases hr : lo ≤ r.val ∧ r.val < hi
      · by_cases e0 : edgeEnd0 k (p, r) = w <;> by_cases e1 : edgeEnd1 k (p, r) = w
        · exact absurd (e0.trans e1.symm) hne
        · simp [hr, e0, e1]
        · simp [hr, e0, e1]
        · simp [hr, e0, e1]
      · simp [hr]
    simp_rw [hval, Finset.sum_add_distrib]
    -- Count occurrences of `w` as `pathPos k p r` for `lo ≤ r < hi` vs `lo < r + 1 ≤ hi`
    cases w with
    | poleU =>
      have s0 : (∑ r : Fin (k + 1),
          if edgeEnd0 k (p, r) = .poleU ∧ lo ≤ r.val ∧ r.val < hi then 1 else 0) =
          if lo = 0 ∧ 0 < hi then 1 else 0 := by
        rw [Finset.sum_eq_single ⟨0, Nat.succ_pos k⟩]
        · simp [edgeEnd0, pathPos]
        · intro r _ hr
          have hr0 : r.val ≠ 0 := fun h => hr (Fin.ext h)
          have hne : edgeEnd0 k (p, r) ≠ .poleU := by
            unfold edgeEnd0 pathPos; simp only [hr0, dite_false]; split_ifs <;> simp
          simp [hne]
        · intro h; exact absurd (Finset.mem_univ _) h
      have s1 : (∑ r : Fin (k + 1),
          if edgeEnd1 k (p, r) = .poleU ∧ lo ≤ r.val ∧ r.val < hi then 1 else 0) = 0 :=
        Finset.sum_eq_zero fun r _ => by
          have hne : edgeEnd1 k (p, r) ≠ .poleU := by
            unfold edgeEnd1 pathPos; simp only [Nat.succ_ne_zero, dite_false]; split_ifs <;> simp
          simp [hne]
      rw [s0, s1]
      have hp0 : (VertexGk.poleU = pathPos k p lo) ↔ lo = 0 := by
        unfold pathPos; by_cases h : lo = 0 <;> simp [h]; split_ifs <;> simp
      have hp1 : (VertexGk.poleU = pathPos k p hi) ↔ hi = 0 := by
        unfold pathPos; by_cases h : hi = 0 <;> simp [h]; split_ifs <;> simp
      simp only [hp0, hp1]
      split_ifs <;> omega
    | poleV =>
      have s0 : (∑ r : Fin (k + 1),
          if edgeEnd0 k (p, r) = .poleV ∧ lo ≤ r.val ∧ r.val < hi then 1 else 0) = 0 :=
        Finset.sum_eq_zero fun r _ => by
          have hr := r.isLt
          have hne : edgeEnd0 k (p, r) ≠ .poleV := by
            unfold edgeEnd0 pathPos
            by_cases h0 : r.val = 0
            · simp [h0]
            · have hk1 : r.val ≤ k := by omega
              simp [h0, hk1]
          simp [hne]
      have s1 : (∑ r : Fin (k + 1),
          if edgeEnd1 k (p, r) = .poleV ∧ lo ≤ r.val ∧ r.val < hi then 1 else 0) =
          if lo ≤ k ∧ k < hi then 1 else 0 := by
        rw [Finset.sum_eq_single ⟨k, Nat.lt_succ_self k⟩]
        · have : edgeEnd1 k (p, ⟨k, Nat.lt_succ_self k⟩) = .poleV := by
            unfold edgeEnd1 pathPos; simp
          simp [this]
        · intro r _ hr
          have hrk : r.val + 1 ≤ k := by
            have := r.isLt
            have : r.val ≠ k := fun h => hr (Fin.ext (by simp; omega))
            omega
          have hne : edgeEnd1 k (p, r) ≠ .poleV := by
            unfold edgeEnd1 pathPos; simp [hrk]
          simp [hne]
        · intro h; exact absurd (Finset.mem_univ _) h
      rw [s0, s1]
      have hp0 : (VertexGk.poleV = pathPos k p lo) ↔ lo = k + 1 := by
        unfold pathPos
        by_cases h0 : lo = 0
        · simp [h0]
        · by_cases h1 : lo ≤ k
          · simp [h0, h1]; omega
          · simp [h0, h1]; omega
      have hp1 : (VertexGk.poleV = pathPos k p hi) ↔ hi = k + 1 := by
        unfold pathPos
        by_cases h0 : hi = 0
        · simp [h0]
        · by_cases h1 : hi ≤ k
          · simp [h0, h1]; omega
          · simp [h0, h1]; omega
      simp only [hp0, hp1]
      split_ifs <;> omega
    | mid q j =>
      have hj := j.isLt
      by_cases hpq : p = q
      · subst hpq
        have s0 : (∑ r : Fin (k + 1),
            if edgeEnd0 k (p, r) = .mid p j ∧ lo ≤ r.val ∧ r.val < hi then 1 else 0) =
            if lo ≤ j.val + 1 ∧ j.val + 1 < hi then 1 else 0 := by
          rw [Finset.sum_eq_single ⟨j.val + 1, by omega⟩]
          · have : edgeEnd0 k (p, ⟨j.val + 1, by omega⟩) = .mid p j := by
              unfold edgeEnd0 pathPos; simp [show j.val + 1 ≤ k by omega]
            simp [this]
          · intro r _ hr
            have hne : edgeEnd0 k (p, r) ≠ .mid p j := by
              unfold edgeEnd0 pathPos
              by_cases h0 : r.val = 0
              · simp [h0]
              · by_cases h1 : r.val ≤ k
                · simp only [h0, dite_false, h1, dite_true, ne_eq, VertexGk.mid.injEq, true_and]
                  intro heq; apply hr; apply Fin.ext; have := congrArg Fin.val heq; simp at this ⊢; omega
                · simp [h0, h1]
            simp [hne]
          · intro h; exact absurd (Finset.mem_univ _) h
        have s1 : (∑ r : Fin (k + 1),
            if edgeEnd1 k (p, r) = .mid p j ∧ lo ≤ r.val ∧ r.val < hi then 1 else 0) =
            if lo ≤ j.val ∧ j.val < hi then 1 else 0 := by
          rw [Finset.sum_eq_single ⟨j.val, by omega⟩]
          · have : edgeEnd1 k (p, ⟨j.val, by omega⟩) = .mid p j := by
              unfold edgeEnd1 pathPos; simp [show j.val + 1 ≤ k by omega]
            simp [this]
          · intro r _ hr
            have hne : edgeEnd1 k (p, r) ≠ .mid p j := by
              unfold edgeEnd1 pathPos
              by_cases h1 : r.val + 1 ≤ k
              · simp only [Nat.succ_ne_zero, dite_false, h1, dite_true, ne_eq, VertexGk.mid.injEq,
                  true_and]
                intro heq; apply hr; apply Fin.ext; have := congrArg Fin.val heq; simp at this ⊢; omega
              · simp [h1]
            simp [hne]
          · intro h; exact absurd (Finset.mem_univ _) h
        rw [s0, s1]
        have hp0 : (VertexGk.mid p j = pathPos k p lo) ↔ lo = j.val + 1 := by
          unfold pathPos
          by_cases h0 : lo = 0
          · simp [h0]
          · by_cases h1 : lo ≤ k
            · simp only [h0, dite_false, h1, dite_true, VertexGk.mid.injEq, true_and]
              constructor
              · intro heq; have := congrArg Fin.val heq; simp at this; omega
              · intro heq; apply Fin.ext; simp; omega
            · simp [h0, h1]; omega
        have hp1 : (VertexGk.mid p j = pathPos k p hi) ↔ hi = j.val + 1 := by
          unfold pathPos
          by_cases h0 : hi = 0
          · simp [h0]
          · by_cases h1 : hi ≤ k
            · simp only [h0, dite_false, h1, dite_true, VertexGk.mid.injEq, true_and]
              constructor
              · intro heq; have := congrArg Fin.val heq; simp at this; omega
              · intro heq; apply Fin.ext; simp; omega
            · simp [h0, h1]; omega
        simp only [hp0, hp1]
        split_ifs <;> omega
      · have s0 : (∑ r : Fin (k + 1),
            if edgeEnd0 k (p, r) = .mid q j ∧ lo ≤ r.val ∧ r.val < hi then 1 else 0) = 0 :=
          Finset.sum_eq_zero fun r _ => by
            have hne : edgeEnd0 k (p, r) ≠ .mid q j := by
              unfold edgeEnd0 pathPos; split_ifs <;> simp [hpq]
            simp [hne]
        have s1 : (∑ r : Fin (k + 1),
            if edgeEnd1 k (p, r) = .mid q j ∧ lo ≤ r.val ∧ r.val < hi then 1 else 0) = 0 :=
          Finset.sum_eq_zero fun r _ => by
            have hne : edgeEnd1 k (p, r) ≠ .mid q j := by
              unfold edgeEnd1 pathPos; split_ifs <;> simp [hpq]
            simp [hne]
        have hp0 : VertexGk.mid q j ≠ pathPos k p lo := by
          unfold pathPos; split_ifs <;> simp [Ne.symm hpq]
        have hp1 : VertexGk.mid q j ≠ pathPos k p hi := by
          unfold pathPos; split_ifs <;> simp [Ne.symm hpq]
        simp [s0, s1, hp0, hp1]
  · intro q _ hqp
    exact Finset.sum_eq_zero fun r _ => by simp [pathSeg, hqp]
  · intro h; exact absurd (Finset.mem_univ p) h

lemma edgeCut_pathSeg_ge_one (k : ℕ) (p : Fin 3) (S : Finset (VertexGk k)) :
    ∀ d lo hi, hi = lo + d → hi ≤ k + 1 →
      (pathPos k p lo ∈ S) ≠ (pathPos k p hi ∈ S) →
      1 ≤ edgeCut k (pathSeg k p lo hi) S
  | 0, lo, hi, hba, _, hne => by
      have : lo = hi := by omega
      subst this; exact absurd rfl hne
  | d + 1, lo, hi, hba, hhi, hne => by
      by_cases hstep : (pathPos k p lo ∈ S) ≠ (pathPos k p (lo + 1) ∈ S)
      · let e₀ : EdgeGk k := (p, ⟨lo, by omega⟩)
        have hterm : (if (edgeEnd0 k e₀ ∈ S) ≠ (edgeEnd1 k e₀ ∈ S) then pathSeg k p lo hi e₀ else 0) = 1 := by
          simp [e₀, edgeEnd0, edgeEnd1, pathSeg, hstep, show lo < hi by omega]
        calc 1 = (if (edgeEnd0 k e₀ ∈ S) ≠ (edgeEnd1 k e₀ ∈ S) then pathSeg k p lo hi e₀ else 0) := hterm.symm
          _ ≤ edgeCut k (pathSeg k p lo hi) S :=
              Finset.single_le_sum
                (f := fun e => if (edgeEnd0 k e ∈ S) ≠ (edgeEnd1 k e ∈ S) then pathSeg k p lo hi e else 0)
                (fun _ _ => Nat.zero_le _) (Finset.mem_univ e₀)
      · push_neg at hstep
        have hne' : (pathPos k p (lo + 1) ∈ S) ≠ (pathPos k p hi ∈ S) := by rw [← hstep]; exact hne
        have hsub := edgeCut_pathSeg_ge_one k p S d (lo + 1) hi (by omega) hhi hne'
        refine le_trans hsub (Finset.sum_le_sum fun e _ => ?_)
        split_ifs
        · unfold pathSeg; split_ifs <;> omega
        · exact le_rfl

lemma edgeDeg_spathGk_mod2 (k : ℕ) (a b w : VertexGk k) :
    edgeDeg k (spathGk k a b) w % 2 =
      ((if w = a then 1 else 0) + (if w = b then 1 else 0)) % 2 := by
  have hp_u : ∀ p : Fin 3, pathPos k p 0 = .poleU := fun p => by simp [pathPos]
  have hp_v : ∀ p : Fin 3, pathPos k p (k + 1) = .poleV := fun p => by simp [pathPos]
  have hp_m : ∀ p : Fin 3, ∀ i : Fin k, pathPos k p (i.val + 1) = .mid p i := fun p i => by
    unfold pathPos; simp [show i.val + 1 ≤ k by omega]
  cases a with
  | poleU =>
    cases b with
    | poleU => simp [spathGk, edgeDeg]; split_ifs <;> simp
    | poleV =>
      have h := edgeDeg_pathSeg_mod2 k 0 0 (k + 1) (Nat.zero_le _) le_rfl w
      simpa [spathGk, hp_u, hp_v] using h
    | mid q j =>
      have h := edgeDeg_pathSeg_mod2 k q 0 (j.val + 1) (Nat.zero_le _) (by omega) w
      simpa [spathGk, hp_u, hp_m] using h
  | poleV =>
    cases b with
    | poleU =>
      have h := edgeDeg_pathSeg_mod2 k 0 0 (k + 1) (Nat.zero_le _) le_rfl w
      rw [hp_u, hp_v] at h
      simp only [spathGk]; rw [h]; omega
    | poleV => simp [spathGk, edgeDeg]; split_ifs <;> simp
    | mid q j =>
      have h := edgeDeg_pathSeg_mod2 k q (j.val + 1) (k + 1) (by omega) le_rfl w
      rw [hp_m, hp_v] at h
      simp only [spathGk]; rw [h]; omega
  | mid p i =>
    have hi := i.isLt
    cases b with
    | poleU =>
      have h := edgeDeg_pathSeg_mod2 k p 0 (i.val + 1) (Nat.zero_le _) (by omega) w
      rw [hp_u, hp_m] at h
      simp only [spathGk]; rw [h]; omega
    | poleV =>
      have h := edgeDeg_pathSeg_mod2 k p (i.val + 1) (k + 1) (by omega) le_rfl w
      simpa [spathGk, hp_m, hp_v] using h
    | mid q j =>
      have hj := j.isLt
      by_cases hpq : p = q
      · subst hpq
        simp only [spathGk, ite_true]
        have h := edgeDeg_pathSeg_mod2 k p (min (i.val + 1) (j.val + 1)) (max (i.val + 1) (j.val + 1))
          min_le_max (by omega) w
        rw [h]
        by_cases hij : i.val ≤ j.val
        · have h1 : min (i.val + 1) (j.val + 1) = i.val + 1 := by omega
          have h2 : max (i.val + 1) (j.val + 1) = j.val + 1 := by omega
          rw [h1, h2, hp_m, hp_m]
        · have h1 : min (i.val + 1) (j.val + 1) = j.val + 1 := by omega
          have h2 : max (i.val + 1) (j.val + 1) = i.val + 1 := by omega
          rw [h1, h2, hp_m, hp_m]; omega
      · simp only [spathGk, hpq, ite_false]
        by_cases hle : (i.val + 1) + (j.val + 1) ≤ (k - i.val) + (k - j.val)
        · rw [if_pos hle, edgeDeg_add, Nat.add_mod,
              edgeDeg_pathSeg_mod2 k p 0 (i.val + 1) (Nat.zero_le _) (by omega) w,
              edgeDeg_pathSeg_mod2 k q 0 (j.val + 1) (Nat.zero_le _) (by omega) w,
              hp_u, hp_u, hp_m, hp_m]
          split_ifs <;> omega
        · rw [if_neg hle, edgeDeg_add, Nat.add_mod,
              edgeDeg_pathSeg_mod2 k p (i.val + 1) (k + 1) (by omega) le_rfl w,
              edgeDeg_pathSeg_mod2 k q (j.val + 1) (k + 1) (by omega) le_rfl w,
              hp_v, hp_v, hp_m, hp_m]
          split_ifs <;> omega

lemma edgeCut_spathGk_ge_one (k : ℕ) (a b : VertexGk k) (S : Finset (VertexGk k))
    (hcross : (a ∈ S) ≠ (b ∈ S)) :
    1 ≤ edgeCut k (spathGk k a b) S := by
  have hp_u : ∀ p : Fin 3, pathPos k p 0 = .poleU := fun p => by simp [pathPos]
  have hp_v : ∀ p : Fin 3, pathPos k p (k + 1) = .poleV := fun p => by simp [pathPos]
  have hp_m : ∀ p : Fin 3, ∀ i : Fin k, pathPos k p (i.val + 1) = .mid p i := fun p i => by
    unfold pathPos; simp [show i.val + 1 ≤ k by omega]
  cases a with
  | poleU =>
    cases b with
    | poleU => exact absurd rfl hcross
    | poleV =>
      exact edgeCut_pathSeg_ge_one k 0 S (k + 1) 0 (k + 1) (by omega) le_rfl
        (by simpa [hp_u, hp_v] using hcross)
    | mid q j =>
      have hj := j.isLt
      exact edgeCut_pathSeg_ge_one k q S (j.val + 1) 0 (j.val + 1) (by omega) (by omega)
        (by simpa [hp_u, hp_m] using hcross)
  | poleV =>
    cases b with
    | poleU =>
      exact edgeCut_pathSeg_ge_one k 0 S (k + 1) 0 (k + 1) (by omega) le_rfl
        (by simpa [hp_u, hp_v] using Ne.symm hcross)
    | poleV => exact absurd rfl hcross
    | mid q j =>
      have hj := j.isLt
      exact edgeCut_pathSeg_ge_one k q S (k - j.val) (j.val + 1) (k + 1) (by omega) le_rfl
        (by simpa [hp_m, hp_v] using Ne.symm hcross)
  | mid p i =>
    have hi := i.isLt
    cases b with
    | poleU =>
      exact edgeCut_pathSeg_ge_one k p S (i.val + 1) 0 (i.val + 1) (by omega) (by omega)
        (by simpa [hp_u, hp_m] using Ne.symm hcross)
    | poleV =>
      exact edgeCut_pathSeg_ge_one k p S (k - i.val) (i.val + 1) (k + 1) (by omega) le_rfl
        (by simpa [hp_m, hp_v] using hcross)
    | mid q j =>
      have hj := j.isLt
      by_cases hpq : p = q
      · subst hpq
        simp only [spathGk, ite_true]
        by_cases hij : i.val ≤ j.val
        · have h1 : min (i.val + 1) (j.val + 1) = i.val + 1 := by omega
          have h2 : max (i.val + 1) (j.val + 1) = j.val + 1 := by omega
          rw [h1, h2]
          exact edgeCut_pathSeg_ge_one k p S (j.val - i.val) (i.val + 1) (j.val + 1) (by omega)
            (by omega) (by simpa [hp_m] using hcross)
        · have h1 : min (i.val + 1) (j.val + 1) = j.val + 1 := by omega
          have h2 : max (i.val + 1) (j.val + 1) = i.val + 1 := by omega
          rw [h1, h2]
          exact edgeCut_pathSeg_ge_one k p S (i.val - j.val) (j.val + 1) (i.val + 1) (by omega)
            (by omega) (by simpa [hp_m] using Ne.symm hcross)
      · simp only [spathGk, hpq, ite_false]
        split_ifs with hle
        · rw [edgeCut_add]
          by_cases hu : (VertexGk.poleU ∈ S) ≠ (VertexGk.mid p i ∈ S)
          · have h1 := edgeCut_pathSeg_ge_one k p S (i.val + 1) 0 (i.val + 1) (by omega) (by omega)
              (by simpa [hp_u, hp_m] using hu)
            omega
          · push_neg at hu
            have hu' : (VertexGk.poleU ∈ S) ≠ (VertexGk.mid q j ∈ S) := by rw [hu]; exact hcross
            have h2 := edgeCut_pathSeg_ge_one k q S (j.val + 1) 0 (j.val + 1) (by omega) (by omega)
              (by simpa [hp_u, hp_m] using hu')
            omega
        · rw [edgeCut_add]
          by_cases hv : (VertexGk.mid p i ∈ S) ≠ (VertexGk.poleV ∈ S)
          · have h1 := edgeCut_pathSeg_ge_one k p S (k - i.val) (i.val + 1) (k + 1) (by omega)
              le_rfl (by simpa [hp_m, hp_v] using hv)
            omega
          · push_neg at hv
            have hv' : (VertexGk.mid q j ∈ S) ≠ (VertexGk.poleV ∈ S) := by
              rw [← hv]; exact Ne.symm hcross
            have h2 := edgeCut_pathSeg_ge_one k q S (k - j.val) (j.val + 1) (k + 1) (by omega)
              le_rfl (by simpa [hp_m, hp_v] using hv')
            omega

/-- Any cyclic sequence on `Fin n` visiting both `S` and `Sᶜ` crosses the cut `(S, Sᶜ)` at least twice. -/
lemma tour_crosses_cut_twice {V : Type*} {n : ℕ} [NeZero n] [Fintype V] [DecidableEq V]
    (π : Fin n ≃ V) (S : Finset V) (hne : S.Nonempty) (hproper : S ≠ Finset.univ) :
    ∃ t₁ t₂ : Fin n, t₁ ≠ t₂ ∧
      ((π t₁ ∈ S) ≠ (π (tourNext t₁) ∈ S)) ∧ ((π t₂ ∈ S) ≠ (π (tourNext t₂) ∈ S)) := by
  have h1 : ∃ i : Fin n, π i ∈ S := by
    rcases hne with ⟨v, hv⟩; exact ⟨π.symm v, by simpa⟩
  have h2 : ∃ j : Fin n, π j ∉ S := by
    have : ∃ v : V, v ∉ S := by
      by_contra hall; push_neg at hall; apply hproper; ext v; simp [hall v]
    rcases this with ⟨v, hv⟩; exact ⟨π.symm v, by simpa⟩
  rcases h1 with ⟨i₀, hi₀⟩
  rcases h2 with ⟨j₀, hj₀⟩
  -- Walk forward from i₀ to j₀ to find a `S → Sᶜ` transition t₁,
  -- and from j₀ to i₀ to find a `Sᶜ → S` transition t₂!
  have hwalk : ∀ (P : V → Prop) [DecidablePred P] (d : ℕ) (a : Fin n),
      P (π a) → ¬ P (π ⟨(a.val + d) % n, Nat.mod_lt _ (NeZero.pos n)⟩) →
      ∃ t : Fin n, P (π t) ∧ ¬ P (π (tourNext t)) := by
    intro P _ d
    induction d with
    | zero =>
      intro a ha hna
      have : (⟨(a.val + 0) % n, Nat.mod_lt _ (NeZero.pos n)⟩ : Fin n) = a :=
        Fin.ext (by simp [Nat.mod_eq_of_lt a.isLt])
      rw [this] at hna; exact absurd ha hna
    | succ d ih =>
      intro a ha hna
      by_cases h1 : P (π (tourNext a))
      · have hnext : (⟨((tourNext a).val + d) % n, Nat.mod_lt _ (NeZero.pos n)⟩ : Fin n) =
            ⟨(a.val + (d + 1)) % n, Nat.mod_lt _ (NeZero.pos n)⟩ := by
          apply Fin.ext; simp only [tourNext]
          rw [Nat.add_mod, Nat.mod_mod, ← Nat.add_mod, add_assoc, add_comm 1 d]
        rw [← hnext] at hna
        exact ih (tourNext a) h1 hna
      · exact ⟨a, ha, h1⟩
  have hn := NeZero.pos n
  let d1 := (j₀.val + n - i₀.val) % n
  have hd1 : (⟨(i₀.val + d1) % n, Nat.mod_lt _ hn⟩ : Fin n) = j₀ := by
    apply Fin.ext; simp only [d1]
    have hi := i₀.isLt; have hj := j₀.isLt
    rw [Nat.add_mod, Nat.mod_mod, ← Nat.add_mod]
    have : i₀.val + (j₀.val + n - i₀.val) = j₀.val + n := by omega
    rw [this, Nat.add_mod_right, Nat.mod_eq_of_lt hj]
  rcases hwalk (· ∈ S) d1 i₀ hi₀ (by rw [hd1]; exact hj₀) with ⟨t₁, ht1a, ht1b⟩
  let d2 := (i₀.val + n - j₀.val) % n
  have hd2 : (⟨(j₀.val + d2) % n, Nat.mod_lt _ hn⟩ : Fin n) = i₀ := by
    apply Fin.ext; simp only [d2]
    have hi := i₀.isLt; have hj := j₀.isLt
    rw [Nat.add_mod, Nat.mod_mod, ← Nat.add_mod]
    have : j₀.val + (i₀.val + n - j₀.val) = i₀.val + n := by omega
    rw [this, Nat.add_mod_right, Nat.mod_eq_of_lt hi]
  rcases hwalk (· ∉ S) d2 j₀ hj₀ (by rw [hd2]; exact not_not.mpr hi₀) with ⟨t₂, ht2a, ht2b⟩
  refine ⟨t₁, t₂, ?_, by simp [ht1a, ht1b], by simp [ht2a, not_not.mp ht2b]⟩
  intro heq; subst heq; exact ht2a ht1a

/-- Core parity + 2-edge-connectivity lower bound for any Eulerian spanning multigraph on `G_k`. -/
lemma eulerian_Gk_lower_bound {k : ℕ} (hk : 1 ≤ k) (m : EdgeGk k → ℕ)
    (heven : ∀ w : VertexGk k, edgeDeg k m w % 2 = 0)
    (hcut : ∀ S : Finset (VertexGk k), S.Nonempty → S ≠ Finset.univ → 2 ≤ edgeCut k m S) :
    4 * k + 2 ≤ ∑ e : EdgeGk k, m e := by
  -- 1. Compute degree at `mid p i` = `m(p, i) + m(p, i+1)` and at `poleU` = `∑ p, m(p, 0)`
  have hdeg_mid : ∀ (p : Fin 3) (i : Fin k),
      edgeDeg k m (.mid p i) = m (p, ⟨i.val, by omega⟩) + m (p, ⟨i.val + 1, by omega⟩) := by
    intro p i
    have hi := i.isLt
    unfold edgeDeg
    rw [Fintype.sum_prod_type, Finset.sum_eq_single p]
    · have hpair : ({⟨i.val, by omega⟩, ⟨i.val + 1, by omega⟩} : Finset (Fin (k + 1))) ⊆ Finset.univ :=
        Finset.subset_univ _
      rw [← Finset.sum_subset hpair]
      · have hne : (⟨i.val, by omega⟩ : Fin (k + 1)) ≠ ⟨i.val + 1, by omega⟩ := by
          intro h; have := congrArg Fin.val h; simp at this
        rw [Finset.sum_pair hne]
        have h1 : edgeEnd1 k (p, ⟨i.val, by omega⟩) = .mid p i := by
          unfold edgeEnd1 pathPos; simp [show i.val + 1 ≤ k by omega]
        have h2 : edgeEnd0 k (p, ⟨i.val + 1, by omega⟩) = .mid p i := by
          unfold edgeEnd0 pathPos; simp [show i.val + 1 ≤ k by omega]
        simp [h1, h2]
      · intro r _ hr
        simp only [Finset.mem_insert, Finset.mem_singleton, not_or] at hr
        have hr1 : r.val ≠ i.val := fun h => hr.1 (Fin.ext h)
        have hr2 : r.val ≠ i.val + 1 := fun h => hr.2 (Fin.ext h)
        have hne0 : edgeEnd0 k (p, r) ≠ .mid p i := by
          unfold edgeEnd0 pathPos
          by_cases h0 : r.val = 0
          · simp [h0]
          · by_cases h1 : r.val ≤ k
            · simp only [h0, dite_false, h1, dite_true, ne_eq, VertexGk.mid.injEq, true_and]
              intro heq; have := congrArg Fin.val heq; simp at this; omega
            · simp [h0, h1]
        have hne1 : edgeEnd1 k (p, r) ≠ .mid p i := by
          unfold edgeEnd1 pathPos
          by_cases h1 : r.val + 1 ≤ k
          · simp only [Nat.succ_ne_zero, dite_false, h1, dite_true, ne_eq, VertexGk.mid.injEq,
              true_and]
            intro heq; have := congrArg Fin.val heq; simp at this; omega
          · simp [h1]
        simp [hne0, hne1]
    · intro q _ hqp
      exact Finset.sum_eq_zero fun r _ => by
        have hne0 : edgeEnd0 k (q, r) ≠ .mid p i := by
          unfold edgeEnd0 pathPos; split_ifs <;> simp [hqp]
        have hne1 : edgeEnd1 k (q, r) ≠ .mid p i := by
          unfold edgeEnd1 pathPos; split_ifs <;> simp [hqp]
        simp [hne0, hne1]
    · intro h; exact absurd (Finset.mem_univ p) h
  have hdeg_u : edgeDeg k m .poleU = ∑ p : Fin 3, m (p, ⟨0, Nat.succ_pos k⟩) := by
    unfold edgeDeg
    rw [Fintype.sum_prod_type]
    refine Finset.sum_congr rfl fun p _ => ?_
    rw [Finset.sum_eq_single ⟨0, Nat.succ_pos k⟩]
    · have : edgeEnd0 k (p, ⟨0, Nat.succ_pos k⟩) = .poleU := by unfold edgeEnd0 pathPos; simp
      rw [if_pos (Or.inl this)]
    · intro r _ hr
      have hr0 : r.val ≠ 0 := fun h => hr (Fin.ext h)
      have hne0 : edgeEnd0 k (p, r) ≠ .poleU := by
        unfold edgeEnd0 pathPos; simp only [hr0, dite_false]; split_ifs <;> simp
      have hne1 : edgeEnd1 k (p, r) ≠ .poleU := by
        unfold edgeEnd1 pathPos; simp only [Nat.succ_ne_zero, dite_false]; split_ifs <;> simp
      simp [hne0, hne1]
    · intro h; exact absurd (Finset.mem_univ _) h
  -- 2. All edges on path `p` have the same parity as `m (p, 0)`
  have hpar_eq : ∀ (p : Fin 3) (r : Fin (k + 1)),
      m (p, r) % 2 = m (p, ⟨0, Nat.succ_pos k⟩) % 2 := by
    intro p r
    rcases r with ⟨rv, hrv⟩
    induction rv with
    | zero => rfl
    | succ rv ih =>
      have hmid := heven (.mid p ⟨rv, by omega⟩)
      rw [hdeg_mid p ⟨rv, by omega⟩] at hmid
      have hprev := ih (by omega)
      change (m (p, ⟨rv, by omega⟩) + m (p, ⟨rv + 1, hrv⟩)) % 2 = 0 at hmid
      omega
  -- 3. Path sum lower bound: if odd then ≥ k + 1; if even then ≥ 2 * k
  have hpath_odd : ∀ p : Fin 3, m (p, ⟨0, Nat.succ_pos k⟩) % 2 = 1 →
      k + 1 ≤ ∑ r : Fin (k + 1), m (p, r) := by
    intro p hodd
    calc k + 1 = ∑ _ : Fin (k + 1), 1 := by simp
      _ ≤ ∑ r : Fin (k + 1), m (p, r) := Finset.sum_le_sum fun r _ => by
          have := hpar_eq p r; omega
  have hpath_even : ∀ p : Fin 3, m (p, ⟨0, Nat.succ_pos k⟩) % 2 = 0 →
      2 * k ≤ ∑ r : Fin (k + 1), m (p, r) := by
    intro p hev
    -- At most one edge on path `p` can have multiplicity 0
    have hlt_absurd : ∀ r₁ r₂ : Fin (k + 1), r₁.val < r₂.val → m (p, r₁) = 0 → m (p, r₂) = 0 → False := by
      intro r₁ r₂ hlt hz1 hz2
      -- Cut S = {mid p i | r₁ ≤ i < r₂} has boundary ONLY {(p, r₁), (p, r₂)}!
      let S : Finset (VertexGk k) :=
        Finset.univ.filter fun v => ∃ i : Fin k, v = .mid p i ∧ r₁.val ≤ i.val ∧ i.val < r₂.val
      have hSne : S.Nonempty := ⟨.mid p ⟨r₁.val, by have := r₂.isLt; omega⟩, by
        simp only [S, Finset.mem_filter, Finset.mem_univ, true_and]
        exact ⟨⟨r₁.val, by have := r₂.isLt; omega⟩, rfl, le_rfl, hlt⟩⟩
      have hSprop : S ≠ Finset.univ := by
        intro h; have : VertexGk.poleU ∈ S := by rw [h]; exact Finset.mem_univ _
        simp only [S, Finset.mem_filter, Finset.mem_univ, true_and] at this
        rcases this with ⟨_, heq, _, _⟩; cases heq
      have hcut0 : edgeCut k m S = 0 := by
        unfold edgeCut
        refine Finset.sum_eq_zero fun e _ => ?_
        rcases e with ⟨q, r⟩
        by_cases hqp : q = p
        · subst q
          by_cases hr1 : r = r₁
          · subst hr1; simp [hz1]
          · by_cases hr2 : r = r₂
            · subst hr2; simp [hz2]
            · have hsame : (edgeEnd0 k (p, r) ∈ S) = (edgeEnd1 k (p, r) ∈ S) := by
                have hmem_pos : ∀ pos : ℕ, pos ≤ k + 1 →
                    (pathPos k p pos ∈ S ↔ r₁.val + 1 ≤ pos ∧ pos ≤ r₂.val) := by
                  intro pos hpos
                  simp only [S, Finset.mem_filter, Finset.mem_univ, true_and]
                  unfold pathPos
                  by_cases h0 : pos = 0
                  · simp only [h0, dite_true]; constructor
                    · rintro ⟨_, heq, _, _⟩; cases heq
                    · omega
                  · by_cases h1 : pos ≤ k
                    · simp only [h0, dite_false, h1, dite_true]
                      constructor
                      · rintro ⟨i, heq, h1', h2'⟩
                        have : i = ⟨pos - 1, by omega⟩ := by cases heq; rfl
                        rw [this] at h1' h2'; simp at h1' h2'; omega
                      · rintro ⟨h1', h2'⟩
                        exact ⟨⟨pos - 1, by omega⟩, rfl, by simp; omega, by simp; omega⟩
                    · simp only [h0, dite_false, h1, dite_false]
                      constructor
                      · rintro ⟨_, heq, _, _⟩; cases heq
                      · rintro ⟨_, h2'⟩; have := r₂.isLt; omega
                unfold edgeEnd0 edgeEnd1
                have hr := r.isLt
                have hne1 : r.val ≠ r₁.val := fun h => hr1 (Fin.ext h)
                have hne2 : r.val ≠ r₂.val := fun h => hr2 (Fin.ext h)
                rw [propext (hmem_pos r.val (by omega)), propext (hmem_pos (r.val + 1) (by omega))]
                exact propext (by omega)
              simp [hsame]
        · have hn0 : edgeEnd0 k (q, r) ∉ S := by
            simp only [S, Finset.mem_filter, Finset.mem_univ, true_and, not_exists]
            intro i ⟨heq, _, _⟩; unfold edgeEnd0 pathPos at heq; split_ifs at heq; cases heq; exact hqp rfl
          have hn1 : edgeEnd1 k (q, r) ∉ S := by
            simp only [S, Finset.mem_filter, Finset.mem_univ, true_and, not_exists]
            intro i ⟨heq, _, _⟩; unfold edgeEnd1 pathPos at heq; split_ifs at heq <;> cases heq <;> exact hqp rfl
          simp [hn0, hn1]
      have h2 := hcut S hSne hSprop
      omega
    have huniq0 : ∀ r₁ r₂ : Fin (k + 1), m (p, r₁) = 0 → m (p, r₂) = 0 → r₁ = r₂ := by
      intro r₁ r₂ hz1 hz2
      rcases lt_trichotomy r₁.val r₂.val with hlt | heq | hgt
      · exact absurd (hlt_absurd r₁ r₂ hlt hz1 hz2) id
      · exact Fin.ext heq
      · exact absurd (hlt_absurd r₂ r₁ hgt hz2 hz1) id
    -- Split into whether there is a 0 edge on path `p`
    by_cases hex0 : ∃ r₀ : Fin (k + 1), m (p, r₀) = 0
    · rcases hex0 with ⟨r₀, hz0⟩
      have hge2 : ∀ r ∈ Finset.univ.erase r₀, 2 ≤ m (p, r) := fun r hr => by
        have hne : r ≠ r₀ := Finset.ne_of_mem_erase hr
        have hnz : m (p, r) ≠ 0 := fun h => hne (huniq0 r r₀ h hz0)
        have hpar := hpar_eq p r
        omega
      calc 2 * k = ∑ _ ∈ Finset.univ.erase r₀, 2 := by
            simp [Finset.card_erase_of_mem (Finset.mem_univ r₀)]; ring
        _ ≤ ∑ r ∈ Finset.univ.erase r₀, m (p, r) := Finset.sum_le_sum hge2
        _ ≤ ∑ r : Fin (k + 1), m (p, r) :=
            Finset.sum_le_sum_of_subset (Finset.erase_subset r₀ Finset.univ)
    · push_neg at hex0
      have hge2 : ∀ r : Fin (k + 1), 2 ≤ m (p, r) := fun r => by
        have hnz := hex0 r
        have hpar := hpar_eq p r
        omega
      calc 2 * k ≤ 2 * (k + 1) := by omega
        _ = ∑ _ : Fin (k + 1), 2 := by simp; ring
        _ ≤ ∑ r : Fin (k + 1), m (p, r) := Finset.sum_le_sum fun r _ => hge2 r
  -- 4. Combine parities at `poleU`
  have hu_even := heven .poleU
  rw [hdeg_u, Fin.sum_univ_three] at hu_even
  rw [Fintype.sum_prod_type, Fin.sum_univ_three]
  have hp0 : m (0, ⟨0, Nat.succ_pos k⟩) % 2 = 0 ∨ m (0, ⟨0, Nat.succ_pos k⟩) % 2 = 1 :=
    Nat.mod_two_eq_zero_or_one _
  have hp1 : m (1, ⟨0, Nat.succ_pos k⟩) % 2 = 0 ∨ m (1, ⟨0, Nat.succ_pos k⟩) % 2 = 1 :=
    Nat.mod_two_eq_zero_or_one _
  have hp2 : m (2, ⟨0, Nat.succ_pos k⟩) % 2 = 0 ∨ m (2, ⟨0, Nat.succ_pos k⟩) % 2 = 1 :=
    Nat.mod_two_eq_zero_or_one _
  rcases hp0 with h0 | h0 <;> rcases hp1 with h1 | h1 <;> rcases hp2 with h2 | h2
  · have := hpath_even 0 h0; have := hpath_even 1 h1; have := hpath_even 2 h2; omega
  · omega
  · omega
  · have := hpath_even 0 h0; have := hpath_odd 1 h1; have := hpath_odd 2 h2; omega
  · omega
  · have := hpath_odd 0 h0; have := hpath_even 1 h1; have := hpath_odd 2 h2; omega
  · have := hpath_odd 0 h0; have := hpath_odd 1 h1; have := hpath_even 2 h2; omega
  · omega

/-- **Unconditional TSP Lower Bound on `G_k`**:
EVERY Hamiltonian cycle `π` on `(G_k, distGk k)` has cost `≥ 4k + 2` for all `k ≥ 1`. -/
theorem opt_Gk_lower_bound {k : ℕ} (hk : 1 ≤ k) (π : Fin (3 * k + 2) ≃ VertexGk k) :
    4 * (k : ℚ) + 2 ≤ tourCost (distGk k) π := by
  let m : EdgeGk k → ℕ := fun e => ∑ t : Fin (3 * k + 2), spathGk k (π t) (π (tourNext t)) e
  have hsum_m : ∑ e : EdgeGk k, m e = ∑ t : Fin (3 * k + 2), distGkNat k (π t) (π (tourNext t)) := by
    simp only [m]
    rw [Finset.sum_comm]
    exact Finset.sum_congr rfl fun t _ => sum_spathGk k (π t) (π (tourNext t))
  have heven : ∀ w : VertexGk k, edgeDeg k m w % 2 = 0 := by
    intro w
    have hdeg_sum : edgeDeg k m w =
        ∑ t : Fin (3 * k + 2), edgeDeg k (spathGk k (π t) (π (tourNext t))) w := by
      unfold edgeDeg
      simp only [m]
      have hite : ∀ e : EdgeGk k,
          (if edgeEnd0 k e = w ∨ edgeEnd1 k e = w
            then ∑ t : Fin (3 * k + 2), spathGk k (π t) (π (tourNext t)) e else 0) =
          ∑ t : Fin (3 * k + 2),
            if edgeEnd0 k e = w ∨ edgeEnd1 k e = w then spathGk k (π t) (π (tourNext t)) e else 0 :=
        fun e => by split_ifs <;> simp
      simp_rw [hite]
      exact Finset.sum_comm
    rw [hdeg_sum]
    have hmod_sum :
        (∑ t : Fin (3 * k + 2), edgeDeg k (spathGk k (π t) (π (tourNext t))) w) % 2 =
        (∑ t : Fin (3 * k + 2),
          ((if w = π t then 1 else 0) + (if w = π (tourNext t) then 1 else 0))) % 2 := by
      -- Prove sum mod 2 respects pointwise mod 2 equality
      have hcong : ∀ (s : Finset (Fin (3 * k + 2))) (f g : Fin (3 * k + 2) → ℕ),
          (∀ t, f t % 2 = g t % 2) → (∑ t ∈ s, f t) % 2 = (∑ t ∈ s, g t) % 2 := by
        intro s f g hfg
        induction s using Finset.cons_induction with
        | empty => simp
        | cons a s' ha ih =>
          rw [Finset.sum_cons, Finset.sum_cons, Nat.add_mod, hfg a, ih, ← Nat.add_mod]
      exact hcong Finset.univ _ _ fun t => edgeDeg_spathGk_mod2 k (π t) (π (tourNext t)) w
    rw [hmod_sum, Finset.sum_add_distrib]
    have hnext_bij : Function.Bijective (tourNext (n := 3 * k + 2)) := by
      refine ⟨fun a b h => ?_, fun b => ?_⟩
      · have ha := a.isLt; have hb := b.isLt
        have hv := congrArg Fin.val h
        simp only [tourNext] at hv
        apply Fin.ext
        by_cases ha1 : a.val + 1 < 3 * k + 2 <;> by_cases hb1 : b.val + 1 < 3 * k + 2
        · rw [Nat.mod_eq_of_lt ha1, Nat.mod_eq_of_lt hb1] at hv; omega
        · have : b.val + 1 = 3 * k + 2 := by omega
          rw [Nat.mod_eq_of_lt ha1, this, Nat.mod_self] at hv; omega
        · have : a.val + 1 = 3 * k + 2 := by omega
          rw [this, Nat.mod_self, Nat.mod_eq_of_lt hb1] at hv; omega
        · omega
      · refine ⟨⟨(b.val + (3 * k + 1)) % (3 * k + 2), Nat.mod_lt _ (by omega)⟩, ?_⟩
        apply Fin.ext; simp only [tourNext]
        rw [Nat.add_mod, Nat.mod_mod, ← Nat.add_mod]
        have : b.val + (3 * k + 1) + 1 = b.val + (3 * k + 2) := by omega
        rw [this, Nat.add_mod_right, Nat.mod_eq_of_lt b.isLt]
    have hsum_eq :
        (∑ t : Fin (3 * k + 2), if w = π (tourNext t) then 1 else 0) =
        (∑ t : Fin (3 * k + 2), if w = π t then 1 else 0) :=
      Fintype.sum_bijective (tourNext (n := 3 * k + 2)) hnext_bij _ _ fun _ => rfl
    rw [hsum_eq]; omega
  have hcut : ∀ S : Finset (VertexGk k), S.Nonempty → S ≠ Finset.univ → 2 ≤ edgeCut k m S := by
    intro S hSne hSprop
    have hcut_sum : edgeCut k m S =
        ∑ t : Fin (3 * k + 2), edgeCut k (spathGk k (π t) (π (tourNext t))) S := by
      unfold edgeCut
      simp only [m]
      have hite : ∀ e : EdgeGk k,
          (if (edgeEnd0 k e ∈ S) ≠ (edgeEnd1 k e ∈ S)
            then ∑ t : Fin (3 * k + 2), spathGk k (π t) (π (tourNext t)) e else 0) =
          ∑ t : Fin (3 * k + 2),
            if (edgeEnd0 k e ∈ S) ≠ (edgeEnd1 k e ∈ S)
            then spathGk k (π t) (π (tourNext t)) e else 0 :=
        fun e => by split_ifs <;> simp
      simp_rw [hite]
      exact Finset.sum_comm
    rw [hcut_sum]
    rcases tour_crosses_cut_twice π S hSne hSprop with ⟨t₁, t₂, hne, hc1, hc2⟩
    have g1 := edgeCut_spathGk_ge_one k (π t₁) (π (tourNext t₁)) S hc1
    have g2 := edgeCut_spathGk_ge_one k (π t₂) (π (tourNext t₂)) S hc2
    calc 2 ≤ edgeCut k (spathGk k (π t₁) (π (tourNext t₁))) S +
             edgeCut k (spathGk k (π t₂) (π (tourNext t₂))) S := by omega
      _ = ∑ t ∈ ({t₁, t₂} : Finset (Fin (3 * k + 2))),
            edgeCut k (spathGk k (π t) (π (tourNext t))) S :=
          (Finset.sum_pair (f := fun t => edgeCut k (spathGk k (π t) (π (tourNext t))) S) hne).symm
      _ ≤ ∑ t : Fin (3 * k + 2), edgeCut k (spathGk k (π t) (π (tourNext t))) S :=
          Finset.sum_le_sum_of_subset (Finset.subset_univ _)
  have hlb := eulerian_Gk_lower_bound hk m heven hcut
  rw [hsum_m] at hlb
  unfold tourCost distGk
  have hcast : (4 * (k : ℚ) + 2) = ((4 * k + 2 : ℕ) : ℚ) := by push_cast; ring
  rw [hcast, ← Nat.cast_sum]
  exact_mod_cast hlb

/-- **Exact Optimal TSP Theorem for `G_k`** (all `k ≥ 1`):
`OPT(G_k) = 4k + 2` unconditionally over all Hamiltonian cycles. -/
theorem opt_Gk_exact {k : ℕ} (hk : 1 ≤ k) :
    (∀ π : Fin (3 * k + 2) ≃ VertexGk k, 4 * (k : ℚ) + 2 ≤ tourCost (distGk k) π) ∧
    tourCost (distGk k) (tourGk k) = 4 * (k : ℚ) + 2 :=
  ⟨opt_Gk_lower_bound hk, tourGk_cost_eq hk⟩

-- -----------------------------------------------------------------------------
-- 2.4 Exact Gap Ratio `(4k + 2) / (3k + 3)`, Concrete Base Cases, & Limit `4/3`
-- -----------------------------------------------------------------------------

/-- Exact Held–Karp integrality gap on `G_k`: `OPT(G_k) / HK(G_k) = (4k + 2) / (3k + 3)`. -/
def gapGk (k : ℕ) : ℚ := (4 * (k : ℚ) + 2) / (3 * (k : ℚ) + 3)

theorem hk_gap_Gk_ratio {k : ℕ} (hk : 1 ≤ k) :
    tourCost (distGk k) (tourGk k) / hkCost (distGk k) (xGk k) = gapGk k := by
  rw [tourGk_cost_eq hk, hkCost_xGk_eq hk, gapGk]

/-- The `G_k` integrality gap is strictly increasing in `k` and strictly below `4/3`. -/
theorem hk_gap_Gk_strictMono : StrictMono gapGk := by
  intro a b hab
  unfold gapGk
  have ha : (0 : ℚ) < 3 * (a : ℚ) + 3 := by positivity
  have hb : (0 : ℚ) < 3 * (b : ℚ) + 3 := by positivity
  rw [div_lt_div_iff₀ ha hb]
  have habq : (a : ℚ) < (b : ℚ) := Nat.cast_lt.mpr hab
  nlinarith

theorem hk_gap_Gk_lt_four_thirds (k : ℕ) : gapGk k < 4 / 3 := by
  unfold gapGk
  have hd : (0 : ℚ) < 3 * (k : ℚ) + 3 := by positivity
  rw [div_lt_div_iff₀ hd (by norm_num : (0 : ℚ) < 3)]
  linarith

/-- For every `ε > 0`, there exists `k ≥ 1` with `gapGk k > 4/3 - ε`. -/
theorem hk_gap_approaches_four_thirds (ε : ℚ) (hε : 0 < ε) :
    ∃ k : ℕ, 1 ≤ k ∧ (4 / 3 : ℚ) - ε < gapGk k := by
  obtain ⟨N, hN⟩ := exists_nat_gt (2 / (3 * ε))
  refine ⟨N + 1, Nat.succ_pos N, ?_⟩
  unfold gapGk
  have hden : (0 : ℚ) < 3 * ((N + 1 : ℕ) : ℚ) + 3 := by positivity
  have hdiff : (4 / 3 : ℚ) - (4 * ((N + 1 : ℕ) : ℚ) + 2) / (3 * ((N + 1 : ℕ) : ℚ) + 3) =
      2 / (3 * (((N + 1 : ℕ) : ℚ) + 1)) := by
    field_simp; ring
  have hlt : 2 / (3 * (((N + 1 : ℕ) : ℚ) + 1)) < ε := by
    have hpos : (0 : ℚ) < 3 * (((N + 1 : ℕ) : ℚ) + 1) := by positivity
    rw [div_lt_iff₀ hpos]
    have h1 : 2 < 3 * ε * (N : ℚ) := by
      have h3e : (0 : ℚ) < 3 * ε := by positivity
      rw [div_lt_iff₀ h3e] at hN; linarith
    have h2 : (N : ℚ) < ((N + 1 : ℕ) : ℚ) + 1 := by push_cast; linarith
    nlinarith
  linarith

/-- Analytic convergence in `ℝ`: `(4k + 2) / (3k + 3) → 4/3` as `k → ∞`. -/
theorem hk_gap_Gk_tendsto_four_thirds :
    Filter.Tendsto (fun k : ℕ => ((gapGk k : ℚ) : ℝ)) Filter.atTop (nhds (4 / 3 : ℝ)) := by
  rw [Metric.tendsto_atTop]
  intro ε hε
  obtain ⟨N, hN⟩ := exists_nat_gt (2 / (3 * ε))
  refine ⟨N, fun n hn => ?_⟩
  rw [Real.dist_eq]
  have hcast : ((gapGk n : ℚ) : ℝ) = (4 * (n : ℝ) + 2) / (3 * (n : ℝ) + 3) := by
    unfold gapGk; push_cast; rfl
  rw [hcast]
  have hden : (0 : ℝ) < 3 * (n : ℝ) + 3 := by positivity
  have hsub : (4 * (n : ℝ) + 2) / (3 * (n : ℝ) + 3) - 4 / 3 = -(2 / (3 * ((n : ℝ) + 1))) := by
    field_simp; ring
  rw [hsub, abs_neg, abs_of_pos (by positivity)]
  have hpos : (0 : ℝ) < 3 * ((n : ℝ) + 1) := by positivity
  rw [div_lt_iff₀ hpos]
  have h1 : 2 < 3 * ε * (N : ℝ) := by
    have h3e : (0 : ℝ) < 3 * ε := by positivity
    rw [div_lt_iff₀ h3e] at hN; linarith
  have h2 : (N : ℝ) ≤ (n : ℝ) := Nat.cast_le.mpr hn
  nlinarith

/-- Concrete exact rational base cases `k = 1, 2, 3`:
- `G_1` (`K_{2,3}`, `n = 5`): `OPT = 6`, `HK = 6`, gap `= 1`
- `G_2` (`n = 8`): `OPT = 10`, `HK = 9`, gap `= 10/9`
- `G_3` (`n = 11`): `OPT = 14`, `HK = 12`, gap `= 7/6`. -/
theorem gk_base_cases_exact :
    (tourCost (distGk 1) (tourGk 1) = 6 ∧ hkCost (distGk 1) (xGk 1) = 6 ∧ gapGk 1 = 1) ∧
    (tourCost (distGk 2) (tourGk 2) = 10 ∧ hkCost (distGk 2) (xGk 2) = 9 ∧ gapGk 2 = 10 / 9) ∧
    (tourCost (distGk 3) (tourGk 3) = 14 ∧ hkCost (distGk 3) (xGk 3) = 12 ∧ gapGk 3 = 7 / 6) := by
  refine ⟨⟨?_, ?_, ?_⟩, ⟨?_, ?_, ?_⟩, ⟨?_, ?_, ?_⟩⟩
  · rw [tourGk_cost_eq (k := 1) (by omega)]; norm_num
  · rw [hkCost_xGk_eq (k := 1) (by omega)]; norm_num
  · unfold gapGk; norm_num
  · rw [tourGk_cost_eq (k := 2) (by omega)]; norm_num
  · rw [hkCost_xGk_eq (k := 2) (by omega)]; norm_num
  · unfold gapGk; norm_num
  · rw [tourGk_cost_eq (k := 3) (by omega)]; norm_num
  · rw [hkCost_xGk_eq (k := 3) (by omega)]; norm_num
  · unfold gapGk; norm_num

-- =============================================================================
-- SECTION 3: STRUCTURAL PROOF FRONTIER (4/3 & TIGHTER UPPER BOUNDS)
-- =============================================================================

-- -----------------------------------------------------------------------------
-- 3.1 Infinite Fractional Family `xGk k` Satisfies `4/3` for EVERY Metric `c`
-- -----------------------------------------------------------------------------

/-- Triangle inequality along path `p`: `c (mid p j) (mid p 0) ≤ pathEdgeCost c p`. -/
lemma metric_path_shortcut {k : ℕ} (hk : 1 ≤ k) (c : VertexGk k → VertexGk k → ℚ)
    (hc : IsMetric c) (p : Fin 3) :
    ∀ m (hm : m < k),
      c (.mid p ⟨m, hm⟩) (.mid p ⟨0, by omega⟩) ≤
        ∑ j : Fin k, if h : j.val < m then c (.mid p j) (.mid p ⟨j.val + 1, by omega⟩) else 0
  | 0, hm => by
      simp only [hc.self_zero, not_lt_zero', dite_false, Finset.sum_const_zero, le_rfl]
  | m + 1, hm => by
      have ih := metric_path_shortcut hk c hc p m (by omega)
      have htri := hc.triangle (.mid p ⟨m + 1, hm⟩) (.mid p ⟨m, by omega⟩) (.mid p ⟨0, by omega⟩)
      have hsym := hc.symm (.mid p ⟨m + 1, hm⟩) (.mid p ⟨m, by omega⟩)
      have hsplit :
          (∑ j : Fin k, if h : j.val < m + 1 then c (.mid p j) (.mid p ⟨j.val + 1, by omega⟩) else 0) =
          c (.mid p ⟨m, by omega⟩) (.mid p ⟨m + 1, hm⟩) +
          (∑ j : Fin k, if h : j.val < m then c (.mid p j) (.mid p ⟨j.val + 1, by omega⟩) else 0) := by
        have hstep : ∀ j : Fin k,
            (if h : j.val < m + 1 then c (.mid p j) (.mid p ⟨j.val + 1, by omega⟩) else 0) =
            (if j = ⟨m, by omega⟩ then c (.mid p ⟨m, by omega⟩) (.mid p ⟨m + 1, hm⟩) else 0) +
            (if h : j.val < m then c (.mid p j) (.mid p ⟨j.val + 1, by omega⟩) else 0) := by
          intro j
          by_cases hjm : j.val < m
          · have h1 : j.val < m + 1 := by omega
            have hne : j ≠ ⟨m, by omega⟩ := fun h => by have := congrArg Fin.val h; simp at this; omega
            simp [hjm, h1, hne]
          · by_cases hje : j.val = m
            · have h1 : j.val < m + 1 := by omega
              have heq : j = ⟨m, by omega⟩ := Fin.ext hje
              rw [dif_pos h1, if_pos heq, dif_neg hjm, add_zero]
              have heq2 : (⟨j.val + 1, by omega⟩ : Fin k) = ⟨m + 1, hm⟩ := Fin.ext (by simp [hje])
              exact congrArg₂ (fun a b => c (.mid p a) (.mid p b)) heq heq2
            · have h1 : ¬(j.val < m + 1) := by omega
              have hne : j ≠ ⟨m, by omega⟩ := fun h => hje (congrArg Fin.val h)
              simp [hjm, h1, hne]
        simp_rw [hstep, Finset.sum_add_distrib]
        have hs1 : (∑ j : Fin k, if j = ⟨m, by omega⟩ then c (.mid p ⟨m, by omega⟩) (.mid p ⟨m + 1, hm⟩) else 0) =
            c (.mid p ⟨m, by omega⟩) (.mid p ⟨m + 1, hm⟩) := by
          rw [Finset.sum_ite_eq' Finset.univ (⟨m, by omega⟩ : Fin k)]; simp
        rw [hs1]
      rw [hsplit]
      linarith

/-- Explicit upper bound on `tourCost c (tourGk k)` for ANY metric `c` on `VertexGk k`. -/
lemma tourGk_metric_upper_bound {k : ℕ} (hk : 1 ≤ k) (c : VertexGk k → VertexGk k → ℚ)
    (hc : IsMetric c) :
    tourCost c (tourGk k) ≤
      c .poleU (.mid 0 ⟨0, by omega⟩) + c .poleU (.mid 2 ⟨0, by omega⟩) +
      c .poleV (.mid 0 ⟨k - 1, by omega⟩) + c .poleV (.mid 1 ⟨k - 1, by omega⟩) +
      pathEdgeCost c 0 + pathEdgeCost c 1 + 2 * pathEdgeCost c 2 +
      c (.mid 1 ⟨0, by omega⟩) (.mid 2 ⟨0, by omega⟩) := by
  -- Decompose `tourCost c (tourGk k)` into the 5 segments of `Fin (3 * k + 2)`
  unfold tourCost
  have hseg : ∀ t : Fin (3 * k + 2),
      c (tourGk k t) (tourGk k (tourNext t)) =
      (if t.val = 0 then c .poleU (.mid 0 ⟨0, by omega⟩) else 0) +
      (if h : 1 ≤ t.val ∧ t.val < k then c (.mid 0 ⟨t.val - 1, by omega⟩) (.mid 0 ⟨t.val, by omega⟩) else 0) +
      (if t.val = k then c (.mid 0 ⟨k - 1, by omega⟩) .poleV else 0) +
      (if t.val = k + 1 then c .poleV (.mid 1 ⟨k - 1, by omega⟩) else 0) +
      (if h : k + 2 ≤ t.val ∧ t.val < 2 * k + 1 then
        c (.mid 1 ⟨2 * k + 1 - t.val, by omega⟩) (.mid 1 ⟨2 * k - t.val, by omega⟩) else 0) +
      (if t.val = 2 * k + 1 then c (.mid 1 ⟨0, by omega⟩) (.mid 2 ⟨0, by omega⟩) else 0) +
      (if h : 2 * k + 2 ≤ t.val ∧ t.val < 3 * k + 1 then
        c (.mid 2 ⟨t.val - (2 * k + 2), by omega⟩) (.mid 2 ⟨t.val - (2 * k + 1), by omega⟩) else 0) +
      (if t.val = 3 * k + 1 then c (.mid 2 ⟨k - 1, by omega⟩) .poleU else 0) := by
    intro t
    have ht := t.isLt
    change c (tourGkFun k t) (tourGkFun k ⟨(t.val + 1) % (3 * k + 2), _⟩) = _
    by_cases hlast : t.val = 3 * k + 1
    · have hmod : (t.val + 1) % (3 * k + 2) = 0 := by rw [hlast]; simp
      have h1 : ¬(t.val = 0) := by omega
      have h2 : ¬(t.val ≤ k) := by omega
      have h3 : ¬(t.val = k + 1) := by omega
      have h4 : ¬(t.val ≤ 2 * k + 1) := by omega
      have ht1 : tourGkFun k t = .mid 2 ⟨k - 1, by omega⟩ := by
        simp only [tourGkFun, h1, h2, h3, h4, dite_false]
        congr 1; apply Fin.ext; simp; omega
      have ht2 : tourGkFun k ⟨(t.val + 1) % (3 * k + 2), Nat.mod_lt _ (by omega)⟩ = .poleU := by
        simp only [tourGkFun, hmod, dite_true]
      rw [ht1, ht2]
      have a1 : ¬(1 ≤ t.val ∧ t.val < k) := by omega
      have a2 : t.val ≠ k := by omega
      have a3 : ¬(k + 2 ≤ t.val ∧ t.val < 2 * k + 1) := by omega
      have a4 : t.val ≠ 2 * k + 1 := by omega
      have a5 : ¬(2 * k + 2 ≤ t.val ∧ t.val < 3 * k + 1) := by omega
      rw [if_neg h1, dif_neg a1, if_neg a2, if_neg h3, dif_neg a3, if_neg a4, dif_neg a5, if_pos hlast]
      ring
    · have hmod : (t.val + 1) % (3 * k + 2) = t.val + 1 := Nat.mod_eq_of_lt (by omega)
      by_cases c0 : t.val = 0
      · have h1' : ¬(t.val + 1 = 0) := by omega
        have h2' : t.val + 1 ≤ k := by omega
        have ht1 : tourGkFun k t = .poleU := by simp [tourGkFun, c0]
        have ht2 : tourGkFun k ⟨(t.val + 1) % (3 * k + 2), Nat.mod_lt _ (by omega)⟩ =
            .mid 0 ⟨0, by omega⟩ := by
          unfold tourGkFun; simp only [hmod, h1', h2', dite_false, dite_true]
          congr 1; apply Fin.ext; simp [c0]
        rw [ht1, ht2]
        have a1 : ¬(1 ≤ t.val ∧ t.val < k) := by omega
        have a2 : t.val ≠ k := by omega
        have a3 : t.val ≠ k + 1 := by omega
        have a4 : ¬(k + 2 ≤ t.val ∧ t.val < 2 * k + 1) := by omega
        have a5 : t.val ≠ 2 * k + 1 := by omega
        have a6 : ¬(2 * k + 2 ≤ t.val ∧ t.val < 3 * k + 1) := by omega
        rw [if_pos c0, dif_neg a1, if_neg a2, if_neg a3, dif_neg a4, if_neg a5, dif_neg a6, if_neg hlast]
        ring
      · by_cases c1 : t.val < k
        · have h1 : t.val ≤ k := by omega
          have h1' : ¬(t.val + 1 = 0) := by omega
          have h2' : t.val + 1 ≤ k := by omega
          have ht1 : tourGkFun k t = .mid 0 ⟨t.val - 1, by omega⟩ := by
            unfold tourGkFun; rw [dif_neg c0, dif_pos h1]
          have ht2 : tourGkFun k ⟨(t.val + 1) % (3 * k + 2), Nat.mod_lt _ (by omega)⟩ =
              .mid 0 ⟨t.val, by omega⟩ := by
            unfold tourGkFun; simp only [hmod, h1', h2', dite_false, dite_true]
            congr 1
          rw [ht1, ht2]
          have a1 : 1 ≤ t.val ∧ t.val < k := by omega
          have a2 : t.val ≠ k := by omega
          have a3 : t.val ≠ k + 1 := by omega
          have a4 : ¬(k + 2 ≤ t.val ∧ t.val < 2 * k + 1) := by omega
          have a5 : t.val ≠ 2 * k + 1 := by omega
          have a6 : ¬(2 * k + 2 ≤ t.val ∧ t.val < 3 * k + 1) := by omega
          rw [if_neg c0, dif_pos a1, if_neg a2, if_neg a3, dif_neg a4, if_neg a5, dif_neg a6, if_neg hlast]
          ring
        · by_cases c2 : t.val = k
          · have h1 : t.val ≤ k := by omega
            have h1' : ¬(t.val + 1 = 0) := by omega
            have h2' : ¬(t.val + 1 ≤ k) := by omega
            have h3' : t.val + 1 = k + 1 := by omega
            have ht1 : tourGkFun k t = .mid 0 ⟨k - 1, by omega⟩ := by
              unfold tourGkFun; rw [dif_neg c0, dif_pos h1]
              congr 1; apply Fin.ext; simp [c2]
            have ht2 : tourGkFun k ⟨(t.val + 1) % (3 * k + 2), Nat.mod_lt _ (by omega)⟩ = .poleV := by
              have hm : (t.val + 1) % (3 * k + 2) = k + 1 := by rw [hmod]; omega
              unfold tourGkFun
              rw [dif_neg (by simp [hm]), dif_neg (by simp [hm]), dif_pos (by simp [hm])]
            rw [ht1, ht2]
            have a1 : ¬(1 ≤ t.val ∧ t.val < k) := by omega
            have a3 : t.val ≠ k + 1 := by omega
            have a4 : ¬(k + 2 ≤ t.val ∧ t.val < 2 * k + 1) := by omega
            have a5 : t.val ≠ 2 * k + 1 := by omega
            have a6 : ¬(2 * k + 2 ≤ t.val ∧ t.val < 3 * k + 1) := by omega
            rw [if_neg c0, dif_neg a1, if_pos c2, if_neg a3, dif_neg a4, if_neg a5, dif_neg a6, if_neg hlast]
            ring
          · by_cases c3 : t.val = k + 1
            · have h1 : ¬(t.val ≤ k) := by omega
              have h1' : ¬(t.val + 1 = 0) := by omega
              have h2' : ¬(t.val + 1 ≤ k) := by omega
              have h3' : ¬(t.val + 1 = k + 1) := by omega
              have h4' : t.val + 1 ≤ 2 * k + 1 := by omega
              have ht1 : tourGkFun k t = .poleV := by
                unfold tourGkFun; rw [dif_neg c0, dif_neg h1, dif_pos c3]
              have ht2 : tourGkFun k ⟨(t.val + 1) % (3 * k + 2), Nat.mod_lt _ (by omega)⟩ =
                  .mid 1 ⟨k - 1, by omega⟩ := by
                have hm : (t.val + 1) % (3 * k + 2) = k + 2 := by rw [hmod]; omega
                unfold tourGkFun
                rw [dif_neg (by dsimp; omega), dif_neg (by dsimp; omega),
                    dif_neg (by dsimp; omega), dif_pos (by dsimp; omega)]
                congr 1; apply Fin.ext; dsimp; omega
              rw [ht1, ht2]
              have a1 : ¬(1 ≤ t.val ∧ t.val < k) := by omega
              have a4 : ¬(k + 2 ≤ t.val ∧ t.val < 2 * k + 1) := by omega
              have a5 : t.val ≠ 2 * k + 1 := by omega
              have a6 : ¬(2 * k + 2 ≤ t.val ∧ t.val < 3 * k + 1) := by omega
              rw [if_neg c0, dif_neg a1, if_neg c2, if_pos c3, dif_neg a4, if_neg a5, dif_neg a6, if_neg hlast]
              ring
            · by_cases c4 : t.val < 2 * k + 1
              · have h1 : ¬(t.val ≤ k) := by omega
                have h3 : t.val ≤ 2 * k + 1 := by omega
                have h1' : ¬(t.val + 1 = 0) := by omega
                have h2' : ¬(t.val + 1 ≤ k) := by omega
                have h3' : ¬(t.val + 1 = k + 1) := by omega
                have h4' : t.val + 1 ≤ 2 * k + 1 := by omega
                have ht1 : tourGkFun k t = .mid 1 ⟨2 * k + 1 - t.val, by omega⟩ := by
                  unfold tourGkFun; rw [dif_neg c0, dif_neg h1, dif_neg c3, dif_pos h3]
                have ht2 : tourGkFun k ⟨(t.val + 1) % (3 * k + 2), Nat.mod_lt _ (by omega)⟩ =
                    .mid 1 ⟨2 * k - t.val, by omega⟩ := by
                  unfold tourGkFun; simp only [hmod, h1', h2', h3', h4', dite_false, dite_true]
                  congr 1; apply Fin.ext; dsimp; omega
                rw [ht1, ht2]
                have a1 : ¬(1 ≤ t.val ∧ t.val < k) := by omega
                have a4 : k + 2 ≤ t.val ∧ t.val < 2 * k + 1 := by omega
                have a5 : t.val ≠ 2 * k + 1 := by omega
                have a6 : ¬(2 * k + 2 ≤ t.val ∧ t.val < 3 * k + 1) := by omega
                rw [if_neg c0, dif_neg a1, if_neg c2, if_neg c3, dif_pos a4, if_neg a5, dif_neg a6, if_neg hlast]
                ring
              · by_cases c5 : t.val = 2 * k + 1
                · have h1 : ¬(t.val ≤ k) := by omega
                  have h3 : t.val ≤ 2 * k + 1 := by omega
                  have h1' : ¬(t.val + 1 = 0) := by omega
                  have h2' : ¬(t.val + 1 ≤ k) := by omega
                  have h3' : ¬(t.val + 1 = k + 1) := by omega
                  have h4' : ¬(t.val + 1 ≤ 2 * k + 1) := by omega
                  have ht1 : tourGkFun k t = .mid 1 ⟨0, by omega⟩ := by
                    unfold tourGkFun; rw [dif_neg c0, dif_neg h1, dif_neg c3, dif_pos h3]
                    congr 1; apply Fin.ext; simp [c5]
                  have ht2 : tourGkFun k ⟨(t.val + 1) % (3 * k + 2), Nat.mod_lt _ (by omega)⟩ =
                      .mid 2 ⟨0, by omega⟩ := by
                    have hm : (t.val + 1) % (3 * k + 2) = 2 * k + 2 := by rw [hmod]; omega
                    unfold tourGkFun
                    rw [dif_neg (by dsimp; omega), dif_neg (by dsimp; omega),
                        dif_neg (by dsimp; omega), dif_neg (by dsimp; omega)]
                    congr 1; apply Fin.ext; dsimp; omega
                  rw [ht1, ht2]
                  have a1 : ¬(1 ≤ t.val ∧ t.val < k) := by omega
                  have a4 : ¬(k + 2 ≤ t.val ∧ t.val < 2 * k + 1) := by omega
                  have a6 : ¬(2 * k + 2 ≤ t.val ∧ t.val < 3 * k + 1) := by omega
                  rw [if_neg c0, dif_neg a1, if_neg c2, if_neg c3, dif_neg a4, if_pos c5, dif_neg a6, if_neg hlast]
                  ring
                · have h1 : ¬(t.val ≤ k) := by omega
                  have h3 : ¬(t.val ≤ 2 * k + 1) := by omega
                  have h1' : ¬(t.val + 1 = 0) := by omega
                  have h2' : ¬(t.val + 1 ≤ k) := by omega
                  have h3' : ¬(t.val + 1 = k + 1) := by omega
                  have h4' : ¬(t.val + 1 ≤ 2 * k + 1) := by omega
                  have ht1 : tourGkFun k t = .mid 2 ⟨t.val - (2 * k + 2), by omega⟩ := by
                    unfold tourGkFun; rw [dif_neg c0, dif_neg h1, dif_neg c3, dif_neg h3]
                  have ht2 : tourGkFun k ⟨(t.val + 1) % (3 * k + 2), Nat.mod_lt _ (by omega)⟩ =
                      .mid 2 ⟨t.val - (2 * k + 1), by omega⟩ := by
                    unfold tourGkFun; simp only [hmod, h1', h2', h3', h4', dite_false]
                    congr 1; apply Fin.ext; dsimp; omega
                  rw [ht1, ht2]
                  have a1 : ¬(1 ≤ t.val ∧ t.val < k) := by omega
                  have a4 : ¬(k + 2 ≤ t.val ∧ t.val < 2 * k + 1) := by omega
                  have a6 : 2 * k + 2 ≤ t.val ∧ t.val < 3 * k + 1 := by omega
                  rw [if_neg c0, dif_neg a1, if_neg c2, if_neg c3, dif_neg a4, if_neg c5, dif_pos a6, if_neg hlast]
                  ring
  simp_rw [hseg, Finset.sum_add_distrib]
  -- Evaluate the 5 singleton sums
  have sum_single : ∀ (m : ℕ) (hm : m < 3 * k + 2) (v : ℚ),
      (∑ t : Fin (3 * k + 2), if t.val = m then v else 0) = v := fun m hm v => by
    rw [Finset.sum_eq_single ⟨m, hm⟩]
    · simp
    · intro b _ hb; have : b.val ≠ m := fun h => hb (Fin.ext h); simp [this]
    · intro h; exact absurd (Finset.mem_univ _) h
  rw [sum_single 0 (by omega), sum_single k (by omega), sum_single (k + 1) (by omega),
      sum_single (2 * k + 1) (by omega), sum_single (3 * k + 1) (by omega)]
  -- Evaluate the 3 path-edge sums by bijection with `Fin k`
  have sP0 : (∑ t : Fin (3 * k + 2),
      if h : 1 ≤ t.val ∧ t.val < k then c (.mid 0 ⟨t.val - 1, by omega⟩) (.mid 0 ⟨t.val, by omega⟩) else 0) =
      pathEdgeCost c 0 := by
    unfold pathEdgeCost
    rw [← Finset.sum_subset (Finset.filter_subset (fun t : Fin (3 * k + 2) => 1 ≤ t.val ∧ t.val < k) Finset.univ)
          (fun t _ ht => by simp only [Finset.mem_filter, Finset.mem_univ, true_and] at ht; exact dif_neg ht),
        ← Finset.sum_subset (Finset.filter_subset (fun j : Fin k => j.val + 1 < k) Finset.univ)
          (fun j _ hj => by simp only [Finset.mem_filter, Finset.mem_univ, true_and] at hj; exact dif_neg hj)]
    refine Finset.sum_bij (fun t ht => ⟨t.val - 1, by simp only [Finset.mem_filter, Finset.mem_univ, true_and] at ht; omega⟩) ?_ ?_ ?_ ?_
    · intro t ht; simp only [Finset.mem_filter, Finset.mem_univ, true_and] at ht ⊢; omega
    · intro a ha b hb hab
      simp only [Finset.mem_filter, Finset.mem_univ, true_and] at ha hb
      have := congrArg Fin.val hab; simp at this; exact Fin.ext (by omega)
    · intro j hj
      simp only [Finset.mem_filter, Finset.mem_univ, true_and] at hj
      exact ⟨⟨j.val + 1, by omega⟩, by simp only [Finset.mem_filter, Finset.mem_univ, true_and]; omega,
        Fin.ext (by simp)⟩
    · intro t ht
      simp only [Finset.mem_filter, Finset.mem_univ, true_and] at ht
      have h1 : t.val - 1 + 1 < k := by omega
      rw [dif_pos ht, dif_pos h1]
      congr 2; apply Fin.ext; simp; omega
  have sP1 : (∑ t : Fin (3 * k + 2),
      if h : k + 2 ≤ t.val ∧ t.val < 2 * k + 1 then
        c (.mid 1 ⟨2 * k + 1 - t.val, by omega⟩) (.mid 1 ⟨2 * k - t.val, by omega⟩) else 0) =
      pathEdgeCost c 1 := by
    unfold pathEdgeCost
    rw [← Finset.sum_subset (Finset.filter_subset (fun t : Fin (3 * k + 2) => k + 2 ≤ t.val ∧ t.val < 2 * k + 1) Finset.univ)
          (fun t _ ht => by simp only [Finset.mem_filter, Finset.mem_univ, true_and] at ht; exact dif_neg ht),
        ← Finset.sum_subset (Finset.filter_subset (fun j : Fin k => j.val + 1 < k) Finset.univ)
          (fun j _ hj => by simp only [Finset.mem_filter, Finset.mem_univ, true_and] at hj; exact dif_neg hj)]
    refine Finset.sum_bij (fun t ht => ⟨2 * k - t.val, by simp only [Finset.mem_filter, Finset.mem_univ, true_and] at ht; omega⟩) ?_ ?_ ?_ ?_
    · intro t ht; simp only [Finset.mem_filter, Finset.mem_univ, true_and] at ht ⊢; omega
    · intro a ha b hb hab
      simp only [Finset.mem_filter, Finset.mem_univ, true_and] at ha hb
      have := congrArg Fin.val hab; simp at this; exact Fin.ext (by omega)
    · intro j hj
      simp only [Finset.mem_filter, Finset.mem_univ, true_and] at hj
      exact ⟨⟨2 * k - j.val, by omega⟩, by simp only [Finset.mem_filter, Finset.mem_univ, true_and]; omega,
        Fin.ext (by simp; omega)⟩
    · intro t ht
      simp only [Finset.mem_filter, Finset.mem_univ, true_and] at ht
      have h1 : 2 * k - t.val + 1 < k := by omega
      rw [dif_pos ht, dif_pos h1, hc.symm]
      congr 2; apply Fin.ext; simp; omega
  have sP2 : (∑ t : Fin (3 * k + 2),
      if h : 2 * k + 2 ≤ t.val ∧ t.val < 3 * k + 1 then
        c (.mid 2 ⟨t.val - (2 * k + 2), by omega⟩) (.mid 2 ⟨t.val - (2 * k + 1), by omega⟩) else 0) =
      pathEdgeCost c 2 := by
    unfold pathEdgeCost
    rw [← Finset.sum_subset (Finset.filter_subset (fun t : Fin (3 * k + 2) => 2 * k + 2 ≤ t.val ∧ t.val < 3 * k + 1) Finset.univ)
          (fun t _ ht => by simp only [Finset.mem_filter, Finset.mem_univ, true_and] at ht; exact dif_neg ht),
        ← Finset.sum_subset (Finset.filter_subset (fun j : Fin k => j.val + 1 < k) Finset.univ)
          (fun j _ hj => by simp only [Finset.mem_filter, Finset.mem_univ, true_and] at hj; exact dif_neg hj)]
    refine Finset.sum_bij (fun t ht => ⟨t.val - (2 * k + 2), by simp only [Finset.mem_filter, Finset.mem_univ, true_and] at ht; omega⟩) ?_ ?_ ?_ ?_
    · intro t ht; simp only [Finset.mem_filter, Finset.mem_univ, true_and] at ht ⊢; omega
    · intro a ha b hb hab
      simp only [Finset.mem_filter, Finset.mem_univ, true_and] at ha hb
      have := congrArg Fin.val hab; simp at this; exact Fin.ext (by omega)
    · intro j hj
      simp only [Finset.mem_filter, Finset.mem_univ, true_and] at hj
      exact ⟨⟨2 * k + 2 + j.val, by omega⟩, by simp only [Finset.mem_filter, Finset.mem_univ, true_and]; omega,
        Fin.ext (by simp)⟩
    · intro t ht
      simp only [Finset.mem_filter, Finset.mem_univ, true_and] at ht
      have h1 : t.val - (2 * k + 2) + 1 < k := by omega
      rw [dif_pos ht, dif_pos h1]
      congr 2; apply Fin.ext; simp; omega
  rw [sP0, sP1, sP2]
  -- Apply triangle inequality to the return edge `(mid 2 (k-1), poleU)`
  have hret : c (.mid 2 ⟨k - 1, by omega⟩) .poleU ≤
      pathEdgeCost c 2 + c .poleU (.mid 2 ⟨0, by omega⟩) := by
    have htri := hc.triangle (.mid 2 ⟨k - 1, by omega⟩) (.mid 2 ⟨0, by omega⟩) .poleU
    have hpath := metric_path_shortcut hk c hc 2 (k - 1) (by omega)
    have hpeq : (∑ j : Fin k, if h : j.val < k - 1 then c (.mid 2 j) (.mid 2 ⟨j.val + 1, by omega⟩) else 0) =
        pathEdgeCost c 2 := by
      unfold pathEdgeCost
      refine Finset.sum_congr rfl fun j _ => ?_
      by_cases h : j.val < k - 1
      · have h' : j.val + 1 < k := by omega
        simp [h, h']
      · have h' : ¬(j.val + 1 < k) := by omega
        simp [h, h']
    rw [hpeq] at hpath
    rw [hc.symm (.mid 2 ⟨0, by omega⟩) .poleU] at htri
    linarith
  rw [hc.symm (.mid 0 ⟨k - 1, by omega⟩) .poleV]
  linarith

/-- Symmetry automorphism of `VertexGk k`: optional pole swap `u ↔ v` (reversing path indices)
and permutation `σ` of the 3 paths. -/
def symmGk (k : ℕ) (flip : Bool) (σ : Equiv.Perm (Fin 3)) : VertexGk k ≃ VertexGk k where
  toFun
    | .poleU => if flip then .poleV else .poleU
    | .poleV => if flip then .poleU else .poleV
    | .mid p i => .mid (σ p) (if flip then ⟨k - 1 - i.val, by have := i.isLt; omega⟩ else i)
  invFun
    | .poleU => if flip then .poleV else .poleU
    | .poleV => if flip then .poleU else .poleV
    | .mid p i => .mid (σ.symm p) (if flip then ⟨k - 1 - i.val, by have := i.isLt; omega⟩ else i)
  left_inv v := by
    cases flip <;> cases v with
    | poleU => rfl
    | poleV => rfl
    | mid p i =>
      simp only [Equiv.symm_apply_apply, Bool.false_eq_true, ite_false, ite_true]
      try (congr 1; apply Fin.ext; simp; have := i.isLt; omega)
  right_inv v := by
    cases flip <;> cases v with
    | poleU => rfl
    | poleV => rfl
    | mid p i =>
      simp only [Equiv.apply_symm_apply, Bool.false_eq_true, ite_false, ite_true]
      try (congr 1; apply Fin.ext; simp; have := i.isLt; omega)

lemma pathEdgeCost_symmGk {k : ℕ} (_hk : 1 ≤ k) (c : VertexGk k → VertexGk k → ℚ)
    (hc : IsMetric c) (flip : Bool) (σ : Equiv.Perm (Fin 3)) (p : Fin 3) :
    pathEdgeCost (fun a b => c (symmGk k flip σ a) (symmGk k flip σ b)) p =
      pathEdgeCost c (σ p) := by
  unfold pathEdgeCost
  cases flip
  · simp [symmGk]
  · simp only [symmGk, ite_true]
    rw [← Finset.sum_subset (Finset.filter_subset (fun j : Fin k => j.val + 1 < k) Finset.univ)
          (fun j _ hj => by simp only [Finset.mem_filter, Finset.mem_univ, true_and] at hj; exact dif_neg hj),
        ← Finset.sum_subset (Finset.filter_subset (fun j : Fin k => j.val + 1 < k) Finset.univ)
          (fun j _ hj => by simp only [Finset.mem_filter, Finset.mem_univ, true_and] at hj; exact dif_neg hj)]
    refine Finset.sum_bij (fun j hj => ⟨k - 2 - j.val, by simp only [Finset.mem_filter, Finset.mem_univ, true_and] at hj; omega⟩) ?_ ?_ ?_ ?_
    · intro j hj; simp only [Finset.mem_filter, Finset.mem_univ, true_and] at hj ⊢; omega
    · intro a ha b hb hab
      simp only [Finset.mem_filter, Finset.mem_univ, true_and] at ha hb
      have := congrArg Fin.val hab; simp at this; exact Fin.ext (by omega)
    · intro j hj
      simp only [Finset.mem_filter, Finset.mem_univ, true_and] at hj
      exact ⟨⟨k - 2 - j.val, by omega⟩, by simp only [Finset.mem_filter, Finset.mem_univ, true_and]; omega,
        Fin.ext (by simp; omega)⟩
    · intro j hj
      simp only [Finset.mem_filter, Finset.mem_univ, true_and] at hj
      have h1 : k - 2 - j.val + 1 < k := by omega
      rw [dif_pos hj, dif_pos h1, hc.symm]
      dsimp only [symmGk, Equiv.coe_fn_mk]
      congr 2 <;> (apply Fin.ext; dsimp; omega)

/-- **Universal `4/3` Theorem for the Entire Infinite `xGk` Fractional Family**:
For ALL `k ≥ 1` and **EVERY** metric `c` on `VertexGk k`, there exists a Hamiltonian cycle `π`
with `tourCost c π ≤ (4 / 3) * hkCost c (xGk k)` (proved via the exact 12-tour symmetric average). -/
theorem xGk_all_metrics_4_3 {k : ℕ} (hk : 1 ≤ k) (c : VertexGk k → VertexGk k → ℚ)
    (hc : IsMetric c) :
    ∃ π : Fin (3 * k + 2) ≃ VertexGk k, tourCost c π ≤ (4 / 3 : ℚ) * hkCost c (xGk k) := by
  let tours : Bool × Equiv.Perm (Fin 3) → (Fin (3 * k + 2) ≃ VertexGk k) :=
    fun ⟨fl, σ⟩ => (tourGk k).trans (symmGk k fl σ)
  let lam : Bool × Equiv.Perm (Fin 3) → ℚ := fun _ => 1 / 12
  have hcard : Fintype.card (Bool × Equiv.Perm (Fin 3)) = 12 := by decide
  have hlam_sum : ∑ idx : Bool × Equiv.Perm (Fin 3), lam idx = 1 := by
    simp [lam, hcard]
  have hbound : ∑ idx : Bool × Equiv.Perm (Fin 3), lam idx * tourCost c (tours idx) ≤
      (4 / 3 : ℚ) * hkCost c (xGk k) := by
    -- Bound each of the 12 tours by applying `tourGk_metric_upper_bound` to the pulled-back metric
    have heach : ∀ (fl : Bool) (σ : Equiv.Perm (Fin 3)),
        tourCost c (tours (fl, σ)) ≤
          let U : Fin 3 → ℚ := fun p => c .poleU (.mid p ⟨0, by omega⟩)
          let V : Fin 3 → ℚ := fun p => c .poleV (.mid p ⟨k - 1, by omega⟩)
          let L : Fin 3 → ℚ := fun p => pathEdgeCost c p
          let Tu : Fin 3 → Fin 3 → ℚ := fun p q => c (.mid p ⟨0, by omega⟩) (.mid q ⟨0, by omega⟩)
          let Tv : Fin 3 → Fin 3 → ℚ := fun p q => c (.mid p ⟨k - 1, by omega⟩) (.mid q ⟨k - 1, by omega⟩)
          if fl then
            V (σ 0) + V (σ 2) + U (σ 0) + U (σ 1) + L (σ 0) + L (σ 1) + 2 * L (σ 2) + Tv (σ 1) (σ 2)
          else
            U (σ 0) + U (σ 2) + V (σ 0) + V (σ 1) + L (σ 0) + L (σ 1) + 2 * L (σ 2) + Tu (σ 1) (σ 2) := by
      intro fl σ
      let c' : VertexGk k → VertexGk k → ℚ := fun a b => c (symmGk k fl σ a) (symmGk k fl σ b)
      have hc' : IsMetric c' := {
        nonneg := fun a b => hc.nonneg _ _
        self_zero := fun a => hc.self_zero _
        symm := fun a b => hc.symm _ _
        triangle := fun a b d => hc.triangle _ _ _
      }
      have hcost_eq : tourCost c (tours (fl, σ)) = tourCost c' (tourGk k) := rfl
      rw [hcost_eq]
      have hub := tourGk_metric_upper_bound hk c' hc'
      rw [pathEdgeCost_symmGk hk c hc fl σ 0,
          pathEdgeCost_symmGk hk c hc fl σ 1,
          pathEdgeCost_symmGk hk c hc fl σ 2] at hub
      cases fl
      · simpa [c', symmGk] using hub
      · have h0 : (⟨k - 1 - 0, by omega⟩ : Fin k) = ⟨k - 1, by omega⟩ := Fin.ext (by simp)
        have h1 : (⟨k - 1 - (k - 1), by omega⟩ : Fin k) = ⟨0, by omega⟩ := Fin.ext (by simp)
        simpa [c', symmGk, h0, h1] using hub
    -- Expand the sum over `Bool × Equiv.Perm (Fin 3)` (12 explicit terms)
    let U : Fin 3 → ℚ := fun p => c .poleU (.mid p ⟨0, by omega⟩)
    let V : Fin 3 → ℚ := fun p => c .poleV (.mid p ⟨k - 1, by omega⟩)
    let L : Fin 3 → ℚ := fun p => pathEdgeCost c p
    let Tu : Fin 3 → Fin 3 → ℚ := fun p q => c (.mid p ⟨0, by omega⟩) (.mid q ⟨0, by omega⟩)
    let Tv : Fin 3 → Fin 3 → ℚ := fun p q => c (.mid p ⟨k - 1, by omega⟩) (.mid q ⟨k - 1, by omega⟩)
    have hsum_le :
        ∑ idx : Bool × Equiv.Perm (Fin 3), lam idx * tourCost c (tours idx) ≤
        (1 / 12 : ℚ) * (
          (∑ σ : Equiv.Perm (Fin 3),
            (V (σ 0) + V (σ 2) + U (σ 0) + U (σ 1) + L (σ 0) + L (σ 1) + 2 * L (σ 2) + Tv (σ 1) (σ 2))) +
          (∑ σ : Equiv.Perm (Fin 3),
            (U (σ 0) + U (σ 2) + V (σ 0) + V (σ 1) + L (σ 0) + L (σ 1) + 2 * L (σ 2) + Tu (σ 1) (σ 2)))) := by
      rw [Fintype.sum_prod_type, Fintype.sum_bool]
      have hfac : ∀ (fl : Bool),
          ∑ σ : Equiv.Perm (Fin 3), lam (fl, σ) * tourCost c (tours (fl, σ)) =
          (1 / 12 : ℚ) * ∑ σ : Equiv.Perm (Fin 3), tourCost c (tours (fl, σ)) := fun fl => by
        rw [Finset.mul_sum]
      rw [hfac true, hfac false, ← mul_add]
      refine mul_le_mul_of_nonneg_left (add_le_add ?_ ?_) (by norm_num)
      · exact Finset.sum_le_sum fun σ _ => by simpa [U, V, L, Tv] using heach true σ
      · exact Finset.sum_le_sum fun σ _ => by simpa [U, V, L, Tu] using heach false σ
    -- Compute the exact averages over the 6 permutations of `Fin 3`
    have havg1 : ∀ f : Fin 3 → ℚ, ∀ i : Fin 3,
        ∑ σ : Equiv.Perm (Fin 3), f (σ i) = 2 * (f 0 + f 1 + f 2) := by
      intro f i
      have hcard_fib : ∀ j : Fin 3, (Finset.univ.filter fun σ : Equiv.Perm (Fin 3) => σ i = j).card = 2 := by
        intro j; fin_cases i <;> fin_cases j <;> decide
      have hpart : ∑ σ : Equiv.Perm (Fin 3), f (σ i) =
          ∑ j : Fin 3, ∑ _ ∈ Finset.univ.filter (fun σ : Equiv.Perm (Fin 3) => σ i = j), f j := by
        rw [← Finset.sum_fiberwise_of_maps_to (g := fun σ : Equiv.Perm (Fin 3) => σ i)
            (fun _ _ => Finset.mem_univ _)]
        refine Finset.sum_congr rfl fun j _ => Finset.sum_congr rfl fun σ hσ => ?_
        simp only [Finset.mem_filter] at hσ; rw [hσ.2]
      rw [hpart]
      simp_rw [Finset.sum_const, hcard_fib, nsmul_eq_mul, Fin.sum_univ_three]
      ring
    have havg2 : ∀ g : Fin 3 → Fin 3 → ℚ, (∀ a b, g a b = g b a) →
        ∑ σ : Equiv.Perm (Fin 3), g (σ 1) (σ 2) = 2 * (g 0 1 + g 0 2 + g 1 2) := by
      intro g hgsym
      have hpart : ∑ σ : Equiv.Perm (Fin 3), g (σ 1) (σ 2) =
          ∑ pq : Fin 3 × Fin 3,
            ∑ _ ∈ Finset.univ.filter (fun σ : Equiv.Perm (Fin 3) => (σ 1, σ 2) = pq), g pq.1 pq.2 := by
        rw [← Finset.sum_fiberwise_of_maps_to (g := fun σ : Equiv.Perm (Fin 3) => (σ 1, σ 2))
            (fun _ _ => Finset.mem_univ _)]
        refine Finset.sum_congr rfl fun pq _ => Finset.sum_congr rfl fun σ hσ => ?_
        simp only [Finset.mem_filter] at hσ
        have h1 : σ 1 = pq.1 := congrArg Prod.fst hσ.2
        have h2 : σ 2 = pq.2 := congrArg Prod.snd hσ.2
        rw [h1, h2]
      rw [hpart, Fintype.sum_prod_type]
      have hcard_eq : ∀ p q : Fin 3,
          (Finset.univ.filter fun σ : Equiv.Perm (Fin 3) => (σ 1, σ 2) = (p, q)).card =
          if p = q then 0 else 1 := by
        intro p q; fin_cases p <;> fin_cases q <;> decide
      simp_rw [Finset.sum_const, hcard_eq, Fin.sum_univ_three]
      simp only [Fin.isValue, Fin.reduceEq, ite_true, ite_false, zero_smul, one_smul, zero_add, add_zero]
      rw [hgsym 1 0, hgsym 2 0, hgsym 2 1]
      ring
    have hS1 : (∑ σ : Equiv.Perm (Fin 3),
        (V (σ 0) + V (σ 2) + U (σ 0) + U (σ 1) + L (σ 0) + L (σ 1) + 2 * L (σ 2) + Tv (σ 1) (σ 2))) =
        4 * (V 0 + V 1 + V 2) + 4 * (U 0 + U 1 + U 2) + 8 * (L 0 + L 1 + L 2) +
          2 * (Tv 0 1 + Tv 0 2 + Tv 1 2) := by
      simp_rw [Finset.sum_add_distrib, ← Finset.mul_sum, havg1,
        havg2 Tv (fun a b => hc.symm _ _)]
      ring
    have hS2 : (∑ σ : Equiv.Perm (Fin 3),
        (U (σ 0) + U (σ 2) + V (σ 0) + V (σ 1) + L (σ 0) + L (σ 1) + 2 * L (σ 2) + Tu (σ 1) (σ 2))) =
        4 * (U 0 + U 1 + U 2) + 4 * (V 0 + V 1 + V 2) + 8 * (L 0 + L 1 + L 2) +
          2 * (Tu 0 1 + Tu 0 2 + Tu 1 2) := by
      simp_rw [Finset.sum_add_distrib, ← Finset.mul_sum, havg1,
        havg2 Tu (fun a b => hc.symm _ _)]
      ring
    rw [hS1, hS2] at hsum_le
    -- Expand `(4 / 3) * hkCost c (xGk k)` and compare term-by-term!
    have hhk : hkCost c (xGk k) =
        (2 / 3 : ℚ) * (U 0 + U 1 + U 2 + V 0 + V 1 + V 2) +
        (L 0 + L 1 + L 2) +
        (1 / 6 : ℚ) * (Tu 0 1 + Tu 0 2 + Tu 1 2 + Tv 0 1 + Tv 0 2 + Tv 1 2) := by
      unfold xGk
      rw [hkCost_add_right, hkCost_add_right,
          hkCost_xU_general hk c hc.symm, hkCost_xV_general hk c hc.symm,
          hkCost_xPath_general c hc.symm]
      simp only [Fin.sum_univ_three, U, V, L, Tu, Tv]
      ring
    rw [hhk]
    have hnnU : 0 ≤ U 0 + U 1 + U 2 := by
      dsimp [U]
      linarith [hc.nonneg .poleU (.mid 0 ⟨0, by omega⟩),
        hc.nonneg .poleU (.mid 1 ⟨0, by omega⟩), hc.nonneg .poleU (.mid 2 ⟨0, by omega⟩)]
    have hnnV : 0 ≤ V 0 + V 1 + V 2 := by
      dsimp [V]
      linarith [hc.nonneg .poleV (.mid 0 ⟨k - 1, by omega⟩),
        hc.nonneg .poleV (.mid 1 ⟨k - 1, by omega⟩), hc.nonneg .poleV (.mid 2 ⟨k - 1, by omega⟩)]
    have hnnTu : 0 ≤ Tu 0 1 + Tu 0 2 + Tu 1 2 := by
      dsimp [Tu]
      linarith [hc.nonneg (.mid 0 ⟨0, by omega⟩) (.mid 1 ⟨0, by omega⟩),
        hc.nonneg (.mid 0 ⟨0, by omega⟩) (.mid 2 ⟨0, by omega⟩),
        hc.nonneg (.mid 1 ⟨0, by omega⟩) (.mid 2 ⟨0, by omega⟩)]
    have hnnTv : 0 ≤ Tv 0 1 + Tv 0 2 + Tv 1 2 := by
      dsimp [Tv]
      linarith [hc.nonneg (.mid 0 ⟨k - 1, by omega⟩) (.mid 1 ⟨k - 1, by omega⟩),
        hc.nonneg (.mid 0 ⟨k - 1, by omega⟩) (.mid 2 ⟨k - 1, by omega⟩),
        hc.nonneg (.mid 1 ⟨k - 1, by omega⟩) (.mid 2 ⟨k - 1, by omega⟩)]
    linarith
  rcases convex_comb_tours_bound c tours lam ((4 / 3 : ℚ) * hkCost c (xGk k))
    (fun _ => by norm_num) hlam_sum hbound with ⟨idx, hidx⟩
  exact ⟨tours idx, hidx⟩

-- -----------------------------------------------------------------------------
-- 3.2 Exact Integrality of `SEP(4)` (`gap ≤ 1` for EVERY symmetric cost `c`)
-- -----------------------------------------------------------------------------

def tour4Of (f g : Fin 4 → Fin 4) (h1 : ∀ i, g (f i) = i) (h2 : ∀ i, f (g i) = i) :
    Fin 4 ≃ Fin 4 :=
  ⟨f, g, h1, h2⟩

def tour4_0 : Fin 4 ≃ Fin 4 :=
  tour4Of
    (fun | 0 => 0 | 1 => 1 | 2 => 2 | 3 => 3)
    (fun | 0 => 0 | 1 => 1 | 2 => 2 | 3 => 3)
    (by decide) (by decide)

def tour4_1 : Fin 4 ≃ Fin 4 :=
  tour4Of
    (fun | 0 => 0 | 1 => 1 | 2 => 3 | 3 => 2)
    (fun | 0 => 0 | 1 => 1 | 2 => 3 | 3 => 2)
    (by decide) (by decide)

def tour4_2 : Fin 4 ≃ Fin 4 :=
  tour4Of
    (fun | 0 => 0 | 1 => 2 | 2 => 1 | 3 => 3)
    (fun | 0 => 0 | 1 => 2 | 2 => 1 | 3 => 3)
    (by decide) (by decide)

/-- **Exact Integrality of `SEP(4)`**: Every `x ∈ SEP(4)` is an exact convex combination
of the 3 Hamiltonian cycles of `K_4`, so `OPT(c) ≤ hkCost c x` for every symmetric cost `c`. -/
theorem sep4_exact_integral (c x : Fin 4 → Fin 4 → ℚ)
    (hcsym : ∀ u v, c u v = c v u) (hx : IsHKFeasible x) :
    ∃ π : Fin 4 ≃ Fin 4, tourCost c π ≤ hkCost c x := by
  have hd0 := hx.deg_two 0
  have hd1 := hx.deg_two 1
  have hd2 := hx.deg_two 2
  have hd3 := hx.deg_two 3
  simp only [Fin.sum_univ_four, hx.diag_zero] at hd0 hd1 hd2 hd3
  have hs10 := hx.symm 1 0; have hs20 := hx.symm 2 0; have hs30 := hx.symm 3 0
  have hs21 := hx.symm 2 1; have hs31 := hx.symm 3 1; have hs32 := hx.symm 3 2
  -- Opposite edges are equal: x 0 1 = x 2 3, x 0 2 = x 1 3, x 0 3 = x 1 2
  have heq01 : x 2 3 = x 0 1 := by linarith
  have heq02 : x 1 3 = x 0 2 := by linarith
  have heq03 : x 1 2 = x 0 3 := by linarith
  let tours : Fin 3 → (Fin 4 ≃ Fin 4) := fun i => match i with
    | 0 => tour4_0
    | 1 => tour4_1
    | 2 => tour4_2
  let lam : Fin 3 → ℚ := fun i => match i with
    | 0 => 1 - x 0 2
    | 1 => 1 - x 0 3
    | 2 => 1 - x 0 1
  have hlam_nn : ∀ i : Fin 3, 0 ≤ lam i := by
    intro i; fin_cases i <;> dsimp [lam] <;> linarith [hx.le_one 0 1, hx.le_one 0 2, hx.le_one 0 3]
  have hlam_sum : ∑ i : Fin 3, lam i = 1 := by
    simp only [Fin.sum_univ_three, lam]; linarith
  have hcomb : ∑ i : Fin 3, lam i * tourCost c (tours i) ≤ hkCost c x := by
    have ht0 : tourCost c tour4_0 = c 0 1 + c 1 2 + c 2 3 + c 0 3 := by
      simp [tourCost, Fin.sum_univ_four, tour4_0, tour4Of, tourNext, hcsym 3 0]
    have ht1 : tourCost c tour4_1 = c 0 1 + c 1 3 + c 2 3 + c 0 2 := by
      simp [tourCost, Fin.sum_univ_four, tour4_1, tour4Of, tourNext, hcsym 3 2, hcsym 2 0]
    have ht2 : tourCost c tour4_2 = c 0 2 + c 1 2 + c 1 3 + c 0 3 := by
      simp [tourCost, Fin.sum_univ_four, tour4_2, tour4Of, tourNext, hcsym 2 1, hcsym 3 0]
    have hhk : hkCost c x =
        c 0 1 * x 0 1 + c 0 2 * x 0 2 + c 0 3 * x 0 3 +
        c 1 2 * x 1 2 + c 1 3 * x 1 3 + c 2 3 * x 2 3 := by
      unfold hkCost
      simp only [Fin.sum_univ_four, hx.diag_zero, mul_zero, add_zero, zero_add]
      rw [hcsym 1 0, hcsym 2 0, hcsym 3 0, hcsym 2 1, hcsym 3 1, hcsym 3 2,
          hs10, hs20, hs30, hs21, hs31, hs32]
      ring
    simp only [Fin.sum_univ_three, tours, lam, ht0, ht1, ht2, hhk]
    rw [heq01, heq02, heq03]
    have hdeg_sum : x 0 1 + x 0 2 + x 0 3 = 2 := by linarith
    have hdiff :
        ((1 - x 0 2) * (c 0 1 + c 1 2 + c 2 3 + c 0 3) +
         (1 - x 0 3) * (c 0 1 + c 1 3 + c 2 3 + c 0 2) +
         (1 - x 0 1) * (c 0 2 + c 1 2 + c 1 3 + c 0 3)) -
        (c 0 1 * x 0 1 + c 0 2 * x 0 2 + c 0 3 * x 0 3 +
         c 1 2 * x 0 3 + c 1 3 * x 0 2 + c 2 3 * x 0 1) =
        (2 - (x 0 1 + x 0 2 + x 0 3)) * (c 0 1 + c 0 2 + c 0 3 + c 1 2 + c 1 3 + c 2 3) := by ring
    rw [hdeg_sum] at hdiff
    linarith
  rcases convex_comb_tours_bound c tours lam (hkCost c x) hlam_nn hlam_sum hcomb with ⟨i, hi⟩
  exact ⟨tours i, hi⟩

-- -----------------------------------------------------------------------------
-- 3.3 Exact Integrality of `SEP(5)` (`gap ≤ 1` for EVERY symmetric cost `c`)
-- -----------------------------------------------------------------------------

/-- Number of strictly fractional unordered edges `(u < v)` of `x` on `Fin 5`. -/
def fracEdgeCount5 (x : Fin 5 → Fin 5 → ℚ) : ℕ :=
  (Finset.univ.filter fun p : Fin 5 × Fin 5 => p.1 < p.2 ∧ 0 < x p.1 p.2 ∧ x p.1 p.2 < 1).card

/-- On `Fin 5`, degree-2 + `[0, 1]` bounds automatically imply all subtour constraints. -/
lemma fin5_isHKFeasible_of_deg_two (x : Fin 5 → Fin 5 → ℚ)
    (hsym : ∀ u v, x u v = x v u) (hdiag : ∀ u, x u u = 0)
    (hnn : ∀ u v, 0 ≤ x u v) (hle : ∀ u v, x u v ≤ 1)
    (hdeg : ∀ u, ∑ v : Fin 5, x u v = 2) : IsHKFeasible x where
  symm := hsym
  diag_zero := hdiag
  nonneg := hnn
  le_one := hle
  deg_two := hdeg
  subtour S hne hprop := by
    suffices hle2 : ∀ T : Finset (Fin 5), T.Nonempty → T.card ≤ 2 → 2 ≤ cutWeight x T by
      by_cases hc : S.card ≤ 2
      · exact hle2 S hne hc
      · rw [← cutWeight_compl x hsym S]
        have hcomp_card : Sᶜ.card = 5 - S.card := by
          have := Finset.card_compl S; simp at this; omega
        have hSlt5 : S.card < 5 := by
          have hle5 : S.card ≤ 5 := by simpa using Finset.card_le_univ S
          have hne5 : S.card ≠ 5 := fun h => hprop (Finset.eq_univ_of_card S (by simpa using h))
          omega
        exact hle2 Sᶜ (Finset.card_pos.mp (by omega)) (by omega)
    intro T hTne hTcard
    rcases Nat.le_iff_lt_or_eq.mp hTcard with hlt | heq2
    · have hc1 : T.card = 1 := by have := Finset.card_pos.mpr hTne; omega
      rcases Finset.card_eq_one.mp hc1 with ⟨a, rfl⟩
      unfold cutWeight
      rw [Finset.sum_singleton]
      have htot := hdeg a
      have hsplit : ∑ v : Fin 5, x a v = x a a + ∑ v ∈ ({a} : Finset (Fin 5))ᶜ, x a v := by
        rw [← Finset.sum_singleton (f := fun v => x a v) a, ← Finset.sum_union disjoint_compl_right,
            Finset.union_compl]
      linarith [hdiag a]
    · rcases Finset.card_eq_two.mp heq2 with ⟨a, b, hab, rfl⟩
      unfold cutWeight
      rw [Finset.sum_pair hab]
      have hsplit : ∀ u : Fin 5,
          ∑ v : Fin 5, x u v = (x u a + x u b) + ∑ v ∈ ({a, b} : Finset (Fin 5))ᶜ, x u v := fun u => by
        rw [← Finset.sum_pair hab (f := fun v => x u v), ← Finset.sum_union disjoint_compl_right,
            Finset.union_compl]
      have ha := hsplit a; rw [hdeg a, hdiag a] at ha
      have hb := hsplit b; rw [hdeg b, hdiag b, hsym b a] at hb
      linarith [hle a b]

/-- Every integral point of `SEP(5)` is a Hamiltonian 5-cycle. -/
lemma fin5_integral_is_tour (c x : Fin 5 → Fin 5 → ℚ)
    (hcsym : ∀ u v, c u v = c v u) (hx : IsHKFeasible x)
    (hint : ∀ u v, x u v = 0 ∨ x u v = 1) :
    ∃ π : Fin 5 ≃ Fin 5, tourCost c π = hkCost c x := by
  let adj : Fin 5 → Fin 5 → Bool := fun u v => decide (x u v = 1)
  have hadj_sym : ∀ u v, adj u v = adj v u := fun u v => by simp [adj, hx.symm u v]
  have hadj_irref : ∀ u, adj u u = false := fun u => by simp [adj, hx.diag_zero u]
  have hadj_deg : ∀ u, (Finset.univ.filter fun v => adj u v = true).card = 2 := by
    intro u
    have hdeg := hx.deg_two u
    have hsum : ∑ v : Fin 5, x u v = ((Finset.univ.filter fun v => adj u v = true).card : ℚ) := by
      rw [← Finset.sum_subset (Finset.filter_subset (fun v : Fin 5 => adj u v = true) Finset.univ)]
      · rw [Finset.sum_congr rfl fun v hv => by
            simp only [Finset.mem_filter, Finset.mem_univ, true_and, adj, decide_eq_true_eq] at hv
            exact hv]
        simp
      · intro v _ hv
        simp only [Finset.mem_filter, Finset.mem_univ, true_and, adj, decide_eq_true_eq] at hv
        rcases hint u v with h0 | h1
        · exact h0
        · exact absurd h1 hv
    rw [hsum] at hdeg
    exact_mod_cast hdeg
  -- Construct the 5-cycle directly starting from 0
  have hnb : ∀ u : Fin 5, ∃ v₁ v₂ : Fin 5, v₁ ≠ v₂ ∧ adj u v₁ = true ∧ adj u v₂ = true ∧
      ∀ w, adj u w = true → w = v₁ ∨ w = v₂ := by
    intro u
    rcases Finset.card_eq_two.mp (hadj_deg u) with ⟨v₁, v₂, hne, heq⟩
    refine ⟨v₁, v₂, hne, ?_, ?_, ?_⟩
    · have : v₁ ∈ Finset.univ.filter (fun v => adj u v = true) := by rw [heq]; simp
      simpa using this
    · have : v₂ ∈ Finset.univ.filter (fun v => adj u v = true) := by rw [heq]; simp
      simpa using this
    · intro w hw
      have : w ∈ ({v₁, v₂} : Finset (Fin 5)) := by rw [← heq]; simpa using hw
      simpa using this
  -- Pick v0 = 0, v1 adjacent to 0, v2 adjacent to v1 (≠ 0), v3 adjacent to v2 (≠ v1), v4 adjacent to v3 (≠ v2)
  rcases hnb 0 with ⟨v1, v4', hv14', ha01, ha04', h0all⟩
  have hv10 : v1 ≠ 0 := fun h => by subst h; simp [hadj_irref] at ha01
  rcases hnb v1 with ⟨a1, b1, hab1, h1a, h1b, h1all⟩
  have h0_in_1 : (0 : Fin 5) = a1 ∨ (0 : Fin 5) = b1 := h1all 0 (by rw [hadj_sym]; exact ha01)
  let v2 : Fin 5 := if a1 = 0 then b1 else a1
  have hv2_adj : adj v1 v2 = true := by unfold v2; split_ifs <;> assumption
  have hv20 : v2 ≠ 0 := by unfold v2; rcases h0_in_1 with rfl | rfl <;> simp [hab1, Ne.symm hab1]
  have hv21 : v2 ≠ v1 := fun h => by rw [h, hadj_irref] at hv2_adj; cases hv2_adj
  rcases hnb v2 with ⟨a2, b2, hab2, h2a, h2b, h2all⟩
  have h1_in_2 : v1 = a2 ∨ v1 = b2 := h2all v1 (by rw [hadj_sym]; exact hv2_adj)
  let v3 : Fin 5 := if a2 = v1 then b2 else a2
  have hv3_adj : adj v2 v3 = true := by unfold v3; split_ifs <;> assumption
  have hv31 : v3 ≠ v1 := by unfold v3; rcases h1_in_2 with rfl | rfl <;> simp [hab2, Ne.symm hab2]
  have hv32 : v3 ≠ v2 := fun h => by rw [h, hadj_irref] at hv3_adj; cases hv3_adj
  -- Show v3 ≠ 0 (otherwise {0, v1, v2} is a triangle and the remaining 2 vertices have deg ≤ 1)
  have hv30 : v3 ≠ 0 := by
    intro h30
    rw [h30] at hv3_adj
    -- Now 0, v1, v2 form a triangle; every vertex in {0, v1, v2} has all 2 neighbors inside {0, v1, v2}
    let T : Finset (Fin 5) := {0, v1, v2}
    have hTcard : T.card = 3 := by
      simp [T, Finset.card_insert_of_not_mem, Ne.symm hv10, Ne.symm hv20, Ne.symm hv21]
    have hcomp_card : Tᶜ.card = 2 := by have := Finset.card_compl T; simp [hTcard] at this; omega
    rcases Finset.card_eq_two.mp hcomp_card with ⟨w1, w2, hw12, hTeq⟩
    have hw1_not : w1 ∉ T := Finset.mem_compl.mp (by rw [hTeq]; simp)
    have hno_edge : ∀ u ∈ T, adj w1 u = false := by
      intro u hu
      cases htrue : adj w1 u
      · rfl
      · exfalso
        have htu : adj u w1 = true := by rw [hadj_sym]; exact htrue
        simp only [T, Finset.mem_insert, Finset.mem_singleton] at hu
        rcases hu with rfl | rfl | rfl
        · have h0_eq : v2 = v4' := by
            rcases h0all v2 (by rw [hadj_sym]; exact hv3_adj) with h | h
            · exact absurd h hv21
            · exact h
          rcases h0all w1 htu with rfl | rfl
          · exact hw1_not (by simp [T])
          · exact hw1_not (by rw [← h0_eq]; simp [T])
        · rcases h1all w1 htu with hw1_eq | hw1_eq
          · rcases h0_in_1 with h | h
            · rw [hw1_eq, ← h] at hw1_not; exact hw1_not (by simp [T])
            · have : a1 = v2 := by unfold v2; rw [if_neg (fun he => hab1 (he.trans h))]
              rw [hw1_eq, this] at hw1_not; exact hw1_not (by simp [T])
          · rcases h0_in_1 with h | h
            · have : b1 = v2 := by unfold v2; rw [if_pos h.symm]
              rw [hw1_eq, this] at hw1_not; exact hw1_not (by simp [T])
            · rw [hw1_eq, ← h] at hw1_not; exact hw1_not (by simp [T])
        · have h0_in_2 : (0 : Fin 5) = a2 ∨ (0 : Fin 5) = b2 := h2all 0 hv3_adj
          rcases h2all w1 htu with hw1_eq | hw1_eq
          · rcases h1_in_2 with h | h
            · rw [hw1_eq, ← h] at hw1_not; exact hw1_not (by simp [T])
            · rcases h0_in_2 with h0 | h0
              · rw [hw1_eq, ← h0] at hw1_not; exact hw1_not (by simp [T])
              · exact absurd (h.trans h0.symm) hv10
          · rcases h1_in_2 with h | h
            · rcases h0_in_2 with h0 | h0
              · exact absurd (h.trans h0.symm) hv10
              · rw [hw1_eq, ← h0] at hw1_not; exact hw1_not (by simp [T])
            · rw [hw1_eq, ← h] at hw1_not; exact hw1_not (by simp [T])
    have hsub : Finset.univ.filter (fun v => adj w1 v = true) ⊆ {w2} := by
      intro v hv
      simp only [Finset.mem_filter, Finset.mem_univ, true_and] at hv
      have hvn : v ∉ T := fun h => by rw [hno_edge v h] at hv; cases hv
      have hvc : v ∈ ({w1, w2} : Finset (Fin 5)) := by rw [← hTeq]; exact Finset.mem_compl.mpr hvn
      simp only [Finset.mem_insert, Finset.mem_singleton] at hvc
      rcases hvc with rfl | rfl
      · rw [hadj_irref] at hv; cases hv
      · simp
    have hle1 : (Finset.univ.filter fun v => adj w1 v = true).card ≤ 1 := by
      calc _ ≤ ({w2} : Finset (Fin 5)).card := Finset.card_le_card hsub
        _ = 1 := Finset.card_singleton w2
    have := hadj_deg w1; omega
  -- Now 0, v1, v2, v3 are 4 distinct vertices; let v4 be the unique remaining vertex!
  let S4 : Finset (Fin 5) := {0, v1, v2, v3}
  have hS4card : S4.card = 4 := by
    simp [S4, Finset.card_insert_of_not_mem, Ne.symm hv10, Ne.symm hv20, Ne.symm hv21,
      Ne.symm hv30, Ne.symm hv31, Ne.symm hv32]
  have hcomp4 : S4ᶜ.card = 1 := by have := Finset.card_compl S4; simp [hS4card] at this; omega
  rcases Finset.card_eq_one.mp hcomp4 with ⟨v4, hv4eq⟩
  have hv4_not : v4 ∉ S4 := Finset.mem_compl.mp (by rw [hv4eq]; simp)
  have hv40 : v4 ≠ 0 := fun h => hv4_not (by rw [h]; simp [S4])
  have hv41 : v4 ≠ v1 := fun h => hv4_not (by rw [h]; simp [S4])
  have hv42 : v4 ≠ v2 := fun h => hv4_not (by rw [h]; simp [S4])
  have hv43 : v4 ≠ v3 := fun h => hv4_not (by rw [h]; simp [S4])
  -- The 2 neighbors of v4 must be 0 and v3 (since v1 has neighbors 0, v2 and v2 has neighbors v1, v3)
  have hv4_not_v1 : adj v4 v1 = false := by
    cases h : adj v4 v1
    · rfl
    · exfalso
      have h1 : adj v1 v4 = true := by rw [hadj_sym]; exact h
      rcases h1all v4 h1 with h' | h'
      · rcases h0_in_1 with h0 | h0
        · exact hv40 (h'.trans h0.symm)
        · have : a1 = v2 := by unfold v2; rw [if_neg (fun he => hab1 (he.trans h0))]
          exact hv42 (h'.trans this)
      · rcases h0_in_1 with h0 | h0
        · have : b1 = v2 := by unfold v2; rw [if_pos h0.symm]
          exact hv42 (h'.trans this)
        · exact hv40 (h'.trans h0.symm)
  have hv4_not_v2 : adj v4 v2 = false := by
    cases h : adj v4 v2
    · rfl
    · exfalso
      have h1 : adj v2 v4 = true := by rw [hadj_sym]; exact h
      rcases h2all v4 h1 with h' | h'
      · rcases h1_in_2 with h0 | h0
        · exact hv41 (h'.trans h0.symm)
        · have : a2 = v3 := by unfold v3; rw [if_neg (fun he => hab2 (he.trans h0))]
          exact hv43 (h'.trans this)
      · rcases h1_in_2 with h0 | h0
        · have : b2 = v3 := by unfold v3; rw [if_pos h0.symm]
          exact hv43 (h'.trans this)
        · exact hv41 (h'.trans h0.symm)
  have hnb4_sub : Finset.univ.filter (fun v => adj v4 v = true) ⊆ {0, v3} := by
    intro v hv
    simp only [Finset.mem_filter, Finset.mem_univ, true_and] at hv
    have hvne : v ≠ v4 := fun h => by subst h; rw [hadj_irref] at hv; cases hv
    have hvS4 : v ∈ S4 := by
      by_cases hmem : v ∈ S4
      · exact hmem
      · exfalso
        have : v ∈ ({v4} : Finset (Fin 5)) := by rw [← hv4eq]; exact Finset.mem_compl.mpr hmem
        exact hvne (Finset.mem_singleton.mp this)
    simp only [S4, Finset.mem_insert, Finset.mem_singleton] at hvS4
    rcases hvS4 with rfl | rfl | rfl | rfl
    · simp
    · rw [hv4_not_v1] at hv; cases hv
    · rw [hv4_not_v2] at hv; cases hv
    · simp
  have hnb4_eq : Finset.univ.filter (fun v => adj v4 v = true) = {0, v3} :=
    Finset.eq_of_subset_of_card_le hnb4_sub (by rw [hadj_deg v4, Finset.card_pair (Ne.symm hv30)])
  have ha40 : adj v4 0 = true := by
    have : (0 : Fin 5) ∈ Finset.univ.filter (fun v => adj v4 v = true) := by rw [hnb4_eq]; simp
    simpa using this
  have ha34 : adj v3 v4 = true := by
    rw [hadj_sym]
    have : v3 ∈ Finset.univ.filter (fun v => adj v4 v = true) := by rw [hnb4_eq]; simp
    simpa using this
  -- Build bijection π = ![0, v1, v2, v3, v4]
  let f : Fin 5 → Fin 5 := ![0, v1, v2, v3, v4]
  have hfinj : Function.Injective f := by
    intro a b hab
    fin_cases a <;> fin_cases b <;>
      simp [f, hv10, hv20, hv21, hv30, hv31, hv32, hv40, hv41, hv42, hv43,
        Ne.symm hv10, Ne.symm hv20, Ne.symm hv21, Ne.symm hv30, Ne.symm hv31, Ne.symm hv32,
        Ne.symm hv40, Ne.symm hv41, Ne.symm hv42, Ne.symm hv43] at hab ⊢
  let π : Fin 5 ≃ Fin 5 := Equiv.ofBijective f (Finite.injective_iff_bijective.mp hfinj)
  refine ⟨π, ?_⟩
  -- Prove `tourCost c π = hkCost c x` by pulling back `hkCost` along `π`!
  have hcycle : ∀ i : Fin 5, adj (π i) (π (tourNext i)) = true := by
    intro i; fin_cases i
    · exact ha01
    · exact hv2_adj
    · exact hv3_adj
    · exact ha34
    · exact ha40
  have hprev_next : ∀ i : Fin 5, tourNext (tourNext (tourNext (tourNext (tourNext i)))) = i := by
    decide
  have hx_edge : ∀ i j : Fin 5,
      x (π i) (π j) = if j = tourNext i ∨ i = tourNext j then 1 else 0 := by
    intro i j
    let prev : Fin 5 := tourNext (tourNext (tourNext (tourNext i)))
    have hprev_eq : tourNext prev = i := hprev_next i
    have hnp_ne : tourNext i ≠ prev := by fin_cases i <;> decide
    have hsub : ({π (tourNext i), π prev} : Finset (Fin 5)) ⊆
        Finset.univ.filter (fun v => adj (π i) v = true) := by
      intro v hv
      simp only [Finset.mem_insert, Finset.mem_singleton] at hv
      simp only [Finset.mem_filter, Finset.mem_univ, true_and]
      rcases hv with rfl | rfl
      · exact hcycle i
      · rw [hadj_sym, ← hprev_eq]; exact hcycle prev
    have heq_nb : ({π (tourNext i), π prev} : Finset (Fin 5)) =
        Finset.univ.filter (fun v => adj (π i) v = true) :=
      Finset.eq_of_subset_of_card_le hsub (by
        rw [hadj_deg (π i), Finset.card_pair (fun h => hnp_ne (π.injective h))])
    by_cases h : j = tourNext i ∨ i = tourNext j
    · rw [if_pos h]
      rcases h with rfl | rfl
      · have := hcycle i; simpa [adj] using this
      · have := hcycle j; rw [hadj_sym] at this; simpa [adj] using this
    · rw [if_neg h]
      rcases hint (π i) (π j) with h0 | h1
      · exact h0
      · exfalso
        have hmem : π j ∈ Finset.univ.filter (fun v => adj (π i) v = true) := by
          simp [adj, h1]
        rw [← heq_nb] at hmem
        simp only [Finset.mem_insert, Finset.mem_singleton] at hmem
        rcases hmem with h1' | h2'
        · exact h (Or.inl (π.injective h1'))
        · have hj : j = prev := π.injective h2'
          rw [hj] at h
          exact h (Or.inr hprev_eq.symm)
  unfold hkCost tourCost
  have hpull : ∑ u : Fin 5, ∑ v : Fin 5, c u v * x u v =
      ∑ i : Fin 5, ∑ j : Fin 5, c (π i) (π j) * x (π i) (π j) := by
    rw [Fintype.sum_equiv π.symm _ (fun i => ∑ v : Fin 5, c (π i) v * x (π i) v)
      (fun u => by simp)]
    refine Finset.sum_congr rfl fun i _ => ?_
    exact Fintype.sum_equiv π.symm _ (fun j => c (π i) (π j) * x (π i) (π j))
      (fun v => by simp)
  rw [hpull]
  simp_rw [hx_edge]
  have hinner : ∀ i : Fin 5,
      ∑ j : Fin 5, c (π i) (π j) * (if j = tourNext i ∨ i = tourNext j then (1 : ℚ) else 0) =
      c (π i) (π (tourNext i)) + c (π (tourNext (tourNext (tourNext (tourNext i))))) (π i) := by
    intro i
    let prev : Fin 5 := tourNext (tourNext (tourNext (tourNext i)))
    have hprev_eq : tourNext prev = i := hprev_next i
    have hnp_ne : tourNext i ≠ prev := by fin_cases i <;> decide
    have hterm : ∀ j : Fin 5,
        c (π i) (π j) * (if j = tourNext i ∨ i = tourNext j then (1 : ℚ) else 0) =
        (if j = tourNext i then c (π i) (π (tourNext i)) else 0) +
        (if j = prev then c (π prev) (π i) else 0) := by
      intro j
      have heq_prev : (i = tourNext j) ↔ j = prev := by
        fin_cases i <;> fin_cases j <;> decide
      simp only [heq_prev]
      by_cases h1 : j = tourNext i
      · subst h1; simp [hnp_ne]
      · by_cases h2 : j = prev
        · subst h2; simp [h1, hcsym]
        · simp [h1, h2]
    simp_rw [hterm, Finset.sum_add_distrib]
    simp [Finset.sum_ite_eq']
    rfl
  simp_rw [hinner, Finset.sum_add_distrib]
  have hshift : ∑ i : Fin 5, c (π (tourNext (tourNext (tourNext (tourNext i))))) (π i) =
      ∑ i : Fin 5, c (π i) (π (tourNext i)) := by
    refine (Fintype.sum_bijective (tourNext (n := 5)) (by decide) _ _ fun i => ?_).symm
    have hcyc : tourNext (tourNext (tourNext (tourNext (tourNext i)))) = i := hprev_next i
    rw [hcyc]
  rw [hshift]; ring

/-- Graph trichotomy on `Fin 5`: any nonempty symmetric irreflexive graph `G` on `Fin 5`
whose non-isolated vertices all have degree `≥ 2` contains a 4-cycle, contains a bowtie,
is an isolated triangle `C_3`, or is an induced 5-cycle `C_5`. -/
lemma fin5_graph_structure (G : Fin 5 → Fin 5 → Bool)
    (hsym : ∀ u v, G u v = G v u) (hirr : ∀ u, G u u = false)
    (hne : ∃ u v, G u v = true)
    (hdeg : ∀ u, (∃ v, G u v = true) → 2 ≤ (Finset.univ.filter fun v => G u v = true).card) :
    (∃ a b c d : Fin 5, a ≠ b ∧ a ≠ c ∧ a ≠ d ∧ b ≠ c ∧ b ≠ d ∧ c ≠ d ∧
      G a b = true ∧ G b c = true ∧ G c d = true ∧ G d a = true) ∨
    (∃ a b c d e : Fin 5, a ≠ b ∧ a ≠ c ∧ a ≠ d ∧ a ≠ e ∧ b ≠ c ∧ b ≠ d ∧ b ≠ e ∧
      c ≠ d ∧ c ≠ e ∧ d ≠ e ∧
      G a b = true ∧ G b c = true ∧ G c a = true ∧
      G a d = true ∧ G d e = true ∧ G e a = true) ∨
    (∃ a b c d e : Fin 5, a ≠ b ∧ a ≠ c ∧ a ≠ d ∧ a ≠ e ∧ b ≠ c ∧ b ≠ d ∧ b ≠ e ∧
      c ≠ d ∧ c ≠ e ∧ d ≠ e ∧
      G a b = true ∧ G b c = true ∧ G c a = true ∧
      G d a = false ∧ G d b = false ∧ G d c = false ∧
      G e a = false ∧ G e b = false ∧ G e c = false ∧ G d e = false) ∨
    (∃ a b c d e : Fin 5, a ≠ b ∧ a ≠ c ∧ a ≠ d ∧ a ≠ e ∧ b ≠ c ∧ b ≠ d ∧ b ≠ e ∧
      c ≠ d ∧ c ≠ e ∧ d ≠ e ∧
      G a b = true ∧ G b c = true ∧ G c d = true ∧ G d e = true ∧ G e a = true ∧
      G a c = false ∧ G c e = false ∧ G e b = false ∧ G b d = false ∧ G d a = false) := by
  have get2 : ∀ u : Fin 5, (∃ v, G u v = true) →
      ∃ v₁ v₂ : Fin 5, v₁ ≠ v₂ ∧ v₁ ≠ u ∧ v₂ ≠ u ∧ G u v₁ = true ∧ G u v₂ = true := by
    intro u hu
    have h2 := hdeg u hu
    rcases Finset.one_lt_card.mp (by omega : 1 < (Finset.univ.filter fun v => G u v = true).card) with
      ⟨v₁, hv₁, v₂, hv₂, hne12⟩
    simp only [Finset.mem_filter, Finset.mem_univ, true_and] at hv₁ hv₂
    refine ⟨v₁, v₂, hne12, (fun h => by subst h; rw [hirr] at hv₁; cases hv₁),
      (fun h => by subst h; rw [hirr] at hv₂; cases hv₂), hv₁, hv₂⟩
  have rem2 : ∀ a b c : Fin 5, a ≠ b → a ≠ c → b ≠ c →
      ∃ d e : Fin 5, d ≠ e ∧ d ≠ a ∧ d ≠ b ∧ d ≠ c ∧ e ≠ a ∧ e ≠ b ∧ e ≠ c := by
    intro a b c hab hac hbc
    let T : Finset (Fin 5) := {a, b, c}
    have hT : T.card = 3 := by simp [T, Finset.card_insert_of_not_mem, hab, hac, hbc]
    have hTc : Tᶜ.card = 2 := by have := Finset.card_compl T; simp [hT] at this; omega
    rcases Finset.card_eq_two.mp hTc with ⟨d, e, hde, hEq⟩
    have hd : d ∉ T := Finset.mem_compl.mp (by rw [hEq]; simp)
    have he : e ∉ T := Finset.mem_compl.mp (by rw [hEq]; simp)
    refine ⟨d, e, hde, fun h => hd (by simp [T, h]), fun h => hd (by simp [T, h]),
      fun h => hd (by simp [T, h]), fun h => he (by simp [T, h]),
      fun h => he (by simp [T, h]), fun h => he (by simp [T, h])⟩
  have mem5 : ∀ a b c d e : Fin 5,
      a ≠ b → a ≠ c → a ≠ d → a ≠ e → b ≠ c → b ≠ d → b ≠ e → c ≠ d → c ≠ e → d ≠ e →
      ∀ v : Fin 5, v = a ∨ v = b ∨ v = c ∨ v = d ∨ v = e := by
    intro a b c d e hab hac had hae hbc hbd hbe hcd hce hde v
    let S : Finset (Fin 5) := {a, b, c, d, e}
    have hS : S = Finset.univ := Finset.eq_univ_of_card S (by
      simp [S, Finset.card_insert_of_not_mem, hab, hac, had, hae, hbc, hbd, hbe, hcd, hce, hde])
    have hv : v ∈ S := by rw [hS]; exact Finset.mem_univ v
    simpa [S] using hv
  rcases hne with ⟨a₀, b₀, hab₀⟩
  rcases get2 a₀ ⟨b₀, hab₀⟩ with ⟨b, c, hbc, hba, hca, gab, gac⟩
  have hab : a₀ ≠ b := Ne.symm hba
  have hac : a₀ ≠ c := Ne.symm hca
  rcases rem2 a₀ b c hab hac hbc with ⟨d, e, hde, hda, hdb, hdc, hea, heb, hec⟩
  have had : a₀ ≠ d := Ne.symm hda
  have hae : a₀ ≠ e := Ne.symm hea
  have hbd : b ≠ d := Ne.symm hdb
  have hbe : b ≠ e := Ne.symm heb
  have hcd : c ≠ d := Ne.symm hdc
  have hce : c ≠ e := Ne.symm hec
  by_cases htri : ∃ u v w : Fin 5, u ≠ v ∧ u ≠ w ∧ v ≠ w ∧ G u v = true ∧ G v w = true ∧ G w u = true
  · rcases htri with ⟨u, v, w, huv, huw, hvw, guv, gvw, gwu⟩
    rcases rem2 u v w huv huw hvw with ⟨x, y, hxy, hxu, hxv, hxw, hyu, hyv, hyw⟩
    have hux := Ne.symm hxu; have huy := Ne.symm hyu
    have hvx := Ne.symm hxv; have hvy := Ne.symm hyv
    have hwx := Ne.symm hxw; have hwy := Ne.symm hyw
    -- Fast case analysis without 128-way branching:
    -- First check if x or y has ≥ 2 neighbors in {u, v, w} (immediate 4-cycle)
    by_cases hxuv : G x u = true ∧ G x v = true
    · left; exact ⟨u, w, v, x, huw, huv, hux, Ne.symm hvw, hwx, hvx, by rw [hsym]; exact gwu, by rw [hsym]; exact gvw, by rw [hsym]; exact hxuv.2, hxuv.1⟩
    · by_cases hxuw : G x u = true ∧ G x w = true
      · left; exact ⟨u, v, w, x, huv, huw, hux, hvw, hvx, hwx, guv, gvw, by rw [hsym]; exact hxuw.2, hxuw.1⟩
      · by_cases hxvw : G x v = true ∧ G x w = true
        · left; exact ⟨v, u, w, x, Ne.symm huv, hvw, hvx, huw, hux, hwx, by rw [hsym]; exact guv, by rw [hsym]; exact gwu, by rw [hsym]; exact hxvw.2, hxvw.1⟩
        · by_cases hyuv : G y u = true ∧ G y v = true
          · left; exact ⟨u, w, v, y, huw, huv, huy, Ne.symm hvw, hwy, hvy, by rw [hsym]; exact gwu, by rw [hsym]; exact gvw, by rw [hsym]; exact hyuv.2, hyuv.1⟩
          · by_cases hyuw : G y u = true ∧ G y w = true
            · left; exact ⟨u, v, w, y, huv, huw, huy, hvw, hvy, hwy, guv, gvw, by rw [hsym]; exact hyuw.2, hyuw.1⟩
            · by_cases hyvw : G y v = true ∧ G y w = true
              · left; exact ⟨v, u, w, y, Ne.symm huv, hvw, hvy, huw, huy, hwy, by rw [hsym]; exact guv, by rw [hsym]; exact gwu, by rw [hsym]; exact hyvw.2, hyvw.1⟩
              · -- Now both x and y have at most 1 neighbor in {u, v, w}.
                cases hxy_e : G x y
                · -- G x y = false: neither x nor y can have ANY edge (since deg ≥ 2 if active)!
                  have hno_x : ∀ z ∈ ({u, v, w} : Finset (Fin 5)), G x z = false := by
                    intro z hz
                    cases gxz : G x z
                    · rfl
                    · exfalso
                      rcases get2 x ⟨z, gxz⟩ with ⟨z₁, z₂, hz12, hzx1, hzx2, gxz1, gxz2⟩
                      have hz_in : ∀ q, G x q = true → q = u ∨ q = v ∨ q = w := by
                        intro q gxq
                        rcases mem5 u v w x y huv huw hux huy hvw hvx hvy hwx hwy hxy q with rfl | rfl | rfl | rfl | rfl
                        · exact Or.inl rfl
                        · exact Or.inr (Or.inl rfl)
                        · exact Or.inr (Or.inr rfl)
                        · rw [hirr] at gxq; cases gxq
                        · rw [hxy_e] at gxq; cases gxq
                      rcases hz_in z₁ gxz1 with rfl | rfl | rfl <;>
                        rcases hz_in z₂ gxz2 with rfl | rfl | rfl
                      · exact hz12 rfl
                      · exact hxuv ⟨gxz1, gxz2⟩
                      · exact hxuw ⟨gxz1, gxz2⟩
                      · exact hxuv ⟨gxz2, gxz1⟩
                      · exact hz12 rfl
                      · exact hxvw ⟨gxz1, gxz2⟩
                      · exact hxuw ⟨gxz2, gxz1⟩
                      · exact hxvw ⟨gxz2, gxz1⟩
                      · exact hz12 rfl
                  have hno_y : ∀ z ∈ ({u, v, w} : Finset (Fin 5)), G y z = false := by
                    intro z hz
                    cases gyz : G y z
                    · rfl
                    · exfalso
                      rcases get2 y ⟨z, gyz⟩ with ⟨z₁, z₂, hz12, hzy1, hzy2, gyz1, gyz2⟩
                      have hz_in : ∀ q, G y q = true → q = u ∨ q = v ∨ q = w := by
                        intro q gyq
                        rcases mem5 u v w x y huv huw hux huy hvw hvx hvy hwx hwy hxy q with rfl | rfl | rfl | rfl | rfl
                        · exact Or.inl rfl
                        · exact Or.inr (Or.inl rfl)
                        · exact Or.inr (Or.inr rfl)
                        · rw [hsym, hxy_e] at gyq; cases gyq
                        · rw [hirr] at gyq; cases gyq
                      rcases hz_in z₁ gyz1 with rfl | rfl | rfl <;>
                        rcases hz_in z₂ gyz2 with rfl | rfl | rfl
                      · exact hz12 rfl
                      · exact hyuv ⟨gyz1, gyz2⟩
                      · exact hyuw ⟨gyz1, gyz2⟩
                      · exact hyuv ⟨gyz2, gyz1⟩
                      · exact hz12 rfl
                      · exact hyvw ⟨gyz1, gyz2⟩
                      · exact hyuw ⟨gyz2, gyz1⟩
                      · exact hyvw ⟨gyz2, gyz1⟩
                      · exact hz12 rfl
                  right; right; left
                  exact ⟨u, v, w, x, y, huv, huw, hux, huy, hvw, hvx, hvy, hwx, hwy, hxy,
                    guv, gvw, gwu, hno_x u (by simp), hno_x v (by simp), hno_x w (by simp),
                    hno_y u (by simp), hno_y v (by simp), hno_y w (by simp), hxy_e⟩
                · -- G x y = true: x has a neighbor in {u, v, w}, and y has a neighbor in {u, v, w}!
                  have hx_in : G x u = true ∨ G x v = true ∨ G x w = true := by
                    rcases get2 x ⟨y, hxy_e⟩ with ⟨z₁, z₂, hz12, hzx1, hzx2, gxz1, gxz2⟩
                    rcases mem5 u v w x y huv huw hux huy hvw hvx hvy hwx hwy hxy z₁ with h1 | h1 | h1 | h1 | h1
                    · rw [h1] at gxz1; exact Or.inl gxz1
                    · rw [h1] at gxz1; exact Or.inr (Or.inl gxz1)
                    · rw [h1] at gxz1; exact Or.inr (Or.inr gxz1)
                    · exact absurd h1 hzx1
                    · rcases mem5 u v w x y huv huw hux huy hvw hvx hvy hwx hwy hxy z₂ with h2 | h2 | h2 | h2 | h2
                      · rw [h2] at gxz2; exact Or.inl gxz2
                      · rw [h2] at gxz2; exact Or.inr (Or.inl gxz2)
                      · rw [h2] at gxz2; exact Or.inr (Or.inr gxz2)
                      · exact absurd h2 hzx2
                      · exact absurd (h1.trans h2.symm) hz12
                  have hy_in : G y u = true ∨ G y v = true ∨ G y w = true := by
                    rcases get2 y ⟨x, by rw [hsym]; exact hxy_e⟩ with ⟨z₁, z₂, hz12, hzy1, hzy2, gyz1, gyz2⟩
                    rcases mem5 u v w x y huv huw hux huy hvw hvx hvy hwx hwy hxy z₁ with h1 | h1 | h1 | h1 | h1
                    · rw [h1] at gyz1; exact Or.inl gyz1
                    · rw [h1] at gyz1; exact Or.inr (Or.inl gyz1)
                    · rw [h1] at gyz1; exact Or.inr (Or.inr gyz1)
                    · rcases mem5 u v w x y huv huw hux huy hvw hvx hvy hwx hwy hxy z₂ with h2 | h2 | h2 | h2 | h2
                      · rw [h2] at gyz2; exact Or.inl gyz2
                      · rw [h2] at gyz2; exact Or.inr (Or.inl gyz2)
                      · rw [h2] at gyz2; exact Or.inr (Or.inr gyz2)
                      · exact absurd (h1.trans h2.symm) hz12
                      · exact absurd h2 hzy2
                    · exact absurd h1 hzy1
                  rcases hx_in with h1 | h2 | h3 <;> rcases hy_in with h4 | h5 | h6
                  · right; left; exact ⟨u, v, w, x, y, huv, huw, hux, huy, hvw, hvx, hvy, hwx, hwy, hxy, guv, gvw, gwu, by rw [hsym]; exact h1, hxy_e, h4⟩
                  · left; exact ⟨u, x, y, v, hux, huy, huv, hxy, hvx.symm, hvy.symm, by rw [hsym]; exact h1, hxy_e, h5, by rw [hsym]; exact guv⟩
                  · left; exact ⟨u, x, y, w, hux, huy, huw, hxy, hwx.symm, hwy.symm, by rw [hsym]; exact h1, hxy_e, h6, gwu⟩
                  · left; exact ⟨v, x, y, u, hvx, hvy, Ne.symm huv, hxy, hux.symm, huy.symm, by rw [hsym]; exact h2, hxy_e, h4, guv⟩
                  · right; left; exact ⟨v, u, w, x, y, Ne.symm huv, hvw, hvx, hvy, huw, hux, huy, hwx, hwy, hxy, by rw [hsym]; exact guv, by rw [hsym]; exact gwu, by rw [hsym]; exact gvw, by rw [hsym]; exact h2, hxy_e, h5⟩
                  · left; exact ⟨v, x, y, w, hvx, hvy, hvw, hxy, hwx.symm, hwy.symm, by rw [hsym]; exact h2, hxy_e, h6, by rw [hsym]; exact gvw⟩
                  · left; exact ⟨w, x, y, u, hwx, hwy, Ne.symm huw, hxy, hux.symm, huy.symm, by rw [hsym]; exact h3, hxy_e, h4, by rw [hsym]; exact gwu⟩
                  · left; exact ⟨w, x, y, v, hwx, hwy, Ne.symm hvw, hxy, hvx.symm, hvy.symm, by rw [hsym]; exact h3, hxy_e, h5, gvw⟩
                  · right; left; exact ⟨w, u, v, x, y, Ne.symm huw, Ne.symm hvw, hwx, hwy, huv, hux, huy, hvx, hvy, hxy, gwu, guv, gvw, by rw [hsym]; exact h3, hxy_e, h6⟩
  · have hnotri : ∀ u v w : Fin 5, u ≠ v → u ≠ w → v ≠ w → G u v = true → G v w = true → G w u = false := by
      intro u v w h1 h2 h3 g1 g2
      cases g3 : G w u
      · rfl
      · exact absurd ⟨u, v, w, h1, h2, h3, g1, g2, g3⟩ htri
    have gbc_f : G b c = false := by
      exact hnotri c a₀ b (Ne.symm hac) (Ne.symm hbc) hab (by rw [hsym]; exact gac) gab
    rcases get2 b ⟨a₀, by rw [hsym]; exact gab⟩ with ⟨b1, b2, hb12, hb1b, hb2b, gb1, gb2⟩
    have hb_de : G b d = true ∨ G b e = true := by
      rcases mem5 a₀ b c d e hab hac had hae hbc hbd hbe hcd hce hde b1 with h1 | h1 | h1 | h1 | h1
      · rcases mem5 a₀ b c d e hab hac had hae hbc hbd hbe hcd hce hde b2 with h2 | h2 | h2 | h2 | h2
        · exact absurd (h1.trans h2.symm) hb12
        · exact absurd h2 hb2b
        · rw [h2, gbc_f] at gb2; cases gb2
        · rw [h2] at gb2; exact Or.inl gb2
        · rw [h2] at gb2; exact Or.inr gb2
      · exact absurd h1 hb1b
      · rw [h1, gbc_f] at gb1; cases gb1
      · rw [h1] at gb1; exact Or.inl gb1
      · rw [h1] at gb1; exact Or.inr gb1
    have htf_step : ∀ p q : Fin 5,
        a₀ ≠ p → a₀ ≠ q → b ≠ p → b ≠ q → c ≠ p → c ≠ q → p ≠ q → G b p = true →
        (∃ a₁ b₁ c₁ d₁ : Fin 5, a₁ ≠ b₁ ∧ a₁ ≠ c₁ ∧ a₁ ≠ d₁ ∧ b₁ ≠ c₁ ∧ b₁ ≠ d₁ ∧ c₁ ≠ d₁ ∧
          G a₁ b₁ = true ∧ G b₁ c₁ = true ∧ G c₁ d₁ = true ∧ G d₁ a₁ = true) ∨
        (∃ a₁ b₁ c₁ d₁ e₁ : Fin 5, a₁ ≠ b₁ ∧ a₁ ≠ c₁ ∧ a₁ ≠ d₁ ∧ a₁ ≠ e₁ ∧ b₁ ≠ c₁ ∧ b₁ ≠ d₁ ∧ b₁ ≠ e₁ ∧
          c₁ ≠ d₁ ∧ c₁ ≠ e₁ ∧ d₁ ≠ e₁ ∧
          G a₁ b₁ = true ∧ G b₁ c₁ = true ∧ G c₁ d₁ = true ∧ G d₁ e₁ = true ∧ G e₁ a₁ = true ∧
          G a₁ c₁ = false ∧ G c₁ e₁ = false ∧ G e₁ b₁ = false ∧ G b₁ d₁ = false ∧ G d₁ a₁ = false) := by
      intro p q hap haq hbp hbq hcp hcq hpq gbp
      have gap_f : G a₀ p = false := by
        rw [hsym]; exact hnotri a₀ b p hab hap hbp gab gbp
      rcases get2 p ⟨b, by rw [hsym]; exact gbp⟩ with ⟨p1, p2, hp12, hp1p, hp2p, gp1, gp2⟩
      have hp_cq : G p c = true ∨ G p q = true := by
        rcases mem5 a₀ b c p q hab hac hap haq hbc hbp hbq hcp hcq hpq p1 with h1 | h1 | h1 | h1 | h1
        · rw [h1, hsym, gap_f] at gp1; cases gp1
        · rcases mem5 a₀ b c p q hab hac hap haq hbc hbp hbq hcp hcq hpq p2 with h2 | h2 | h2 | h2 | h2
          · rw [h2, hsym, gap_f] at gp2; cases gp2
          · exact absurd (h1.trans h2.symm) hp12
          · rw [h2] at gp2; exact Or.inl gp2
          · exact absurd h2 hp2p
          · rw [h2] at gp2; exact Or.inr gp2
        · rw [h1] at gp1; exact Or.inl gp1
        · exact absurd h1 hp1p
        · rw [h1] at gp1; exact Or.inr gp1
      cases hpc : G p c
      · have gpq : G p q = true := by
          rcases hp_cq with h | h
          · rw [hpc] at h; cases h
          · exact h
        have gbq_f : G b q = false := by
          rw [hsym]; exact hnotri b p q hbp hbq hpq gbp gpq
        rcases get2 q ⟨p, by rw [hsym]; exact gpq⟩ with ⟨q1, q2, hq12, hq1q, hq2q, gq1, gq2⟩
        have hq_ac : G q a₀ = true ∨ G q c = true := by
          rcases mem5 a₀ b c p q hab hac hap haq hbc hbp hbq hcp hcq hpq q1 with h1 | h1 | h1 | h1 | h1
          · rw [h1] at gq1; exact Or.inl gq1
          · rw [h1, hsym, gbq_f] at gq1; cases gq1
          · rw [h1] at gq1; exact Or.inr gq1
          · rcases mem5 a₀ b c p q hab hac hap haq hbc hbp hbq hcp hcq hpq q2 with h2 | h2 | h2 | h2 | h2
            · rw [h2] at gq2; exact Or.inl gq2
            · rw [h2, hsym, gbq_f] at gq2; cases gq2
            · rw [h2] at gq2; exact Or.inr gq2
            · exact absurd (h1.trans h2.symm) hq12
            · exact absurd h2 hq2q
          · exact absurd h1 hq1q
        cases hqa : G q a₀
        · have gqc : G q c = true := by
            rcases hq_ac with h | h
            · rw [hqa] at h; cases h
            · exact h
          right
          refine ⟨a₀, b, p, q, c, hab, hap, haq, hac, hbp, hbq, hbc, hpq, Ne.symm hcp, Ne.symm hcq,
            gab, gbp, gpq, gqc, by rw [hsym]; exact gac,
            gap_f, hpc, by rw [hsym]; exact gbc_f, gbq_f, hqa⟩
        · left
          exact ⟨a₀, b, p, q, hab, hap, haq, hbp, hbq, hpq, gab, gbp, gpq, hqa⟩
      · left
        exact ⟨a₀, b, p, c, hab, hap, hac, hbp, hbc, Ne.symm hcp, gab, gbp, hpc, by rw [hsym]; exact gac⟩
    rcases hb_de with gbd | gbe
    · rcases htf_step d e had hae hbd hbe hcd hce hde gbd with h4 | h5
      · exact Or.inl h4
      · exact Or.inr (Or.inr (Or.inr h5))
    · rcases htf_step e d hae had hbe hbd hce hcd (Ne.symm hde) gbe with h4 | h5
      · exact Or.inl h4
      · exact Or.inr (Or.inr (Or.inr h5))

/-- Any fractional point of `SEP(5)` admits a nonzero zero-degree-change direction `d`
supported strictly on its fractional edges (via a 4-cycle or bowtie, ruling out `C_3` and `C_5`
by exact parity obstructions). -/
lemma fin5_exists_alternating_dir (x : Fin 5 → Fin 5 → ℚ) (hx : IsHKFeasible x)
    (hfrac : ∃ u v : Fin 5, 0 < x u v ∧ x u v < 1) :
    ∃ d : Fin 5 → Fin 5 → ℚ,
      (∀ u v, d u v = d v u) ∧ (∀ u, d u u = 0) ∧ (∀ u, ∑ v : Fin 5, d u v = 0) ∧
      (∀ u v, d u v ≠ 0 → 0 < x u v ∧ x u v < 1) ∧ (∃ u v, d u v ≠ 0) := by
  let G : Fin 5 → Fin 5 → Bool := fun u v => decide (0 < x u v ∧ x u v < 1)
  have hGsym : ∀ u v, G u v = G v u := fun u v => by simp [G, hx.symm u v]
  have hGirr : ∀ u, G u u = false := fun u => by simp [G, hx.diag_zero u]
  have hGne : ∃ u v, G u v = true := by
    rcases hfrac with ⟨u, v, h1, h2⟩; exact ⟨u, v, by simp [G, h1, h2]⟩
  have hGint : ∀ u v, G u v = false → x u v = 0 ∨ x u v = 1 := by
    intro u v hf
    simp only [G, decide_eq_false_iff_not, not_and, not_lt] at hf
    have hnn := hx.nonneg u v; have hle := hx.le_one u v
    by_cases h0 : x u v = 0
    · exact Or.inl h0
    · exact Or.inr (le_antisymm hle (hf (lt_of_le_of_ne hnn (Ne.symm h0))))
  -- Every vertex with a fractional edge must have at least 2 fractional edges
  have hGdeg : ∀ u, (∃ v, G u v = true) → 2 ≤ (Finset.univ.filter fun v => G u v = true).card := by
    intro u ⟨v₀, hv₀⟩
    by_contra hlt
    have hcard1 : (Finset.univ.filter fun v => G u v = true).card = 1 := by
      have hpos : 1 ≤ (Finset.univ.filter fun v => G u v = true).card :=
        Finset.card_pos.mpr ⟨v₀, by simp [hv₀]⟩
      omega
    rcases Finset.card_eq_one.mp hcard1 with ⟨w, hw⟩
    have hw_frac : 0 < x u w ∧ x u w < 1 := by
      have : w ∈ Finset.univ.filter (fun v => G u v = true) := by rw [hw]; simp
      simpa [G] using this
    have hother_int : ∀ v : Fin 5, v ≠ w → x u v = 0 ∨ x u v = 1 := by
      intro v hvw
      apply hGint u v
      by_contra ht
      have : v ∈ Finset.univ.filter (fun v => G u v = true) := by
        simp [Bool.eq_true_of_not_eq_false ht]
      rw [hw] at this; exact hvw (Finset.mem_singleton.mp this)
    -- Sum of the 4 other edges is an integer in {0, 1, 2, 3, 4}, contradicting 0 < x u w < 1 and sum = 2!
    have hsum_int : ∃ k : ℕ, ∑ v ∈ Finset.univ.erase w, x u v = (k : ℚ) := by
      have : ∀ s : Finset (Fin 5), (∀ v ∈ s, x u v = 0 ∨ x u v = 1) →
          ∃ k : ℕ, ∑ v ∈ s, x u v = (k : ℚ) := by
        intro s
        induction s using Finset.cons_induction with
        | empty => intro _; exact ⟨0, by simp⟩
        | cons a s' ha ih =>
          intro hall
          rcases ih (fun v hv => hall v (Finset.mem_cons_of_mem hv)) with ⟨k, hk⟩
          rw [Finset.sum_cons, hk]
          rcases hall a (Finset.mem_cons_self a s') with h0 | h1
          · exact ⟨k, by rw [h0, zero_add]⟩
          · exact ⟨k + 1, by rw [h1]; push_cast; ring⟩
      exact this (Finset.univ.erase w) fun v hv => hother_int v (Finset.ne_of_mem_erase hv)
    rcases hsum_int with ⟨k, hk⟩
    have htot := hx.deg_two u
    rw [← Finset.add_sum_erase Finset.univ (fun v => x u v) (Finset.mem_univ w), hk] at htot
    -- `x u w + k = 2` with `0 < x u w < 1` and `k : ℕ` is impossible!
    have hk_lt2 : (k : ℚ) < 2 := by linarith
    have hk_gt1 : (1 : ℚ) < (k : ℚ) := by linarith
    have hk1 : k < 2 := by exact_mod_cast hk_lt2
    have hk2 : 1 < k := by exact_mod_cast hk_gt1
    omega
  -- Helper: symmetric indicator of an undirected edge `{p, q}` on `Fin 5`
  let edgeInd : Fin 5 → Fin 5 → Fin 5 → Fin 5 → ℚ := fun p q u v =>
    if (u = p ∧ v = q) ∨ (u = q ∧ v = p) then 1 else 0
  have edgeInd_symm : ∀ p q u v, edgeInd p q u v = edgeInd p q v u := fun p q u v => by
    dsimp [edgeInd]
    have hiff : ((u = p ∧ v = q) ∨ (u = q ∧ v = p)) ↔ ((v = p ∧ u = q) ∨ (v = q ∧ u = p)) :=
      ⟨fun h => h.symm.imp And.symm And.symm, fun h => h.symm.imp And.symm And.symm⟩
    simp [hiff]
  have edgeInd_diag : ∀ {p q : Fin 5}, p ≠ q → ∀ u, edgeInd p q u u = 0 := fun hpq u => by
    dsimp [edgeInd]; split_ifs with h
    · exfalso; rcases h with ⟨h1, h2⟩ | ⟨h1, h2⟩
      · exact hpq (h1.symm.trans h2)
      · exact hpq (h2.symm.trans h1)
    · rfl
  have edgeInd_sum : ∀ {p q : Fin 5}, p ≠ q → ∀ u,
      ∑ v : Fin 5, edgeInd p q u v = (if u = p then (1 : ℚ) else 0) + (if u = q then 1 else 0) := by
    intro p q hpq u
    have hpt : ∀ v : Fin 5, edgeInd p q u v =
        (if u = p then (if v = q then (1 : ℚ) else 0) else 0) +
        (if u = q then (if v = p then (1 : ℚ) else 0) else 0) := fun v => by
      dsimp [edgeInd]
      by_cases hup : u = p
      · subst hup; by_cases hvq : v = q
        · subst hvq; simp [hpq]
        · simp [hpq, hvq]
      · by_cases huq : u = q
        · subst huq; by_cases hvp : v = p
          · subst hvp; simp [hpq, Ne.symm hpq]
          · simp [hpq, Ne.symm hpq, hvp]
        · simp [hup, huq]
    simp_rw [hpt, Finset.sum_add_distrib]
    by_cases hup : u = p
    · subst hup; simp [hpq]
    · by_cases huq : u = q
      · subst huq; simp [hpq, Ne.symm hpq]
      · simp [hup, huq]
  have edgeInd_ne_zero : ∀ {p q u v : Fin 5}, edgeInd p q u v ≠ 0 →
      (u = p ∧ v = q) ∨ (u = q ∧ v = p) := fun h => by
    dsimp [edgeInd] at h; split_ifs at h with h'
    · exact h'
    · exact absurd rfl h
  have edgeInd_self : ∀ p q : Fin 5, edgeInd p q p q = 1 := fun p q => by simp [edgeInd]
  have edgeInd_zero_of_ne : ∀ {p q u v : Fin 5}, ¬((u = p ∧ v = q) ∨ (u = q ∧ v = p)) →
      edgeInd p q u v = 0 := fun h => by simp [edgeInd, h]
  -- Apply the finite graph structure theorem on `Fin 5`
  rcases fin5_graph_structure G hGsym hGirr hGne hGdeg with h4 | hbow | hc3 | hc5
  · -- Case 1: 4-cycle `a - b - c - e - a`
    rcases h4 with ⟨a, b, c, e, hab, hac, hae, hbc, hbe, hce, gab, gbc, gce, gea⟩
    let d : Fin 5 → Fin 5 → ℚ := fun u v =>
      edgeInd a b u v + edgeInd c e u v - edgeInd b c u v - edgeInd e a u v
    refine ⟨d, ?_, ?_, ?_, ?_, ⟨a, b, ?_⟩⟩
    · intro u v; dsimp [d]
      rw [edgeInd_symm a b, edgeInd_symm c e, edgeInd_symm b c, edgeInd_symm e a]
    · intro u; dsimp [d]
      rw [edgeInd_diag hab, edgeInd_diag hce, edgeInd_diag hbc, edgeInd_diag (Ne.symm hae)]; ring
    · intro u; dsimp [d]
      simp only [Finset.sum_sub_distrib, Finset.sum_add_distrib,
        edgeInd_sum hab, edgeInd_sum hce, edgeInd_sum hbc, edgeInd_sum (Ne.symm hae)]
      ring
    · intro u v hne
      dsimp [d] at hne
      have hor : edgeInd a b u v ≠ 0 ∨ edgeInd c e u v ≠ 0 ∨ edgeInd b c u v ≠ 0 ∨ edgeInd e a u v ≠ 0 := by
        by_cases h1 : edgeInd a b u v = 0
        · by_cases h2 : edgeInd c e u v = 0
          · by_cases h3 : edgeInd b c u v = 0
            · by_cases h4 : edgeInd e a u v = 0
              · exfalso; apply hne; rw [h1, h2, h3, h4]; ring
              · exact Or.inr (Or.inr (Or.inr h4))
            · exact Or.inr (Or.inr (Or.inl h3))
          · exact Or.inr (Or.inl h2)
        · exact Or.inl h1
      rcases hor with h1 | h2 | h3 | h4
      · rcases edgeInd_ne_zero h1 with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩
        · simpa [G] using gab
        · rw [hGsym] at gab; simpa [G] using gab
      · rcases edgeInd_ne_zero h2 with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩
        · simpa [G] using gce
        · rw [hGsym] at gce; simpa [G] using gce
      · rcases edgeInd_ne_zero h3 with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩
        · simpa [G] using gbc
        · rw [hGsym] at gbc; simpa [G] using gbc
      · rcases edgeInd_ne_zero h4 with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩
        · simpa [G] using gea
        · rw [hGsym] at gea; simpa [G] using gea
    · dsimp [d]
      rw [edgeInd_self a b,
          edgeInd_zero_of_ne (by rintro (⟨h, _⟩ | ⟨h, _⟩); exact hac h; exact hae h),
          edgeInd_zero_of_ne (by rintro (⟨h, _⟩ | ⟨h, _⟩); exact hab h; exact hac h),
          edgeInd_zero_of_ne (by rintro (⟨h, _⟩ | ⟨_, h⟩); exact hae h; exact hbe h)]
      norm_num
  · -- Case 2: Bowtie `{a, b, c}` and `{a, e, f}` sharing `a`
    rcases hbow with ⟨a, b, c, e, f, hab, hac, hae, haf, hbc, hbe, hbf, hce, hcf, hef,
      gab, gbc, gca, gae, gef, gfa⟩
    let d : Fin 5 → Fin 5 → ℚ := fun u v =>
      edgeInd a b u v + edgeInd a c u v + edgeInd e f u v -
      edgeInd b c u v - edgeInd a e u v - edgeInd a f u v
    refine ⟨d, ?_, ?_, ?_, ?_, ⟨a, b, ?_⟩⟩
    · intro u v; dsimp [d]
      rw [edgeInd_symm a b, edgeInd_symm a c, edgeInd_symm e f,
          edgeInd_symm b c, edgeInd_symm a e, edgeInd_symm a f]
    · intro u; dsimp [d]
      rw [edgeInd_diag hab, edgeInd_diag hac, edgeInd_diag hef,
          edgeInd_diag hbc, edgeInd_diag hae, edgeInd_diag haf]; ring
    · intro u; dsimp [d]
      simp only [Finset.sum_sub_distrib, Finset.sum_add_distrib,
        edgeInd_sum hab, edgeInd_sum hac, edgeInd_sum hef,
        edgeInd_sum hbc, edgeInd_sum hae, edgeInd_sum haf]
      ring
    · intro u v hne
      dsimp [d] at hne
      have hor : edgeInd a b u v ≠ 0 ∨ edgeInd a c u v ≠ 0 ∨ edgeInd e f u v ≠ 0 ∨
          edgeInd b c u v ≠ 0 ∨ edgeInd a e u v ≠ 0 ∨ edgeInd a f u v ≠ 0 := by
        by_cases h1 : edgeInd a b u v = 0
        · by_cases h2 : edgeInd a c u v = 0
          · by_cases h3 : edgeInd e f u v = 0
            · by_cases h4 : edgeInd b c u v = 0
              · by_cases h5 : edgeInd a e u v = 0
                · by_cases h6 : edgeInd a f u v = 0
                  · exfalso; apply hne; rw [h1, h2, h3, h4, h5, h6]; ring
                  · exact Or.inr (Or.inr (Or.inr (Or.inr (Or.inr h6))))
                · exact Or.inr (Or.inr (Or.inr (Or.inr (Or.inl h5))))
              · exact Or.inr (Or.inr (Or.inr (Or.inl h4)))
            · exact Or.inr (Or.inr (Or.inl h3))
          · exact Or.inr (Or.inl h2)
        · exact Or.inl h1
      rcases hor with h1 | h2 | h3 | h4 | h5 | h6
      · rcases edgeInd_ne_zero h1 with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩
        · simpa [G] using gab
        · rw [hGsym] at gab; simpa [G] using gab
      · rcases edgeInd_ne_zero h2 with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩
        · rw [hGsym] at gca; simpa [G] using gca
        · simpa [G] using gca
      · rcases edgeInd_ne_zero h3 with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩
        · simpa [G] using gef
        · rw [hGsym] at gef; simpa [G] using gef
      · rcases edgeInd_ne_zero h4 with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩
        · simpa [G] using gbc
        · rw [hGsym] at gbc; simpa [G] using gbc
      · rcases edgeInd_ne_zero h5 with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩
        · simpa [G] using gae
        · rw [hGsym] at gae; simpa [G] using gae
      · rcases edgeInd_ne_zero h6 with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩
        · rw [hGsym] at gfa; simpa [G] using gfa
        · simpa [G] using gfa
    · dsimp [d]
      rw [edgeInd_self a b,
          edgeInd_zero_of_ne (by rintro (⟨_, h⟩ | ⟨h, _⟩); exact hbc h; exact hac h),
          edgeInd_zero_of_ne (by rintro (⟨h, _⟩ | ⟨h, _⟩); exact hae h; exact haf h),
          edgeInd_zero_of_ne (by rintro (⟨h, _⟩ | ⟨h, _⟩); exact hab h; exact hac h),
          edgeInd_zero_of_ne (by rintro (⟨_, h⟩ | ⟨h, _⟩); exact hbe h; exact hae h),
          edgeInd_zero_of_ne (by rintro (⟨_, h⟩ | ⟨h, _⟩); exact hbf h; exact haf h)]
      norm_num
  · -- Case 3: Isolated triangle `C_3` — exact parity contradiction `3 = 4 - 2 * x d e`!
    exfalso
    rcases hc3 with ⟨a, b, c, e, f, hab, hac, hae, haf, hbc, hbe, hbf, hce, hcf, hef,
      gab, gbc, gca, gea, geb, gec, gfa, gfb, gfc, gef⟩
    let S5 : Finset (Fin 5) := {a, b, c, e, f}
    have hS5 : S5 = Finset.univ := Finset.eq_univ_of_card S5 (by
      simp [S5, Finset.card_insert_of_not_mem, hab, hac, hae, haf, hbc, hbe, hbf, hce, hcf, hef])
    have hdeg_exp : ∀ u : Fin 5, x u a + x u b + x u c + x u e + x u f = 2 := fun u => by
      have h := hx.deg_two u
      rw [← hS5] at h
      simp only [S5, Finset.sum_insert, Finset.mem_insert, Finset.mem_singleton, Finset.sum_singleton,
        hab, hac, hae, haf, hbc, hbe, hbf, hce, hcf, hef, or_self, not_false_eq_true] at h
      linarith
    have ha := hdeg_exp a; rw [hx.diag_zero a] at ha
    have hb := hdeg_exp b; rw [hx.diag_zero b] at hb
    have hc' := hdeg_exp c; rw [hx.diag_zero c] at hc'
    have he := hdeg_exp e; rw [hx.diag_zero e] at he
    have hf := hdeg_exp f; rw [hx.diag_zero f] at hf
    have fab : 0 < x a b ∧ x a b < 1 := by simpa [G] using gab
    have fbc : 0 < x b c ∧ x b c < 1 := by simpa [G] using gbc
    have fca : 0 < x c a ∧ x c a < 1 := by simpa [G] using gca
    have iea := hGint e a gea; have ieb := hGint e b geb; have iec := hGint e c gec
    have ifa := hGint f a gfa; have ifb := hGint f b gfb; have ifc := hGint f c gfc
    have ief := hGint e f gef
    rw [hx.symm a e] at ha; rw [hx.symm a f] at ha; rw [hx.symm a c] at ha
    rw [hx.symm b a] at hb; rw [hx.symm b e] at hb; rw [hx.symm b f] at hb
    rw [hx.symm c b] at hc'; rw [hx.symm c e] at hc'; rw [hx.symm c f] at hc'
    rw [hx.symm f e] at hf
    -- At each of a, b, c: `x e u + x f u` lies in `(0, 2)` and both terms are in `{0, 1}`, so sum = 1!
    have sa : x e a + x f a = 1 := by rcases iea with h1 | h1 <;> rcases ifa with h2 | h2 <;> linarith
    have sb : x e b + x f b = 1 := by rcases ieb with h1 | h1 <;> rcases ifb with h2 | h2 <;> linarith
    have sc : x e c + x f c = 1 := by rcases iec with h1 | h1 <;> rcases ifc with h2 | h2 <;> linarith
    -- Summing gives `3 = 4 - 2 * x e f`, impossible for `x e f ∈ {0, 1}`!
    rcases ief with h1 | h1 <;> linarith
  · -- Case 4: Induced 5-cycle `C_5` — exact parity contradiction `2 * (chord_sum) = 5`!
    exfalso
    rcases hc5 with ⟨a, b, c, e, f, hab, hac, hae, haf, hbc, hbe, hbf, hce, hcf, hef,
      gab, gbc, gce, gef, gfa, gac, gcf, gfb, gbe, gea⟩
    let S5 : Finset (Fin 5) := {a, b, c, e, f}
    have hS5 : S5 = Finset.univ := Finset.eq_univ_of_card S5 (by
      simp [S5, Finset.card_insert_of_not_mem, hab, hac, hae, haf, hbc, hbe, hbf, hce, hcf, hef])
    have hdeg_exp : ∀ u : Fin 5, x u a + x u b + x u c + x u e + x u f = 2 := fun u => by
      have h := hx.deg_two u
      rw [← hS5] at h
      simp only [S5, Finset.sum_insert, Finset.mem_insert, Finset.mem_singleton, Finset.sum_singleton,
        hab, hac, hae, haf, hbc, hbe, hbf, hce, hcf, hef, or_self, not_false_eq_true] at h
      linarith
    have ha := hdeg_exp a; rw [hx.diag_zero a] at ha
    have hb := hdeg_exp b; rw [hx.diag_zero b] at hb
    have hc' := hdeg_exp c; rw [hx.diag_zero c] at hc'
    have he := hdeg_exp e; rw [hx.diag_zero e] at he
    have hf := hdeg_exp f; rw [hx.diag_zero f] at hf
    have fab : 0 < x a b ∧ x a b < 1 := by simpa [G] using gab
    have fbc : 0 < x b c ∧ x b c < 1 := by simpa [G] using gbc
    have fce : 0 < x c e ∧ x c e < 1 := by simpa [G] using gce
    have fef : 0 < x e f ∧ x e f < 1 := by simpa [G] using gef
    have ffa : 0 < x f a ∧ x f a < 1 := by simpa [G] using gfa
    have iac := hGint a c gac; have icf := hGint c f gcf; have ifb := hGint f b gfb
    have ibe := hGint b e gbe; have iea := hGint e a gea
    rw [hx.symm a e, hx.symm a f] at ha
    rw [hx.symm b a, hx.symm b f] at hb
    rw [hx.symm c a, hx.symm c b] at hc'
    rw [hx.symm e b, hx.symm e c] at he
    rw [hx.symm f c, hx.symm f e] at hf
    have sa : x a c + x e a = 1 := by rcases iac with h1 | h1 <;> rcases iea with h2 | h2 <;> linarith
    have sb : x b e + x f b = 1 := by rcases ibe with h1 | h1 <;> rcases ifb with h2 | h2 <;> linarith
    have sc : x a c + x c f = 1 := by rcases iac with h1 | h1 <;> rcases icf with h2 | h2 <;> linarith
    have se : x e a + x b e = 1 := by rcases iea with h1 | h1 <;> rcases ibe with h2 | h2 <;> linarith
    have sf : x f b + x c f = 1 := by rcases ifb with h1 | h1 <;> rcases icf with h2 | h2 <;> linarith
    -- `2 * (x a c + x c f + x f b + x b e + x e a) = 5`, impossible with all 5 in `{0, 1}`!
    rcases iac with h1 | h1 <;> rcases icf with h2 | h2 <;> rcases ifb with h3 | h3 <;>
      rcases ibe with h4 | h4 <;> rcases iea with h5 | h5 <;> linarith

/-- **Exact Integrality of `SEP(5)`**:
For EVERY symmetric cost `c` on `Fin 5` and EVERY `x ∈ SEP(5)`, there exists a Hamiltonian
cycle `π : Fin 5 ≃ Fin 5` with `tourCost c π ≤ hkCost c x` (gap `≤ 1`). -/
theorem sep5_exact_integral (c x : Fin 5 → Fin 5 → ℚ)
    (hcsym : ∀ u v, c u v = c v u) (hx : IsHKFeasible x) :
    ∃ π : Fin 5 ≃ Fin 5, tourCost c π ≤ hkCost c x := by
  suffices hind : ∀ m : ℕ, ∀ y : Fin 5 → Fin 5 → ℚ, IsHKFeasible y → fracEdgeCount5 y ≤ m →
      ∃ π : Fin 5 ≃ Fin 5, tourCost c π ≤ hkCost c y from
    hind (fracEdgeCount5 x) x hx le_rfl
  intro m
  induction m with
  | zero =>
    intro y hy h0
    have hint : ∀ u v : Fin 5, y u v = 0 ∨ y u v = 1 := by
      intro u v
      by_cases huv : u = v
      · subst huv; exact Or.inl (hy.diag_zero u)
      · have hno : ¬(0 < y u v ∧ y u v < 1) := by
          intro hfr
          have hcard0 : fracEdgeCount5 y = 0 := Nat.le_zero.mp h0
          rcases lt_or_gt_of_ne huv with hlt | hgt
          · have hmem : (u, v) ∈ Finset.univ.filter (fun p : Fin 5 × Fin 5 => p.1 < p.2 ∧ 0 < y p.1 p.2 ∧ y p.1 p.2 < 1) := by
              simp [hlt, hfr]
            have hpos := Finset.card_pos.mpr ⟨(u, v), hmem⟩
            unfold fracEdgeCount5 at hcard0; omega
          · have hmem : (v, u) ∈ Finset.univ.filter (fun p : Fin 5 × Fin 5 => p.1 < p.2 ∧ 0 < y p.1 p.2 ∧ y p.1 p.2 < 1) := by
              simp [hgt, hy.symm v u, hfr]
            have hpos := Finset.card_pos.mpr ⟨(v, u), hmem⟩
            unfold fracEdgeCount5 at hcard0; omega
        have hnn := hy.nonneg u v; have hle := hy.le_one u v
        by_cases hz : y u v = 0
        · exact Or.inl hz
        · exact Or.inr (le_antisymm hle (not_lt.mp fun hlt => hno ⟨lt_of_le_of_ne hnn (Ne.symm hz), hlt⟩))
    rcases fin5_integral_is_tour c y hcsym hy hint with ⟨π, hπ⟩
    exact ⟨π, le_of_eq hπ⟩
  | succ m ih =>
    intro y hy hle
    by_cases h0 : fracEdgeCount5 y = 0
    · exact ih y hy (by omega)
    · have hne : (Finset.univ.filter fun p : Fin 5 × Fin 5 => p.1 < p.2 ∧ 0 < y p.1 p.2 ∧ y p.1 p.2 < 1).Nonempty :=
        Finset.card_pos.mp (Nat.pos_of_ne_zero h0)
      rcases hne with ⟨⟨u₀, v₀⟩, huv₀⟩
      simp only [Finset.mem_filter, Finset.mem_univ, true_and] at huv₀
      rcases fin5_exists_alternating_dir y hy ⟨u₀, v₀, huv₀.2⟩ with
        ⟨d₀, hdsym0, hddiag0, hddeg0, hdsupp0, ⟨a₀, b₀, hnz0⟩⟩
      -- Orient `d` so that `hkCost c d ≤ 0`
      let s : ℚ := if hkCost c d₀ ≤ 0 then 1 else -1
      let d : Fin 5 → Fin 5 → ℚ := fun u v => s * d₀ u v
      have hdsym : ∀ u v, d u v = d v u := fun u v => by simp [d, hdsym0 u v]
      have hddiag : ∀ u, d u u = 0 := fun u => by simp [d, hddiag0 u]
      have hddeg : ∀ u, ∑ v : Fin 5, d u v = 0 := fun u => by
        simp only [d, ← Finset.mul_sum, hddeg0 u, mul_zero]
      have hdsupp : ∀ u v, d u v ≠ 0 → 0 < y u v ∧ y u v < 1 := fun u v h =>
        hdsupp0 u v (fun hz => h (by simp [d, hz]))
      have hdcost : hkCost c d ≤ 0 := by
        have hsc : hkCost c d = s * hkCost c d₀ := by
          unfold hkCost; simp only [d]
          have : ∀ u : Fin 5, ∑ v : Fin 5, c u v * (s * d₀ u v) = s * ∑ v : Fin 5, c u v * d₀ u v :=
            fun u => by rw [Finset.mul_sum]; refine Finset.sum_congr rfl fun v _ => by ring
          simp_rw [this, ← Finset.mul_sum]; ring
        rw [hsc]
        dsimp [s]; split_ifs with hle0 <;> linarith
      have hs_nz : s ≠ 0 := by dsimp [s]; split_ifs <;> norm_num
      have hdnz : ∃ p : Fin 5 × Fin 5, d p.1 p.2 ≠ 0 := ⟨(a₀, b₀), mul_ne_zero hs_nz hnz0⟩
      -- Compute exact step size `t > 0` to the first `[0, 1]` boundary!
      let active : Finset (Fin 5 × Fin 5) := Finset.univ.filter fun p => d p.1 p.2 ≠ 0
      have hact_ne : active.Nonempty := by
        rcases hdnz with ⟨p, hp⟩; exact ⟨p, by simp [active, hp]⟩
      let stepBound : Fin 5 × Fin 5 → ℚ := fun p =>
        if 0 < d p.1 p.2 then (1 - y p.1 p.2) / d p.1 p.2 else y p.1 p.2 / (-d p.1 p.2)
      have hsb_pos : ∀ p ∈ active, 0 < stepBound p := by
        intro p hp
        simp only [active, Finset.mem_filter, Finset.mem_univ, true_and] at hp
        have hfr := hdsupp p.1 p.2 hp
        dsimp [stepBound]
        split_ifs with hpos
        · exact div_pos (by linarith) hpos
        · exact div_pos hfr.1 (by have : d p.1 p.2 < 0 := lt_of_le_of_ne (not_lt.mp hpos) hp; linarith)
      obtain ⟨p_min, hp_min_mem, hp_min_le⟩ := Finset.exists_min_image active stepBound hact_ne
      let t : ℚ := stepBound p_min
      have ht_pos : 0 < t := hsb_pos p_min hp_min_mem
      let y' : Fin 5 → Fin 5 → ℚ := fun u v => y u v + t * d u v
      have hy'_feas : IsHKFeasible y' := by
        apply fin5_isHKFeasible_of_deg_two
        · intro u v; simp [y', hy.symm u v, hdsym u v]
        · intro u; simp [y', hy.diag_zero u, hddiag u]
        · intro u v
          dsimp [y']
          by_cases hd0' : d u v = 0
          · rw [hd0', mul_zero, add_zero]; exact hy.nonneg u v
          · by_cases hpos : 0 < d u v
            · nlinarith [hy.nonneg u v]
            · have hneg : d u v < 0 := lt_of_le_of_ne (not_lt.mp hpos) hd0'
              have hle_t : t ≤ y u v / (-d u v) := by
                have := hp_min_le (u, v) (by simp [active, hd0'])
                simpa [t, stepBound, hpos] using this
              have hmul : t * (-d u v) ≤ y u v := (le_div_iff₀ (by linarith)).mp hle_t
              linarith
        · intro u v
          dsimp [y']
          by_cases hd0' : d u v = 0
          · rw [hd0', mul_zero, add_zero]; exact hy.le_one u v
          · by_cases hpos : 0 < d u v
            · have hle_t : t ≤ (1 - y u v) / d u v := by
                have := hp_min_le (u, v) (by simp [active, hd0'])
                simpa [t, stepBound, hpos] using this
              have hmul : t * d u v ≤ 1 - y u v := (le_div_iff₀ hpos).mp hle_t
              linarith
            · have hneg : d u v < 0 := lt_of_le_of_ne (not_lt.mp hpos) hd0'
              nlinarith [hy.le_one u v]
        · intro u
          simp only [y', Finset.sum_add_distrib, ← Finset.mul_sum, hy.deg_two u, hddeg u, mul_zero, add_zero]
      -- Fractional edge set strictly shrinks!
      have hsub :
          (Finset.univ.filter fun p : Fin 5 × Fin 5 => p.1 < p.2 ∧ 0 < y' p.1 p.2 ∧ y' p.1 p.2 < 1) ⊂
          (Finset.univ.filter fun p : Fin 5 × Fin 5 => p.1 < p.2 ∧ 0 < y p.1 p.2 ∧ y p.1 p.2 < 1) := by
        rw [Finset.ssubset_iff_subset_ne]
        refine ⟨?_, ?_⟩
        · intro p hp
          simp only [Finset.mem_filter, Finset.mem_univ, true_and] at hp ⊢
          refine ⟨hp.1, ?_⟩
          by_cases hd0' : d p.1 p.2 = 0
          · simpa [y', hd0'] using hp.2
          · exact hdsupp p.1 p.2 hd0'
        · -- `p_min` (ordered as `q` with `q.1 < q.2`) is in the old set but NOT the new set!
          simp only [active, Finset.mem_filter, Finset.mem_univ, true_and] at hp_min_mem
          have hne_p : p_min.1 ≠ p_min.2 := fun heq => hp_min_mem (by rw [heq, hddiag])
          let q : Fin 5 × Fin 5 := if p_min.1 < p_min.2 then p_min else (p_min.2, p_min.1)
          have hq_lt : q.1 < q.2 := by
            dsimp [q]; split_ifs with hlt
            · exact hlt
            · exact lt_of_le_of_ne (not_lt.mp hlt) (Ne.symm hne_p)
          have hq_old : 0 < y q.1 q.2 ∧ y q.1 q.2 < 1 := by
            have := hdsupp p_min.1 p_min.2 hp_min_mem
            dsimp [q]; split_ifs
            · exact this
            · simpa [hy.symm p_min.2 p_min.1] using this
          have hq_new : y' q.1 q.2 = 0 ∨ y' q.1 q.2 = 1 := by
            have hy_eq : y' q.1 q.2 = y' p_min.1 p_min.2 := by
              dsimp [q]; split_ifs
              · rfl
              · exact hy'_feas.symm p_min.2 p_min.1
            rw [hy_eq]
            dsimp [y', t, stepBound]
            split_ifs with hpos
            · right; have hne0 : d p_min.1 p_min.2 ≠ 0 := ne_of_gt hpos; field_simp
            · left; have hne0 : -d p_min.1 p_min.2 ≠ 0 := by
                intro h; apply hp_min_mem; linarith
              field_simp
          intro heq
          have hmem_old : q ∈ Finset.univ.filter (fun p : Fin 5 × Fin 5 => p.1 < p.2 ∧ 0 < y p.1 p.2 ∧ y p.1 p.2 < 1) := by
            simp [hq_lt, hq_old]
          rw [← heq] at hmem_old
          simp only [Finset.mem_filter, Finset.mem_univ, true_and] at hmem_old
          rcases hq_new with h0' | h1' <;> linarith [hmem_old.2.1, hmem_old.2.2]
      have hcard_lt : fracEdgeCount5 y' < fracEdgeCount5 y := Finset.card_lt_card hsub
      have hcost_le : hkCost c y' ≤ hkCost c y := by
        have hlin : hkCost c y' = hkCost c y + t * hkCost c d := by
          unfold hkCost; dsimp [y']
          have h1 : ∀ u : Fin 5, ∑ v : Fin 5, c u v * (y u v + t * d u v) =
              (∑ v : Fin 5, c u v * y u v) + t * (∑ v : Fin 5, c u v * d u v) := fun u => by
            rw [Finset.mul_sum, ← Finset.sum_add_distrib]
            refine Finset.sum_congr rfl fun v _ => by ring
          simp_rw [h1, Finset.sum_add_distrib, ← Finset.mul_sum]; ring
        rw [hlin]
        nlinarith
      rcases ih y' hy'_feas (by omega) with ⟨π, hπ⟩
      exact ⟨π, le_trans hπ hcost_le⟩

/-- Integer-scaled Boyd–Carr prism (`2 * xPrism6`), enabling instant `ℕ` kernel checks. -/
def xPrism6Nat (u v : Fin 6) : ℕ :=
  if (u = 0 ∧ v = 3) ∨ (u = 3 ∧ v = 0) ∨
     (u = 1 ∧ v = 4) ∨ (u = 4 ∧ v = 1) ∨
     (u = 2 ∧ v = 5) ∨ (u = 5 ∧ v = 2) then 2
  else if (u.val < 3 ∧ v.val < 3 ∧ u ≠ v) ∨ (3 ≤ u.val ∧ 3 ≤ v.val ∧ u ≠ v) then 1
  else 0

/-- **Boyd–Carr `n = 6` Half-Integral Prism Point** (`1` on spokes, `1/2` on the two triangles). -/
def xPrism6 (u v : Fin 6) : ℚ := (xPrism6Nat u v : ℚ) / 2

theorem xPrism6_isHKFeasible : IsHKFeasible xPrism6 where
  symm u v := by
    have h : xPrism6Nat u v = xPrism6Nat v u := by revert u v; decide
    simp [xPrism6, h]
  diag_zero u := by
    have h : xPrism6Nat u u = 0 := by revert u; decide
    simp [xPrism6, h]
  nonneg u v := by unfold xPrism6; positivity
  le_one u v := by
    have h : xPrism6Nat u v ≤ 2 := by revert u v; decide
    have hq : (xPrism6Nat u v : ℚ) ≤ 2 := by exact_mod_cast h
    unfold xPrism6; linarith
  deg_two u := by
    have h : ∑ v : Fin 6, xPrism6Nat u v = 4 := by revert u; decide
    have hq : (∑ v : Fin 6, (xPrism6Nat u v : ℚ)) = 4 := by exact_mod_cast h
    unfold xPrism6
    rw [← Finset.sum_div, hq]; norm_num
  subtour S hne hprop := by
    have h : 4 ≤ ∑ u ∈ S, ∑ v ∈ Sᶜ, xPrism6Nat u v := by
      revert S hne hprop; decide
    have hq : (4 : ℚ) ≤ ∑ u ∈ S, ∑ v ∈ Sᶜ, (xPrism6Nat u v : ℚ) := by exact_mod_cast h
    unfold cutWeight xPrism6
    simp_rw [← Finset.sum_div]
    linarith

def tour6Of (f g : Fin 6 → Fin 6) (h1 : ∀ i, g (f i) = i) (h2 : ∀ i, f (g i) = i) :
    Fin 6 ≃ Fin 6 :=
  ⟨f, g, h1, h2⟩

-- The 3 two-spoke Hamiltonian cycles on the Boyd-Carr prism:
def prismTour2_0 : Fin 6 ≃ Fin 6 :=
  tour6Of
    (fun | 0 => 0 | 1 => 3 | 2 => 5 | 3 => 4 | 4 => 1 | 5 => 2)
    (fun | 0 => 0 | 1 => 4 | 2 => 5 | 3 => 1 | 4 => 3 | 5 => 2)
    (by decide) (by decide)
def prismTour2_1 : Fin 6 ≃ Fin 6 :=
  tour6Of
    (fun | 0 => 1 | 1 => 4 | 2 => 3 | 3 => 5 | 4 => 2 | 5 => 0)
    (fun | 0 => 5 | 1 => 0 | 2 => 4 | 3 => 2 | 4 => 1 | 5 => 3)
    (by decide) (by decide)
def prismTour2_2 : Fin 6 ≃ Fin 6 :=
  tour6Of
    (fun | 0 => 2 | 1 => 5 | 2 => 4 | 3 => 3 | 4 => 0 | 5 => 1)
    (fun | 0 => 4 | 1 => 5 | 2 => 0 | 3 => 3 | 4 => 2 | 5 => 1)
    (by decide) (by decide)

-- The 6 three-spoke Hamiltonian cycles on the Boyd-Carr prism:
def prismTour3_0 : Fin 6 ≃ Fin 6 :=
  tour6Of
    (fun | 0 => 0 | 1 => 3 | 2 => 4 | 3 => 1 | 4 => 2 | 5 => 5)
    (fun | 0 => 0 | 1 => 3 | 2 => 4 | 3 => 1 | 4 => 2 | 5 => 5)
    (by decide) (by decide)
def prismTour3_1 : Fin 6 ≃ Fin 6 :=
  tour6Of
    (fun | 0 => 0 | 1 => 3 | 2 => 5 | 3 => 2 | 4 => 1 | 5 => 4)
    (fun | 0 => 0 | 1 => 4 | 2 => 3 | 3 => 1 | 4 => 5 | 5 => 2)
    (by decide) (by decide)
def prismTour3_2 : Fin 6 ≃ Fin 6 :=
  tour6Of
    (fun | 0 => 1 | 1 => 4 | 2 => 3 | 3 => 0 | 4 => 2 | 5 => 5)
    (fun | 0 => 3 | 1 => 0 | 2 => 4 | 3 => 2 | 4 => 1 | 5 => 5)
    (by decide) (by decide)
def prismTour3_3 : Fin 6 ≃ Fin 6 :=
  tour6Of
    (fun | 0 => 1 | 1 => 4 | 2 => 5 | 3 => 2 | 4 => 0 | 5 => 3)
    (fun | 0 => 4 | 1 => 0 | 2 => 3 | 3 => 5 | 4 => 1 | 5 => 2)
    (by decide) (by decide)
def prismTour3_4 : Fin 6 ≃ Fin 6 :=
  tour6Of
    (fun | 0 => 2 | 1 => 5 | 2 => 3 | 3 => 0 | 4 => 1 | 5 => 4)
    (fun | 0 => 3 | 1 => 4 | 2 => 0 | 3 => 2 | 4 => 5 | 5 => 1)
    (by decide) (by decide)
def prismTour3_5 : Fin 6 ≃ Fin 6 :=
  tour6Of
    (fun | 0 => 2 | 1 => 5 | 2 => 4 | 3 => 1 | 4 => 0 | 5 => 3)
    (fun | 0 => 4 | 1 => 3 | 2 => 0 | 3 => 5 | 4 => 2 | 5 => 1)
    (by decide) (by decide)

def xPrism6Table : Fin 6 → Fin 6 → ℕ
  | 0 => fun | 0 => 0 | 1 => 1 | 2 => 1 | 3 => 2 | 4 => 0 | 5 => 0
  | 1 => fun | 0 => 1 | 1 => 0 | 2 => 1 | 3 => 0 | 4 => 2 | 5 => 0
  | 2 => fun | 0 => 1 | 1 => 1 | 2 => 0 | 3 => 0 | 4 => 0 | 5 => 2
  | 3 => fun | 0 => 2 | 1 => 0 | 2 => 0 | 3 => 0 | 4 => 1 | 5 => 1
  | 4 => fun | 0 => 0 | 1 => 2 | 2 => 0 | 3 => 1 | 4 => 0 | 5 => 1
  | 5 => fun | 0 => 0 | 1 => 0 | 2 => 2 | 3 => 1 | 4 => 1 | 5 => 0

lemma hkCost_xPrism6 (c : Fin 6 → Fin 6 → ℚ) (hcsym : ∀ u v, c u v = c v u) :
    hkCost c xPrism6 =
      (c 0 3 + c 1 4 + c 2 5) +
      (1 / 2 : ℚ) * (c 0 1 + c 1 2 + c 0 2 + c 3 4 + c 4 5 + c 3 5) := by
  have hv : ∀ u v : Fin 6, xPrism6Nat u v = xPrism6Table u v := by decide
  unfold hkCost
  simp only [Fin.sum_univ_six, xPrism6, hv, xPrism6Table]
  rw [hcsym 1 0, hcsym 2 0, hcsym 3 0, hcsym 2 1, hcsym 4 1, hcsym 5 2,
      hcsym 4 3, hcsym 5 3, hcsym 5 4]
  norm_num
  ring

/-- **Boyd–Carr Prism `4/3` Bound** (holds for EVERY symmetric nonnegative cost `c`,
even WITHOUT triangle inequality, using only the 3 two-spoke tours!). -/
theorem boyd_carr_prism6_4_3 (c : Fin 6 → Fin 6 → ℚ)
    (hcsym : ∀ u v, c u v = c v u) (hcnn : ∀ u v, 0 ≤ c u v) :
    ∃ π : Fin 6 ≃ Fin 6, tourCost c π ≤ (4 / 3 : ℚ) * hkCost c xPrism6 := by
  let tours : Fin 3 → (Fin 6 ≃ Fin 6) := fun i => match i with
    | 0 => prismTour2_0
    | 1 => prismTour2_1
    | 2 => prismTour2_2
  let lam : Fin 3 → ℚ := fun _ => 1 / 3
  have ht0 : tourCost c prismTour2_0 = c 0 3 + c 3 5 + c 4 5 + c 1 4 + c 1 2 + c 0 2 := by
    simp only [tourCost, Fin.sum_univ_six, prismTour2_0, tour6Of, tourNext]; norm_num
    rw [hcsym 5 4, hcsym 4 1, hcsym 2 0]
  have ht1 : tourCost c prismTour2_1 = c 1 4 + c 3 4 + c 3 5 + c 2 5 + c 0 2 + c 0 1 := by
    simp only [tourCost, Fin.sum_univ_six, prismTour2_1, tour6Of, tourNext]; norm_num
    rw [hcsym 4 3, hcsym 5 2, hcsym 2 0]
  have ht2 : tourCost c prismTour2_2 = c 2 5 + c 4 5 + c 3 4 + c 0 3 + c 0 1 + c 1 2 := by
    simp only [tourCost, Fin.sum_univ_six, prismTour2_2, tour6Of, tourNext]; norm_num
    rw [hcsym 5 4, hcsym 4 3, hcsym 3 0]
  have hcomb : ∑ i : Fin 3, lam i * tourCost c (tours i) ≤ (4 / 3 : ℚ) * hkCost c xPrism6 := by
    rw [hkCost_xPrism6 c hcsym]
    simp only [Fin.sum_univ_three, tours, lam, ht0, ht1, ht2]
    linarith [hcnn 0 3, hcnn 1 4, hcnn 2 5]
  rcases convex_comb_tours_bound c tours lam ((4 / 3 : ℚ) * hkCost c xPrism6)
    (fun _ => by norm_num) (by simp [lam, Fin.sum_univ_three]) hcomb with ⟨i, hi⟩
  exact ⟨tours i, hi⟩

/-- **Sharp Boyd–Carr Prism `10/9` Theorem**:
For EVERY metric `c` on 6 vertices, `OPT(c) ≤ (10/9) * hkCost c xPrism6` via the exact
uniform average of the 3 two-spoke + 6 three-spoke Hamiltonian cycles. -/
theorem boyd_carr_prism6_10_9 (c : Fin 6 → Fin 6 → ℚ) (hc : IsMetric c) :
    ∃ π : Fin 6 ≃ Fin 6, tourCost c π ≤ (10 / 9 : ℚ) * hkCost c xPrism6 := by
  let tours : Fin 9 → (Fin 6 ≃ Fin 6) := fun i => match i with
    | 0 => prismTour2_0
    | 1 => prismTour2_1
    | 2 => prismTour2_2
    | 3 => prismTour3_0
    | 4 => prismTour3_1
    | 5 => prismTour3_2
    | 6 => prismTour3_3
    | 7 => prismTour3_4
    | 8 => prismTour3_5
  let lam : Fin 9 → ℚ := fun _ => 1 / 9
  have hs := hc.symm
  have ht2_0 : tourCost c prismTour2_0 = c 0 3 + c 3 5 + c 4 5 + c 1 4 + c 1 2 + c 0 2 := by
    simp only [tourCost, Fin.sum_univ_six, prismTour2_0, tour6Of, tourNext]; norm_num
    rw [hs 5 4, hs 4 1, hs 2 0]
  have ht2_1 : tourCost c prismTour2_1 = c 1 4 + c 3 4 + c 3 5 + c 2 5 + c 0 2 + c 0 1 := by
    simp only [tourCost, Fin.sum_univ_six, prismTour2_1, tour6Of, tourNext]; norm_num
    rw [hs 4 3, hs 5 2, hs 2 0]
  have ht2_2 : tourCost c prismTour2_2 = c 2 5 + c 4 5 + c 3 4 + c 0 3 + c 0 1 + c 1 2 := by
    simp only [tourCost, Fin.sum_univ_six, prismTour2_2, tour6Of, tourNext]; norm_num
    rw [hs 5 4, hs 4 3, hs 3 0]
  have ht3_0 : tourCost c prismTour3_0 = c 0 3 + c 3 4 + c 1 4 + c 1 2 + c 2 5 + c 0 5 := by
    simp only [tourCost, Fin.sum_univ_six, prismTour3_0, tour6Of, tourNext]; norm_num
    rw [hs 4 1, hs 5 0]
  have ht3_1 : tourCost c prismTour3_1 = c 0 3 + c 3 5 + c 2 5 + c 1 2 + c 1 4 + c 0 4 := by
    simp only [tourCost, Fin.sum_univ_six, prismTour3_1, tour6Of, tourNext]; norm_num
    rw [hs 5 2, hs 2 1, hs 4 0]
  have ht3_2 : tourCost c prismTour3_2 = c 1 4 + c 3 4 + c 0 3 + c 0 2 + c 2 5 + c 1 5 := by
    simp only [tourCost, Fin.sum_univ_six, prismTour3_2, tour6Of, tourNext]; norm_num
    rw [hs 4 3, hs 3 0, hs 5 1]
  have ht3_3 : tourCost c prismTour3_3 = c 1 4 + c 4 5 + c 2 5 + c 0 2 + c 0 3 + c 1 3 := by
    simp only [tourCost, Fin.sum_univ_six, prismTour3_3, tour6Of, tourNext]; norm_num
    rw [hs 5 2, hs 2 0, hs 3 1]
  have ht3_4 : tourCost c prismTour3_4 = c 2 5 + c 3 5 + c 0 3 + c 0 1 + c 1 4 + c 2 4 := by
    simp only [tourCost, Fin.sum_univ_six, prismTour3_4, tour6Of, tourNext]; norm_num
    rw [hs 5 3, hs 3 0, hs 4 2]
  have ht3_5 : tourCost c prismTour3_5 = c 2 5 + c 4 5 + c 1 4 + c 0 1 + c 0 3 + c 2 3 := by
    simp only [tourCost, Fin.sum_univ_six, prismTour3_5, tour6Of, tourNext]; norm_num
    rw [hs 5 4, hs 4 1, hs 1 0, hs 3 2]
  -- 12 symmetric triangle inequalities bounding the 6 cross edges
  have t05a := hc.triangle 0 3 5; have t05b := hc.triangle 0 2 5
  have t04a := hc.triangle 0 3 4; have t04b := hc.triangle 0 1 4
  have t15a := hc.triangle 1 4 5; have t15b := hc.triangle 1 2 5
  have t13a := hc.triangle 1 4 3; rw [hs 4 3] at t13a
  have t13b := hc.triangle 1 0 3; rw [hs 1 0] at t13b
  have t24a := hc.triangle 2 5 4; rw [hs 5 4] at t24a
  have t24b := hc.triangle 2 1 4; rw [hs 2 1] at t24b
  have t23a := hc.triangle 2 5 3; rw [hs 5 3] at t23a
  have t23b := hc.triangle 2 0 3; rw [hs 2 0] at t23b
  have hcomb : ∑ i : Fin 9, lam i * tourCost c (tours i) ≤ (10 / 9 : ℚ) * hkCost c xPrism6 := by
    rw [hkCost_xPrism6 c hs]
    have hsum9 : ∀ f : Fin 9 → ℚ,
        ∑ i : Fin 9, f i = f 0 + f 1 + f 2 + f 3 + f 4 + f 5 + f 6 + f 7 + f 8 := fun f => by
      simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, add_zero]
      change f 0 + (f 1 + (f 2 + (f 3 + (f 4 + (f 5 + (f 6 + (f 7 + f 8))))))) = _
      ring
    rw [hsum9]
    dsimp only [tours, lam]
    rw [ht2_0, ht2_1, ht2_2, ht3_0, ht3_1, ht3_2, ht3_3, ht3_4, ht3_5]
    linarith
  rcases convex_comb_tours_bound c tours lam ((10 / 9 : ℚ) * hkCost c xPrism6)
    (fun _ => by norm_num) (by simp [lam]) hcomb with ⟨i, hi⟩
  exact ⟨tours i, hi⟩

/-- Natural-number version of `cPrism6Tight` for fast kernel verification. -/
def cPrism6TightNat (u v : Fin 6) : ℕ :=
  if u = v then 0
  else if (u = 0 ∧ v = 3) ∨ (u = 3 ∧ v = 0) ∨
          (u = 1 ∧ v = 4) ∨ (u = 4 ∧ v = 1) ∨
          (u = 2 ∧ v = 5) ∨ (u = 5 ∧ v = 2) then 1
  else if (u.val < 3 ∧ v.val < 3) ∨ (3 ≤ u.val ∧ 3 ≤ v.val) then 2
  else 3

/-- Tight `n = 6` Boyd–Carr metric: spokes = 1, triangles = 2, cross non-spokes = 3. -/
def cPrism6Tight (u v : Fin 6) : ℚ := (cPrism6TightNat u v : ℚ)

def yPrism6Tight (_ : Fin 6) : ℚ := 1 / 2

def zPrism6TightNat (S : Finset (Fin 6)) : ℕ :=
  if S = ({0, 3} : Finset (Fin 6)) ∨ S = ({1, 4} : Finset (Fin 6)) ∨ S = ({2, 5} : Finset (Fin 6))
  then 1 else 0

def zPrism6Tight (S : Finset (Fin 6)) : ℚ := (zPrism6TightNat S : ℚ) / 2

/-- **Exact Tightness of `10/9` on `n = 6`**:
`cPrism6Tight` is a metric with exact `HK = 9` (dual certified) and exact `OPT = 10`
over all Hamiltonian cycles on `Fin 6` (achieving gap `10/9`). -/
theorem boyd_carr_prism6_10_9_tight :
    IsMetric cPrism6Tight ∧
    (∀ x : Fin 6 → Fin 6 → ℚ, IsHKFeasible x → 9 ≤ hkCost cPrism6Tight x) ∧
    hkCost cPrism6Tight xPrism6 = 9 ∧
    tourCost cPrism6Tight prismTour2_0 = 10 ∧
    (∀ π : Fin 6 ≃ Fin 6, 10 ≤ tourCost cPrism6Tight π) := by
  have hmet : IsMetric cPrism6Tight := {
    nonneg := fun u v => Nat.cast_nonneg _
    self_zero := fun u => by
      have h : cPrism6TightNat u u = 0 := by revert u; decide
      simp [cPrism6Tight, h]
    symm := fun u v => by
      have h : cPrism6TightNat u v = cPrism6TightNat v u := by revert u v; decide
      simp [cPrism6Tight, h]
    triangle := fun u v w => by
      have h : cPrism6TightNat u w ≤ cPrism6TightNat u v + cPrism6TightNat v w := by
        revert u v w; decide
      unfold cPrism6Tight; exact_mod_cast h
  }
  have hdual : IsHKDualFeasible cPrism6Tight yPrism6Tight zPrism6Tight := {
    z_nonneg := fun S => by unfold zPrism6Tight; positivity
    z_proper := fun S hS => by
      have h : zPrism6TightNat S = 0 := by revert S hS; decide
      simp [zPrism6Tight, h]
    edge_bound := fun u v huv => by
      have h : 2 + ∑ S : Finset (Fin 6), (if (u ∈ S) ≠ (v ∈ S) then zPrism6TightNat S else 0) ≤
          2 * cPrism6TightNat u v := by
        revert u v huv; decide
      have hq : (2 : ℚ) + ∑ S : Finset (Fin 6),
          (if (u ∈ S) ≠ (v ∈ S) then (zPrism6TightNat S : ℚ) else 0) ≤
          2 * (cPrism6TightNat u v : ℚ) := by
        have hcast : ((2 + ∑ S : Finset (Fin 6),
            (if (u ∈ S) ≠ (v ∈ S) then zPrism6TightNat S else 0) : ℕ) : ℚ) ≤
            ((2 * cPrism6TightNat u v : ℕ) : ℚ) := Nat.cast_le.mpr h
        push_cast at hcast
        have hite : ∀ S : Finset (Fin 6),
            ((if (u ∈ S) ≠ (v ∈ S) then zPrism6TightNat S else 0 : ℕ) : ℚ) =
            if (u ∈ S) ≠ (v ∈ S) then (zPrism6TightNat S : ℚ) else 0 := fun S => by split_ifs <;> simp
        simpa [hite] using hcast
      unfold yPrism6Tight zPrism6Tight cPrism6Tight
      have hdiv : ∑ S : Finset (Fin 6), (if (u ∈ S) ≠ (v ∈ S) then (zPrism6TightNat S : ℚ) / 2 else 0) =
          (∑ S : Finset (Fin 6), (if (u ∈ S) ≠ (v ∈ S) then (zPrism6TightNat S : ℚ) else 0)) / 2 := by
        rw [Finset.sum_div]
        refine Finset.sum_congr rfl fun S _ => by split_ifs <;> ring
      rw [hdiv]; linarith
  }
  have hdobj : hkDualObj yPrism6Tight zPrism6Tight = 9 := by
    have hz : ∑ S : Finset (Fin 6), zPrism6TightNat S = 3 := by decide
    have hzq : (∑ S : Finset (Fin 6), (zPrism6TightNat S : ℚ)) = 3 := by exact_mod_cast hz
    have hy : (∑ u : Fin 6, yPrism6Tight u) = 3 := by unfold yPrism6Tight; norm_num
    have hz' : (∑ S : Finset (Fin 6), zPrism6Tight S) = 3 / 2 := by
      unfold zPrism6Tight; rw [← Finset.sum_div, hzq]
    unfold hkDualObj
    rw [hy, hz']; norm_num
  have hhk9 : hkCost cPrism6Tight xPrism6 = 9 := by
    have hnat : ∑ u : Fin 6, ∑ v : Fin 6, cPrism6TightNat u v * xPrism6Nat u v = 36 := by decide
    have hq : (∑ u : Fin 6, ∑ v : Fin 6, (cPrism6TightNat u v : ℚ) * (xPrism6Nat u v : ℚ)) = 36 := by
      exact_mod_cast hnat
    unfold hkCost cPrism6Tight xPrism6
    have hmul : ∀ u v : Fin 6, (cPrism6TightNat u v : ℚ) * ((xPrism6Nat u v : ℚ) / 2) =
        ((cPrism6TightNat u v : ℚ) * (xPrism6Nat u v : ℚ)) / 2 := fun _ _ => by ring
    simp_rw [hmul, ← Finset.sum_div, hq]; norm_num
  have hopt10 : tourCost cPrism6Tight prismTour2_0 = 10 := by
    have hnat : ∑ i : Fin 6, cPrism6TightNat (prismTour2_0 i) (prismTour2_0 (tourNext i)) = 10 := by decide
    unfold tourCost cPrism6Tight
    exact_mod_cast hnat
  have hlb : ∀ π : Fin 6 ≃ Fin 6, 10 ≤ tourCost cPrism6Tight π := by
    intro π
    let isA : Fin 6 → Bool := fun v => decide (v.val < 3)
    let crossSet : Finset (Fin 6) := Finset.univ.filter fun t => isA (π t) ≠ isA (π (tourNext t))
    let spokeSet : Finset (Fin 6) := Finset.univ.filter fun t => cPrism6TightNat (π t) (π (tourNext t)) = 1
    have hspoke_sub : spokeSet ⊆ crossSet := by
      intro t ht
      simp only [spokeSet, crossSet, Finset.mem_filter, Finset.mem_univ, true_and] at ht ⊢
      revert ht
      generalize π t = a; generalize π (tourNext t) = b
      fin_cases a <;> fin_cases b <;> decide
    -- Every spoke edge `{i, i+3}` can appear at most once in the 6-cycle `π`!
    have hspoke_le3 : spokeSet.card ≤ 3 := by
      let pairIdx : Fin 6 → Fin 3 := fun v => ⟨v.val % 3, Nat.mod_lt _ (by omega)⟩
      have hinj : ∀ t₁ ∈ spokeSet, ∀ t₂ ∈ spokeSet, pairIdx (π t₁) = pairIdx (π t₂) → t₁ = t₂ := by
        intro t₁ ht₁ t₂ ht₂ hp
        simp only [spokeSet, Finset.mem_filter, Finset.mem_univ, true_and] at ht₁ ht₂
        -- If pairIdx (π t₁) = pairIdx (π t₂) and both are spoke edges, either π t₁ = π t₂ (so t₁ = t₂)
        -- or π t₁ and π t₂ are opposite endpoints of the same spoke, forcing a 2-cycle!
        have hspoke_inv : ∀ a b : Fin 6, cPrism6TightNat a b = 1 →
            b.val = (a.val + 3) % 6 := by decide
        have hb := hspoke_inv _ _ ht₁
        have hd := hspoke_inv _ _ ht₂
        have hcase : π t₁ = π t₂ ∨ (π t₁ = π (tourNext t₂) ∧ π (tourNext t₁) = π t₂) := by
          have hmod : (π t₁).val % 3 = (π t₂).val % 3 := congrArg Fin.val hp
          have h1lt := (π t₁).isLt
          have h2lt := (π t₂).isLt
          by_cases heq : (π t₁).val = (π t₂).val
          · exact Or.inl (Fin.ext heq)
          · right; constructor
            · exact Fin.ext (by omega)
            · exact Fin.ext (by omega)
        rcases hcase with h1 | ⟨h2a, h2b⟩
        · exact π.injective h1
        · have e1 : t₁ = tourNext t₂ := π.injective h2a
          have e2 : tourNext t₁ = t₂ := π.injective h2b
          rw [e1] at e2
          exfalso; revert e2; fin_cases t₂ <;> decide
      calc spokeSet.card = (spokeSet.image (fun t => pairIdx (π t))).card :=
            (Finset.card_image_of_injOn hinj).symm
        _ ≤ (Finset.univ : Finset (Fin 3)).card := Finset.card_le_card (Finset.subset_univ _)
        _ = 3 := by decide
    -- Cross count is ≥ 2 and even!
    have hcross_ge2 : 2 ≤ crossSet.card := by
      let A : Finset (Fin 6) := {0, 1, 2}
      rcases tour_crosses_cut_twice π A (by decide) (by decide) with ⟨t₁, t₂, hne, hc1, hc2⟩
      have hm1 : t₁ ∈ crossSet := by
        simp only [crossSet, Finset.mem_filter, Finset.mem_univ, true_and]
        revert hc1; generalize π t₁ = a; generalize π (tourNext t₁) = b
        fin_cases a <;> fin_cases b <;> decide
      have hm2 : t₂ ∈ crossSet := by
        simp only [crossSet, Finset.mem_filter, Finset.mem_univ, true_and]
        revert hc2; generalize π t₂ = a; generalize π (tourNext t₂) = b
        fin_cases a <;> fin_cases b <;> decide
      calc 2 = ({t₁, t₂} : Finset (Fin 6)).card := (Finset.card_pair hne).symm
        _ ≤ crossSet.card := Finset.card_le_card (by intro x hx; simp at hx; rcases hx with rfl | rfl <;> assumption)
    have hcross_even : crossSet.card % 2 = 0 := by
      let enterSet : Finset (Fin 6) := Finset.univ.filter fun t => isA (π t) = false ∧ isA (π (tourNext t)) = true
      let leaveSet : Finset (Fin 6) := Finset.univ.filter fun t => isA (π t) = true ∧ isA (π (tourNext t)) = false
      have hdisj : Disjoint enterSet leaveSet := by
        rw [Finset.disjoint_left]; intro t h1 h2
        simp only [enterSet, leaveSet, Finset.mem_filter] at h1 h2
        rw [h1.2.1] at h2; cases h2.2.1
      have hunion : crossSet = enterSet ∪ leaveSet := by
        ext t; simp only [crossSet, enterSet, leaveSet, Finset.mem_union, Finset.mem_filter,
          Finset.mem_univ, true_and]
        cases isA (π t) <;> cases isA (π (tourNext t)) <;> decide
      have heq_card : enterSet.card = leaveSet.card := by
        have hsum_A : ∀ f : Fin 6 → ℕ,
            (∑ t : Fin 6, f (tourNext t)) = ∑ t : Fin 6, f t := fun f =>
          Fintype.sum_bijective (tourNext (n := 6)) (by decide) _ _ fun _ => rfl
        have h1 : ∑ t : Fin 6, (if isA (π t) = true then (1 : ℕ) else 0) =
            ∑ t : Fin 6, (if isA (π (tourNext t)) = true then (1 : ℕ) else 0) :=
          (hsum_A (fun t => if isA (π t) = true then 1 else 0)).symm
        have h2 : ∀ t : Fin 6,
            (if isA (π t) = true then (1 : ℕ) else 0) + (if isA (π t) = false ∧ isA (π (tourNext t)) = true then 1 else 0) =
            (if isA (π (tourNext t)) = true then 1 else 0) + (if isA (π t) = true ∧ isA (π (tourNext t)) = false then 1 else 0) := by
          intro t; cases isA (π t) <;> cases isA (π (tourNext t)) <;> decide
        have h3 := Finset.sum_congr (s₁ := Finset.univ) (s₂ := Finset.univ) rfl fun t _ => h2 t
        simp only [Finset.sum_add_distrib] at h3
        have hen : (∑ t : Fin 6, if isA (π t) = false ∧ isA (π (tourNext t)) = true then 1 else 0) = enterSet.card := by
          simp [enterSet]
        have hlv : (∑ t : Fin 6, if isA (π t) = true ∧ isA (π (tourNext t)) = false then 1 else 0) = leaveSet.card := by
          simp [leaveSet]
        omega
      rw [hunion, Finset.card_union_of_disjoint hdisj, heq_card]; omega
    have hcost_nat : ∑ t : Fin 6, cPrism6TightNat (π t) (π (tourNext t)) =
        spokeSet.card * 1 + (crossSet.card - spokeSet.card) * 3 + (6 - crossSet.card) * 2 := by
      have hpoint : ∀ t : Fin 6,
          cPrism6TightNat (π t) (π (tourNext t)) =
          (if t ∈ spokeSet then 1 else 0) +
          (if t ∈ crossSet \ spokeSet then 3 else 0) +
          (if t ∈ crossSetᶜ then 2 else 0) := by
        intro t
        have hne : π t ≠ π (tourNext t) := fun h => by
          have := π.injective h; revert this; fin_cases t <;> decide
        simp only [spokeSet, crossSet, Finset.mem_sdiff, Finset.mem_compl, Finset.mem_filter,
          Finset.mem_univ, true_and]
        revert hne
        generalize π t = a; generalize π (tourNext t) = b
        fin_cases a <;> fin_cases b <;> decide
      simp_rw [hpoint, Finset.sum_add_distrib]
      simp only [Finset.sum_ite_mem, Finset.univ_inter, Finset.sum_const, smul_eq_mul]
      rw [Finset.card_sdiff hspoke_sub, Finset.card_compl]
      simp
    have hsle : spokeSet.card ≤ crossSet.card := Finset.card_le_card hspoke_sub
    have hcle : crossSet.card ≤ 6 := by simpa using Finset.card_le_univ crossSet
    have hnat : 10 ≤ ∑ t : Fin 6, cPrism6TightNat (π t) (π (tourNext t)) := by
      rw [hcost_nat]; omega
    unfold tourCost cPrism6Tight
    exact_mod_cast hnat
  refine ⟨hmet, fun x hx => ?_, hhk9, hopt10, hlb⟩
  calc (9 : ℚ) = hkDualObj yPrism6Tight zPrism6Tight := hdobj.symm
    _ ≤ hkCost cPrism6Tight x := hk_weak_duality cPrism6Tight x yPrism6Tight zPrism6Tight hx hdual

end EML.HeldKarp43
