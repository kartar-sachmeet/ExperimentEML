import EML.Basic
import Mathlib.Algebra.Group.Defs
import Mathlib.Data.ZMod.Defs
import Mathlib.Tactic.Abel

/-!
# EML Equational Frontier: Abelian-Inversion Variety, `STS(9)` Separation, and Distributive Obstruction

This file establishes four foundational results on the equational theory of the single binary
operator `eml(a, b) = exp(a) - log(b)` with constant `1`:

1. **Analytic soundness of the 3-variable global size-5 law `law10z` (`law10z_sound_complex`):**
   `eml(L(eml(z, y)), x) = eml(L(eml(z, x)), y)` holds **globally** in flat `Complex` `EML.eml`
   (zero strip or real-line guard, requiring only `eml z y ≠ 0` and `eml z x ≠ 0`).

2. **Exact characterization of the Abelian-Inversion variety `V_AbBij` (`abBij_of_axioms`,
   `axioms_of_abBij`):**
   A magma `(M, op, c1)` satisfies the four axioms `abBijAxioms = [law0, law1, law6, law10z]`
   **if and only if** `M` carries an Abelian group structure `(M, +, -, 0)` with `0 = c1` and a
   bijection `h : M ≃ M` (`h u = op u c1`) such that `op y x = h.symm (h (h y) - x)`.
   Consequently, all 17 size-`≤ 5` laws and all 10 previously undecided size-6 Wilkie candidates
   (`law_48 .. law_111`) hold in every model of `abBijAxioms` (`abBij_entails_undecided_w6`).
   We also prove directly that `{law0, law1, law6, law10}` already entails `law13` in every magma
   (`law13_of_law0_law1_law6_law10`).

3. **Complete separation of `law10z` and all 10 undecided size-6 Wilkie candidates from all 17
   size-`≤ 5` laws (`sts_separation`, `not_derives_undecided_w6_and_law10z`):**
   The 10-element non-associative Steiner loop `STS(9)` (affine plane `AG(2, 3)` plus identity `0`)
   twisted by the involution `h = (0 1)(2 3)` satisfies **all 17** laws of size `≤ 5` in
   `laws/rules_n6_xy.json` (`law_0 .. law_16`, including guarded real-line laws unconditionally)
   while simultaneously falsifying `law10z` and **all 10** undecided size-6 Wilkie candidates
   (`law_48, law_53, law_55, law_58, law_59, law_60, law_61, law_77, law_80, law_111`).

4. **Universal separation of the distributive frontier (`law_63, law_114, law_115`) from the entire
   variety `V_AbBij` (`z4_separation`, `not_derives_distributive_n6_from_abBij_valid`):**
   The 4-element Abelian-Inversion magma `(ZMod 4, opZ4, 0)` with `opZ4 y x = swap23 (y - x)` lies
   in `V_AbBij` and falsifies all three size-6 distributive laws `law_63, law_114, law_115`.
   Hence none of them is derivable in equational logic from **any** set of `V_AbBij`-valid EML
   identities of arbitrary size and arity.
-/

namespace EML.WilkieFrontier

/-! ## 1. Term language and Birkhoff equational logic -/

inductive Term : Type
  | one : Term
  | var : Fin 3 → Term
  | eml : Term → Term → Term
  deriving DecidableEq, Repr

def interp {M : Type*} (op : M → M → M) (c1 : M) (env : Fin 3 → M) : Term → M
  | .one     => c1
  | .var i   => env i
  | .eml a b => op (interp op c1 env a) (interp op c1 env b)

def subst (σ : Fin 3 → Term) : Term → Term
  | .one     => .one
  | .var i   => σ i
  | .eml a b => .eml (subst σ a) (subst σ b)

theorem interp_subst {M : Type*} (op : M → M → M) (c1 : M)
    (env : Fin 3 → M) (σ : Fin 3 → Term) :
    ∀ t, interp op c1 env (subst σ t) = interp op c1 (fun i => interp op c1 env (σ i)) t
  | .one     => rfl
  | .var _   => rfl
  | .eml a b => by simp only [subst, interp, interp_subst op c1 env σ a, interp_subst op c1 env σ b]

abbrev Law := Term × Term

def Holds {M : Type*} (op : M → M → M) (c1 : M) (l : Law) : Prop :=
  ∀ env, interp op c1 env l.1 = interp op c1 env l.2

/-- Standard equational deduction from a list of axioms `Γ`. -/
inductive Derives (Γ : List Law) : Term → Term → Prop
  | ax    {l : Law} (hl : l ∈ Γ) (σ : Fin 3 → Term) : Derives Γ (subst σ l.1) (subst σ l.2)
  | refl  (t : Term) : Derives Γ t t
  | symm  {s t : Term} : Derives Γ s t → Derives Γ t s
  | trans {r s t : Term} : Derives Γ r s → Derives Γ s t → Derives Γ r t
  | congr {a b c d : Term} : Derives Γ a b → Derives Γ c d → Derives Γ (.eml a c) (.eml b d)

theorem Derives.sound {M : Type*} (op : M → M → M) (c1 : M) {Γ : List Law}
    (hΓ : ∀ l ∈ Γ, Holds op c1 l) {s t : Term} (d : Derives Γ s t) :
    Holds op c1 (s, t) := by
  induction d with
  | ax hl σ =>
    intro env
    rw [interp_subst, interp_subst]
    exact hΓ _ hl _
  | refl _ => intro _; rfl
  | symm _ ih => intro env; exact (ih env).symm
  | trans _ _ ih1 ih2 => intro env; exact (ih1 env).trans (ih2 env)
  | congr _ _ ih1 ih2 => intro env; exact congrArg₂ op (ih1 env) (ih2 env)

/-! ## 2. Exact rulebook laws (`laws/rules_n6_xy.json`) and `law10z` -/

-- All 17 laws of size ≤ 5 from `laws/rules_n6_xy.json`
def law0 : Law :=
  (.eml (.var 1) (.eml (.eml (.var 1) (.var 0)) .one),
   .eml .one (.eml (.eml .one (.var 0)) .one))

def law1 : Law :=
  (.eml (.eml (.var 1) (.eml (.eml (.var 1) (.var 0)) .one)) .one, .var 0)

def law2 : Law :=
  (.eml (.eml (.var 1) (.eml (.eml (.var 1) .one) .one)) (.var 0),
   .eml (.eml .one (.eml (.eml .one .one) .one)) (.var 0))

def law3 : Law :=
  (.eml (.eml (.var 1) (.eml (.eml (.var 1) (.var 0)) .one)) (.var 0),
   .eml (.eml .one (.eml (.eml .one (.var 0)) .one)) (.var 0))

def law4 : Law :=
  (.eml (.eml (.var 0) (.eml (.eml (.var 0) (.var 0)) .one)) (.var 1),
   .eml (.eml .one (.eml (.eml .one (.var 0)) .one)) (.var 1))

def law5 : Law :=
  (.eml (.eml (.var 1) (.eml (.eml (.var 1) (.var 0)) .one)) (.var 1),
   .eml (.eml .one (.eml (.eml .one (.var 0)) .one)) (.var 1))

def law6 : Law :=
  (.eml .one (.eml (.eml .one (.eml (.var 0) .one)) .one), .var 0)

def law7 : Law :=
  (.eml (.eml (.var 1) (.eml (.eml (.var 1) (.eml .one .one)) .one)) (.var 0),
   .eml .one (.var 0))

def law8 : Law :=
  (.eml (.eml (.var 1) (.eml (.eml (.var 1) (.eml (.var 0) .one)) .one)) (.var 0),
   .eml (.var 0) (.var 0))

def law9 : Law :=
  (.eml (.eml .one (.eml (.eml .one (.eml (.var 0) .one)) .one)) (.var 1),
   .eml (.var 0) (.var 1))

def law10 : Law :=
  (.eml (.eml .one (.eml (.eml .one (.eml .one (.var 1))) .one)) (.var 0),
   .eml (.eml .one (.eml (.eml .one (.eml .one (.var 0))) .one)) (.var 1))

def law11 : Law :=
  (.eml (.eml .one (.eml (.eml .one (.eml (.var 0) (.var 1))) .one)) (.var 0),
   .eml (.eml .one (.eml (.eml .one (.eml (.var 0) (.var 0))) .one)) (.var 1))

def law12 : Law :=
  (.eml (.var 1) (.eml (.eml (.var 0) (.eml (.eml .one .one) .one)) .one),
   .eml .one (.eml (.eml (.var 0) (.eml (.eml (.var 1) .one) .one)) .one))

def law13 : Law :=
  (.eml (.var 1) (.eml (.eml .one (.eml (.eml (.var 0) .one) .one)) .one),
   .eml (.var 0) (.eml (.eml .one (.eml (.eml (.var 1) .one) .one)) .one))

def law14 : Law :=
  (.eml (.var 1) (.eml (.eml .one (.eml (.eml (.var 0) (.var 0)) .one)) .one),
   .eml (.var 0) (.eml (.eml .one (.eml (.eml (.var 1) (.var 0)) .one)) .one))

def law15 : Law :=
  (.eml (.var 1) (.eml (.eml (.var 0) (.eml (.eml .one (.var 0)) .one)) .one),
   .eml .one (.eml (.eml (.var 0) (.eml (.eml (.var 1) (.var 0)) .one)) .one))

def law16 : Law :=
  (.eml (.var 1) (.eml (.eml (.var 0) (.eml (.eml .one (.var 1)) .one)) .one),
   .eml .one (.eml (.eml (.var 0) (.eml (.eml (.var 1) (.var 1)) .one)) .one))

/-- 3-variable global size-5 generalization of `law_10` / `law_11`:
`eml(L(eml(z, y)), x) = eml(L(eml(z, x)), y)`. -/
def law10z : Law :=
  (.eml (.eml .one (.eml (.eml .one (.eml (.var 2) (.var 1))) .one)) (.var 0),
   .eml (.eml .one (.eml (.eml .one (.eml (.var 2) (.var 0))) .one)) (.var 1))

-- All 10 previously undecided size-6 Wilkie candidates from `laws/rules_n6_xy.json`
def law48 : Law :=
  (.eml (.var 1) (.eml (.eml (.var 0) (.eml (.eml (.eml .one .one) .one) .one)) .one),
   .eml (.eml .one .one) (.eml (.eml (.var 0) (.eml (.eml (.var 1) .one) .one)) .one))

def law53 : Law :=
  (.eml (.var 1) (.eml (.eml (.eml .one .one) (.eml (.eml (.var 0) .one) .one)) .one),
   .eml (.var 0) (.eml (.eml (.eml .one .one) (.eml (.eml (.var 1) .one) .one)) .one))

def law55 : Law :=
  (.eml (.var 1) (.eml (.eml (.var 0) (.eml (.eml .one (.eml .one .one)) .one)) .one),
   .eml .one (.eml (.eml (.var 0) (.eml (.eml (.var 1) (.eml .one .one)) .one)) .one))

def law58 : Law :=
  (.eml (.var 1) (.eml (.eml (.var 0) (.eml (.eml (.eml (.var 0) .one) .one) .one)) .one),
   .eml (.eml (.var 0) .one) (.eml (.eml (.var 0) (.eml (.eml (.var 1) .one) .one)) .one))

def law59 : Law :=
  (.eml (.var 0) (.eml (.eml (.var 1) (.eml (.eml (.eml (.var 0) .one) .one) .one)) .one),
   .eml (.eml (.var 0) .one) (.eml (.eml (.var 1) (.eml (.eml (.var 0) .one) .one)) .one))

def law60 : Law :=
  (.eml (.var 1) (.eml (.eml (.eml (.var 0) .one) (.eml (.eml (.var 0) .one) .one)) .one),
   .eml (.var 0) (.eml (.eml (.eml (.var 0) .one) (.eml (.eml (.var 1) .one) .one)) .one))

def law61 : Law :=
  (.eml (.var 1) (.eml (.eml .one (.eml (.eml (.var 0) (.eml .one .one)) .one)) .one),
   .eml (.var 0) (.eml (.eml .one (.eml (.eml (.var 1) (.eml .one .one)) .one)) .one))

def law77 : Law :=
  (.eml (.var 1) (.eml (.eml (.var 0) (.eml (.eml .one (.eml (.var 0) .one)) .one)) .one),
   .eml .one (.eml (.eml (.var 0) (.eml (.eml (.var 1) (.eml (.var 0) .one)) .one)) .one))

def law80 : Law :=
  (.eml (.var 1) (.eml (.eml (.var 0) (.eml (.eml .one (.eml (.var 1) .one)) .one)) .one),
   .eml .one (.eml (.eml (.var 0) (.eml (.eml (.var 1) (.eml (.var 1) .one)) .one)) .one))

def law111 : Law :=
  (.eml (.var 1) (.eml (.eml .one (.eml (.eml (.var 0) (.eml (.var 0) .one)) .one)) .one),
   .eml (.var 0) (.eml (.eml .one (.eml (.eml (.var 1) (.eml (.var 0) .one)) .one)) .one))

-- All 3 size-6 distributive (non-`V_AbBij`) laws from `laws/rules_n6_xy.json`
def law63 : Law :=
  (.eml (.var 1) (.eml (.eml (.var 1) (.var 0)) (.eml (.eml (.eml (.var 1) .one) .one) .one)),
   .eml .one (.eml (.eml .one (.var 0)) (.eml (.eml (.eml .one .one) .one) .one)))

def law114 : Law :=
  (.eml (.var 1) (.eml (.eml (.var 1) .one) (.eml (.eml (.eml (.var 1) (.var 0)) .one) .one)),
   .eml (.var 0) (.eml (.eml (.var 0) .one) (.eml (.eml (.eml (.var 0) (.var 0)) .one) .one)))

def law115 : Law :=
  (.eml (.var 1) (.eml (.eml (.var 1) (.var 0)) (.eml (.eml (.eml (.var 1) (.var 1)) .one) .one)),
   .eml (.var 0) (.eml (.eml (.var 0) (.var 0)) (.eml (.eml (.eml (.var 0) (.var 1)) .one) .one)))

def lawsLe5 : List Law :=
  [law0, law1, law2, law3, law4, law5, law6, law7, law8, law9,
   law10, law11, law12, law13, law14, law15, law16]

def undecidedW6 : List Law :=
  [law48, law53, law55, law58, law59, law60, law61, law77, law80, law111]

def distributiveN6 : List Law :=
  [law63, law114, law115]

def abBijAxioms : List Law :=
  [law0, law1, law6, law10z]

/-! ## 3. Analytic Soundness of `law10z` Globally on `ℂ` -/

private theorem complex_exp_L_eq (u : ℂ) (hu : u ≠ 0) :
    Complex.exp (EML.eml 1 (EML.eml (EML.eml 1 u) 1)) = u := by
  simp only [EML.eml, Complex.log_one, sub_zero]
  rw [Complex.exp_sub, Complex.exp_log (Complex.exp_ne_zero _),
      Complex.exp_sub, div_div_eq_mul_div,
      mul_div_cancel_left₀ _ (Complex.exp_ne_zero _)]
  exact Complex.exp_log hu

/-- **Theorem 1 (`law10z` is a global flat-plane `ℂ` identity):**
Without any strip or real-line guard, `law10z` holds on all of `ℂ` wherever the two inner
`eml` arguments are nonzero. -/
theorem law10z_sound_complex (x y z : ℂ)
    (hzy : EML.eml z y ≠ 0) (hzx : EML.eml z x ≠ 0) :
    interp EML.eml 1 ![x, y, z] law10z.1 = interp EML.eml 1 ![x, y, z] law10z.2 := by
  simp only [law10z, interp, Matrix.cons_val_zero, Matrix.cons_val_one, Matrix.cons_val]
  have h1 : EML.eml (EML.eml 1 (EML.eml (EML.eml 1 (EML.eml z y)) 1)) x =
      EML.eml z y - Complex.log x := by
    change Complex.exp (EML.eml 1 (EML.eml (EML.eml 1 (EML.eml z y)) 1)) - Complex.log x = _
    rw [complex_exp_L_eq (EML.eml z y) hzy]
  have h2 : EML.eml (EML.eml 1 (EML.eml (EML.eml 1 (EML.eml z x)) 1)) y =
      EML.eml z x - Complex.log y := by
    change Complex.exp (EML.eml 1 (EML.eml (EML.eml 1 (EML.eml z x)) 1)) - Complex.log y = _
    rw [complex_exp_L_eq (EML.eml z x) hzx]
  rw [h1, h2]
  simp only [EML.eml]
  ring

/-! ## 4. Exact Characterization of the Abelian-Inversion Variety `V_AbBij` -/

/-- A magma `(M, op, c1)` is in `V_AbBij` if there exists an Abelian group structure on `M` with
`0 = c1` and a bijection `h : M ≃ M` such that `op y x = h.symm (h (h y) - x)`. -/
def IsAbBij {M : Type*} (op : M → M → M) (c1 : M) : Prop :=
  ∃ (grp : AddCommGroup M) (h : M ≃ M),
    grp.zero = c1 ∧ ∀ y x : M, op y x = h.symm (grp.sub (h (h y)) x)

/-- **Theorem 2a (Forward Characterization):**
Every magma satisfying `abBijAxioms = [law0, law1, law6, law10z]` is an Abelian-Inversion magma
`op y x = h.symm (h (h y) - x)` with `0 = c1` and `h u = op u c1`. -/
theorem abBij_of_axioms {M : Type*} (op : M → M → M) (c1 : M)
    (h0 : Holds op c1 law0) (h1 : Holds op c1 law1)
    (h6 : Holds op c1 law6) (h10z : Holds op c1 law10z) :
    IsAbBij op c1 := by
  let hf : M → M := fun u => op u c1
  let Lf : M → M := fun u => op c1 (op (op c1 u) c1)
  have hL : ∀ x, hf (Lf x) = x := fun x => h1 ![x, c1, c1]
  have Lh : ∀ x, Lf (hf x) = x := fun x => h6 ![x, c1, c1]
  let h : M ≃ M := ⟨hf, Lf, Lh, hL⟩
  have hR : ∀ y x, op y (hf (op y x)) = Lf x := fun y x => h0 ![x, y, c1]
  -- Define subtraction `a ⊖ b := h (op (L (L a)) b)`
  let subOp : M → M → M := fun a b => h (op (h.symm (h.symm a)) b)
  have h_op : ∀ y x, op y x = h.symm (subOp (h (h y)) x) := by
    intro y x
    simp only [subOp, Equiv.symm_apply_apply]
  have h_sub_zero : ∀ a, subOp a c1 = a := by
    intro a
    change hf (op (Lf (Lf a)) c1) = a
    change hf (hf (Lf (Lf a))) = a
    rw [hL, hL]
  have h_sub_self_left : ∀ a b, subOp a (subOp a b) = b := by
    intro a b
    change hf (op (Lf (Lf a)) (hf (op (Lf (Lf a)) b))) = b
    rw [hR, hL]
  have h_sub_rcomm : ∀ a b c, subOp (subOp a b) c = subOp (subOp a c) b := by
    intro a b c
    have h10 := congrArg hf (h10z ![c, b, Lf (Lf a)])
    simpa only [law10z, interp, Matrix.cons_val_zero, Matrix.cons_val_one, Matrix.cons_val,
      subOp, h, hf, Lf, Equiv.coe_fn_mk, Equiv.coe_fn_symm_mk, hL, Lh] using h10
  let negOp : M → M := fun x => subOp c1 x
  let addOp : M → M → M := fun x y => subOp x (negOp y)
  have h_neg_neg : ∀ x, negOp (negOp x) = x := fun x => h_sub_self_left c1 x
  have h_sub_self : ∀ x, subOp x x = c1 := by
    intro x
    have := h_sub_self_left x c1
    rwa [h_sub_zero] at this
  have h_neg_zero : negOp c1 = c1 := h_sub_self c1
  have h_add_zero : ∀ x, addOp x c1 = x := by
    intro x; simp only [addOp, h_neg_zero, h_sub_zero]
  have h_add_neg : ∀ x, addOp x (negOp x) = c1 := by
    intro x; simp only [addOp, h_neg_neg, h_sub_self]
  have h_neg_sub : ∀ b c, addOp (negOp b) c = subOp c b := by
    intro b c
    calc addOp (negOp b) c
        = subOp (subOp c1 b) (subOp c1 c) := rfl
      _ = subOp (subOp c1 (subOp c1 c)) b := h_sub_rcomm c1 b (subOp c1 c)
      _ = subOp c b := by rw [h_sub_self_left]
  have h_add_comm : ∀ x y, addOp x y = addOp y x := by
    intro x y
    calc addOp x y
        = addOp (negOp (negOp x)) y := by rw [h_neg_neg]
      _ = subOp y (negOp x) := h_neg_sub (negOp x) y
      _ = addOp y x := rfl
  have h_zero_add : ∀ x, addOp c1 x = x := by
    intro x; rw [h_add_comm, h_add_zero]
  have h_neg_add : ∀ x, addOp (negOp x) x = c1 := by
    intro x; rw [h_add_comm, h_add_neg]
  have h_add_assoc : ∀ x y z, addOp (addOp x y) z = addOp x (addOp y z) := by
    intro x y z
    calc addOp (addOp x y) z
        = subOp (addOp y x) (negOp z) := by rw [h_add_comm x y]
      _ = subOp (subOp y (negOp x)) (negOp z) := rfl
      _ = subOp (subOp y (negOp z)) (negOp x) := h_sub_rcomm y (negOp x) (negOp z)
      _ = addOp (addOp y z) x := rfl
      _ = addOp x (addOp y z) := h_add_comm _ x
  have h_sub_eq : ∀ a b, subOp a b = addOp a (negOp b) := by
    intro a b; simp only [addOp, h_neg_neg]
  letI : Zero M := ⟨c1⟩
  letI : Add M := ⟨addOp⟩
  letI : Neg M := ⟨negOp⟩
  letI : Sub M := ⟨subOp⟩
  let grp : AddCommGroup M :=
    { add := addOp
      zero := c1
      neg := negOp
      sub := subOp
      add_assoc := h_add_assoc
      zero_add := h_zero_add
      add_zero := h_add_zero
      add_comm := h_add_comm
      neg_add_cancel := h_neg_add
      sub_eq_add_neg := h_sub_eq
      nsmul := nsmulRec
      zsmul := zsmulRec }
  exact ⟨grp, h, rfl, h_op⟩

/-- **Theorem 2b (Converse Characterization):**
Every Abelian-Inversion magma `op y x = h.symm (h (h y) - x)` with `c1 = 0` satisfies all four
axioms `abBijAxioms = [law0, law1, law6, law10z]`. -/
theorem axioms_of_abBij {G : Type*} [AddCommGroup G] (h : G ≃ G) :
    ∀ l ∈ abBijAxioms, Holds (fun y x => h.symm (h (h y) - x)) (0 : G) l := by
  intro l hl
  simp only [abBijAxioms, List.mem_cons, List.not_mem_nil, or_false] at hl
  rcases hl with rfl | rfl | rfl | rfl
  · intro env; simp [law0, interp]
  · intro env; simp [law1, interp]
  · intro env; simp [law6, interp]
  · intro env
    simp only [law10z, interp, sub_zero, sub_sub_cancel, Equiv.apply_symm_apply, Equiv.symm_apply_apply]
    congr 1; abel

private theorem abBij_entails_undecided_w6_of_group {G : Type*} [AddCommGroup G] (h : G ≃ G) :
    ∀ l ∈ undecidedW6, Holds (fun y x => h.symm (h (h y) - x)) (0 : G) l := by
  intro l hl
  simp only [undecidedW6, List.mem_cons, List.not_mem_nil, or_false] at hl
  rcases hl with rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl <;>
    (intro env; simp only [law48, law53, law55, law58, law59, law60, law61, law77, law80, law111,
      interp, sub_zero, Equiv.apply_symm_apply, Equiv.symm_apply_apply]; congr 1; abel)

/-- Every model of `abBijAxioms = [law0, law1, law6, law10z]` satisfies all 10 previously
undecided size-6 Wilkie candidates (`law48 .. law111`). -/
theorem abBij_entails_undecided_w6 {M : Type*} (op : M → M → M) (c1 : M)
    (hax : ∀ l ∈ abBijAxioms, Holds op c1 l) :
    ∀ l ∈ undecidedW6, Holds op c1 l := by
  have h0 : Holds op c1 law0 := hax _ (by simp [abBijAxioms])
  have h1 : Holds op c1 law1 := hax _ (by simp [abBijAxioms])
  have h6 : Holds op c1 law6 := hax _ (by simp [abBijAxioms])
  have h10z : Holds op c1 law10z := hax _ (by simp [abBijAxioms])
  rcases abBij_of_axioms op c1 h0 h1 h6 h10z with ⟨grp, h, hc1, hop⟩
  letI : AddCommGroup M := grp
  have hop_eq : op = fun y x => h.symm (h (h y) - x) := funext fun y => funext fun x => hop y x
  have hc1_eq : c1 = (0 : M) := hc1.symm
  rw [hop_eq, hc1_eq]
  exact abBij_entails_undecided_w6_of_group h

/-- **Bonus Collapse Theorem (`law13` from `{law0, law1, law6, law10}`):**
In any magma (finite or infinite), `{law0, law1, law6, law10}` already implies `law13`.
Hence in every finite magma, `law1 + law10` already implies `law13`. -/
theorem law13_of_law0_law1_law6_law10 {M : Type*} (op : M → M → M) (c1 : M)
    (h0 : Holds op c1 law0) (h1 : Holds op c1 law1)
    (h6 : Holds op c1 law6) (h10 : Holds op c1 law10) :
    Holds op c1 law13 := by
  let hf : M → M := fun u => op u c1
  let Lf : M → M := fun u => op c1 (op (op c1 u) c1)
  have hL : ∀ x, hf (Lf x) = x := fun x => h1 ![x, c1, c1]
  have Lh : ∀ x, Lf (hf x) = x := fun x => h6 ![x, c1, c1]
  have hR : ∀ y x, op y (hf (op y x)) = Lf x := fun y x => h0 ![x, y, c1]
  -- Define involution `g y x := hf (op y x)` and symmetric table `M_sym a b := g (Lf (Lf (g c1 a))) b`
  let g : M → M → M := fun y x => hf (op y x)
  have hg_inv : ∀ y x, g y (g y x) = x := fun y x => by
    change hf (op y (hf (op y x))) = x
    rw [hR, hL]
  have hg_c1 : ∀ y, g y c1 = hf (hf y) := fun _ => rfl
  have hg_sym : ∀ a b, g (Lf (op c1 b)) a = g (Lf (op c1 a)) b := fun a b => by
    exact congrArg hf (h10 ![a, b, c1])
  -- Notice `op c1 u = Lf (g c1 u)`, so `Lf (op c1 u) = Lf (Lf (g c1 u))`
  have h_op_eq : ∀ y x, op y x = Lf (g y x) := fun y x => (Lh (op y x)).symm
  -- Rewrite `law13` via `g`: LHS = `Lf (g y (g c1 (hf (hf x))))`, RHS = `Lf (g x (g c1 (hf (hf y))))`
  intro env
  let x := env 0
  let y := env 1
  have h_key : ∀ u, Lf (op c1 (g c1 (hf (hf u)))) = u := fun u => by
    rw [h_op_eq c1, hg_inv, Lh, Lh]
  have h_g_eq : g y (g c1 (hf (hf x))) = g x (g c1 (hf (hf y))) := by
    calc g y (g c1 (hf (hf x)))
        = g (Lf (op c1 (g c1 (hf (hf y))))) (g c1 (hf (hf x))) := by rw [h_key y]
      _ = g (Lf (op c1 (g c1 (hf (hf x))))) (g c1 (hf (hf y))) := hg_sym _ _
      _ = g x (g c1 (hf (hf y))) := by rw [h_key x]
  change op y (hf (op c1 (hf (hf x)))) = op x (hf (op c1 (hf (hf y))))
  rw [h_op_eq y, h_op_eq x]
  exact congrArg Lf h_g_eq

/-! ## 5. The 10-Element Affine-Plane Steiner Loop `STS(9)` Counter-Model -/

namespace STS9

/-- The Steiner loop of order 10 on `{0} ∪ AG(2, 3)`.
`0` is the identity, `x * x = 0`, and distinct nonzero elements `a, b` represent points
`((a-1)/3, (a-1)%3)` and `((b-1)/3, (b-1)%3)` in `AG(2, 3) = (Z/3Z)²`, multiplying to the third
collinear point `(-p - q) mod 3`. -/
def steinerLoop (a b : Fin 10) : Fin 10 :=
  if a.val = 0 then b
  else if b.val = 0 then a
  else if a.val = b.val then 0
  else
    let p := a.val - 1
    let q := b.val - 1
    let x := (6 - (p / 3 + q / 3)) % 3
    let y := (6 - (p % 3 + q % 3)) % 3
    ⟨1 + 3 * x + y, by omega⟩

/-- Involution `h = (0 1)(2 3)` on `Fin 10`. -/
def hTwist (x : Fin 10) : Fin 10 :=
  match x.val with
  | 0 => 1
  | 1 => 0
  | 2 => 3
  | 3 => 2
  | _ => x

/-- Twisted Steiner-loop magma: `op y x = hTwist (steinerLoop y x)`, with `c1 = 0`. -/
def op (y x : Fin 10) : Fin 10 := hTwist (steinerLoop y x)

/-- Reduce checking a 2-variable law on `Fin 10` from `Fin 3 → Fin 10` (1000 envs) to `100` pairs. -/
private def eval2 (x y : Fin 10) : Term → Fin 10
  | .one     => 0
  | .var 0   => x
  | .var 1   => y
  | .var 2   => 0
  | .eml a b => op (eval2 x y a) (eval2 x y b)

private def isTwoVar : Term → Bool
  | .one     => true
  | .var 0   => true
  | .var 1   => true
  | .var 2   => false
  | .eml a b => isTwoVar a && isTwoVar b

private theorem interp_eq_eval2 (env : Fin 3 → Fin 10) :
    ∀ t, isTwoVar t = true → interp op 0 env t = eval2 (env 0) (env 1) t
  | .one, _     => rfl
  | .var 0, _   => rfl
  | .var 1, _   => rfl
  | .var 2, h   => by simp [isTwoVar] at h
  | .eml a b, h => by
    simp only [isTwoVar, Bool.and_eq_true] at h
    simp only [interp, eval2, interp_eq_eval2 env a h.1, interp_eq_eval2 env b h.2]

private theorem holds_of_eval2 (l : Law)
    (h2l : isTwoVar l.1 = true) (h2r : isTwoVar l.2 = true)
    (heq : ∀ x y : Fin 10, eval2 x y l.1 = eval2 x y l.2) :
    Holds op 0 l := by
  intro env
  rw [interp_eq_eval2 env l.1 h2l, interp_eq_eval2 env l.2 h2r]
  exact heq (env 0) (env 1)

private theorem holds_law0 : Holds op 0 law0 := holds_of_eval2 _ rfl rfl (by decide)
private theorem holds_law1 : Holds op 0 law1 := holds_of_eval2 _ rfl rfl (by decide)
private theorem holds_law2 : Holds op 0 law2 := holds_of_eval2 _ rfl rfl (by decide)
private theorem holds_law3 : Holds op 0 law3 := holds_of_eval2 _ rfl rfl (by decide)
private theorem holds_law4 : Holds op 0 law4 := holds_of_eval2 _ rfl rfl (by decide)
private theorem holds_law5 : Holds op 0 law5 := holds_of_eval2 _ rfl rfl (by decide)
private theorem holds_law6 : Holds op 0 law6 := holds_of_eval2 _ rfl rfl (by decide)
private theorem holds_law7 : Holds op 0 law7 := holds_of_eval2 _ rfl rfl (by decide)
private theorem holds_law8 : Holds op 0 law8 := holds_of_eval2 _ rfl rfl (by decide)
private theorem holds_law9 : Holds op 0 law9 := holds_of_eval2 _ rfl rfl (by decide)
private theorem holds_law10 : Holds op 0 law10 := holds_of_eval2 _ rfl rfl (by decide)
private theorem holds_law11 : Holds op 0 law11 := holds_of_eval2 _ rfl rfl (by decide)
private theorem holds_law12 : Holds op 0 law12 := holds_of_eval2 _ rfl rfl (by decide)
private theorem holds_law13 : Holds op 0 law13 := holds_of_eval2 _ rfl rfl (by decide)
private theorem holds_law14 : Holds op 0 law14 := holds_of_eval2 _ rfl rfl (by decide)
private theorem holds_law15 : Holds op 0 law15 := holds_of_eval2 _ rfl rfl (by decide)
private theorem holds_law16 : Holds op 0 law16 := holds_of_eval2 _ rfl rfl (by decide)

theorem holds_all_le5 : ∀ l ∈ lawsLe5, Holds op 0 l := by
  intro l hl
  simp only [lawsLe5, List.mem_cons, List.not_mem_nil, or_false] at hl
  rcases hl with rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl |
      rfl | rfl | rfl | rfl | rfl | rfl | rfl
  · exact holds_law0
  · exact holds_law1
  · exact holds_law2
  · exact holds_law3
  · exact holds_law4
  · exact holds_law5
  · exact holds_law6
  · exact holds_law7
  · exact holds_law8
  · exact holds_law9
  · exact holds_law10
  · exact holds_law11
  · exact holds_law12
  · exact holds_law13
  · exact holds_law14
  · exact holds_law15
  · exact holds_law16

theorem not_holds_law10z : ¬ Holds op 0 law10z :=
  fun h => absurd (h ![1, 2, 4]) (by decide)

theorem not_holds_law48 : ¬ Holds op 0 law48 :=
  fun h => absurd (h ![2, 4, 0]) (by decide)

theorem not_holds_law53 : ¬ Holds op 0 law53 :=
  fun h => absurd (h ![2, 4, 0]) (by decide)

theorem not_holds_law55 : ¬ Holds op 0 law55 :=
  fun h => absurd (h ![2, 4, 0]) (by decide)

theorem not_holds_law58 : ¬ Holds op 0 law58 :=
  fun h => absurd (h ![2, 4, 0]) (by decide)

theorem not_holds_law59 : ¬ Holds op 0 law59 :=
  fun h => absurd (h ![2, 4, 0]) (by decide)

theorem not_holds_law60 : ¬ Holds op 0 law60 :=
  fun h => absurd (h ![2, 4, 0]) (by decide)

theorem not_holds_law61 : ¬ Holds op 0 law61 :=
  fun h => absurd (h ![2, 4, 0]) (by decide)

theorem not_holds_law77 : ¬ Holds op 0 law77 :=
  fun h => absurd (h ![2, 4, 0]) (by decide)

theorem not_holds_law80 : ¬ Holds op 0 law80 :=
  fun h => absurd (h ![4, 2, 0]) (by decide)

theorem not_holds_law111 : ¬ Holds op 0 law111 :=
  fun h => absurd (h ![2, 4, 0]) (by decide)

/-- **Theorem 3 (Complete Separation of `law10z` and all 10 undecided size-6 Wilkie candidates
from all 17 size-`≤ 5` laws):**
None of `law10z, law48, law53, law55, law58, law59, law60, law61, law77, law80, law111` is
derivable in equational logic from `lawsLe5 = [law0, ..., law16]`, even when all guarded real-line
laws of size `≤ 5` are assumed unconditionally. -/
theorem not_derives_undecided_w6_and_law10z (l : Law) (hl : l ∈ law10z :: undecidedW6) :
    ¬ Derives lawsLe5 l.1 l.2 := by
  intro d
  have h := d.sound op 0 holds_all_le5
  simp only [undecidedW6, List.mem_cons, List.not_mem_nil, or_false] at hl
  rcases hl with rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl
  · exact not_holds_law10z h
  · exact not_holds_law48 h
  · exact not_holds_law53 h
  · exact not_holds_law55 h
  · exact not_holds_law58 h
  · exact not_holds_law59 h
  · exact not_holds_law60 h
  · exact not_holds_law61 h
  · exact not_holds_law77 h
  · exact not_holds_law80 h
  · exact not_holds_law111 h

end STS9

/-! ## 6. The 4-Element Abelian-Inversion Counter-Model Separating the Distributive Frontier -/

namespace Z4Swap

/-- Transposition `swap23 = (2 3)` as an involution on `ZMod 4`. -/
def swap23Fun : ZMod 4 → ZMod 4
  | 0 => 0
  | 1 => 1
  | 2 => 3
  | 3 => 2

theorem swap23_invol (x : ZMod 4) : swap23Fun (swap23Fun x) = x := by
  fin_cases x <;> rfl

def swap23 : ZMod 4 ≃ ZMod 4 :=
  ⟨swap23Fun, swap23Fun, swap23_invol, swap23_invol⟩

/-- `op y x = swap23 (swap23 (swap23 y) - x) = swap23 (y - x)` on `ZMod 4`. -/
def op (y x : ZMod 4) : ZMod 4 :=
  swap23.symm (swap23 (swap23 y) - x)

theorem isAbBij_op : IsAbBij op (0 : ZMod 4) :=
  ⟨inferInstance, swap23, rfl, fun _ _ => rfl⟩

theorem holds_abBij : ∀ l ∈ abBijAxioms, Holds op (0 : ZMod 4) l :=
  axioms_of_abBij swap23

theorem not_holds_law63 : ¬ Holds op (0 : ZMod 4) law63 :=
  fun h => absurd (h ![0, 1, 0]) (by decide)

theorem not_holds_law114 : ¬ Holds op (0 : ZMod 4) law114 :=
  fun h => absurd (h ![0, 1, 0]) (by decide)

theorem not_holds_law115 : ¬ Holds op (0 : ZMod 4) law115 :=
  fun h => absurd (h ![0, 1, 0]) (by decide)

/-- **Theorem 4 (Universal Separation of the Distributive Frontier from `V_AbBij`):**
For **any** set `Γ` of EML identities that hold in every Abelian-Inversion magma (in particular
`abBijAxioms`, or all 113 non-distributive size-`≤ 6` laws, or all 1,385 non-distributive size-7
laws, or any finite/infinite subset of `Th(V_AbBij)` of arbitrary arity), none of the three
size-6 distributive laws `law_63, law_114, law_115` is derivable from `Γ` in equational logic. -/
theorem not_derives_distributive_n6_from_abBij_valid
    (Γ : List Law)
    (hΓ : ∀ l ∈ Γ, ∀ (G : Type) [AddCommGroup G] (h : G ≃ G),
      Holds (fun y x => h.symm (h (h y) - x)) (0 : G) l)
    (l : Law) (hl : l ∈ distributiveN6) :
    ¬ Derives Γ l.1 l.2 := by
  intro d
  have hmodel : ∀ r ∈ Γ, Holds op (0 : ZMod 4) r := fun r hr => hΓ r hr (ZMod 4) swap23
  have h := d.sound op (0 : ZMod 4) hmodel
  simp only [distributiveN6, List.mem_cons, List.not_mem_nil, or_false] at hl
  rcases hl with rfl | rfl | rfl
  · exact not_holds_law63 h
  · exact not_holds_law114 h
  · exact not_holds_law115 h

theorem not_derives_distributive_n6_from_abBijAxioms (l : Law) (hl : l ∈ distributiveN6) :
    ¬ Derives abBijAxioms l.1 l.2 :=
  not_derives_distributive_n6_from_abBij_valid abBijAxioms
    (fun r hr _ _ h => axioms_of_abBij h r hr) l hl

end Z4Swap

end EML.WilkieFrontier
