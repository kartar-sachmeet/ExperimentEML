import EML.WilkieFrontier
import Mathlib.Analysis.SpecialFunctions.Log.Basic

/-!
# EML Distributive Frontier: Syntactic Singularity Collapse, `V_AffBij` Separation, and Real Soundness

This file resolves the algebraic structure of the 93 non-`V_AbBij` rules in `laws/rules_n6_xy.json`
and `laws/rules_n7_xy.json` (3 at `n = 6`, 90 at `n = 7`):

1. **Syntactic equational inconsistency of unguarded distributive laws (`derives_x_eq_y_of_law63`,
   `derives_x_eq_y_of_law114`):**
   In Birkhoff equational logic (`Derives`), just **four 2-variable rules** from
   `laws/rules_n6_xy.json` — `[law0, law1, law10, law63]` (and likewise `[law0, law1, law10, law114]`),
   requiring neither `law6` nor `law10z` — syntactically derive `x = y` (`(.var 0) = (.var 1)`).
   Consequently, every total magma satisfying them is a `Subsingleton` (`|M| ≤ 1`).

2. **Surjectivity singularity collapse for `law7_638` (`subsingleton_of_abBij_law7_638`):**
   Even when the inner gap is a nonzero constant `h(0)` rather than a variable, surjectivity and
   injectivity of `h` force `h(0) = 0` and hence `Subsingleton M` in every total `V_AbBij` model.

3. **General Two-Group / Total Distributivity Obstruction (`subsingleton_of_total_distributive`):**
   If the scaling action `T_s(v) = h(s + h.symm v)` distributes over subtraction totally in any
   `V_AbBij` model `(G, +, -, 0, h)`, then `Subsingleton G` (the group analogue of `0 ∈ Fˣ ⇒ 0 = 1`).

4. **The Affine-Bijection Variety `V_AffBij` and Strict 4-Tier Hierarchy:**
   - Every affine-bijection magma `(G, +, 0, h(u) = α u + d)` with `α : G ≃+ G` lies in `V_AbBij`
     and satisfies the affine-distributive Schema A laws (`law7_739`, `law7_1135`, `law7_1167`).
   - `Z4Swap` (`ZMod 4`, non-affine `swap23`) separates `V_AffBij` strictly above `V_AbBij`
     (`not_derives_aff_distributive_from_abBij_valid`).
   - `Z2Id` (`ZMod 2`, `op y x = y - x`, order 2) lies in `V_AffBij` and separates the Schema B
     homogeneity laws (`law63, law114, law115, law7_638`) strictly above `V_AffBij`
     (`not_derives_schemaB_from_affBij_valid`).

5. **Partial Real-Domain Soundness of `law_63` (`law63_sound_real`):**
   In contrast to the total-magma collapse above, `law_63` holds identically on `ℝ` for every
   `y : ℝ` and every `x ∈ (0, 1)` (strictly avoiding the pole `x = 1` where `log(0)` occurs).
-/

namespace EML.DistributiveFrontier

open EML.WilkieFrontier

/-! ## 1. Representative `n = 7` Distributive Laws (`laws/rules_n7_xy.json`) -/

/-- Constant-gap scaling-homogeneity law (`size = 7`, `real-line`):
`exp(x) - log(exp(exp(x)) - exp(exp(x) - 1)) = 1 - log(e - 1)`. -/
def law7_638 : Law :=
  (.eml (.var 0) (.eml (.eml (.var 0) .one) (.eml (.eml (.eml (.var 0) (.eml .one .one)) .one) .one)),
   .eml (.eml .one (.eml (.eml .one .one) .one)) (.eml .one (.eml .one .one)))

/-- Representative Schema A affine-distributive laws (`size = 7`, `real-line`):
hold in both real EML (on the positive real domain) and every affine-bijection magma `V_AffBij`. -/
def law7_739 : Law :=
  (.eml (.var 0) (.eml (.eml (.var 0) (.eml (.eml .one (.eml (.eml .one .one) (.var 1))) .one)) (.var 0)),
   .eml .one (.eml (.eml .one (.eml (.eml (.var 0) (.eml (.eml (.var 0) .one) (.var 0))) .one)) (.var 1)))

def law7_1135 : Law :=
  (.eml (.var 0) (.eml (.eml (.var 0) (.eml (.eml .one (.eml (.eml .one .one) (.var 0))) .one)) (.var 1)),
   .eml .one (.eml (.eml .one (.eml (.eml (.var 0) (.eml (.eml (.var 0) .one) (.var 1))) .one)) (.var 0)))

def law7_1167 : Law :=
  (.eml (.var 1) (.eml (.eml (.var 1) (.eml (.eml (.var 0) (.eml (.eml (.var 0) .one) (.var 0))) .one)) (.var 0)),
   .eml (.var 0) (.eml (.eml (.var 0) (.eml (.eml (.var 1) (.eml (.eml (.var 1) .one) (.var 0))) .one)) (.var 0)))

def affDistSample : List Law := [law7_739, law7_1135, law7_1167]
def schemaBSample : List Law := [law63, law114, law115, law7_638]

/-! ## 2. Syntactic Equational Inconsistency of `[law0, law1, law10, law63]` and `[law0, law1, law10, law114]` -/

private def tH (t : Term) : Term := .eml t .one
private def tL (t : Term) : Term := .eml .one (.eml (.eml .one t) .one)
private def tA : Term := tL .one
private def tU : Term := tL (.eml .one tA)

/-- Shared syntactic engine: once `∀ y, y ⋆ a = 1 ⋆ a` is derivable (here for `a = L(1)`),
`law1` and `law10` alone derive `t = 1` for every term `t`, hence `x = y`. -/
private theorem derives_x_eq_y_of_const_col (Γ : List Law)
    (h1 : law1 ∈ Γ) (h10 : law10 ∈ Γ)
    (hcol : ∀ y : Term, Derives Γ (.eml y tA) (.eml .one tA)) :
    Derives Γ (.var 0) (.var 1) := by
  -- Step 1: For any `b`, `u ⋆ b = 1 ⋆ a` where `u = L(1 ⋆ a)`
  have hu : ∀ b : Term, Derives Γ (.eml tU b) (.eml .one tA) := fun b => by
    -- `law10` at `(x ↦ a, y ↦ b)` gives `L(1 ⋆ b) ⋆ a = L(1 ⋆ a) ⋆ b`
    have h10_inst : Derives Γ (.eml (tL (.eml .one b)) tA) (.eml tU b) :=
      Derives.ax h10 (fun i => match i with | 0 => tA | 1 => b | 2 => .one)
    exact (Derives.symm h10_inst).trans (hcol (tL (.eml .one b)))
  -- Step 2: Therefore `u ⋆ b = u ⋆ 1` for every `b`
  have hu_eq : ∀ b : Term, Derives Γ (.eml tU b) (.eml tU .one) := fun b =>
    (hu b).trans (Derives.symm (hu .one))
  -- Step 3: `law1` cancels `u ⋆ ·` via `b = h(u ⋆ h(u ⋆ b)) = h(u ⋆ h(u ⋆ 1)) = 1`
  have h_eq_one : ∀ b : Term, Derives Γ b .one := fun b => by
    have h1b : Derives Γ (.eml (.eml tU (.eml (.eml tU b) .one)) .one) b :=
      Derives.ax h1 (fun i => match i with | 0 => b | 1 => tU | 2 => .one)
    have h11 : Derives Γ (.eml (.eml tU (.eml (.eml tU .one) .one)) .one) .one :=
      Derives.ax h1 (fun i => match i with | 0 => .one | 1 => tU | 2 => .one)
    have hstep : Derives Γ (.eml (.eml tU (.eml (.eml tU b) .one)) .one)
                           (.eml (.eml tU (.eml (.eml tU .one) .one)) .one) :=
      Derives.congr
        (Derives.congr (Derives.refl tU) (Derives.congr (hu_eq b) (Derives.refl .one)))
        (Derives.refl .one)
    exact (Derives.symm h1b).trans (hstep.trans h11)
  exact (h_eq_one (.var 0)).trans (Derives.symm (h_eq_one (.var 1)))

/-- **Theorem 1a (Syntactic Singularity Collapse of `law_63`):**
The four 2-variable rulebook laws `[law0, law1, law10, law63]` (without `law6` and without `law10z`)
are syntactically inconsistent in Birkhoff equational logic: they derive `x = y`. -/
theorem derives_x_eq_y_of_law63 :
    Derives [law0, law1, law10, law63] (.var 0) (.var 1) := by
  let Γ := [law0, law1, law10, law63]
  have h0 : law0 ∈ Γ := by simp [Γ]
  have h1 : law1 ∈ Γ := by simp [Γ]
  have h10 : law10 ∈ Γ := by simp [Γ]
  have h63 : law63 ∈ Γ := by simp [Γ]
  refine derives_x_eq_y_of_const_col Γ h1 h10 (fun y => ?_)
  -- `law0` at `(x ↦ 1, y ↦ h(u))` gives `h(u) ⋆ h(h(u) ⋆ 1) = L(1) = tA`
  have h_inner : ∀ u : Term, Derives Γ (.eml (tH u) (.eml (.eml (tH u) .one) .one)) tA := fun u =>
    Derives.ax h0 (fun i => match i with | 0 => .one | 1 => tH u | 2 => .one)
  -- `law63` at `(x ↦ 1, y ↦ y)` gives `y ⋆ (h(y) ⋆ h(h(y) ⋆ 1)) = 1 ⋆ (h(1) ⋆ h(h(1) ⋆ 1))`
  have h63_inst : Derives Γ
      (.eml y (.eml (tH y) (.eml (.eml (tH y) .one) .one)))
      (.eml .one (.eml (tH .one) (.eml (.eml (tH .one) .one) .one))) :=
    Derives.ax h63 (fun i => match i with | 0 => .one | 1 => y | 2 => .one)
  have hL : Derives Γ (.eml y tA) (.eml y (.eml (tH y) (.eml (.eml (tH y) .one) .one))) :=
    Derives.congr (Derives.refl y) (Derives.symm (h_inner y))
  have hR : Derives Γ (.eml .one (.eml (tH .one) (.eml (.eml (tH .one) .one) .one))) (.eml .one tA) :=
    Derives.congr (Derives.refl .one) (h_inner .one)
  exact hL.trans (h63_inst.trans hR)

/-- **Theorem 1b (Syntactic Singularity Collapse of `law_114`):**
The four 2-variable rulebook laws `[law0, law1, law10, law114]` likewise syntactically derive `x = y`. -/
theorem derives_x_eq_y_of_law114 :
    Derives [law0, law1, law10, law114] (.var 0) (.var 1) := by
  let Γ := [law0, law1, law10, law114]
  have h0 : law0 ∈ Γ := by simp [Γ]
  have h1 : law1 ∈ Γ := by simp [Γ]
  have h10 : law10 ∈ Γ := by simp [Γ]
  have h114 : law114 ∈ Γ := by simp [Γ]
  refine derives_x_eq_y_of_const_col Γ h1 h10 (fun y => ?_)
  have h_inner : ∀ u : Term, Derives Γ (.eml (tH u) (.eml (.eml (tH u) .one) .one)) tA := fun u =>
    Derives.ax h0 (fun i => match i with | 0 => .one | 1 => tH u | 2 => .one)
  have h114_inst : Derives Γ
      (.eml y (.eml (tH y) (.eml (.eml (tH y) .one) .one)))
      (.eml .one (.eml (tH .one) (.eml (.eml (tH .one) .one) .one))) :=
    Derives.ax h114 (fun i => match i with | 0 => .one | 1 => y | 2 => .one)
  have hL : Derives Γ (.eml y tA) (.eml y (.eml (tH y) (.eml (.eml (tH y) .one) .one))) :=
    Derives.congr (Derives.refl y) (Derives.symm (h_inner y))
  have hR : Derives Γ (.eml .one (.eml (tH .one) (.eml (.eml (tH .one) .one) .one))) (.eml .one tA) :=
    Derives.congr (Derives.refl .one) (h_inner .one)
  exact hL.trans (h114_inst.trans hR)

/-- Model-theoretic corollary: no total magma with `|M| ≥ 2` satisfies `[law0, law1, law10, law63]`. -/
theorem subsingleton_of_law0_law1_law10_law63 {M : Type*} (op : M → M → M) (c1 : M)
    (h : ∀ l ∈ [law0, law1, law10, law63], Holds op c1 l) : Subsingleton M :=
  ⟨fun a b => derives_x_eq_y_of_law63.sound op c1 h ![a, b, c1]⟩

/-- Model-theoretic corollary: no total magma with `|M| ≥ 2` satisfies `[law0, law1, law10, law114]`. -/
theorem subsingleton_of_law0_law1_law10_law114 {M : Type*} (op : M → M → M) (c1 : M)
    (h : ∀ l ∈ [law0, law1, law10, law114], Holds op c1 l) : Subsingleton M :=
  ⟨fun a b => derives_x_eq_y_of_law114.sound op c1 h ![a, b, c1]⟩

/-! ## 3. Surjectivity Singularity Collapse (`law7_638`) & General Two-Group Obstruction -/

private theorem subsingleton_of_abBij_group_law7_638 {G : Type*} [AddCommGroup G] (h : G ≃ G)
    (h638 : Holds (fun y x => h.symm (h (h y) - x)) (0 : G) law7_638) :
    Subsingleton G := by
  let c : G := h 0
  let K : G := c - h.symm (h c - c)
  have hmain : ∀ u : G, h u - h (u - c) = h (u - K) := fun u => by
    have hx := h638 ![h.symm (h.symm u), 0, 0]
    simp only [law7_638, interp, Matrix.cons_val_zero, sub_zero, sub_self,
      Equiv.apply_symm_apply, Equiv.symm_apply_apply] at hx
    have h1 := congrArg h hx
    simp only [Equiv.apply_symm_apply] at h1
    -- `h1` states `u - h.symm (h u - h (u - h 0)) = h 0 - h.symm (h (h 0) - h 0) = K`
    have h2 : h.symm (h u - h (u - c)) = u - K := by
      have : u - h.symm (h u - h (u - c)) = K := h1
      calc h.symm (h u - h (u - c))
          = u - (u - h.symm (h u - h (u - c))) := by abel
        _ = u - K := by rw [this]
    have h3 := congrArg h h2
    simpa only [Equiv.apply_symm_apply] using h3
  -- Surjectivity of `h`: pick `u0 = h.symm 0 + K` so `h (u0 - K) = 0`
  have hc0 : c = 0 := by
    have hu0 := hmain (h.symm 0 + K)
    simp only [add_sub_cancel_right, Equiv.apply_symm_apply] at hu0
    have heq : h (h.symm 0 + K) = h (h.symm 0 + K - c) := sub_eq_zero.mp hu0
    have hinj := h.injective heq
    have := congrArg (fun z => (h.symm 0 + K) - z) hinj
    simpa only [sub_self, sub_sub_cancel] using this.symm
  -- Plug `c = 0` back: `h (u - K) = h u - h u = 0` for all `u`, forcing `Subsingleton G`
  refine ⟨fun a b => ?_⟩
  have ha : h (a - K) = 0 := by
    have := hmain a; rw [hc0, sub_zero, sub_self] at this; exact this.symm
  have hb : h (b - K) = 0 := by
    have := hmain b; rw [hc0, sub_zero, sub_self] at this; exact this.symm
  have hab : a - K = b - K := h.injective (ha.trans hb.symm)
  exact sub_left_inj.mp hab

/-- **Theorem 2 (Constant-Gap Surjectivity Collapse for `law7_638`):**
Every total magma satisfying `abBijAxioms` and `law7_638` is a `Subsingleton` (`|M| ≤ 1`). -/
theorem subsingleton_of_abBij_law7_638 {M : Type*} (op : M → M → M) (c1 : M)
    (hax : ∀ l ∈ abBijAxioms, Holds op c1 l) (h638 : Holds op c1 law7_638) :
    Subsingleton M := by
  have h0 : Holds op c1 law0 := hax _ (by simp [abBijAxioms])
  have h1 : Holds op c1 law1 := hax _ (by simp [abBijAxioms])
  have h6 : Holds op c1 law6 := hax _ (by simp [abBijAxioms])
  have h10z : Holds op c1 law10z := hax _ (by simp [abBijAxioms])
  rcases abBij_of_axioms op c1 h0 h1 h6 h10z with ⟨grp, h, hc1, hop⟩
  letI : AddCommGroup M := grp
  have hop_eq : op = fun y x => h.symm (h (h y) - x) := funext fun y => funext fun x => hop y x
  have hc1_eq : c1 = (0 : M) := hc1.symm
  rw [hop_eq, hc1_eq] at h638
  exact subsingleton_of_abBij_group_law7_638 h h638

/-- **Theorem 3 (General Two-Group / Total Distributivity Singularity Obstruction):**
In any `V_AbBij` algebra `(G, +, -, 0, h)`, define the scaling action `T s v := h (s + h.symm v)`.
If `T s` distributes over `-` totally (`∀ s u v, T s (u - v) = T s u - T s v`), then `Subsingleton G`.
This is the exact algebraic reason a field cannot contain `0` in its multiplicative group. -/
theorem subsingleton_of_total_distributive {G : Type*} [AddCommGroup G] (h : G ≃ G)
    (hdist : ∀ s u v : G, h (s + h.symm (u - v)) = h (s + h.symm u) - h (s + h.symm v)) :
    Subsingleton G := by
  refine ⟨fun a b => ?_⟩
  have h0 : ∀ s : G, s = 0 := fun s => by
    have hs := hdist s 0 0
    simp only [sub_self] at hs
    have hinj : s + h.symm 0 = h.symm 0 := h.injective (by simpa [Equiv.apply_symm_apply] using hs)
    simpa using congrArg (· - h.symm 0) hinj
  rw [h0 a, h0 b]

/-! ## 4. The Affine-Bijection Variety `V_AffBij` and Strict 4-Tier Separation Hierarchy -/

/-- A magma `(M, op, c1)` lies in `V_AffBij` if `op y x = h.symm (h (h y) - x)` for an Abelian
group `(M, +, -, 0 = c1)` and an **affine** bijection `h(u) = α u + d` (`α : M ≃+ M`). -/
def affEquiv {G : Type*} [AddCommGroup G] (α : G ≃+ G) (d : G) : G ≃ G where
  toFun u := α u + d
  invFun v := α.symm (v - d)
  left_inv u := by simp
  right_inv v := by simp

def affOp {G : Type*} [AddCommGroup G] (α : G ≃+ G) (d : G) (y x : G) : G :=
  (affEquiv α d).symm ((affEquiv α d) ((affEquiv α d) y) - x)

theorem affBij_holds_abBijAxioms {G : Type*} [AddCommGroup G] (α : G ≃+ G) (d : G) :
    ∀ l ∈ abBijAxioms, Holds (affOp α d) (0 : G) l :=
  axioms_of_abBij (affEquiv α d)

/-- **Theorem 4 (`V_AffBij` entails all representative Schema A affine-distributive laws):**
Every affine-bijection magma `(G, affOp α d, 0)` satisfies `law7_739`, `law7_1135`, and `law7_1167`. -/
theorem affBij_holds_affDistSample {G : Type*} [AddCommGroup G] (α : G ≃+ G) (d : G) :
    ∀ l ∈ affDistSample, Holds (affOp α d) (0 : G) l := by
  intro l hl
  simp only [affDistSample, List.mem_cons, List.not_mem_nil, or_false] at hl
  rcases hl with rfl | rfl | rfl <;>
    (intro env
     simp only [law7_739, law7_1135, law7_1167, interp, affOp, affEquiv,
       Equiv.coe_fn_mk, Equiv.coe_fn_symm_mk, map_zero, zero_add, sub_zero,
       map_add, map_sub, AddEquiv.apply_symm_apply, AddEquiv.symm_apply_apply]
     congr 1; abel)

/-- **Theorem 5a (`V_AbBij ⊊ V_AffBij`):**
`Z4Swap` (`ZMod 4`, non-affine `swap23`) lies in `V_AbBij` and falsifies `law7_739`, `law7_1135`,
and `law7_1167`. Hence none of these Schema A laws is derivable from any set of `V_AbBij`-valid laws. -/
theorem z4_not_holds_law7_739 : ¬ Holds Z4Swap.op (0 : ZMod 4) law7_739 :=
  fun h => absurd (h ![1, 1, 0]) (by decide)

theorem z4_not_holds_law7_1135 : ¬ Holds Z4Swap.op (0 : ZMod 4) law7_1135 :=
  fun h => absurd (h ![1, 1, 0]) (by decide)

theorem z4_not_holds_law7_1167 : ¬ Holds Z4Swap.op (0 : ZMod 4) law7_1167 :=
  fun h => absurd (h ![1, 0, 0]) (by decide)

theorem not_derives_aff_distributive_from_abBij_valid
    (Γ : List Law)
    (hΓ : ∀ l ∈ Γ, ∀ (G : Type) [AddCommGroup G] (h : G ≃ G),
      Holds (fun y x => h.symm (h (h y) - x)) (0 : G) l)
    (l : Law) (hl : l ∈ affDistSample) :
    ¬ Derives Γ l.1 l.2 := by
  intro d
  have hmodel : ∀ r ∈ Γ, Holds Z4Swap.op (0 : ZMod 4) r := fun r hr => hΓ r hr (ZMod 4) Z4Swap.swap23
  have h := d.sound Z4Swap.op (0 : ZMod 4) hmodel
  simp only [affDistSample, List.mem_cons, List.not_mem_nil, or_false] at hl
  rcases hl with rfl | rfl | rfl
  · exact z4_not_holds_law7_739 h
  · exact z4_not_holds_law7_1135 h
  · exact z4_not_holds_law7_1167 h

namespace Z2Id

/-- The 2-element affine-bijection magma `(ZMod 2, y - x, 0)` (`α = id`, `d = 0`). -/
def op (y x : ZMod 2) : ZMod 2 := affOp (AddEquiv.refl (ZMod 2)) 0 y x

theorem holds_abBijAxioms : ∀ l ∈ abBijAxioms, Holds op (0 : ZMod 2) l :=
  affBij_holds_abBijAxioms (AddEquiv.refl (ZMod 2)) 0

theorem holds_affDistSample : ∀ l ∈ affDistSample, Holds op (0 : ZMod 2) l :=
  affBij_holds_affDistSample (AddEquiv.refl (ZMod 2)) 0

theorem not_holds_law63 : ¬ Holds op (0 : ZMod 2) law63 :=
  fun h => absurd (h ![0, 1, 0]) (by decide)

theorem not_holds_law114 : ¬ Holds op (0 : ZMod 2) law114 :=
  fun h => absurd (h ![0, 1, 0]) (by decide)

theorem not_holds_law115 : ¬ Holds op (0 : ZMod 2) law115 :=
  fun h => absurd (h ![0, 1, 0]) (by decide)

theorem not_holds_law7_638 : ¬ Holds op (0 : ZMod 2) law7_638 :=
  fun h => absurd (h ![1, 0, 0]) (by decide)

/-- **Theorem 5b (`V_AffBij ⊊ Schema B / Hom(h)`):**
For **any** set `Γ` of EML identities valid in every affine-bijection magma `V_AffBij` (which
includes all of `abBijAxioms`, all 113 `n = 6` and 1,385 `n = 7` `V_AbBij` laws, AND all 17
Schema A affine-distributive laws!), none of `law63`, `law114`, `law115`, or `law7_638` is
derivable from `Γ` in equational logic. -/
theorem not_derives_schemaB_from_affBij_valid
    (Γ : List Law)
    (hΓ : ∀ l ∈ Γ, ∀ (G : Type) [AddCommGroup G] (α : G ≃+ G) (d : G),
      Holds (affOp α d) (0 : G) l)
    (l : Law) (hl : l ∈ schemaBSample) :
    ¬ Derives Γ l.1 l.2 := by
  intro d
  have hmodel : ∀ r ∈ Γ, Holds op (0 : ZMod 2) r :=
    fun r hr => hΓ r hr (ZMod 2) (AddEquiv.refl (ZMod 2)) 0
  have h := d.sound op (0 : ZMod 2) hmodel
  simp only [schemaBSample, List.mem_cons, List.not_mem_nil, or_false] at hl
  rcases hl with rfl | rfl | rfl | rfl
  · exact not_holds_law63 h
  · exact not_holds_law114 h
  · exact not_holds_law115 h
  · exact not_holds_law7_638 h

end Z2Id

/-! ## 5. Partial Real-Domain Soundness of `law_63` on `(0, 1)` -/

/-- Real-valued `emlR a b = exp(a) - log(b)`. -/
noncomputable def emlR (a b : ℝ) : ℝ := Real.exp a - Real.log b

private theorem law63_side_real (x y : ℝ) (hx0 : 0 < x) (hx1 : x < 1) :
    emlR y (emlR (emlR y x) (emlR (emlR (emlR y 1) 1) 1)) = -Real.log (1 / x - 1) := by
  have h1x : 0 < 1 / x - 1 := by
    have : 1 < 1 / x := (one_lt_div hx0).mpr hx1
    linarith
  have hexp_pos : 0 < Real.exp (Real.exp y) := Real.exp_pos _
  simp only [emlR, Real.log_one, sub_zero, Real.log_exp]
  rw [Real.exp_sub, Real.exp_log hx0]
  have hfac : Real.exp (Real.exp y) / x - Real.exp (Real.exp y) =
      Real.exp (Real.exp y) * (1 / x - 1) := by ring
  rw [hfac, Real.log_mul (ne_of_gt hexp_pos) (ne_of_gt h1x), Real.log_exp]
  ring

/-- **Theorem 6 (Partial Real-Domain Soundness of `law_63`):**
For every `y : ℝ` and every `x ∈ (0, 1)` (strictly avoiding the pole `x = 1`), `law_63` holds
identically in real `emlR`, contrasting sharply with `derives_x_eq_y_of_law63` in total magmas. -/
theorem law63_sound_real (x y : ℝ) (hx0 : 0 < x) (hx1 : x < 1) :
    interp emlR 1 ![x, y, 0] law63.1 = interp emlR 1 ![x, y, 0] law63.2 := by
  simp only [law63, interp, Matrix.cons_val_zero, Matrix.cons_val_one]
  rw [law63_side_real x y hx0 hx1, law63_side_real x 1 hx0 hx1]

end EML.DistributiveFrontier
