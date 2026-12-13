import EML.Basic

namespace EML

inductive TreeN (n : Nat) where
  | one
  | var (i : Fin n)
  | eml (left right : TreeN n)
  deriving Repr, DecidableEq

namespace TreeN

noncomputable def eval : TreeN n → (Fin n → ℂ) → ℂ
  | .one, _ => 1
  | .var i, env => env i
  | .eml a b, env => EML.eml (a.eval env) (b.eval env)

def Defined : TreeN n → (Fin n → ℂ) → Prop
  | .one, _ | .var _, _ => True
  | .eml a b, env => a.Defined env ∧ b.Defined env ∧ b.eval env ≠ 0

def subst (σ : Fin n → TreeN m) : TreeN n → TreeN m
  | .one => .one
  | .var i => σ i
  | .eml a b => .eml (a.subst σ) (b.subst σ)

@[simp] theorem subst_var (t : TreeN n) : t.subst var = t := by
  induction t <;> simp_all [subst]

theorem subst_subst (τ : Fin m → TreeN k) (σ : Fin n → TreeN m) (t : TreeN n) :
    (t.subst σ).subst τ = t.subst (fun i => (σ i).subst τ) := by
  induction t <;> simp_all [subst]

theorem eval_subst (σ : Fin n → TreeN m) (t : TreeN n) (env : Fin m → ℂ) :
    (t.subst σ).eval env = t.eval (fun i => (σ i).eval env) := by
  induction t <;> simp_all [eval, subst]

/-- Only substitutions for variables actually used in the tree must be defined. -/
def AllVars (P : Fin n → Prop) : TreeN n → Prop
  | .one => True
  | .var i => P i
  | .eml a b => a.AllVars P ∧ b.AllVars P

theorem defined_subst (σ : Fin n → TreeN m) (t : TreeN n) (env : Fin m → ℂ) :
    (t.subst σ).Defined env ↔
    t.Defined (fun i => (σ i).eval env) ∧ t.AllVars (fun i => (σ i).Defined env) := by
  induction t <;> simp_all [Defined, subst, AllVars, eval_subst, and_assoc, and_left_comm, and_comm]

def embed3 : Tree → TreeN 3
  | .one => .one
  | .var i => .var i
  | .eml a b => .eml (embed3 a) (embed3 b)

def toTree3 : TreeN 3 → Tree
  | .one => .one
  | .var i => .var i
  | .eml a b => .eml (toTree3 a) (toTree3 b)

@[simp] theorem toTree3_embed3 (t : Tree) : toTree3 (embed3 t) = t := by
  induction t <;> simp_all [toTree3, embed3]

@[simp] theorem embed3_toTree3 (t : TreeN 3) : embed3 (toTree3 t) = t := by
  induction t <;> simp_all [toTree3, embed3]

def equiv3 : Tree ≃ TreeN 3 := ⟨embed3, toTree3, toTree3_embed3, embed3_toTree3⟩

@[simp] theorem eval_embed3 (t : Tree) (env : Env) : (embed3 t).eval env = t.eval env := by
  induction t <;> simp_all [eval, Tree.eval, embed3]

@[simp] theorem defined_embed3 (t : Tree) (env : Env) :
    (embed3 t).Defined env ↔ t.Defined env := by
  induction t <;> simp_all [Defined, Tree.Defined, embed3]

end TreeN
end EML
