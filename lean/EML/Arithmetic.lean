import EML.Domains
import EML.PiDiscovery

/-! Exact arithmetic constructions for EML trees. -/

namespace EML.Arithmetic

open EML

/-- Exponentiating the generated logarithm tree recovers every nonzero input.
On the negative real axis the generated logarithm may differ from the
principal logarithm by a multiple of `2πi`; exponentiation still recovers the
input exactly. -/
theorem exp_logTree_eval (t : Tree) (env : Env) (hnz : t.eval env ≠ 0) :
    Complex.exp ((logTree t).eval env) = t.eval env := by
  have h_eval : (logTree t).eval env =
      Complex.exp 1 - Complex.log (Complex.exp (Complex.exp 1 - Complex.log (t.eval env))) := by
    simp [logTree, Tree.eval, EML.eml, Complex.log_one]
  rw [h_eval, Complex.exp_sub, Complex.exp_log (Complex.exp_ne_zero _),
    Complex.exp_sub, Complex.exp_log hnz]
  field_simp

/-- The tree form `EML(logTree a, EML(b, 1))` represents `a-b` whenever `a`
is nonzero and `b` is real. -/
def differenceTree (a b : Tree) : Tree := .eml (logTree a) (.eml b .one)

/-- The EML representation of subtraction, with explicit logarithm encoding. -/
abbrev subtractTree := differenceTree

theorem differenceTree_defined (a b : Tree) (env : Env)
    (ha : a.Defined env) (hb : b.Defined env) (ha_ne : a.eval env ≠ 0) :
    (differenceTree a b).Defined env := by
  have hlog : (logTree a).Defined env := defined_logTree a env ha ha_ne
  change (logTree a).Defined env ∧ (Tree.eml b Tree.one).Defined env ∧
    (Tree.eml b Tree.one).eval env ≠ 0
  refine ⟨hlog, ?_, ?_⟩
  · change b.Defined env ∧ Tree.one.Defined env ∧ Tree.one.eval env ≠ 0
    exact ⟨hb, trivial, one_ne_zero⟩
  · simp [Tree.eval, EML.eml, Complex.log_one]

theorem differenceTree_eval (a b : Tree) (env : Env)
    (ha_ne : a.eval env ≠ 0) (hb_real : (b.eval env).im = 0) :
    (differenceTree a b).eval env = a.eval env - b.eval env := by
  rw [differenceTree, Tree.eval, EML.eml, exp_logTree_eval a env ha_ne]
  rw [show (Tree.eml b Tree.one).eval env = Complex.exp (b.eval env) by
    simp [Tree.eval, EML.eml, Complex.log_one]]
  rw [log_exp_of_real hb_real]

/-- The subtraction tree remains exact for a complex right operand anywhere
in the principal logarithm strip, including the upper endpoint. -/
theorem differenceTree_eval_strip (a b : Tree) (env : Env)
    (ha_ne : a.eval env ≠ 0)
    (hb_lower : -Real.pi < (b.eval env).im)
    (hb_upper : (b.eval env).im ≤ Real.pi) :
    (differenceTree a b).eval env = a.eval env - b.eval env := by
  rw [differenceTree, Tree.eval, EML.eml, exp_logTree_eval a env ha_ne]
  rw [show (Tree.eml b Tree.one).eval env = Complex.exp (b.eval env) by
    simp [Tree.eval, EML.eml, Complex.log_one]]
  rw [Complex.log_exp hb_lower hb_upper]

def oneTree : Tree := .one
def cTree : Tree := EML.PiDiscovery.negTree
def minusOneTree : Tree := subtractTree (subtractTree cTree oneTree) cTree

/-- Starting from one and repeatedly subtracting the constructed `-1` tree
builds positive natural integers without numeric leaves. -/
def integerTreeNat : Nat → Tree
  | 0 => oneTree
  | n + 1 => subtractTree (integerTreeNat n) minusOneTree

theorem cTree_eval (env : Env) :
    cTree.eval env = (Real.exp 1 - Real.exp (Real.exp 1) : ℂ) :=
  EML.PiDiscovery.eval_negTree env

theorem cTree_defined (env : Env) : cTree.Defined env :=
  EML.PiDiscovery.negTree_defined env

theorem oneTree_eval (env : Env) : oneTree.eval env = 1 := rfl

theorem oneTree_defined (env : Env) : oneTree.Defined env := trivial

theorem cTree_real (env : Env) : (cTree.eval env).im = 0 := by
  rw [cTree_eval, Complex.sub_im]
  simp [Complex.exp_im]

theorem cTree_ne_zero (env : Env) : cTree.eval env ≠ 0 := by
  rw [cTree_eval, ← Complex.ofReal_sub]
  exact Complex.ofReal_ne_zero.mpr (ne_of_lt EML.PiDiscovery.neg_argument_lt_zero)

private theorem c_sub_one_eval (env : Env) :
    (subtractTree cTree oneTree).eval env = cTree.eval env - 1 := by
  rw [differenceTree_eval cTree oneTree env (cTree_ne_zero env)]
  · simp [oneTree_eval]
  · rw [oneTree_eval]
    simp

private theorem c_sub_one_defined (env : Env) :
    (subtractTree cTree oneTree).Defined env := by
  apply differenceTree_defined
  · exact cTree_defined env
  · exact oneTree_defined env
  · exact cTree_ne_zero env

private theorem c_sub_one_real (env : Env) :
    ((subtractTree cTree oneTree).eval env).im = 0 := by
  rw [c_sub_one_eval, Complex.sub_im, cTree_real]
  simp

private theorem c_sub_one_ne_zero (env : Env) :
    (subtractTree cTree oneTree).eval env ≠ 0 := by
  rw [c_sub_one_eval, cTree_eval]
  norm_cast
  have hc := EML.PiDiscovery.neg_argument_lt_zero
  linarith

theorem minusOneTree_defined (env : Env) : minusOneTree.Defined env := by
  apply differenceTree_defined
  · exact c_sub_one_defined env
  · exact cTree_defined env
  · exact c_sub_one_ne_zero env

theorem minusOneTree_eval (env : Env) : minusOneTree.eval env = -1 := by
  change (differenceTree (subtractTree cTree oneTree) cTree).eval env = -1
  rw [differenceTree_eval (subtractTree cTree oneTree) cTree env
    (c_sub_one_ne_zero env) (cTree_real env)]
  rw [c_sub_one_eval]
  ring

theorem integerTreeNat_eval (env : Env) (n : Nat) :
    (integerTreeNat n).eval env = ((n + 1 : Nat) : ℂ) := by
  induction n with
  | zero => simp [integerTreeNat, oneTree, Tree.eval]
  | succ n ih =>
      change (differenceTree (integerTreeNat n) minusOneTree).eval env = ((n.succ + 1 : Nat) : ℂ)
      rw [differenceTree_eval (integerTreeNat n) minusOneTree env]
      · rw [ih, minusOneTree_eval]
        norm_num
      · rw [ih]
        norm_cast
      · rw [minusOneTree_eval]
        simp

theorem integerTreeNat_defined (env : Env) (n : Nat) :
    (integerTreeNat n).Defined env := by
  induction n with
  | zero => exact oneTree_defined env
  | succ n ih =>
      apply differenceTree_defined
      · exact ih
      · exact minusOneTree_defined env
      · rw [integerTreeNat_eval]
        norm_cast

def sevenTree : Tree := integerTreeNat 6
def thirtySevenTree : Tree := integerTreeNat 36

theorem sevenTree_defined (env : Env) : sevenTree.Defined env := integerTreeNat_defined env 6
theorem sevenTree_eval (env : Env) : sevenTree.eval env = 7 := by
  simpa [sevenTree] using integerTreeNat_eval env 6

theorem thirtySevenTree_defined (env : Env) : thirtySevenTree.Defined env :=
  integerTreeNat_defined env 36
theorem thirtySevenTree_eval (env : Env) : thirtySevenTree.eval env = 37 := by
  simpa [thirtySevenTree] using integerTreeNat_eval env 36

#print axioms exp_logTree_eval
#print axioms differenceTree_eval
#print axioms minusOneTree_eval
#print axioms sevenTree_eval
#print axioms thirtySevenTree_eval

end EML.Arithmetic
