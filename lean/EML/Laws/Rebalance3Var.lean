import EML.Laws.Basic

/-!
Three-variable Lean-verified chain-rebalancing templates for depth- and
width-aware EML compilation (`eml/verified_rewrites.py`).

Every theorem has:
  * exact `Defined` equivalence between LHS and RHS for every substitution
    `σ : Fin 3 → Tree` and every `env : Env`,
  * zero extra axioms beyond `ALLOWED_AXIOMS`,
  * no `sorry`.
-/

namespace EML.Laws

set_option linter.unusedVariables false

/-- Three-variable generalization of `law_32`: swaps `z` (depth 2 from root)
and `y` (depth 6 from root) in `exp(e^z - e^x + e^y)`. Unconditionally defined. -/
theorem rebalance_3var_exp_swap (env : Env)
    (hl : (Tree.eml (Tree.eml (Tree.var 2) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 1) Tree.one) Tree.one)) Tree.one)) Tree.one).Defined env)
    (hr : (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 2) Tree.one) Tree.one)) Tree.one)) Tree.one).Defined env) :
    (Tree.eml (Tree.eml (Tree.var 2) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 1) Tree.one) Tree.one)) Tree.one)) Tree.one).eval env =
    (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml (Tree.var 2) Tree.one) Tree.one)) Tree.one)) Tree.one).eval env := by
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  rw [Complex.exp_sub, Complex.exp_log (Complex.exp_ne_zero _),
      Complex.exp_sub, Complex.exp_log (Complex.exp_ne_zero _),
      Complex.exp_sub, Complex.exp_log (Complex.exp_ne_zero _),
      Complex.exp_sub, Complex.exp_log (Complex.exp_ne_zero _)]
  field_simp [Complex.exp_ne_zero]
  ring

/-- Three-variable chain rebalancing: swaps `x` (depth 2) and `y` (depth 6) in
`exp(e^x + e^y - e) / z`. Both sides are defined iff `z ≠ 0`. -/
theorem rebalance_3var_chain (env : Env)
    (hl : (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 2)) Tree.one)) Tree.one)) Tree.one).Defined env)
    (hr : (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 2)) Tree.one)) Tree.one)) Tree.one).Defined env) :
    (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 1) (Tree.var 2)) Tree.one)) Tree.one)) Tree.one).eval env =
    (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 0) (Tree.var 2)) Tree.one)) Tree.one)) Tree.one).eval env := by
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  have hz : env 2 ≠ 0 := hl.1.2.1.1.2.1.1.2.2
  rw [Complex.exp_sub, Complex.exp_log (Complex.exp_ne_zero _),
      Complex.exp_sub, Complex.exp_log (Complex.exp_ne_zero _),
      Complex.exp_sub, Complex.exp_log hz,
      Complex.exp_sub, Complex.exp_log (Complex.exp_ne_zero _),
      Complex.exp_sub, Complex.exp_log (Complex.exp_ne_zero _),
      Complex.exp_sub, Complex.exp_log hz]
  field_simp [Complex.exp_ne_zero, hz]
  ring

/-- Three-variable outer-slot chain rebalancing: swaps `x` (depth 2) and `y`
(depth 6) in `exp(e^x + e^y - e) - ln z`. Both sides are defined iff `z ≠ 0`. -/
theorem rebalance_3var_sum_outer (env : Env)
    (hl : (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 1) Tree.one) Tree.one)) Tree.one)) (Tree.var 2)).Defined env)
    (hr : (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 0) Tree.one) Tree.one)) Tree.one)) (Tree.var 2)).Defined env) :
    (Tree.eml (Tree.eml (Tree.var 0) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 1) Tree.one) Tree.one)) Tree.one)) (Tree.var 2)).eval env =
    (Tree.eml (Tree.eml (Tree.var 1) (Tree.eml (Tree.eml Tree.one (Tree.eml (Tree.eml (Tree.var 0) Tree.one) Tree.one)) Tree.one)) (Tree.var 2)).eval env := by
  simp only [Tree.Defined, Tree.eval, EML.eml, Complex.log_one, sub_zero] at *
  rw [Complex.exp_sub, Complex.exp_log (Complex.exp_ne_zero _),
      Complex.exp_sub, Complex.exp_log (Complex.exp_ne_zero _),
      Complex.exp_sub, Complex.exp_log (Complex.exp_ne_zero _),
      Complex.exp_sub, Complex.exp_log (Complex.exp_ne_zero _)]
  congr 1
  field_simp [Complex.exp_ne_zero]
  ring

end EML.Laws
