import EML.ComplexConstants
import EML.RealArithmetic
import Mathlib.Data.Real.Pi.Bounds
import Mathlib.Data.Complex.ExponentialBounds

set_option maxHeartbeats 800000

/-! An EML-only construction of `i*x` on the closed real interval `[0,1]`.

It uses `i*exp(x) - i*(exp(x)-x)`.  Both scale factors are positive, even at
zero, which avoids ever taking a logarithm of `x`. -/

namespace EML.Trigonometry

open EML EML.Arithmetic EML.ComplexConstants EML.RealArithmetic

def angleTree : Tree := .var 0
def expTree (t : Tree) : Tree := .eml t .one
def pTree : Tree := expTree angleTree
def qTree : Tree := subtractTree pTree angleTree

def imaginaryScaleTree (p : Tree) : Tree :=
  expTree (subtractTree logITree (negateRealTree (logTree p)))

def ixTree : Tree := subtractTree (imaginaryScaleTree pTree) (imaginaryScaleTree qTree)

theorem angleTree_defined (env : Env) : angleTree.Defined env := trivial

theorem angleTree_eval (env : Env) (x : ℝ) (hx : env 0 = (x : ℂ)) :
    angleTree.eval env = (x : ℂ) := by
  change env 0 = (x : ℂ)
  exact hx

private theorem expTree_defined (t : Tree) (env : Env) (ht : t.Defined env) :
    (expTree t).Defined env := by
  change t.Defined env ∧ True ∧ Tree.one.eval env ≠ 0
  exact ⟨ht, trivial, by simp [Tree.eval]⟩

private theorem expTree_eval (t : Tree) (env : Env) :
    (expTree t).eval env = Complex.exp (t.eval env) := by
  simp [expTree, Tree.eval, EML.eml, Tree.one]

private theorem angle_products (env : Env) (x : ℝ) (hx : env 0 = (x : ℂ))
    (hx0 : 0 ≤ x) (hx1 : x ≤ 1) :
    pTree.Defined env ∧ pTree.eval env = (Real.exp x : ℂ) ∧
    qTree.Defined env ∧ qTree.eval env = ((Real.exp x - x : ℝ) : ℂ) ∧
    0 < Real.exp x - x ∧ Real.exp x - x < Real.pi := by
  have hangle : angleTree.eval env = (x : ℂ) := angleTree_eval env x hx
  have hpdef := expTree_defined angleTree env (angleTree_defined env)
  have hpev : pTree.eval env = (Real.exp x : ℂ) := by
    rw [pTree, expTree_eval, hangle, ← Complex.ofReal_exp]
  have hppos : 0 < Real.exp x := Real.exp_pos x
  have hqdef := subtractTree_defined_of_real pTree angleTree env hpdef
    (angleTree_defined env) (by rw [hpev]; exact Complex.ofReal_ne_zero.mpr hppos.ne')
  have hqev : qTree.eval env = ((Real.exp x - x : ℝ) : ℂ) := by
    rw [qTree, subtractTree_eval_of_real pTree angleTree env
      (by rw [hpev]; exact Complex.ofReal_ne_zero.mpr hppos.ne')]
    · rw [hpev, hangle, ← Complex.ofReal_sub]
    · simp [hangle]
  have hqpos : 0 < Real.exp x - x := by
    have := Real.add_one_le_exp x
    linarith
  have hexp_bound : Real.exp x ≤ Real.exp 1 := Real.exp_le_exp.mpr hx1
  have hexp_one : Real.exp 1 < 3 := by
    have h := Real.exp_one_lt_d9
    norm_num at h ⊢
    linarith
  have hq_lt_pi : Real.exp x - x < Real.pi := by
    have hpi : (3 : ℝ) < Real.pi := Real.pi_gt_three
    linarith
  exact ⟨hpdef, hpev, hqdef, hqev, hqpos, hq_lt_pi⟩

private theorem logTree_positive_eval (t : Tree) (env : Env) (r : ℝ)
    (ht : t.Defined env) (he : t.eval env = (r : ℂ)) (hr : 0 < r) :
    (logTree t).Defined env ∧ (logTree t).eval env = (Real.log r : ℂ) := by
  have hne : t.eval env ≠ 0 := by rw [he]; exact Complex.ofReal_ne_zero.mpr hr.ne'
  have hd := defined_logTree t env ht hne
  have hcut : OffCut (t.eval env) := by
    rw [he]
    exact offCut_of_positiveReal ⟨by simp, hr⟩
  have hev := eval_logTree t env hcut
  refine ⟨hd, ?_⟩
  rw [hev, he, ← Complex.ofReal_log (le_of_lt hr)]

private theorem scale_defined_eval (p : Tree) (env : Env) (r : ℝ)
    (hr : 0 < r)
    (hlogEval : (logTree p).eval env = (Real.log r : ℂ))
    (hlogDef : (logTree p).Defined env) :
    (imaginaryScaleTree p).Defined env ∧
    (imaginaryScaleTree p).eval env = (Complex.I * (r : ℂ)) := by
  have hnegDef := negateRealTree_defined (logTree p) env (Real.log r)
    hlogDef hlogEval
  have hnegEval := negateRealTree_eval (logTree p) env (Real.log r)
    hlogDef hlogEval
  have hsubDef := differenceTree_defined logITree (negateRealTree (logTree p)) env
    (logITree_defined env) hnegDef (by
      rw [logITree_eval]
      rw [Complex.log_I]
      intro hz
      have hi := congrArg Complex.im hz
      simp at hi
      nlinarith [Real.pi_pos])
  have hsubEval := differenceTree_eval logITree (negateRealTree (logTree p)) env
    (by rw [logITree_eval, Complex.log_I]
        intro hz
        have hi := congrArg Complex.im hz
        simp at hi
        nlinarith [Real.pi_pos]) (by rw [hnegEval]; simp)
  have hscaleDef := expTree_defined
    (subtractTree logITree (negateRealTree (logTree p))) env hsubDef
  refine ⟨hscaleDef, ?_⟩
  rw [imaginaryScaleTree, expTree_eval, hsubEval, hnegEval]
  simp only [Complex.ofReal_neg, sub_neg_eq_add]
  rw [Complex.exp_add]
  have hi : Complex.exp (logITree.eval env) = Complex.I := by
    rw [logITree_eval]
    exact Complex.exp_log Complex.I_ne_zero
  rw [hi, ← Complex.ofReal_exp, Real.exp_log hr]

private theorem scaleP (env : Env) (x : ℝ) (hx : env 0 = (x : ℂ))
    (hx0 : 0 ≤ x) (hx1 : x ≤ 1) :
    (imaginaryScaleTree pTree).Defined env ∧
    (imaginaryScaleTree pTree).eval env = Complex.I * (Real.exp x : ℂ) := by
  obtain ⟨hp, hpev, _, _, _, _⟩ := angle_products env x hx hx0 hx1
  have hlog := logTree_positive_eval pTree env (Real.exp x) hp hpev (Real.exp_pos x)
  exact scale_defined_eval pTree env (Real.exp x) (Real.exp_pos x)
    hlog.2 hlog.1

private theorem scaleQ (env : Env) (x : ℝ) (hx : env 0 = (x : ℂ))
    (hx0 : 0 ≤ x) (hx1 : x ≤ 1) :
    (imaginaryScaleTree qTree).Defined env ∧
    (imaginaryScaleTree qTree).eval env = Complex.I * ((Real.exp x - x : ℝ) : ℂ) := by
  obtain ⟨_, _, hq, hqev, hqpos, hqLt⟩ := angle_products env x hx hx0 hx1
  have hlog := logTree_positive_eval qTree env (Real.exp x - x) hq hqev hqpos
  exact scale_defined_eval qTree env (Real.exp x - x) hqpos hlog.2 hlog.1

theorem ixTree_defined (env : Env) (x : ℝ) (hx : env 0 = (x : ℂ))
    (hx0 : 0 ≤ x) (hx1 : x ≤ 1) : ixTree.Defined env := by
  obtain ⟨hp, hpEval⟩ := scaleP env x hx hx0 hx1
  obtain ⟨hq, hqEval⟩ := scaleQ env x hx hx0 hx1
  apply differenceTree_defined
  · exact hp
  · exact hq
  · rw [hpEval]
    exact mul_ne_zero Complex.I_ne_zero
      (Complex.ofReal_ne_zero.mpr (Real.exp_pos x).ne')

theorem ixTree_eval (env : Env) (x : ℝ) (hx : env 0 = (x : ℂ))
    (hx0 : 0 ≤ x) (hx1 : x ≤ 1) : ixTree.eval env = (Complex.I * (x : ℂ)) := by
  obtain ⟨hp, hpEval⟩ := scaleP env x hx hx0 hx1
  obtain ⟨hq, hqEval⟩ := scaleQ env x hx hx0 hx1
  obtain ⟨_, _, _, _, _, hqLt⟩ := angle_products env x hx hx0 hx1
  have hqStripLo : -Real.pi < ((imaginaryScaleTree qTree).eval env).im := by
    rw [hqEval]
    simp only [Complex.mul_im, Complex.I_re, Complex.I_im, Complex.ofReal_re,
      Complex.ofReal_im, zero_mul, one_mul, zero_add]
    linarith [Real.pi_pos]
  have hqStripHi : ((imaginaryScaleTree qTree).eval env).im ≤ Real.pi := by
    rw [hqEval]
    simp only [Complex.mul_im, Complex.I_re, Complex.I_im, Complex.ofReal_re,
      Complex.ofReal_im, zero_mul, one_mul, zero_add]
    exact hqLt.le
  rw [ixTree]
  rw [differenceTree_eval_strip (imaginaryScaleTree pTree)
    (imaginaryScaleTree qTree) env]
  · rw [hpEval, hqEval, ← mul_sub]
    congr 1
    rw [← Complex.ofReal_sub]
    congr 1
    ring
  · rw [hpEval]
    exact mul_ne_zero Complex.I_ne_zero
      (Complex.ofReal_ne_zero.mpr (Real.exp_pos x).ne')
  · exact hqStripLo
  · exact hqStripHi

end EML.Trigonometry
