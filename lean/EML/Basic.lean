import Mathlib.Analysis.SpecialFunctions.Complex.Log
import Mathlib.Analysis.SpecialFunctions.Pow.Complex
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-! Exact complex semantics for the Python EML grammar.

`Defined` excludes every zero logarithm input. Mathlib totalizes `log 0`,
whereas Python's evaluator raises an exception, so equality alone is insufficient.
Theorems establish mathematical identities, not floating-point error bounds.
-/
namespace EML

inductive Tree where
  | one
  | var (index : Fin 3)
  | eml (left right : Tree)
  deriving Repr, DecidableEq

abbrev Env := Fin 3 → ℂ

noncomputable def eml (a b : ℂ) : ℂ := Complex.exp a - Complex.log b

noncomputable def Tree.eval : Tree → Env → ℂ
  | .one, _ => 1
  | .var i, env => env i
  | .eml a b, env => EML.eml (a.eval env) (b.eval env)

def Tree.Defined : Tree → Env → Prop
  | .one, _ => True
  | .var _, _ => True
  | .eml a b, env => a.Defined env ∧ b.Defined env ∧ b.eval env ≠ 0

/-- Exclude zero and the upper endpoint of the principal-log argument range.
This is the domain on which the project's logarithm template is valid. -/
def OffCut (z : ℂ) : Prop := z ≠ 0 ∧ (Complex.log z).im < Real.pi

/-- Strict strip avoids the periodic ambiguity in `log (exp z)`. -/
def InStrip (z : ℂ) : Prop := -Real.pi < z.im ∧ z.im < Real.pi

theorem log_exp_real (r : ℝ) : Complex.log (Complex.exp (r : ℂ)) = r := by
  apply Complex.log_exp
  · simpa using (neg_lt_zero.mpr Real.pi_pos)
  · simpa using Real.pi_pos.le

@[simp] theorem log_exp_one : Complex.log (Complex.exp (1 : ℂ)) = 1 := by
  simpa using log_exp_real 1

@[simp] theorem log_exp_exp_one :
    Complex.log (Complex.exp (Complex.exp (1 : ℂ))) = Complex.exp 1 := by
  rw [← Complex.ofReal_one, ← Complex.ofReal_exp]
  exact log_exp_real (Real.exp 1)

/-- This template needs a branch condition; it is not a global complex identity. -/
theorem log_template (z : ℂ) (hz : (Complex.log z).im < Real.pi) :
    eml 1 (eml (eml 1 z) 1) = Complex.log z := by
  have he : (Complex.exp (1 : ℂ)).im = 0 := by
    rw [← Complex.ofReal_one, ← Complex.ofReal_exp]
    rfl
  have hlo : -Real.pi < (Complex.exp 1 - Complex.log z).im := by
    simp only [Complex.sub_im, he]
    linarith
  have hhi : (Complex.exp 1 - Complex.log z).im ≤ Real.pi := by
    have h := Complex.neg_pi_lt_log_im z
    simp only [Complex.sub_im, he]
    linarith
  simp only [eml, Complex.log_one, sub_zero]
  rw [Complex.log_exp hlo hhi]
  ring

theorem log_template_exp (z : ℂ) (hz : InStrip z) :
    eml 1 (eml (eml 1 (eml z 1)) 1) = z := by
  have hlog : Complex.log (Complex.exp z) = z := Complex.log_exp hz.1 hz.2.le
  simp only [eml, Complex.log_one, sub_zero] at *
  have ht := log_template (Complex.exp z) (by rw [hlog]; exact hz.2)
  simp only [eml, Complex.log_one, sub_zero] at ht
  rw [ht, hlog]

end EML
