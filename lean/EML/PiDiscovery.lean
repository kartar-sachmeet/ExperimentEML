import EML.Basic
import Mathlib.Tactic.Linarith

/-! A constant-only EML tree whose principal logarithm carries `-π` in its
imaginary component.  This identifies a component of the constructed value;
it does not claim that the tree evaluates to the real number π. -/

namespace EML.PiDiscovery

open EML

def eTree : Tree := .eml .one .one
def expETree : Tree := .eml eTree .one
def expExpETree : Tree := .eml expETree .one
def negTree : Tree := .eml .one expExpETree
def piBearingTree : Tree := .eml .one negTree

private theorem exp_one_gt_one : (1 : ℝ) < Real.exp 1 := by
  have h := Real.add_one_le_exp (1 : ℝ)
  linarith

private theorem exp_one_lt_exp_exp_one : Real.exp 1 < Real.exp (Real.exp 1) :=
  Real.exp_lt_exp_of_lt exp_one_gt_one

theorem neg_argument_lt_zero : Real.exp 1 - Real.exp (Real.exp 1) < 0 :=
  sub_neg.mpr exp_one_lt_exp_exp_one

private theorem eTree_defined (env : Env) : eTree.Defined env := by
  simp [eTree, Tree.Defined, Tree.eval, EML.eml, Complex.log_one]

private theorem expETree_defined (env : Env) : expETree.Defined env := by
  change eTree.Defined env ∧ True ∧ (1 : ℂ) ≠ 0
  exact ⟨eTree_defined env, trivial, one_ne_zero⟩

private theorem expExpETree_defined (env : Env) : expExpETree.Defined env := by
  change expETree.Defined env ∧ True ∧ (1 : ℂ) ≠ 0
  exact ⟨expETree_defined env, trivial, one_ne_zero⟩

private theorem eval_eTree (env : Env) : eTree.eval env = (Real.exp 1 : ℂ) := by
  simp [eTree, Tree.eval, EML.eml, Complex.log_one, Complex.ofReal_exp]

private theorem eval_expETree (env : Env) :
    expETree.eval env = (Real.exp (Real.exp 1) : ℂ) := by
  rw [expETree, Tree.eval, EML.eml, eval_eTree]
  simp [Tree.eval, Complex.log_one, Complex.ofReal_exp]

private theorem eval_expExpETree (env : Env) :
    expExpETree.eval env = (Real.exp (Real.exp (Real.exp 1)) : ℂ) := by
  rw [expExpETree, Tree.eval, EML.eml, eval_expETree]
  simp [Tree.eval, Complex.log_one, Complex.ofReal_exp, EML.log_exp_real]

theorem eval_negTree (env : Env) :
    negTree.eval env = (Real.exp 1 - Real.exp (Real.exp 1) : ℂ) := by
  rw [negTree, Tree.eval, EML.eml, eval_expExpETree]
  simp only [Tree.eval]
  rw [Complex.ofReal_exp, EML.log_exp_real]
  simp [Complex.ofReal_exp]

theorem negTree_defined (env : Env) : negTree.Defined env := by
  change True ∧ expExpETree.Defined env ∧ expExpETree.eval env ≠ 0
  refine ⟨trivial, expExpETree_defined env, ?_⟩
  rw [eval_expExpETree]
  exact Complex.ofReal_ne_zero.mpr (Real.exp_pos _).ne'

theorem piBearingTree_defined (env : Env) : piBearingTree.Defined env := by
  change True ∧ negTree.Defined env ∧ negTree.eval env ≠ 0
  refine ⟨trivial, negTree_defined env, ?_⟩
  rw [eval_negTree]
  rw [← Complex.ofReal_sub]
  exact Complex.ofReal_ne_zero.mpr (ne_of_lt neg_argument_lt_zero)

theorem pi_component_identity (env : Env) :
    (piBearingTree.eval env).im = -Real.pi := by
  rw [piBearingTree, Tree.eval, EML.eml, eval_negTree]
  simp only [Tree.eval]
  have he : (Complex.exp (1 : ℂ)).im = 0 := by
    rw [← Complex.ofReal_one, ← Complex.ofReal_exp]
    rfl
  rw [Complex.sub_im, he, Complex.log_im, ← Complex.ofReal_sub,
    Complex.arg_ofReal_of_neg neg_argument_lt_zero]
  simp

theorem pi_tree_euler_link (env : Env) :
    Complex.exp ((-(piBearingTree.eval env).im : ℝ) * Complex.I) = -1 := by
  rw [pi_component_identity]
  norm_cast
  simp [Complex.exp_pi_mul_I]

#print axioms pi_component_identity
#print axioms pi_tree_euler_link

end EML.PiDiscovery
