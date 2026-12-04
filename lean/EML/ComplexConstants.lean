import EML.Arithmetic
import Mathlib.Data.Real.Pi.Bounds

set_option maxHeartbeats 800000

/-! Primitive-free EML constructions of `i` and `π`.

These are exact Lean identities for explicit trees. Numerical evaluation near
the negative real branch cut can choose the other floating point side. -/

namespace EML.ComplexConstants

open EML
open EML.Arithmetic

def expTree (t : Tree) : Tree := .eml t .one

theorem expTree_defined (t : Tree) (env : Env) (ht : t.Defined env) :
    (expTree t).Defined env := by
  change t.Defined env ∧ True ∧ (Tree.one.eval env) ≠ 0
  exact ⟨ht, trivial, one_ne_zero⟩

theorem expTree_eval (t : Tree) (env : Env) :
    (expTree t).eval env = Complex.exp (t.eval env) := by
  simp [expTree, Tree.eval, EML.eml, Complex.log_one]

def twoTree : Tree := subtractTree oneTree minusOneTree

theorem twoTree_defined (env : Env) : twoTree.Defined env := by
  apply differenceTree_defined
  · exact oneTree_defined env
  · exact minusOneTree_defined env
  · simp [oneTree, Tree.eval]

theorem twoTree_eval (env : Env) : twoTree.eval env = 2 := by
  change (differenceTree oneTree minusOneTree).eval env = 2
  rw [differenceTree_eval_strip oneTree minusOneTree env]
  · rw [oneTree_eval, minusOneTree_eval]
    norm_num
  · simp [oneTree, Tree.eval]
  · rw [minusOneTree_eval]
    simp
    linarith [Real.pi_pos]
  · rw [minusOneTree_eval]
    simp
    exact Real.pi_pos.le

private theorem log_neg_exp (r : ℝ) :
    Complex.log (-(Real.exp r : ℂ)) = (r : ℂ) + Real.pi * Complex.I := by
  rw [show -(Real.exp r : ℂ) = (-1 : ℂ) * (Real.exp r : ℝ) by ring,
    Complex.log_mul_ofReal (Real.exp r) (Real.exp_pos r) (-1) (by norm_num),
    Complex.log_neg_one]
  simp [Complex.ofReal_exp]

private theorem exp_exp_one_coe :
    Complex.exp (Complex.exp (1 : ℂ)) = (Real.exp (Real.exp 1) : ℂ) := by
  have h1 : Complex.exp (1 : ℂ) = (Real.exp 1 : ℂ) := by
    rw [← Complex.ofReal_one, ← Complex.ofReal_exp]
  rw [h1, ← Complex.ofReal_exp]

def wTree : Tree := logTree minusOneTree

theorem wTree_defined (env : Env) : wTree.Defined env :=
  defined_logTree minusOneTree env (minusOneTree_defined env) (by
    rw [minusOneTree_eval]
    norm_num)

theorem wTree_eval (env : Env) : wTree.eval env = -Real.pi * Complex.I := by
  simp only [wTree, logTree, Tree.eval, EML.eml, Complex.log_one]
  rw [minusOneTree_eval, Complex.log_neg_one, Complex.exp_sub_pi_mul_I]
  simp only [sub_zero]
  rw [exp_exp_one_coe, log_neg_exp (Real.exp 1)]
  rw [← Complex.ofReal_one, ← Complex.ofReal_exp]
  ring

private theorem wTree_eval_ne_zero (env : Env) : wTree.eval env ≠ 0 := by
  rw [wTree_eval]
  exact mul_ne_zero (neg_ne_zero.mpr (Complex.ofReal_ne_zero.mpr Real.pi_pos.ne')) Complex.I_ne_zero

private theorem log_neg_pi_I :
    Complex.log (-Real.pi * Complex.I) = (Real.log Real.pi : ℂ) - (Real.pi / 2) * Complex.I := by
  have h : -Real.pi * Complex.I = (-Complex.I) * (Real.pi : ℝ) := by ring
  rw [h, Complex.log_mul_ofReal Real.pi Real.pi_pos (-Complex.I) (by simp), Complex.log_neg_I]
  ring

private theorem log_w_off_cut (env : Env) : OffCut (wTree.eval env) := by
  rw [wTree_eval]
  constructor
  · intro h
    have := congrArg Complex.im h
    simp at this
    exact (Real.pi_pos.ne' this).elim
  · rw [log_neg_pi_I]
    simp
    nlinarith [Real.pi_pos]

def twoLogTree : Tree := logTree twoTree

theorem twoLogTree_defined (env : Env) : twoLogTree.Defined env :=
  defined_logTree twoTree env (twoTree_defined env) (by rw [twoTree_eval]; norm_num)

theorem twoLogTree_eval (env : Env) : twoLogTree.eval env = Complex.log (2 : ℂ) := by
  change (logTree twoTree).eval env = Complex.log (2 : ℂ)
  have h := eval_logTree twoTree env (by
    rw [twoTree_eval]
    constructor
    · norm_num
    · rw [← Complex.ofReal_ofNat 2, Complex.log_im,
        Complex.arg_ofReal_of_nonneg (by norm_num : (0:ℝ) ≤ 2)]
      exact Real.pi_pos)
  rw [twoTree_eval] at h
  exact h

def logWTree : Tree := logTree wTree

theorem logWTree_defined (env : Env) : logWTree.Defined env :=
  defined_logTree wTree env (wTree_defined env) (by
    rw [wTree_eval]
    exact mul_ne_zero (neg_ne_zero.mpr (Complex.ofReal_ne_zero.mpr Real.pi_pos.ne')) Complex.I_ne_zero)

theorem logWTree_eval (env : Env) : logWTree.eval env = Complex.log (wTree.eval env) :=
  eval_logTree wTree env (log_w_off_cut env)

private theorem log_w_value :
    Complex.log (-Real.pi * Complex.I) = (Real.log Real.pi : ℂ) - (Real.pi / 2) * Complex.I :=
  log_neg_pi_I

def halfWArgumentTree : Tree := subtractTree logWTree twoLogTree

private theorem logWTree_ne_zero (env : Env) : logWTree.eval env ≠ 0 := by
  rw [logWTree_eval, wTree_eval, log_w_value]
  intro h
  have hi := congrArg Complex.im h
  simp at hi
  nlinarith [Real.pi_pos]

private theorem logWTree_strip (env : Env) :
    -Real.pi < (logWTree.eval env).im ∧ (logWTree.eval env).im ≤ Real.pi := by
  rw [logWTree_eval, wTree_eval, log_w_value]
  simp
  constructor <;> nlinarith [Real.pi_pos]

private theorem twoLogTree_strip (env : Env) :
    -Real.pi < (twoLogTree.eval env).im ∧ (twoLogTree.eval env).im ≤ Real.pi := by
  rw [twoLogTree_eval]
  simp [Complex.log_im, Complex.arg_ofReal_of_nonneg (by norm_num : (0:ℝ) ≤ 2)]
  constructor <;> nlinarith [Real.pi_pos]

theorem halfWArgumentTree_defined (env : Env) : halfWArgumentTree.Defined env :=
  differenceTree_defined logWTree twoLogTree env
    (logWTree_defined env) (twoLogTree_defined env) (logWTree_ne_zero env)

theorem halfWArgumentTree_eval (env : Env) :
    halfWArgumentTree.eval env = logWTree.eval env - twoLogTree.eval env := by
  exact differenceTree_eval_strip logWTree twoLogTree env (logWTree_ne_zero env)
    (twoLogTree_strip env).1 (twoLogTree_strip env).2

def halfWTree : Tree := expTree halfWArgumentTree

theorem halfWTree_defined (env : Env) : halfWTree.Defined env :=
  expTree_defined halfWArgumentTree env (halfWArgumentTree_defined env)

theorem halfWTree_eval (env : Env) : halfWTree.eval env = -(Real.pi / 2) * Complex.I := by
  rw [halfWTree, expTree_eval]
  rw [halfWArgumentTree_eval, Complex.exp_sub]
  change Complex.exp ((logTree wTree).eval env) /
    Complex.exp ((logTree twoTree).eval env) = -(Real.pi / 2) * Complex.I
  rw [exp_logTree_eval wTree env (wTree_eval_ne_zero env),
    exp_logTree_eval twoTree env (by rw [twoTree_eval]; norm_num),
    wTree_eval, twoTree_eval]
  field_simp

def minusITree : Tree := expTree halfWTree

theorem minusITree_defined (env : Env) : minusITree.Defined env :=
  expTree_defined halfWTree env (halfWTree_defined env)

theorem minusITree_eval (env : Env) : minusITree.eval env = -Complex.I := by
  rw [minusITree, expTree_eval, halfWTree_eval]
  simpa [neg_div] using Complex.exp_neg_pi_div_two_mul_I

def cNegateTree (t : Tree) : Tree := subtractTree (subtractTree cTree t) cTree

private theorem cTree_strip (env : Env) :
    -Real.pi < (cTree.eval env).im ∧ (cTree.eval env).im ≤ Real.pi := by
  rw [cTree_real]
  exact ⟨by linarith [Real.pi_pos], Real.pi_pos.le⟩

private theorem cSubTree_defined (t : Tree) (env : Env) (ht : t.Defined env) :
    (subtractTree cTree t).Defined env := by
  exact differenceTree_defined cTree t env (cTree_defined env) ht (cTree_ne_zero env)

private theorem cSubTree_eval (t : Tree) (env : Env)
    (ht_real : (t.eval env).im = 0) :
    (subtractTree cTree t).eval env = cTree.eval env - t.eval env :=
  differenceTree_eval cTree t env (cTree_ne_zero env) ht_real

private theorem cSubNeZero (t : Tree) (env : Env)
    (h : (subtractTree cTree t).eval env ≠ 0) :
    (subtractTree cTree t).eval env ≠ 0 := h

theorem cNegateTree_defined (t : Tree) (env : Env) (ht : t.Defined env)
    (_ht_strip : -Real.pi < (t.eval env).im ∧ (t.eval env).im ≤ Real.pi)
    (hsub : (subtractTree cTree t).eval env ≠ 0) : (cNegateTree t).Defined env := by
  apply differenceTree_defined
  · exact cSubTree_defined t env ht
  · exact cTree_defined env
  · exact hsub

theorem cNegateTree_eval (t : Tree) (env : Env)
    (ht_real : -Real.pi < (t.eval env).im ∧ (t.eval env).im ≤ Real.pi)
    (hsub : (subtractTree cTree t).eval env ≠ 0) :
    (cNegateTree t).eval env = -t.eval env := by
  change (differenceTree (subtractTree cTree t) cTree).eval env = -t.eval env
  rw [differenceTree_eval_strip (subtractTree cTree t) cTree env hsub
      (cTree_strip env).1 (cTree_strip env).2]
  rw [differenceTree_eval_strip cTree t env (cTree_ne_zero env) ht_real.1 ht_real.2]
  rw [cTree_eval]
  ring

def iTree : Tree := cNegateTree minusITree

private theorem minusITree_strip (env : Env) :
    -Real.pi < (minusITree.eval env).im ∧ (minusITree.eval env).im ≤ Real.pi := by
  rw [minusITree_eval]
  simp
  constructor <;> nlinarith [Real.pi_pos, Real.pi_gt_three]

private theorem cSubMinusINeZero (env : Env) :
    (subtractTree cTree minusITree).eval env ≠ 0 := by
  rw [differenceTree_eval_strip cTree minusITree env (cTree_ne_zero env)
      (minusITree_strip env).1 (minusITree_strip env).2,
    cTree_eval, minusITree_eval]
  intro h
  have hi := congrArg Complex.im h
  simp [Complex.exp_im] at hi

theorem iTree_defined (env : Env) : iTree.Defined env :=
  cNegateTree_defined minusITree env (minusITree_defined env) (minusITree_strip env)
    (cSubMinusINeZero env)

theorem iTree_eval (env : Env) : iTree.eval env = Complex.I := by
  change (cNegateTree minusITree).eval env = Complex.I
  rw [cNegateTree_eval minusITree env (minusITree_strip env) (cSubMinusINeZero env),
    minusITree_eval]
  simp

def logITree : Tree := logTree iTree

theorem logITree_defined (env : Env) : logITree.Defined env :=
  defined_logTree iTree env (iTree_defined env) (by simp [iTree_eval])

theorem logITree_eval (env : Env) : logITree.eval env = Complex.log Complex.I := by
  change (logTree iTree).eval env = Complex.log Complex.I
  have h := eval_logTree iTree env (by
    rw [iTree_eval]
    constructor
    · simp
    · simp [Complex.log_im, Complex.arg_I, Real.pi_pos])
  rw [iTree_eval] at h
  exact h

private theorem logITree_strip (env : Env) :
    -Real.pi < (logITree.eval env).im ∧ (logITree.eval env).im ≤ Real.pi := by
  rw [logITree_eval, Complex.log_I]
  simp
  constructor <;> nlinarith [Real.pi_pos]

private theorem logITree_realPart (env : Env) : (logITree.eval env).re = 0 := by
  rw [logITree_eval, Complex.log_I]
  simp

def negLogWTree : Tree := cNegateTree logWTree

private theorem logWTreeSubTreeNeZero (env : Env) :
    (subtractTree cTree logWTree).eval env ≠ 0 := by
  rw [differenceTree_eval_strip cTree logWTree env (cTree_ne_zero env)
      (logWTree_strip env).1 (logWTree_strip env).2,
    cTree_eval, logWTree_eval, wTree_eval, log_w_value]
  intro h
  have hi := congrArg Complex.im h
  simp [Complex.exp_im] at hi
  nlinarith [Real.pi_pos]

theorem negLogWTree_defined (env : Env) : negLogWTree.Defined env :=
  cNegateTree_defined logWTree env (logWTree_defined env) (logWTree_strip env)
    (logWTreeSubTreeNeZero env)

theorem negLogWTree_eval (env : Env) : negLogWTree.eval env = -logWTree.eval env :=
  cNegateTree_eval logWTree env (logWTree_strip env) (logWTreeSubTreeNeZero env)

def piArgumentTree : Tree := subtractTree logITree negLogWTree

private theorem negLogWTree_strip (env : Env) :
    -Real.pi < (negLogWTree.eval env).im ∧ (negLogWTree.eval env).im ≤ Real.pi := by
  rw [negLogWTree_eval, logWTree_eval, wTree_eval, log_w_value]
  simp
  constructor <;> nlinarith [Real.pi_pos]

private theorem logITree_ne_zero (env : Env) : logITree.eval env ≠ 0 := by
  rw [logITree_eval, Complex.log_I]
  intro h
  have hi := congrArg Complex.im h
  simp at hi
  exact Real.pi_pos.ne' hi

theorem piArgumentTree_defined (env : Env) : piArgumentTree.Defined env :=
  differenceTree_defined logITree negLogWTree env
    (logITree_defined env) (negLogWTree_defined env) (logITree_ne_zero env)

theorem piArgumentTree_eval (env : Env) :
    piArgumentTree.eval env = (Real.log Real.pi : ℂ) := by
  change (differenceTree logITree negLogWTree).eval env = (Real.log Real.pi : ℂ)
  rw [differenceTree_eval_strip logITree negLogWTree env (logITree_ne_zero env)
      (negLogWTree_strip env).1 (negLogWTree_strip env).2,
    logITree_eval, Complex.log_I, negLogWTree_eval, logWTree_eval, wTree_eval, log_w_value]
  ring

def piTree : Tree := expTree piArgumentTree

theorem piTree_defined (env : Env) : piTree.Defined env :=
  expTree_defined piArgumentTree env (piArgumentTree_defined env)

theorem piTree_eval (env : Env) : piTree.eval env = (Real.pi : ℂ) := by
  rw [piTree, expTree_eval, piArgumentTree_eval]
  rw [Complex.ofReal_log (by positivity : (0:ℝ) ≤ Real.pi)]
  exact Complex.exp_log (Complex.ofReal_ne_zero.mpr Real.pi_pos.ne')

#print axioms iTree_eval
#print axioms piTree_eval

end EML.ComplexConstants
