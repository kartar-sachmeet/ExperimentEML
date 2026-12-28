import EML.Substitution
import Mathlib.Data.Fintype.EquivFin

/-! # Separating `law_7`, `law_8`, `law_9` from the smaller EML laws

The laws are the trees of `laws/rules_n6_xy.json` (`x = var 0`, `y = var 1`),
read in an arbitrary magma `(M, op, c)`: `Tree.eml` is `op` and `Tree.one` is
`c`.  With `h u = op u c`:

* `law_1` with `law_6`, or with `law_0`, both taken without their guards, makes
  `h` injective and gives `law_7 .. law_9` in every magma;
* `law_1` alone gives them in every finite magma;
* `law_1 .. law_5` do **not** give them: `op` on `ℕ` below satisfies the five
  and falsifies all three, so none of the three is derivable (`not_derives`).

Check with `cd lean && lake env lean ../experiments/eml_math_frontier/WilkieMagma.lean`.
-/
namespace EML.WilkieMagma

open EML

abbrev Law := Tree × Tree

local notation "𝟙" => Tree.one
local notation "X" => Tree.var 0
local notation "Y" => Tree.var 1
local infixl:70 " ⋆ " => Tree.eml

def law0 : Law := (Y ⋆ (Y ⋆ X ⋆ 𝟙), 𝟙 ⋆ (𝟙 ⋆ X ⋆ 𝟙))
def law1 : Law := (Y ⋆ (Y ⋆ X ⋆ 𝟙) ⋆ 𝟙, X)
def law2 : Law := (Y ⋆ (Y ⋆ 𝟙 ⋆ 𝟙) ⋆ X, 𝟙 ⋆ (𝟙 ⋆ 𝟙 ⋆ 𝟙) ⋆ X)
def law3 : Law := (Y ⋆ (Y ⋆ X ⋆ 𝟙) ⋆ X, 𝟙 ⋆ (𝟙 ⋆ X ⋆ 𝟙) ⋆ X)
def law4 : Law := (X ⋆ (X ⋆ X ⋆ 𝟙) ⋆ Y, 𝟙 ⋆ (𝟙 ⋆ X ⋆ 𝟙) ⋆ Y)
def law5 : Law := (Y ⋆ (Y ⋆ X ⋆ 𝟙) ⋆ Y, 𝟙 ⋆ (𝟙 ⋆ X ⋆ 𝟙) ⋆ Y)
def law6 : Law := (𝟙 ⋆ (𝟙 ⋆ (X ⋆ 𝟙) ⋆ 𝟙), X)
def law7 : Law := (Y ⋆ (Y ⋆ (𝟙 ⋆ 𝟙) ⋆ 𝟙) ⋆ X, 𝟙 ⋆ X)
def law8 : Law := (Y ⋆ (Y ⋆ (X ⋆ 𝟙) ⋆ 𝟙) ⋆ X, X ⋆ X)
def law9 : Law := (𝟙 ⋆ (𝟙 ⋆ (X ⋆ 𝟙) ⋆ 𝟙) ⋆ Y, X ⋆ Y)

/-! ## Magma semantics and equational derivability -/

section Semantics
variable {M : Type*} (op : M → M → M) (c : M)

/-- Value of a tree in the magma `(M, op, c)`. -/
def interp : Tree → (Fin 3 → M) → M
  | .one, _ => c
  | .var i, env => env i
  | .eml a b, env => op (interp a env) (interp b env)

/-- The law holds in `(M, op, c)` for every assignment. -/
def Holds (l : Law) : Prop := ∀ env, interp op c l.1 env = interp op c l.2 env

theorem interp_subst (σ : Fin 3 → Tree) (t : Tree) (env : Fin 3 → M) :
    interp op c (t.subst σ) env = interp op c t (fun i => interp op c (σ i) env) := by
  induction t with
  | one => rfl
  | var i => rfl
  | eml a b iha ihb => simp only [Tree.subst, interp, iha, ihb]

end Semantics

/-- Equational logic over the axioms `Ax`: substitution instances closed under
reflexivity, symmetry, transitivity and congruence. -/
inductive Derives (Ax : List Law) : Tree → Tree → Prop
  | ax {l : Law} (hl : l ∈ Ax) (σ : Fin 3 → Tree) : Derives Ax (l.1.subst σ) (l.2.subst σ)
  | refl (t : Tree) : Derives Ax t t
  | symm {s t : Tree} : Derives Ax s t → Derives Ax t s
  | trans {s t u : Tree} : Derives Ax s t → Derives Ax t u → Derives Ax s u
  | congr {a a' b b' : Tree} :
      Derives Ax a a' → Derives Ax b b' → Derives Ax (.eml a b) (.eml a' b')

/-- Soundness: whatever is derivable holds in every magma satisfying the axioms. -/
theorem Derives.sound {Ax : List Law} {s t : Tree} (d : Derives Ax s t)
    {M : Type*} (op : M → M → M) (c : M) (h : ∀ l ∈ Ax, Holds op c l) : Holds op c (s, t) := by
  induction d with
  | ax hl σ => intro env; simpa only [interp_subst] using h _ hl _
  | refl t => exact fun _ => rfl
  | symm _ ih => exact fun env => (ih env).symm
  | trans _ _ ih₁ ih₂ => exact fun env => (ih₁ env).trans (ih₂ env)
  | congr _ _ ih₁ ih₂ => exact fun env => congrArg₂ op (ih₁ env) (ih₂ env)

/-! ## When `law_7 .. law_9` do follow -/

section Positive
variable {M : Type*} {op : M → M → M} {c : M}

theorem law1_apply (h1 : Holds op c law1) (x y : M) : op (op y (op (op y x) c)) c = x :=
  h1 ![x, y, c]

/-- `law_1` and injectivity of `h u = op u c` give all three laws. -/
theorem laws789_of_injective (h1 : Holds op c law1) (hinj : Function.Injective fun u => op u c) :
    Holds op c law7 ∧ Holds op c law8 ∧ Holds op c law9 := by
  have key (x y : M) : op y (op (op y (op x c)) c) = x := hinj (law1_apply h1 (op x c) y)
  exact ⟨fun env => congrArg (op · (env 0)) (key c (env 1)),
    fun env => congrArg (op · (env 0)) (key (env 0) (env 1)),
    fun env => congrArg (op · (env 1)) (key (env 0) c)⟩

/-- `law_6` without its strip guard makes `h` injective. -/
theorem injective_of_law6 (h6 : Holds op c law6) : Function.Injective fun u => op u c := by
  have key (x : M) : op c (op (op c (op x c)) c) = x := h6 ![x, c, c]
  intro u v huv
  rw [← key u, ← key v]
  exact congrArg (fun w => op c (op (op c w) c)) huv

/-- `law_1` and `law_0` without its real-line guard make `h` injective. -/
theorem injective_of_law0 (h1 : Holds op c law1) (h0 : Holds op c law0) :
    Function.Injective fun u => op u c := by
  have key (x y : M) : op y (op (op y x) c) = op c (op (op c x) c) := h0 ![x, y, c]
  -- `s x = c * h (c * x)` satisfies `s (h m) = m`: write `m = h y` and use `x = h (h y)`
  have s_h (m : M) : op c (op (op c (op m c)) c) = m := by
    obtain ⟨y, rfl⟩ : ∃ y, op y c = m := ⟨_, law1_apply h1 m c⟩
    have e := law1_apply h1 c y
    rw [← key _ y]
    have e2 : op (op y (op (op y c) c)) c = c := e
    rw [e2]
  intro u v huv
  rw [← s_h u, ← s_h v]
  exact congrArg (fun w => op c (op (op c w) c)) huv

/-- The audit observation: unguarded `law_6` with `law_1` gives the three laws in
**every** magma, finite or infinite. -/
theorem laws789_of_law1_law6 (h1 : Holds op c law1) (h6 : Holds op c law6) :
    Holds op c law7 ∧ Holds op c law8 ∧ Holds op c law9 :=
  laws789_of_injective h1 (injective_of_law6 h6)

/-- The same with the other guarded law, `law_0`. -/
theorem laws789_of_law0_law1 (h0 : Holds op c law0) (h1 : Holds op c law1) :
    Holds op c law7 ∧ Holds op c law8 ∧ Holds op c law9 :=
  laws789_of_injective h1 (injective_of_law0 h1 h0)

/-- In a finite magma `law_1` alone is enough: `h` is onto, hence injective. -/
theorem laws789_of_finite [Finite M] (h1 : Holds op c law1) :
    Holds op c law7 ∧ Holds op c law8 ∧ Holds op c law9 :=
  laws789_of_injective h1
    (Finite.injective_iff_surjective.2 fun x => ⟨_, law1_apply h1 x c⟩)

end Positive

/-! ## The infinite counter-model

`M = ℕ`, `c = 1`, `h u = u / 2` (onto, two-to-one).  Row `u` is
`op u x = lift u (inv u x)`: `inv u` is an involution of `ℕ` with
`inv u 1 = h (h u)`, and `lift u` is a section of `h` with
`lift u (h (h u)) = h u`; these give `law_1` and `op u 1 = h u`.
Rows `u` and `u'` agree when `h u = h u'`, except that rows 1 and 5 also swap
the columns 4 and 5.  Laws 2-5 never look at those entries; 7-9 do. -/

/-- Exchange 1 with `u / 4`; rows 1 and 5 also exchange 4 with 5. -/
def inv (u x : ℕ) : ℕ :=
  if x = 1 then u / 4 else if x = u / 4 then 1
  else if u = 1 ∨ u = 5 then (if x = 4 then 5 else if x = 5 then 4 else x) else x

/-- A section of `(· / 2)` sending `u / 4` to `u / 2`. -/
def lift (u x : ℕ) : ℕ := if x = u / 4 then u / 2 else 2 * x

def op (u x : ℕ) : ℕ := lift u (inv u x)

theorem inv_inv (u x : ℕ) : inv u (inv u x) = x := by
  unfold inv; split_ifs <;> omega

theorem lift_half (u x : ℕ) : lift u x / 2 = x := by
  unfold lift; split_ifs <;> omega

theorem op_one (u : ℕ) : op u 1 = u / 2 := by simp [op, inv, lift]

/-- `y * h (y * x)` is the section `lift y`. -/
theorem op_op (y x : ℕ) : op y (op (op y x) 1) = lift y x := by
  rw [op_one, op, op, lift_half, inv_inv]

theorem lift_one (x : ℕ) : lift 1 x = 2 * x := by unfold lift; split_ifs <;> omega

/-- Rows of one fibre of `h` agree off the exceptional entries. -/
theorem row_congr {u v x : ℕ} (h : u / 2 = v / 2)
    (hx : (x ≠ 4 ∧ x ≠ 5) ∨ (¬(u = 1 ∨ u = 5) ∧ ¬(v = 1 ∨ v = 5))) : op u x = op v x := by
  have h4 : u / 4 = v / 4 := by omega
  have hi : inv u x = inv v x := by
    unfold inv
    rcases hx with ⟨h1, h2⟩ | ⟨h1, h2⟩
    · simp only [h4, h1, h2, if_false, ite_self]
    · simp only [h4, h1, h2, if_false]
  simp only [op, lift, hi, h, h4]

theorem holds_law1 : Holds op 1 law1 := fun env => by
  show op (op (env 1) (op (op (env 1) (env 0)) 1)) 1 = env 0
  rw [op_op, op_one, lift_half]

theorem holds_law2 : Holds op 1 law2 := fun env => by
  simp only [law2, interp]
  rw [op_op, op_op]
  have h := lift_half (env 1) 1
  exact row_congr (by rw [h, lift_half]) (.inr ⟨by omega, by rw [lift_one]; omega⟩)

theorem holds_law3 : Holds op 1 law3 := fun env => by
  show op (op (env 1) (op (op (env 1) (env 0)) 1)) (env 0) = op (op 1 (op (op 1 (env 0)) 1)) (env 0)
  rw [op_op, op_op]
  have h := lift_half (env 1) (env 0)
  exact row_congr (by rw [h, lift_half]) (by rw [lift_one]; omega)

theorem holds_law4 : Holds op 1 law4 := fun env => by
  show op (op (env 0) (op (op (env 0) (env 0)) 1)) (env 1) = op (op 1 (op (op 1 (env 0)) 1)) (env 1)
  rw [op_op, op_op, lift_one]
  congr 1
  unfold lift; split_ifs <;> omega

theorem holds_law5 : Holds op 1 law5 := fun env => by
  show op (op (env 1) (op (op (env 1) (env 0)) 1)) (env 1) = op (op 1 (op (op 1 (env 0)) 1)) (env 1)
  rw [op_op, op_op]
  refine row_congr (by rw [lift_half, lift_half]) ?_
  rw [lift_one]
  unfold lift; split_ifs <;> omega

/-- At `x = 4, y = 0` the sides are 8 and 10. -/
theorem not_holds_law7 : ¬ Holds op 1 law7 := fun h => absurd (h ![4, 0, 0]) (by decide)
/-- At `x = 5, y = 0` the sides are 10 and 8. -/
theorem not_holds_law8 : ¬ Holds op 1 law8 := fun h => absurd (h ![5, 0, 0]) (by decide)
/-- At `x = 1, y = 4` the sides are 8 and 10. -/
theorem not_holds_law9 : ¬ Holds op 1 law9 := fun h => absurd (h ![1, 4, 0]) (by decide)

/-- **Separation.** An infinite magma satisfies `law_1 .. law_5` and falsifies
each of `law_7`, `law_8`, `law_9`. -/
theorem separation :
    (∀ l ∈ [law1, law2, law3, law4, law5], Holds op 1 l) ∧
      ¬ Holds op 1 law7 ∧ ¬ Holds op 1 law8 ∧ ¬ Holds op 1 law9 := by
  refine ⟨?_, not_holds_law7, not_holds_law8, not_holds_law9⟩
  simp only [List.forall_mem_cons, List.not_mem_nil, false_implies, implies_true, and_true]
  exact ⟨holds_law1, holds_law2, holds_law3, holds_law4, holds_law5⟩

/-- None of `law_7 .. law_9` is derivable from `law_1 .. law_5` in equational logic. -/
theorem not_derives (l : Law) (hl : l ∈ [law7, law8, law9]) :
    ¬ Derives [law1, law2, law3, law4, law5] l.1 l.2 := by
  intro d
  have h := d.sound op 1 separation.1
  simp only [List.mem_cons, List.not_mem_nil, or_false] at hl
  rcases hl with rfl | rfl | rfl
  · exact not_holds_law7 h
  · exact not_holds_law8 h
  · exact not_holds_law9 h

end EML.WilkieMagma

