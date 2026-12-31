import EML.Basic
import EML.Symmetry
import EML.Covering

/-! Flat-Only Pure EML Tree Identities & Formal Flat-vs-Staircase Separation.

Proves two key results discovered by `eml/flat_tree_discovery.py`:
  1. **`whisker_R_eml_right_flat_global` (`FLAT_GLOBAL`):**
     Left-slot whiskering strictifies the `2πi` monodromy of `R(y, x) = L(x)` into an
     unconditional 3-variable flat-plane identity in `EML.Tree.eval` (requiring only `x ≠ 0`,
     zero strip or real-line guards!):
       `EML(R(y, x), z).eval env = EML(L(x), z).eval env`.
  2. **`flat_only_periodicity_separation` (`STRICTLY_FLAT_ONLY` — Flat TRUE, Staircase FALSE):**
     Formally proves that the flat principal-branch identity
       `eml(y, exp(a + 2πi)) = eml(y, exp(a))`
     holds **unconditionally for ALL `a, y : ℂ`** in flat `EML.eml`, yet **FAILS for ALL `a : ℂ`
     and ALL `y : Lifted`** on the universal covering `EML.Covering.emlR` by exact `-2πi`!
     Together with `EML.Covering.lift_collapse_global` (true on staircase, false in flat `ℂ`),
     this establishes strict semantic incomparability of flat vs staircase equational theories.
-/
namespace EML.FlatDiscovered

open EML EML.Covering Complex

/-- Generalized log gadget `R(y, x) = eml(y, eml(eml(y, x), 1))`. -/
def RTree (y x : Tree) : Tree :=
  .eml y (.eml (.eml y x) .one)

/-- Canonical log gadget `L(x) = R(1, x)`. -/
def LTree (x : Tree) : Tree :=
  RTree .one x

/-- Helper: `exp(R(y, x)) = x` globally in flat `Tree.eval` for any `x ≠ 0` (zero strip guard!). -/
theorem exp_RTree_eval (env : Env) (hx : env 0 ≠ 0) :
    Complex.exp ((RTree (.var 1) (.var 0)).eval env) = env 0 := by
  simp only [RTree, Tree.eval, EML.eml, Complex.log_one, sub_zero]
  rw [Complex.exp_sub, Complex.exp_log (Complex.exp_ne_zero _),
      Complex.exp_sub, div_div_eq_mul_div,
      mul_div_cancel_left₀ _ (Complex.exp_ne_zero _)]
  exact Complex.exp_log hx

/-- **Theorem 1 (`FLAT_GLOBAL` 3-Variable Tree Identity):**
For EVERY complex `x, y, z` with `x ≠ 0` (no `OffCut`, no `InStrip`, no `real-line` guard!),
`EML(R(y, x), z).eval env = EML(L(x), z).eval env` in flat `EML.Tree.eval`. -/
theorem whisker_R_eml_right_flat_global (env : Env) (hx : env 0 ≠ 0) :
    (Tree.eml (RTree (.var 1) (.var 0)) (.var 2)).eval env =
      (Tree.eml (LTree (.var 0)) (.var 2)).eval env := by
  simp only [Tree.eval, EML.eml]
  have hL : Complex.exp ((RTree (.var 1) (.var 0)).eval env) = env 0 :=
    exp_RTree_eval env hx
  have hR : Complex.exp ((LTree (.var 0)).eval env) = env 0 := by
    simp only [LTree, RTree, Tree.eval, EML.eml, Complex.log_one, sub_zero]
    rw [Complex.exp_sub, Complex.exp_log (Complex.exp_ne_zero _),
        Complex.exp_sub, div_div_eq_mul_div,
        mul_div_cancel_left₀ _ (Complex.exp_ne_zero _)]
    exact Complex.exp_log hx
  rw [hL, hR]

/-- **Theorem 2a (`STRICTLY_FLAT_ONLY`, Flat Side):**
In flat `EML.eml`, `eml(y, exp(a + 2πi)) = eml(y, exp(a))` holds **unconditionally**
for EVERY `a, y : ℂ` (principal-branch floor-forgetting). -/
theorem flat_only_periodicity_holds_flat (a y : ℂ) :
    EML.eml y (EML.eml (a + 2 * Real.pi * I) 1) =
      EML.eml y (EML.eml a 1) := by
  simp only [EML.eml, Complex.log_one, sub_zero, Complex.exp_add,
    Complex.exp_two_pi_mul_I, mul_one]

/-- **Theorem 2b (`STRICTLY_FLAT_ONLY`, Staircase Refutation):**
On the universal covering `EML.Covering.emlR`, the exact same expression differs by
`-2πi ≠ 0` for EVERY `a : ℂ` and EVERY `y : Lifted`! -/
theorem flat_only_periodicity_fails_staircase (a : ℂ) (y : Lifted) :
    (emlR y (emlR (.flat (a + 2 * Real.pi * I)) (.sheet 0))).proj -
      (emlR y (emlR (.flat a) (.sheet 0))).proj = -(2 * Real.pi * I) := by
  simp only [emlR_one, proj_emlR, Lifted.proj_flat, Lifted.log_sheet]
  ring

/-- Combined formal separation: TRUE globally in flat `EML.eml`, FALSE globally in `EML.Covering.emlR`. -/
theorem flat_only_periodicity_separation :
    (∀ a y : ℂ, EML.eml y (EML.eml (a + 2 * Real.pi * I) 1) = EML.eml y (EML.eml a 1)) ∧
    (∀ (a : ℂ) (y : Lifted),
      (emlR y (emlR (.flat (a + 2 * Real.pi * I)) (.sheet 0))).proj ≠
        (emlR y (emlR (.flat a) (.sheet 0))).proj) := by
  refine ⟨flat_only_periodicity_holds_flat, fun a y heq => ?_⟩
  have h := flat_only_periodicity_fails_staircase a y
  rw [heq, sub_self] at h
  have hne : -(2 * (Real.pi : ℂ) * I) ≠ 0 := by
    simp [Real.pi_ne_zero, Complex.I_ne_zero]
  exact hne h.symm

end EML.FlatDiscovered
