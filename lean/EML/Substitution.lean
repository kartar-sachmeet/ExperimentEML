import EML.Domains

/-! Substitution and compositional semantics for EML trees. -/
namespace EML

/-- Simultaneous substitution for the three variable leaves. -/
def Tree.subst (σ : Fin 3 → Tree) : Tree → Tree
  | .one => .one
  | .var i => σ i
  | .eml a b => .eml (subst σ a) (subst σ b)

@[simp] theorem eval_subst (σ : Fin 3 → Tree) (t : Tree) (env : Env) :
    (t.subst σ).eval env = t.eval (fun i => (σ i).eval env) := by
  induction t with
  | one => rfl
  | var i => rfl
  | eml a b iha ihb => simp [Tree.subst, Tree.eval, iha, ihb]

/-- If every replacement is defined and the original tree is defined after
evaluating those replacements, then the substituted tree is defined. -/
theorem defined_subst (σ : Fin 3 → Tree) (t : Tree) (env : Env)
    (hσ : ∀ i, (σ i).Defined env)
    (ht : t.Defined (fun i => (σ i).eval env)) :
    (t.subst σ).Defined env := by
  induction t with
  | one => trivial
  | var i => exact hσ i
  | eml a b iha ihb =>
      simp only [Tree.Defined] at ht ⊢
      rcases ht with ⟨ha, hb, hnz⟩
      exact ⟨iha ha, ihb hb, by simpa [eval_subst] using hnz⟩

/-- Simultaneous substitution composes by substituting into each replacement. -/
theorem subst_comp (σ τ : Fin 3 → Tree) (t : Tree) :
    (t.subst σ).subst τ = t.subst (fun i => (σ i).subst τ) := by
  induction t with
  | one => rfl
  | var i => rfl
  | eml a b iha ihb => simp [Tree.subst, iha, ihb]

/-- Pointwise equal substitutions produce equal trees. -/
theorem subst_congr (σ τ : Fin 3 → Tree) (t : Tree)
    (h : ∀ i, σ i = τ i) : t.subst σ = t.subst τ := by
  induction t with
  | one => rfl
  | var i => exact h i
  | eml a b iha ihb => simp [Tree.subst, iha, ihb]

/-- Replacing both children by semantically equivalent trees preserves the
value and the Python definedness condition of their EML parent. -/
theorem eml_congr (a a' b b' : Tree) (env : Env)
    (ha : a.eval env = a'.eval env)
    (hb : b.eval env = b'.eval env)
    (hda : a.Defined env ↔ a'.Defined env)
    (hdb : b.Defined env ↔ b'.Defined env) :
    (Tree.eml a b).eval env = (Tree.eml a' b').eval env ∧
    ((Tree.eml a b).Defined env ↔ (Tree.eml a' b').Defined env) := by
  constructor
  · simp [Tree.eval, EML.eml, ha, hb]
  · simp only [Tree.Defined]
    rw [hda, hdb, hb]

/-! `logTemplate` is a compatibility name for the shared domain template. -/
abbrev logTemplate := logTree

/-- Substituting an arbitrary tree for a leaf in the variable template gives
the same certified logarithm evaluation. -/
theorem eval_logTemplate_subst (σ : Fin 3 → Tree) (i : Fin 3) (env : Env)
    (h : OffCut ((σ i).eval env)) :
    ((logTemplate (.var i)).subst σ).eval env = Complex.log ((σ i).eval env) := by
  rw [eval_subst]
  exact logTree_eval (σ i) env h

/-- Substitution preserves evaluation compositionally, including nested EML nodes. -/
theorem eval_subst_comp (σ τ : Fin 3 → Tree) (t : Tree) (env : Env) :
    ((t.subst σ).subst τ).eval env =
      t.eval (fun i => ((σ i).subst τ).eval env) := by
  rw [eval_subst, eval_subst]
  congr 1
  funext i
  exact (eval_subst τ (σ i) env).symm

end EML
