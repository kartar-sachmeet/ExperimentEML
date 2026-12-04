import EML.Compact
import Mathlib.Analysis.SpecialFunctions.Log.Base
import Mathlib.Analysis.SpecialFunctions.Complex.Arctan
import Mathlib.Analysis.SpecialFunctions.Arsinh

/-! # The operator ladder

Every operator of school and undergraduate mathematics as an EML tree over
`{1, x, y}`, with its exact domain, rung by rung.  Each theorem states
`Defined ∧ eval = target`, so every logarithm inside the tree has a nonzero
argument on the stated domain.

## Rung 1: addition and subtraction with no excluded points on the reals

The cheap gadgets of `EML.Compact` exclude isolated points (`addRealTree`
needs `y ≠ e`, `differenceTree` needs `x ≠ 0`), because a logarithm somewhere
sees `e - y` or `x`.  Lifting that argument off the real axis removes the
exclusion: `liftTree` (seven operations) is a constant `C` whose exponential
`K = e^C` has `0 < Im K < π`.  Then for real `a, b`, `K - b` is never `0`, and
`log (exp (K - a - b)) = K - a - b` exactly, so

* `a + b = eml(C, exp(eml(log(eml(C, exp b)), exp a)))`        (23 operations)
* `a - b = eml(log(eml(C, exp b)), exp(eml(C, exp a)))`         (23 operations)

hold for **every** pair of reals.
-/
set_option linter.unnecessarySeqFocus false

namespace EML.Ladder

open EML EML.Arithmetic EML.Compact

/-! ### Small helpers -/

theorem exp_eval (t : Tree) (env : Env) :
    (Tree.eml t .one).eval env = Complex.exp (t.eval env) := by
  simp [Tree.eval, EML.eml, Complex.log_one]

theorem exp_defined (t : Tree) (env : Env) (ht : t.Defined env) :
    (Tree.eml t .one).Defined env := ⟨ht, trivial, one_ne_zero⟩

theorem exp_ne (t : Tree) (env : Env) : (Tree.eml t .one).eval env ≠ 0 := by
  rw [exp_eval]; exact Complex.exp_ne_zero _

theorem log_of_neg_real {r : ℝ} (hr : r < 0) :
    Complex.log (r : ℂ) = (Real.log (-r) : ℂ) + Real.pi * Complex.I := by
  apply Complex.ext
  · simp [Complex.log_re, Complex.norm_real, Real.norm_eq_abs, abs_of_neg hr]
  · simp [Complex.log_im, Complex.arg_ofReal_of_neg hr]

theorem log_ofReal_exp (r : ℝ) : Complex.log ((Real.exp r : ℝ) : ℂ) = r := by
  rw [← Complex.ofReal_log (Real.exp_pos r).le, Real.log_exp]

theorem log_exp_of_im {z : ℂ} (hlo : -Real.pi < z.im) (hhi : z.im ≤ Real.pi) :
    Complex.log (Complex.exp z) = z := Complex.log_exp hlo hhi

/-! ### The lift constant -/

/-- `C = e - log(e^e - log(e - e^e))`: seven operations. -/
def liftTree : Tree :=
  .eml .one (.eml eTree (.eml .one (.eml (.eml eTree .one) .one)))

/-- The value `w = e^e - log(e - e^e)` of the inner subtree. -/
noncomputable def liftW : ℂ :=
  (Real.exp (Real.exp 1) : ℂ) - ((Real.log (Real.exp (Real.exp 1) - Real.exp 1) : ℂ)
    + Real.pi * Complex.I)

private theorem cexp_one : Complex.exp 1 = (Real.exp 1 : ℂ) := by
  rw [← Complex.ofReal_one, ← Complex.ofReal_exp]

private theorem cexp_e : Complex.exp (Complex.exp 1) = (Real.exp (Real.exp 1) : ℂ) := by
  rw [cexp_one, ← Complex.ofReal_exp]

private theorem e_lt_ee : Real.exp 1 < Real.exp (Real.exp 1) :=
  Real.exp_lt_exp.mpr (by have := Real.add_one_le_exp 1; linarith)

private theorem inner_eval (env : Env) :
    (Tree.eml .one (.eml (.eml eTree .one) .one)).eval env =
      ((Real.exp 1 - Real.exp (Real.exp 1) : ℝ) : ℂ) := by
  have h1 : (Tree.eml (.eml eTree .one) .one).eval env =
      Complex.exp (Complex.exp (Complex.exp 1)) := by
    rw [exp_eval, exp_eval, eTree_eval]
  rw [show (Tree.eml .one (.eml (.eml eTree .one) .one)).eval env =
      Complex.exp 1 - Complex.log ((Tree.eml (.eml eTree .one) .one).eval env) from rfl, h1,
    cexp_e, ← Complex.ofReal_exp, log_ofReal_exp, cexp_one]
  push_cast; ring

private theorem w_eval (env : Env) :
    (Tree.eml eTree (.eml .one (.eml (.eml eTree .one) .one))).eval env = liftW := by
  rw [show (Tree.eml eTree (.eml .one (.eml (.eml eTree .one) .one))).eval env =
      Complex.exp (eTree.eval env) -
        Complex.log ((Tree.eml .one (.eml (.eml eTree .one) .one)).eval env) from rfl,
    inner_eval, eTree_eval, cexp_e,
    log_of_neg_real (by linarith [e_lt_ee]), liftW]
  congr 3
  ring_nf

private theorem liftW_re : liftW.re = Real.exp (Real.exp 1)
    - Real.log (Real.exp (Real.exp 1) - Real.exp 1) := by
  simp only [liftW, Complex.sub_re, Complex.add_re, Complex.ofReal_re, Complex.mul_re,
    Complex.I_re, Complex.I_im, Complex.ofReal_im]
  ring

private theorem liftW_im : liftW.im = -Real.pi := by
  simp only [liftW, Complex.sub_im, Complex.add_im, Complex.ofReal_im, Complex.mul_im,
    Complex.I_re, Complex.I_im, Complex.ofReal_re]
  ring

private theorem liftW_ne : liftW ≠ 0 := by
  intro h
  have := congrArg Complex.im h
  rw [liftW_im] at this
  simp at this
  exact Real.pi_ne_zero this

/-- `K = e^C = e^e / w`. -/
noncomputable def liftK : ℂ := (Real.exp (Real.exp 1) : ℂ) / liftW

theorem liftTree_defined (env : Env) : liftTree.Defined env := by
  refine ⟨trivial, ⟨eTree_defined env, ⟨trivial, exp_defined _ env (exp_defined _ env
    (eTree_defined env)), ?_⟩, ?_⟩, ?_⟩
  · exact exp_ne _ env
  · rw [inner_eval]; exact_mod_cast (sub_ne_zero.mpr e_lt_ee.ne)
  · rw [w_eval]; exact liftW_ne

theorem liftTree_exp (env : Env) : Complex.exp (liftTree.eval env) = liftK := by
  rw [show liftTree.eval env = Complex.exp 1 -
      Complex.log ((Tree.eml eTree (.eml .one (.eml (.eml eTree .one) .one))).eval env) from rfl,
    w_eval, Complex.exp_sub, Complex.exp_log liftW_ne, cexp_e, liftK]

/-- `0 < Im K < π`. -/
theorem liftK_im : 0 < liftK.im ∧ liftK.im < Real.pi := by
  set a := Real.exp 1
  set b := Real.exp a
  set A := b - Real.log (b - a)
  have hba : a < b := e_lt_ee
  have hlog : Real.log (b - a) ≤ b - a - 1 := Real.log_le_sub_one_of_pos (by linarith)
  have hA : a + 1 ≤ A := by simp only [A]; linarith
  have ha : 2.7 < a := by have := Real.exp_one_gt_d9; simp only [a]; norm_num at this ⊢; linarith
  have ha3 : a < 3 := by have := Real.exp_one_lt_d9; simp only [a]; norm_num at this ⊢; linarith
  have hb : b < 21 := by
    have h3 : b < Real.exp 3 := Real.exp_lt_exp.mpr ha3
    have : Real.exp 3 = Real.exp 1 ^ 3 := by rw [← Real.exp_nat_mul]; norm_num
    have h1 := Real.exp_one_lt_d9
    have : Real.exp 1 ^ 3 < 21 := by
      calc Real.exp 1 ^ 3 < 2.7182818286 ^ 3 := by gcongr
        _ < 21 := by norm_num
    linarith
  have hpi := Real.pi_gt_three
  have hns : Complex.normSq liftW = A ^ 2 + Real.pi ^ 2 := by
    rw [Complex.normSq_apply, liftW_re, liftW_im]; ring
  have hpos : 0 < A ^ 2 + Real.pi ^ 2 := by positivity
  have him : liftK.im = b * Real.pi / (A ^ 2 + Real.pi ^ 2) := by
    rw [liftK, Complex.div_im, hns, liftW_im, liftW_re]
    simp only [Complex.ofReal_im, Complex.ofReal_re, zero_mul, zero_div, zero_sub]
    simp only [b, a, A]
    ring
  have hbpos : 0 < b := Real.exp_pos _
  rw [him]
  constructor
  · positivity
  · rw [div_lt_iff₀ hpos]
    have : b < A ^ 2 + Real.pi ^ 2 := by nlinarith
    nlinarith

theorem liftK_ne_real (r : ℝ) : liftK - r ≠ 0 := by
  intro h
  have := congrArg Complex.im h
  simp at this
  linarith [liftK_im.1]

/-! ### Total real addition and subtraction -/

/-- `a + b`, twenty-three operations plus leaves. -/
def addTotalTree (a b : Tree) : Tree :=
  .eml liftTree (.eml (.eml (logTree (.eml liftTree (.eml b .one))) (.eml a .one)) .one)

/-- `a - b`, twenty-three operations plus leaves. -/
def subTotalTree (a b : Tree) : Tree :=
  .eml (logTree (.eml liftTree (.eml b .one))) (.eml (.eml liftTree (.eml a .one)) .one)

private theorem kminus_eval (t : Tree) (env : Env) (r : ℝ) (hr : t.eval env = r) :
    (Tree.eml liftTree (.eml t .one)).eval env = liftK - r := by
  rw [show (Tree.eml liftTree (.eml t .one)).eval env =
      Complex.exp (liftTree.eval env) - Complex.log ((Tree.eml t .one).eval env) from rfl,
    liftTree_exp, exp_eval, hr, ← Complex.ofReal_exp, log_ofReal_exp]

private theorem kminus_defined (t : Tree) (env : Env) (ht : t.Defined env) :
    (Tree.eml liftTree (.eml t .one)).Defined env :=
  ⟨liftTree_defined env, exp_defined t env ht, exp_ne t env⟩

private theorem kminus_ne (t : Tree) (env : Env) (r : ℝ) (hr : t.eval env = r) :
    (Tree.eml liftTree (.eml t .one)).eval env ≠ 0 := by
  rw [kminus_eval t env r hr]; exact liftK_ne_real r

theorem addTotal_spec (a b : Tree) (env : Env) (ha : a.Defined env) (hb : b.Defined env)
    (x y : ℝ) (hx : a.eval env = x) (hy : b.eval env = y) :
    (addTotalTree a b).Defined env ∧ (addTotalTree a b).eval env = x + y := by
  have hk := kminus_eval b env y hy
  have hl := exp_logTree_eval _ env (kminus_ne b env y hy)
  rw [hk] at hl
  have hin : (Tree.eml (logTree (.eml liftTree (.eml b .one))) (.eml a .one)).eval env =
      liftK - y - x := by
    rw [show (Tree.eml (logTree (.eml liftTree (.eml b .one))) (.eml a .one)).eval env =
        Complex.exp ((logTree (.eml liftTree (.eml b .one))).eval env) -
          Complex.log ((Tree.eml a .one).eval env) from rfl, hl, exp_eval, hx,
      ← Complex.ofReal_exp, log_ofReal_exp]
  refine ⟨⟨liftTree_defined env, exp_defined _ env ⟨defined_logTree _ env
    (kminus_defined b env hb) (kminus_ne b env y hy), exp_defined a env ha, exp_ne a env⟩,
    exp_ne _ env⟩, ?_⟩
  rw [show (addTotalTree a b).eval env = Complex.exp (liftTree.eval env) -
      Complex.log ((Tree.eml (.eml (logTree (.eml liftTree (.eml b .one))) (.eml a .one))
        .one).eval env) from rfl, exp_eval, hin, liftTree_exp]
  have hi : (liftK - y - x).im = liftK.im := by simp
  rw [log_exp_of_im (by rw [hi]; linarith [liftK_im.1, Real.pi_pos])
    (by rw [hi]; exact liftK_im.2.le)]
  ring

theorem subTotal_spec (a b : Tree) (env : Env) (ha : a.Defined env) (hb : b.Defined env)
    (x y : ℝ) (hx : a.eval env = x) (hy : b.eval env = y) :
    (subTotalTree a b).Defined env ∧ (subTotalTree a b).eval env = x - y := by
  have hl := exp_logTree_eval _ env (kminus_ne b env y hy)
  rw [kminus_eval b env y hy] at hl
  refine ⟨⟨defined_logTree _ env (kminus_defined b env hb) (kminus_ne b env y hy),
    exp_defined _ env (kminus_defined a env ha), exp_ne _ env⟩, ?_⟩
  rw [show (subTotalTree a b).eval env =
      Complex.exp ((logTree (.eml liftTree (.eml b .one))).eval env) -
        Complex.log ((Tree.eml (.eml liftTree (.eml a .one)) .one).eval env) from rfl,
    hl, exp_eval, kminus_eval a env x hx]
  have hi : (liftK - x).im = liftK.im := by simp
  rw [log_exp_of_im (by rw [hi]; linarith [liftK_im.1, Real.pi_pos])
    (by rw [hi]; exact liftK_im.2.le)]
  ring

/-- `x + y` for **all** real `x, y`: twenty-three operations. -/
theorem add_xy_total (env : Env) (x y : ℝ) (hx : env 0 = x) (hy : env 1 = y) :
    (addTotalTree xTree yTree).Defined env ∧ (addTotalTree xTree yTree).eval env = x + y :=
  addTotal_spec xTree yTree env trivial trivial x y hx hy

/-- `x - y` for **all** real `x, y`: twenty-three operations. -/
theorem sub_xy_total (env : Env) (x y : ℝ) (hx : env 0 = x) (hy : env 1 = y) :
    (subTotalTree xTree yTree).Defined env ∧ (subTotalTree xTree yTree).eval env = x - y :=
  subTotal_spec xTree yTree env trivial trivial x y hx hy

/-- `x - y` in five operations for complex `x ≠ 0`, `-π < Im y ≤ π`. -/
theorem sub_xy (env : Env) (hx : env 0 ≠ 0) (hlo : -Real.pi < (env 1).im)
    (hhi : (env 1).im ≤ Real.pi) :
    (differenceTree xTree yTree).Defined env ∧
      (differenceTree xTree yTree).eval env = env 0 - env 1 :=
  ⟨differenceTree_defined _ _ env trivial trivial hx,
    differenceTree_eval_strip _ _ env hx hlo hhi⟩

/-! ## Guards

Every compact gadget carries a guard `exp 1 - log w ≠ 0`.  It says exactly
`w ≠ e^e`. -/

theorem guard_of_ne {w : ℂ} (hw : w ≠ Complex.exp (Complex.exp 1)) :
    Complex.exp 1 - Complex.log w ≠ 0 := by
  intro h
  apply hw
  have hl : Complex.log w = Complex.exp 1 := (sub_eq_zero.mp h).symm
  by_cases h0 : w = 0
  · rw [h0, Complex.log_zero] at hl
    exact absurd hl.symm (Complex.exp_ne_zero 1)
  · rw [← Complex.exp_log h0, hl]

theorem ne_ee_of_im {w : ℂ} (h : w.im ≠ 0) : w ≠ Complex.exp (Complex.exp 1) := by
  intro hw; apply h; rw [hw, cexp_e]; exact Complex.ofReal_im _

theorem log_ne_zero_of_ne_one {w : ℂ} (h0 : w ≠ 0) (h1 : w ≠ 1) : Complex.log w ≠ 0 := by
  intro h; apply h1; rw [← Complex.exp_log h0, h, Complex.exp_zero]

/-! ## Rung 3: powers, roots, logarithms to any base, absolute value -/

/-- `a ^ b = exp(b log a)` (principal), twelve operations plus leaves. -/
def powTree (a b : Tree) : Tree := .eml (mulTree b (logTree a)) .one

/-- `log_b a = log a / log b`, fourteen operations plus leaves. -/
def logbTree (a b : Tree) : Tree := divTree (logTree a) (logTree b)

/-- `a ^ (1/b) = exp(log a / b)`, twelve operations plus leaves. -/
def rootTree (a b : Tree) : Tree := .eml (divTree (logTree a) b) .one

/-- `|a| = exp(log(a²) / 2)` for real `a`. -/
def absTree (a : Tree) : Tree := .eml (divTree (logTree (squareTree a)) twoNineTree) .one

private theorem lg_spec (a : Tree) (env : Env) (ha : a.Defined env) (ha0 : a.eval env ≠ 0)
    (hcut : (Complex.log (a.eval env)).im < Real.pi) :
    (logTree a).Defined env ∧ (logTree a).eval env = Complex.log (a.eval env) :=
  ⟨defined_logTree a env ha ha0, logTree_eval a env ⟨ha0, hcut⟩⟩

theorem pow_spec (a b : Tree) (env : Env) (ha : a.Defined env) (hb : b.Defined env)
    (ha0 : a.eval env ≠ 0) (hcut : (Complex.log (a.eval env)).im < Real.pi)
    (ha1 : a.eval env ≠ 1) (hb0 : b.eval env ≠ 0)
    (hbe : b.eval env ≠ Complex.exp (Complex.exp 1)) :
    (powTree a b).Defined env ∧ (powTree a b).eval env = a.eval env ^ b.eval env := by
  obtain ⟨hld, hl⟩ := lg_spec a env ha ha0 hcut
  have hl0 : (logTree a).eval env ≠ 0 := by rw [hl]; exact log_ne_zero_of_ne_one ha0 ha1
  refine ⟨exp_defined _ env (mulTree_defined _ _ env hb hld hb0 hl0 (guard_of_ne hbe)), ?_⟩
  rw [powTree, exp_eval, mulTree_eval _ _ env hb0 hl0 (guard_of_ne hbe), hl,
    Complex.cpow_def_of_ne_zero ha0, mul_comm]

theorem logb_spec (a b : Tree) (env : Env) (ha : a.Defined env) (hb : b.Defined env)
    (ha0 : a.eval env ≠ 0) (hacut : (Complex.log (a.eval env)).im < Real.pi)
    (ha1 : a.eval env ≠ 1)
    (hb0 : b.eval env ≠ 0) (hbcut : (Complex.log (b.eval env)).im < Real.pi)
    (hb1 : b.eval env ≠ 1)
    (hbe : Complex.log (b.eval env) ≠ Complex.exp (Complex.exp 1)) :
    (logbTree a b).Defined env ∧
      (logbTree a b).eval env = Complex.log (a.eval env) / Complex.log (b.eval env) := by
  obtain ⟨had, hal⟩ := lg_spec a env ha ha0 hacut
  obtain ⟨hbd, hbl⟩ := lg_spec b env hb hb0 hbcut
  have hal0 : (logTree a).eval env ≠ 0 := by rw [hal]; exact log_ne_zero_of_ne_one ha0 ha1
  have hbl0 : (logTree b).eval env ≠ 0 := by rw [hbl]; exact log_ne_zero_of_ne_one hb0 hb1
  have hg : Complex.exp 1 - Complex.log ((logTree b).eval env) ≠ 0 := by
    rw [hbl]; exact guard_of_ne hbe
  exact ⟨divTree_defined _ _ env had hbd hal0 hbl0 hg, by
    rw [logbTree, divTree_eval _ _ env hal0 hbl0 hg, hal, hbl]⟩

theorem root_spec (a b : Tree) (env : Env) (ha : a.Defined env) (hb : b.Defined env)
    (ha0 : a.eval env ≠ 0) (hcut : (Complex.log (a.eval env)).im < Real.pi)
    (ha1 : a.eval env ≠ 1) (hb0 : b.eval env ≠ 0)
    (hbe : b.eval env ≠ Complex.exp (Complex.exp 1)) :
    (rootTree a b).Defined env ∧ (rootTree a b).eval env = a.eval env ^ (b.eval env)⁻¹ := by
  obtain ⟨hld, hl⟩ := lg_spec a env ha ha0 hcut
  have hl0 : (logTree a).eval env ≠ 0 := by rw [hl]; exact log_ne_zero_of_ne_one ha0 ha1
  refine ⟨exp_defined _ env (divTree_defined _ _ env hld hb hl0 hb0 (guard_of_ne hbe)), ?_⟩
  rw [rootTree, exp_eval, divTree_eval _ _ env hl0 hb0 (guard_of_ne hbe), hl,
    Complex.cpow_def_of_ne_zero ha0, div_eq_mul_inv]

private theorem two_eval (env : Env) : twoNineTree.eval env = 2 := (two_nine env).2

private theorem two_guard (env : Env) :
    Complex.exp 1 - Complex.log (twoNineTree.eval env) ≠ 0 := by
  rw [two_eval]; exact guard_of_ne (by
    intro h
    have : ‖(2 : ℂ)‖ = ‖Complex.exp (Complex.exp 1)‖ := by rw [h]
    rw [cexp_e, Complex.norm_real, Real.norm_eq_abs, abs_of_pos (Real.exp_pos _)] at this
    have h2 : Real.exp 1 < Real.exp (Real.exp 1) := e_lt_ee
    have h3 : (2 : ℝ) < Real.exp 1 := by
      have := Real.add_one_lt_exp (one_ne_zero); linarith
    norm_num at this; linarith)

theorem abs_spec (a : Tree) (env : Env) (ha : a.Defined env) (r : ℝ) (hr : a.eval env = r)
    (h0 : r ≠ 0) (h1 : r ≠ 1) (hm1 : r ≠ -1) (he : (r : ℂ) ≠ Complex.exp (Complex.exp 1)) :
    (absTree a).Defined env ∧ (absTree a).eval env = (|r| : ℝ) := by
  have hr0 : a.eval env ≠ 0 := by rw [hr]; exact_mod_cast h0
  have hg : Complex.exp 1 - Complex.log (a.eval env) ≠ 0 := guard_of_ne (by rw [hr]; exact he)
  have hsq : (squareTree a).eval env = ((r ^ 2 : ℝ) : ℂ) := by
    rw [squareTree_eval a env hr0 hg, hr]; push_cast; ring
  have hpos : 0 < r ^ 2 := by positivity
  have hsq0 : (squareTree a).eval env ≠ 0 := by rw [hsq]; exact_mod_cast hpos.ne'
  have hlog : Complex.log ((squareTree a).eval env) = ((Real.log (r ^ 2) : ℝ) : ℂ) := by
    rw [hsq, Complex.ofReal_log hpos.le]
  have hcut : (Complex.log ((squareTree a).eval env)).im < Real.pi := by
    rw [hlog, Complex.ofReal_im]; exact Real.pi_pos
  obtain ⟨hld, hl⟩ := lg_spec (squareTree a) env (mulTree_defined a a env ha ha hr0 hr0 hg)
    hsq0 hcut
  have hne1 : r ^ 2 ≠ 1 := by
    intro h
    have : (r - 1) * (r + 1) = 0 := by ring_nf; linarith
    rcases mul_eq_zero.mp this with h' | h'
    · exact h1 (by linarith)
    · exact hm1 (by linarith)
  have hl0 : (logTree (squareTree a)).eval env ≠ 0 := by
    rw [hl, hlog]; exact_mod_cast Real.log_ne_zero_of_pos_of_ne_one hpos hne1
  have h2d := (two_nine env).1
  have h20 : twoNineTree.eval env ≠ 0 := by rw [two_eval]; norm_num
  refine ⟨exp_defined _ env (divTree_defined _ _ env hld h2d hl0 h20 (two_guard env)), ?_⟩
  rw [absTree, exp_eval, divTree_eval _ _ env hl0 h20 (two_guard env), hl, hlog, two_eval]
  have : Real.log (r ^ 2) / 2 = Real.log |r| := by
    rw [← Real.log_abs, abs_pow, Real.log_pow]; push_cast; ring
  rw [show ((Real.log (r ^ 2) : ℝ) : ℂ) / 2 = ((Real.log (r ^ 2) / 2 : ℝ) : ℂ) by push_cast; ring,
    this, ← Complex.ofReal_exp, Real.exp_log (abs_pos.mpr h0)]

/-- `x ^ y` (principal) in twelve operations. -/
theorem pow_xy (env : Env) (hx : env 0 ≠ 0) (hcut : (Complex.log (env 0)).im < Real.pi)
    (hx1 : env 0 ≠ 1) (hy : env 1 ≠ 0) (hye : env 1 ≠ Complex.exp (Complex.exp 1)) :
    (powTree xTree yTree).Defined env ∧ (powTree xTree yTree).eval env = env 0 ^ env 1 :=
  pow_spec xTree yTree env trivial trivial hx hcut hx1 hy hye

/-- `log_y x` for positive reals in fourteen operations (`Real.logb y x`). -/
theorem logb_xy (env : Env) (x y : ℝ) (hx : env 0 = x) (hy : env 1 = y) (hx0 : 0 < x)
    (hx1 : x ≠ 1) (hy0 : 0 < y) (hy1 : y ≠ 1) (hye : Real.log y ≠ Real.exp (Real.exp 1)) :
    (logbTree xTree yTree).Defined env ∧
      (logbTree xTree yTree).eval env = (Real.logb y x : ℂ) := by
  have ex : xTree.eval env = x := hx
  have ey : yTree.eval env = y := hy
  have lx : Complex.log (xTree.eval env) = (Real.log x : ℂ) := by
    rw [ex, Complex.ofReal_log hx0.le]
  have ly : Complex.log (yTree.eval env) = (Real.log y : ℂ) := by
    rw [ey, Complex.ofReal_log hy0.le]
  have h := logb_spec xTree yTree env trivial trivial (by rw [ex]; exact_mod_cast hx0.ne')
    (by rw [lx, Complex.ofReal_im]; exact Real.pi_pos) (by rw [ex]; exact_mod_cast hx1)
    (by rw [ey]; exact_mod_cast hy0.ne') (by rw [ly, Complex.ofReal_im]; exact Real.pi_pos)
    (by rw [ey]; exact_mod_cast hy1) (by rw [ly, cexp_e]; exact_mod_cast hye)
  refine ⟨h.1, ?_⟩
  rw [h.2, lx, ly, Real.logb]; push_cast; ring

/-- `x ^ (1/y)` (principal) in twelve operations. -/
theorem root_xy (env : Env) (hx : env 0 ≠ 0) (hcut : (Complex.log (env 0)).im < Real.pi)
    (hx1 : env 0 ≠ 1) (hy : env 1 ≠ 0) (hye : env 1 ≠ Complex.exp (Complex.exp 1)) :
    (rootTree xTree yTree).Defined env ∧
      (rootTree xTree yTree).eval env = env 0 ^ (env 1)⁻¹ :=
  root_spec xTree yTree env trivial trivial hx hcut hx1 hy hye

/-- `|x|` for real `x ∉ {0, ±1, e^e}`. -/
theorem abs_x (env : Env) (x : ℝ) (hx : env 0 = x) (h0 : x ≠ 0) (h1 : x ≠ 1) (hm1 : x ≠ -1)
    (he : x ≠ Real.exp (Real.exp 1)) :
    (absTree xTree).Defined env ∧ (absTree xTree).eval env = (|x| : ℝ) :=
  abs_spec xTree env trivial x hx h0 h1 hm1 (by rw [cexp_e]; exact_mod_cast he)

/-! ## Rung 4: trigonometry on the complex plane

`cos z = cosh(iz)`, `sin z = -i sinh(iz)`, `tan z = -i tanh(iz)`: the certified
hyperbolic gadgets applied to `iz = i * z`.  Valid on all of `ℂ` except a
discrete set (zeros of the function or of its denominator, and the points
where a gadget's argument hits `e^e`).  The earlier `EulerTrig` trees covered
only `[0, 1]`. -/

/-- `i * t`, eight operations plus `i` (33) and `t`. -/
def izTree (t : Tree) : Tree := mulTree iCompactTree t

def cosZTree (t : Tree) : Tree := coshTree (izTree t)
def sinZTree (t : Tree) : Tree := mulTree negITree (sinhTree (izTree t))
def tanZTree (t : Tree) : Tree := mulTree negITree (tanhTree (izTree t))
def cotZTree (t : Tree) : Tree := divTree (cosZTree t) (sinZTree t)
def secZTree (t : Tree) : Tree := reciprocalTree (cosZTree t)
def cscZTree (t : Tree) : Tree := reciprocalTree (sinZTree t)

theorem I_ne_ee : Complex.I ≠ Complex.exp (Complex.exp 1) := ne_ee_of_im (by simp)
theorem negI_ne_ee : -Complex.I ≠ Complex.exp (Complex.exp 1) := ne_ee_of_im (by simp)

theorem iz_spec (t : Tree) (env : Env) (ht : t.Defined env) (h0 : t.eval env ≠ 0) :
    (izTree t).Defined env ∧ (izTree t).eval env = t.eval env * Complex.I := by
  obtain ⟨hid, hi⟩ := i_thirty_three env
  have hi0 : iCompactTree.eval env ≠ 0 := by rw [hi]; exact Complex.I_ne_zero
  have hg : Complex.exp 1 - Complex.log (iCompactTree.eval env) ≠ 0 := by
    rw [hi]; exact guard_of_ne I_ne_ee
  exact ⟨mulTree_defined _ _ env hid ht hi0 h0 hg, by rw [izTree, mulTree_eval _ _ env hi0 h0 hg,
    hi, mul_comm]⟩

theorem exp_two_add_one (z : ℂ) :
    Complex.exp (2 * (z * Complex.I)) + 1 = 2 * Complex.exp (z * Complex.I) * Complex.cos z := by
  rw [Complex.cos, show -z * Complex.I = -(z * Complex.I) by ring, Complex.exp_neg,
    show (2 : ℂ) * (z * Complex.I) = z * Complex.I + z * Complex.I by ring, Complex.exp_add]
  have := Complex.exp_ne_zero (z * Complex.I)
  field_simp
  ring

theorem exp_two_sub_one (z : ℂ) :
    Complex.exp (2 * (z * Complex.I)) - 1 =
      2 * Complex.I * Complex.exp (z * Complex.I) * Complex.sin z := by
  rw [Complex.sin, show -z * Complex.I = -(z * Complex.I) by ring, Complex.exp_neg,
    show (2 : ℂ) * (z * Complex.I) = z * Complex.I + z * Complex.I by ring, Complex.exp_add]
  have := Complex.exp_ne_zero (z * Complex.I)
  field_simp
  ring_nf
  rw [Complex.I_sq]
  ring

theorem cosZ_spec (t : Tree) (env : Env) (ht : t.Defined env) (h0 : t.eval env ≠ 0)
    (hc : Complex.cos (t.eval env) ≠ 0)
    (he : 2 * Complex.exp (t.eval env * Complex.I) ≠ Complex.exp (Complex.exp 1)) :
    (cosZTree t).Defined env ∧ (cosZTree t).eval env = Complex.cos (t.eval env) := by
  obtain ⟨hd, hv⟩ := iz_spec t env ht h0
  have hz0 : (izTree t).eval env ≠ 0 := by rw [hv]; exact mul_ne_zero h0 Complex.I_ne_zero
  have h := cosh_spec (izTree t) env hd hz0
    (by rw [hv, exp_two_add_one]; exact mul_ne_zero (mul_ne_zero two_ne_zero
      (Complex.exp_ne_zero _)) hc)
    (by rw [hv]; exact guard_of_ne he)
  exact ⟨h.1, by rw [cosZTree, h.2, hv, Complex.cosh_mul_I]⟩

theorem sinZ_spec (t : Tree) (env : Env) (ht : t.Defined env) (h0 : t.eval env ≠ 0)
    (hs : Complex.sin (t.eval env) ≠ 0)
    (he : 2 * Complex.exp (t.eval env * Complex.I) ≠ Complex.exp (Complex.exp 1)) :
    (sinZTree t).Defined env ∧ (sinZTree t).eval env = Complex.sin (t.eval env) := by
  obtain ⟨hd, hv⟩ := iz_spec t env ht h0
  have hz0 : (izTree t).eval env ≠ 0 := by rw [hv]; exact mul_ne_zero h0 Complex.I_ne_zero
  have h := sinh_spec (izTree t) env hd hz0
    (by rw [hv, exp_two_sub_one]; exact mul_ne_zero (mul_ne_zero (mul_ne_zero two_ne_zero
      Complex.I_ne_zero) (Complex.exp_ne_zero _)) hs)
    (by rw [hv]; exact guard_of_ne he)
  have hsv : (sinhTree (izTree t)).eval env = Complex.sin (t.eval env) * Complex.I := by
    rw [h.2, hv, Complex.sinh_mul_I]
  have hs0 : (sinhTree (izTree t)).eval env ≠ 0 := by
    rw [hsv]; exact mul_ne_zero hs Complex.I_ne_zero
  obtain ⟨hnd, hn⟩ := neg_i_twenty_nine env
  have hn0 : negITree.eval env ≠ 0 := by rw [hn]; exact neg_ne_zero.mpr Complex.I_ne_zero
  have hg : Complex.exp 1 - Complex.log (negITree.eval env) ≠ 0 := by
    rw [hn]; exact guard_of_ne negI_ne_ee
  refine ⟨mulTree_defined _ _ env hnd h.1 hn0 hs0 hg, ?_⟩
  rw [sinZTree, mulTree_eval _ _ env hn0 hs0 hg, hn, hsv]
  ring_nf
  rw [Complex.I_sq]
  ring

theorem tanZ_spec (t : Tree) (env : Env) (ht : t.Defined env) (h0 : t.eval env ≠ 0)
    (hs : Complex.sin (t.eval env) ≠ 0) (hc : Complex.cos (t.eval env) ≠ 0)
    (he : Complex.exp (2 * (t.eval env * Complex.I)) + 1 ≠ Complex.exp (Complex.exp 1)) :
    (tanZTree t).Defined env ∧ (tanZTree t).eval env = Complex.tan (t.eval env) := by
  obtain ⟨hd, hv⟩ := iz_spec t env ht h0
  have hz0 : (izTree t).eval env ≠ 0 := by rw [hv]; exact mul_ne_zero h0 Complex.I_ne_zero
  have h := tanh_spec (izTree t) env hd hz0
    (by rw [hv, exp_two_sub_one]; exact mul_ne_zero (mul_ne_zero (mul_ne_zero two_ne_zero
      Complex.I_ne_zero) (Complex.exp_ne_zero _)) hs)
    (by rw [hv, exp_two_add_one]; exact mul_ne_zero (mul_ne_zero two_ne_zero
      (Complex.exp_ne_zero _)) hc)
    (by rw [hv]; exact guard_of_ne he)
  have htv : (tanhTree (izTree t)).eval env = Complex.tan (t.eval env) * Complex.I := by
    rw [h.2, hv, Complex.tanh_mul_I]
  have ht0 : (tanhTree (izTree t)).eval env ≠ 0 := by
    rw [htv, Complex.tan_eq_sin_div_cos]
    exact mul_ne_zero (div_ne_zero hs hc) Complex.I_ne_zero
  obtain ⟨hnd, hn⟩ := neg_i_twenty_nine env
  have hn0 : negITree.eval env ≠ 0 := by rw [hn]; exact neg_ne_zero.mpr Complex.I_ne_zero
  have hg : Complex.exp 1 - Complex.log (negITree.eval env) ≠ 0 := by
    rw [hn]; exact guard_of_ne negI_ne_ee
  refine ⟨mulTree_defined _ _ env hnd h.1 hn0 ht0 hg, ?_⟩
  rw [tanZTree, mulTree_eval _ _ env hn0 ht0 hg, hn, htv]
  ring_nf
  rw [Complex.I_sq]
  ring

theorem cotZ_spec (t : Tree) (env : Env) (ht : t.Defined env) (h0 : t.eval env ≠ 0)
    (hs : Complex.sin (t.eval env) ≠ 0) (hc : Complex.cos (t.eval env) ≠ 0)
    (he : 2 * Complex.exp (t.eval env * Complex.I) ≠ Complex.exp (Complex.exp 1))
    (hse : Complex.sin (t.eval env) ≠ Complex.exp (Complex.exp 1)) :
    (cotZTree t).Defined env ∧ (cotZTree t).eval env = Complex.cot (t.eval env) := by
  obtain ⟨hcd, hcv⟩ := cosZ_spec t env ht h0 hc he
  obtain ⟨hsd, hsv⟩ := sinZ_spec t env ht h0 hs he
  have hc0 : (cosZTree t).eval env ≠ 0 := by rw [hcv]; exact hc
  have hs0 : (sinZTree t).eval env ≠ 0 := by rw [hsv]; exact hs
  have hg : Complex.exp 1 - Complex.log ((sinZTree t).eval env) ≠ 0 := by
    rw [hsv]; exact guard_of_ne hse
  exact ⟨divTree_defined _ _ env hcd hsd hc0 hs0 hg, by
    rw [cotZTree, divTree_eval _ _ env hc0 hs0 hg, hcv, hsv, Complex.cot_eq_cos_div_sin]⟩

theorem secZ_spec (t : Tree) (env : Env) (ht : t.Defined env) (h0 : t.eval env ≠ 0)
    (hc : Complex.cos (t.eval env) ≠ 0)
    (he : 2 * Complex.exp (t.eval env * Complex.I) ≠ Complex.exp (Complex.exp 1))
    (hce : Complex.cos (t.eval env) ≠ Complex.exp (Complex.exp 1)) :
    (secZTree t).Defined env ∧ (secZTree t).eval env = (Complex.cos (t.eval env))⁻¹ := by
  obtain ⟨hcd, hcv⟩ := cosZ_spec t env ht h0 hc he
  have hc0 : (cosZTree t).eval env ≠ 0 := by rw [hcv]; exact hc
  have hg : Complex.exp 1 - Complex.log ((cosZTree t).eval env) ≠ 0 := by
    rw [hcv]; exact guard_of_ne hce
  exact ⟨reciprocalTree_defined _ env hcd hc0 hg, by
    rw [secZTree, reciprocalTree_eval _ env hc0 hg, hcv]⟩

theorem cscZ_spec (t : Tree) (env : Env) (ht : t.Defined env) (h0 : t.eval env ≠ 0)
    (hs : Complex.sin (t.eval env) ≠ 0)
    (he : 2 * Complex.exp (t.eval env * Complex.I) ≠ Complex.exp (Complex.exp 1))
    (hse : Complex.sin (t.eval env) ≠ Complex.exp (Complex.exp 1)) :
    (cscZTree t).Defined env ∧ (cscZTree t).eval env = (Complex.sin (t.eval env))⁻¹ := by
  obtain ⟨hsd, hsv⟩ := sinZ_spec t env ht h0 hs he
  have hs0 : (sinZTree t).eval env ≠ 0 := by rw [hsv]; exact hs
  have hg : Complex.exp 1 - Complex.log ((sinZTree t).eval env) ≠ 0 := by
    rw [hsv]; exact guard_of_ne hse
  exact ⟨reciprocalTree_defined _ env hsd hs0 hg, by
    rw [cscZTree, reciprocalTree_eval _ env hs0 hg, hsv]⟩

/-- On the real line the side conditions are: `x ∉ πℤ/2`-type zeros only
(`2 e^{ix}` and `sin x` are never `e^e` for real `x`). -/
theorem real_guard (x : ℝ) : 2 * Complex.exp ((x : ℂ) * Complex.I) ≠ Complex.exp (Complex.exp 1) := by
  intro h
  have := congrArg (‖·‖) h
  simp only [norm_mul, Complex.norm_exp_ofReal_mul_I, mul_one, cexp_e, Complex.norm_real,
    Real.norm_eq_abs, abs_of_pos (Real.exp_pos _)] at this
  have h2 : Real.exp 1 < Real.exp (Real.exp 1) := e_lt_ee
  have h3 : (2 : ℝ) < Real.exp 1 := by have := Real.add_one_lt_exp (one_ne_zero); linarith
  norm_num at this; linarith

theorem real_sin_guard (x : ℝ) : Complex.sin x ≠ Complex.exp (Complex.exp 1) := by
  rw [← Complex.ofReal_sin, cexp_e]
  intro h
  have h' : Real.sin x = Real.exp (Real.exp 1) := by exact_mod_cast h
  have h1 := Real.sin_le_one x
  have h2 : (1 : ℝ) < Real.exp (Real.exp 1) := Real.one_lt_exp_iff.mpr (Real.exp_pos 1)
  linarith

theorem real_cos_guard (x : ℝ) : Complex.cos x ≠ Complex.exp (Complex.exp 1) := by
  rw [← Complex.ofReal_cos, cexp_e]
  intro h
  have h' : Real.cos x = Real.exp (Real.exp 1) := by exact_mod_cast h
  have h1 := Real.cos_le_one x
  have h2 : (1 : ℝ) < Real.exp (Real.exp 1) := Real.one_lt_exp_iff.mpr (Real.exp_pos 1)
  linarith

/-- `sin x` for every real `x ∉ πℤ`. -/
theorem sin_real (env : Env) (x : ℝ) (hx : env 0 = x) (hs : Real.sin x ≠ 0) :
    (sinZTree xTree).Defined env ∧ (sinZTree xTree).eval env = (Real.sin x : ℂ) := by
  have ex : xTree.eval env = x := hx
  have h0 : xTree.eval env ≠ 0 := by
    rw [ex]; intro h; apply hs; rw [Complex.ofReal_eq_zero.mp h, Real.sin_zero]
  have h := sinZ_spec xTree env trivial h0 (by rw [ex, ← Complex.ofReal_sin]; exact_mod_cast hs)
    (by rw [ex]; exact real_guard x)
  exact ⟨h.1, by rw [h.2, ex, Complex.ofReal_sin]⟩

/-- `cos x` for every real `x ≠ 0` with `cos x ≠ 0`. -/
theorem cos_real (env : Env) (x : ℝ) (hx : env 0 = x) (h0 : x ≠ 0) (hc : Real.cos x ≠ 0) :
    (cosZTree xTree).Defined env ∧ (cosZTree xTree).eval env = (Real.cos x : ℂ) := by
  have ex : xTree.eval env = x := hx
  have h := cosZ_spec xTree env trivial (by rw [ex]; exact_mod_cast h0)
    (by rw [ex, ← Complex.ofReal_cos]; exact_mod_cast hc) (by rw [ex]; exact real_guard x)
  exact ⟨h.1, by rw [h.2, ex, Complex.ofReal_cos]⟩

/-! ## Rung 5: inverse trigonometric and hyperbolic functions

`arctan z = -i/2 · log((1 + iz)/(1 - iz))` (Mathlib's `Complex.arctan`),
`arcsin x = arctan(x / √(1 - x²))`, `arccos x = π/2 - arcsin x`,
`arsinh x = log(x + √(1 + x²))`. -/

/-- `-i/2`. -/
def negIHalfTree : Tree := divTree negITree twoNineTree

/-- `√p = exp(log p / 2)` for positive real `p`. -/
def sqrtPosTree (p : Tree) : Tree := .eml (divTree (logTree p) twoNineTree) .one

def arctanTree (t : Tree) : Tree :=
  mulTree negIHalfTree (logTree (divTree (plusOneTree (izTree t))
    (plusOneTree (mulTree negITree t))))

def arcsinTree (t : Tree) : Tree :=
  arctanTree (divTree t (sqrtPosTree (subTotalTree .one (squareTree t))))

/-- `π/2`. -/
def halfPiTree : Tree := divTree piCompactTree twoNineTree

def arccosTree (t : Tree) : Tree := subTotalTree halfPiTree (arcsinTree t)

def arsinhTree (t : Tree) : Tree :=
  logTree (addTotalTree t (sqrtPosTree (plusOneTree (squareTree t))))

private theorem two_ne (env : Env) : twoNineTree.eval env ≠ 0 := by rw [two_eval]; norm_num

theorem negIHalf_spec (env : Env) :
    negIHalfTree.Defined env ∧ negIHalfTree.eval env = -Complex.I / 2 := by
  obtain ⟨hnd, hn⟩ := neg_i_twenty_nine env
  have hn0 : negITree.eval env ≠ 0 := by rw [hn]; exact neg_ne_zero.mpr Complex.I_ne_zero
  exact ⟨divTree_defined _ _ env hnd (two_nine env).1 hn0 (two_ne env) (two_guard env), by
    rw [negIHalfTree, divTree_eval _ _ env hn0 (two_ne env) (two_guard env), hn, two_eval]⟩

theorem sqrtPos_spec (p : Tree) (env : Env) (hp : p.Defined env) (r : ℝ) (hr : p.eval env = r)
    (hpos : 0 < r) (h1 : r ≠ 1) :
    (sqrtPosTree p).Defined env ∧ (sqrtPosTree p).eval env = (Real.sqrt r : ℂ) := by
  have hp0 : p.eval env ≠ 0 := by rw [hr]; exact_mod_cast hpos.ne'
  have hlog : Complex.log (p.eval env) = (Real.log r : ℂ) := by rw [hr, Complex.ofReal_log hpos.le]
  obtain ⟨hld, hl⟩ := lg_spec p env hp hp0 (by rw [hlog, Complex.ofReal_im]; exact Real.pi_pos)
  have hl0 : (logTree p).eval env ≠ 0 := by
    rw [hl, hlog]; exact_mod_cast Real.log_ne_zero_of_pos_of_ne_one hpos h1
  refine ⟨exp_defined _ env (divTree_defined _ _ env hld (two_nine env).1 hl0 (two_ne env)
    (two_guard env)), ?_⟩
  rw [sqrtPosTree, exp_eval, divTree_eval _ _ env hl0 (two_ne env) (two_guard env), hl, hlog,
    two_eval, Real.sqrt_eq_rpow, Real.rpow_def_of_pos hpos]
  push_cast; ring_nf

private theorem q_im (x : ℝ) (hx : x ≠ 0) :
    ((1 + (x : ℂ) * Complex.I) / (1 - (x : ℂ) * Complex.I)).im ≠ 0 := by
  have hd : (1 - (x : ℂ) * Complex.I) ≠ 0 := by
    intro h; have := congrArg Complex.re h; simp at this
  intro him
  have hmul := div_mul_cancel₀ (1 + (x : ℂ) * Complex.I) hd
  have hre := congrArg Complex.re hmul
  have hi := congrArg Complex.im hmul
  simp [Complex.mul_re, Complex.mul_im, him] at hre hi
  rw [hre] at hi
  exact hx (by linarith)

theorem arctan_real_spec (t : Tree) (env : Env) (ht : t.Defined env) (x : ℝ)
    (hx : t.eval env = x) (h0 : x ≠ 0) :
    (arctanTree t).Defined env ∧ (arctanTree t).eval env = (Real.arctan x : ℂ) := by
  have ht0 : t.eval env ≠ 0 := by rw [hx]; exact_mod_cast h0
  obtain ⟨hid, hiv⟩ := iz_spec t env ht ht0
  have hi0 : (izTree t).eval env ≠ 0 := by rw [hiv]; exact mul_ne_zero ht0 Complex.I_ne_zero
  have hA := plusOneTree_eval _ env hi0
  have hAd := plusOneTree_defined _ env hid hi0
  obtain ⟨hnd, hn⟩ := neg_i_twenty_nine env
  have hn0 : negITree.eval env ≠ 0 := by rw [hn]; exact neg_ne_zero.mpr Complex.I_ne_zero
  have hng : Complex.exp 1 - Complex.log (negITree.eval env) ≠ 0 := by
    rw [hn]; exact guard_of_ne negI_ne_ee
  have hm := mulTree_eval _ _ env hn0 ht0 hng
  have hmd := mulTree_defined _ _ env hnd ht hn0 ht0 hng
  have hm0 : (mulTree negITree t).eval env ≠ 0 := by
    rw [hm, hn]; exact mul_ne_zero (neg_ne_zero.mpr Complex.I_ne_zero) ht0
  have hB := plusOneTree_eval _ env hm0
  have hBd := plusOneTree_defined _ env hmd hm0
  have eA : (plusOneTree (izTree t)).eval env = 1 + (x : ℂ) * Complex.I := by
    rw [hA, hiv, hx]; ring
  have eB : (plusOneTree (mulTree negITree t)).eval env = 1 - (x : ℂ) * Complex.I := by
    rw [hB, hm, hn, hx]; ring
  have hA0 : (plusOneTree (izTree t)).eval env ≠ 0 := by
    rw [eA]; intro h; have := congrArg Complex.re h; simp at this
  have hB0 : (plusOneTree (mulTree negITree t)).eval env ≠ 0 := by
    rw [eB]; intro h; have := congrArg Complex.re h; simp at this
  have hBg : Complex.exp 1 - Complex.log ((plusOneTree (mulTree negITree t)).eval env) ≠ 0 := by
    rw [eB]; exact guard_of_ne (ne_ee_of_im (by simpa using h0))
  have hQ := divTree_eval _ _ env hA0 hB0 hBg
  rw [eA, eB] at hQ
  have hQd := divTree_defined _ _ env hAd hBd hA0 hB0 hBg
  have hQim := q_im x h0
  have hQ0 : ((1 + (x : ℂ) * Complex.I) / (1 - (x : ℂ) * Complex.I)) ≠ 0 := fun h => hQim (by rw [h]; simp)
  have hcut : (Complex.log ((1 + (x : ℂ) * Complex.I) / (1 - (x : ℂ) * Complex.I))).im < Real.pi := by
    rw [Complex.log_im]
    exact lt_of_le_of_ne (Complex.arg_le_pi _) (fun h => hQim (Complex.arg_eq_pi_iff.mp h).2)
  obtain ⟨hLd, hL⟩ := lg_spec _ env hQd (by rw [hQ]; exact hQ0) (by rw [hQ]; exact hcut)
  have hL0 : (logTree (divTree (plusOneTree (izTree t))
      (plusOneTree (mulTree negITree t)))).eval env ≠ 0 := by
    rw [hL, hQ]; exact log_ne_zero_of_ne_one hQ0 (fun h => hQim (by rw [h]; simp))
  obtain ⟨hcd, hc⟩ := negIHalf_spec env
  have hc0 : negIHalfTree.eval env ≠ 0 := by
    rw [hc]; exact div_ne_zero (neg_ne_zero.mpr Complex.I_ne_zero) two_ne_zero
  have hcg : Complex.exp 1 - Complex.log (negIHalfTree.eval env) ≠ 0 := by
    rw [hc]; exact guard_of_ne (ne_ee_of_im (by simp))
  refine ⟨mulTree_defined _ _ env hcd hLd hc0 hL0 hcg, ?_⟩
  rw [arctanTree, mulTree_eval _ _ env hc0 hL0 hcg, hc, hL, hQ, Complex.ofReal_arctan,
    Complex.arctan]

/-- `arctan x` for every real `x ≠ 0`. -/
theorem arctan_real (env : Env) (x : ℝ) (hx : env 0 = x) (h0 : x ≠ 0) :
    (arctanTree xTree).Defined env ∧ (arctanTree xTree).eval env = (Real.arctan x : ℂ) :=
  arctan_real_spec xTree env trivial x hx h0

theorem arcsin_spec (t : Tree) (env : Env) (ht : t.Defined env) (x : ℝ) (hx : t.eval env = x)
    (h0 : x ≠ 0) (hlo : -1 < x) (hhi : x < 1) :
    (arcsinTree t).Defined env ∧ (arcsinTree t).eval env = (Real.arcsin x : ℂ) := by
  have ht0 : t.eval env ≠ 0 := by rw [hx]; exact_mod_cast h0
  have hee : (x : ℂ) ≠ Complex.exp (Complex.exp 1) := by
    rw [cexp_e]; intro h
    have h' : x = Real.exp (Real.exp 1) := by exact_mod_cast h
    have : (1 : ℝ) < Real.exp (Real.exp 1) := Real.one_lt_exp_iff.mpr (Real.exp_pos 1)
    linarith
  have hg : Complex.exp 1 - Complex.log (t.eval env) ≠ 0 := guard_of_ne (by rw [hx]; exact hee)
  have hsq : (squareTree t).eval env = ((x ^ 2 : ℝ) : ℂ) := by
    rw [squareTree_eval t env ht0 hg, hx]; push_cast; ring
  have hsqd : (squareTree t).Defined env := mulTree_defined t t env ht ht ht0 ht0 hg
  obtain ⟨hpd, hp⟩ := subTotal_spec .one (squareTree t) env trivial hsqd 1 (x ^ 2)
    (by simp [Tree.eval]) hsq
  have hx2 : 0 < x ^ 2 := by positivity
  have hx21 : x ^ 2 < 1 := by nlinarith
  have hp' : (subTotalTree .one (squareTree t)).eval env = ((1 - x ^ 2 : ℝ) : ℂ) := by
    rw [hp]; push_cast; ring
  obtain ⟨hsd, hs⟩ := sqrtPos_spec _ env hpd (1 - x ^ 2) hp' (by linarith) (by linarith)
  have hspos : 0 < Real.sqrt (1 - x ^ 2) := Real.sqrt_pos.mpr (by linarith)
  have hs0 : (sqrtPosTree (subTotalTree .one (squareTree t))).eval env ≠ 0 := by
    rw [hs]; exact_mod_cast hspos.ne'
  have hsg : Complex.exp 1 - Complex.log ((sqrtPosTree (subTotalTree .one
      (squareTree t))).eval env) ≠ 0 := by
    rw [hs]
    refine guard_of_ne (fun h => ?_)
    rw [cexp_e] at h
    have h' : Real.sqrt (1 - x ^ 2) = Real.exp (Real.exp 1) := by exact_mod_cast h
    have : Real.sqrt (1 - x ^ 2) ≤ 1 := Real.sqrt_le_one.mpr (by linarith)
    have : (1 : ℝ) < Real.exp (Real.exp 1) := Real.one_lt_exp_iff.mpr (Real.exp_pos 1)
    linarith
  have hq := divTree_eval _ _ env ht0 hs0 hsg
  have hqd := divTree_defined _ _ env ht hsd ht0 hs0 hsg
  rw [hs, hx] at hq
  have hq' : (divTree t (sqrtPosTree (subTotalTree .one (squareTree t)))).eval env =
      ((x / Real.sqrt (1 - x ^ 2) : ℝ) : ℂ) := by rw [hq]; push_cast; ring
  obtain ⟨had, ha⟩ := arctan_real_spec _ env hqd _ hq' (div_ne_zero h0 hspos.ne')
  exact ⟨had, by rw [arcsinTree, ha, Real.arcsin_eq_arctan ⟨hlo, hhi⟩]⟩

theorem halfPi_spec (env : Env) :
    halfPiTree.Defined env ∧ halfPiTree.eval env = ((Real.pi / 2 : ℝ) : ℂ) := by
  obtain ⟨hpd, hp⟩ := pi_forty_eight env
  have hp0 : piCompactTree.eval env ≠ 0 := by rw [hp]; exact_mod_cast Real.pi_ne_zero
  exact ⟨divTree_defined _ _ env hpd (two_nine env).1 hp0 (two_ne env) (two_guard env), by
    rw [halfPiTree, divTree_eval _ _ env hp0 (two_ne env) (two_guard env), hp, two_eval]
    push_cast; ring⟩

/-- `arcsin x` for real `0 < |x| < 1`. -/
theorem arcsin_real (env : Env) (x : ℝ) (hx : env 0 = x) (h0 : x ≠ 0) (hlo : -1 < x)
    (hhi : x < 1) :
    (arcsinTree xTree).Defined env ∧ (arcsinTree xTree).eval env = (Real.arcsin x : ℂ) :=
  arcsin_spec xTree env trivial x hx h0 hlo hhi

/-- `arccos x` for real `0 < |x| < 1`. -/
theorem arccos_real (env : Env) (x : ℝ) (hx : env 0 = x) (h0 : x ≠ 0) (hlo : -1 < x)
    (hhi : x < 1) :
    (arccosTree xTree).Defined env ∧ (arccosTree xTree).eval env = (Real.arccos x : ℂ) := by
  obtain ⟨hpd, hp⟩ := halfPi_spec env
  obtain ⟨had, ha⟩ := arcsin_spec xTree env trivial x hx h0 hlo hhi
  obtain ⟨hd, hv⟩ := subTotal_spec _ _ env hpd had _ _ hp ha
  exact ⟨hd, by rw [arccosTree, hv, Real.arccos_eq_pi_div_two_sub_arcsin]; push_cast; ring⟩

/-- `arsinh x` for real `x ≠ 0`, `x ≠ e^e`. -/
theorem arsinh_real (env : Env) (x : ℝ) (hx : env 0 = x) (h0 : x ≠ 0)
    (he : x ≠ Real.exp (Real.exp 1)) :
    (arsinhTree xTree).Defined env ∧ (arsinhTree xTree).eval env = (Real.arsinh x : ℂ) := by
  have ex : xTree.eval env = x := hx
  have ht0 : xTree.eval env ≠ 0 := by rw [ex]; exact_mod_cast h0
  have hg : Complex.exp 1 - Complex.log (xTree.eval env) ≠ 0 :=
    guard_of_ne (by rw [ex, cexp_e]; exact_mod_cast he)
  have hsq : (squareTree xTree).eval env = ((x ^ 2 : ℝ) : ℂ) := by
    rw [squareTree_eval xTree env ht0 hg, ex]; push_cast; ring
  have hsqd : (squareTree xTree).Defined env := mulTree_defined _ _ env trivial trivial ht0 ht0 hg
  have hx2 : 0 < x ^ 2 := by positivity
  have hsq0 : (squareTree xTree).eval env ≠ 0 := by rw [hsq]; exact_mod_cast hx2.ne'
  have hp : (plusOneTree (squareTree xTree)).eval env = ((1 + x ^ 2 : ℝ) : ℂ) := by
    rw [plusOneTree_eval _ env hsq0, hsq]; push_cast; ring
  have hpd := plusOneTree_defined _ env hsqd hsq0
  obtain ⟨hsd, hs⟩ := sqrtPos_spec _ env hpd _ hp (by positivity) (by linarith)
  obtain ⟨had, ha⟩ := addTotal_spec xTree _ env trivial hsd x _ ex hs
  have hpos : 0 < x + Real.sqrt (1 + x ^ 2) := by
    have : |x| < Real.sqrt (1 + x ^ 2) := by
      rw [← Real.sqrt_sq_eq_abs]; exact Real.sqrt_lt_sqrt (sq_nonneg x) (by linarith)
    linarith [neg_abs_le x]
  have ha0 : (addTotalTree xTree (sqrtPosTree (plusOneTree (squareTree xTree)))).eval env ≠ 0 := by
    rw [ha]; exact_mod_cast hpos.ne'
  have hlog : Complex.log ((addTotalTree xTree (sqrtPosTree (plusOneTree (squareTree xTree)))).eval
      env) = (Real.log (x + Real.sqrt (1 + x ^ 2)) : ℂ) := by
    rw [ha, ← Complex.ofReal_add, Complex.ofReal_log hpos.le]
  obtain ⟨hld, hl⟩ := lg_spec _ env had ha0 (by rw [hlog, Complex.ofReal_im]; exact Real.pi_pos)
  exact ⟨hld, by rw [arsinhTree, hl, hlog, Real.arsinh]⟩

/-! ## Rung 6: floor and fractional part from the branch cut

The principal logarithm is discontinuous: `Im log(exp(iθ)) = θ mod 2π` in
`(-π, π]`.  That sawtooth is the fractional part.  With
`z = -exp(-2πix) = exp(i(π - 2πx))`, `log z = i(π - 2π·fract x)`, and

  `fract x = A - (i/2π)(e - log z)`,  `A = 1/2 + ie/2π`.

Every logarithm argument is kept off zero by the lift constant (`K - x` in
place of `x`), so `fract` and `⌊x⌋ = x - fract x` hold for **every** real `x`.
Floor-type operations are therefore EML-expressible; with them the integer
functions built from `+, -, ×, ⌊/⌋, ^` (Mazzanti's arithmetic terms, which
include `n!`) are too. -/

def twoPiITree : Tree := mulTree (negNatTree 2) negPiITree
def negTwoPiITree : Tree := mulTree twoNineTree negPiITree
def dTree : Tree := reciprocalTree negTwoPiITree
def expKTree : Tree := .eml liftTree .one
def mTree : Tree := mulTree negOneTree (.eml (mulTree negTwoPiITree expKTree) .one)
def uTree (t : Tree) : Tree := .eml (mulTree twoPiITree (.eml liftTree (.eml t .one))) .one
def zTree (t : Tree) : Tree := mulTree (uTree t) mTree
def vTree (t : Tree) : Tree := .eml .one (zTree t)
def aTree : Tree := logTree (mulTree (.eml halfTree .one) (.eml (mulTree eTree dTree) .one))
def fracTree (t : Tree) : Tree := .eml (logTree aTree) (.eml (mulTree dTree (vTree t)) .one)
def floorTree (t : Tree) : Tree := subTotalTree t (fracTree t)

theorem ne_ee_of_norm_lt {w : ℂ} (h : ‖w‖ < Real.exp (Real.exp 1)) :
    w ≠ Complex.exp (Complex.exp 1) := by
  intro hw; rw [hw, cexp_e, Complex.norm_real, Real.norm_eq_abs,
    abs_of_pos (Real.exp_pos _)] at h; exact lt_irrefl _ h

private theorem one_lt_ee : (1 : ℝ) < Real.exp (Real.exp 1) :=
  Real.one_lt_exp_iff.mpr (Real.exp_pos 1)

private theorem pi_ne : (Real.pi : ℂ) ≠ 0 := Complex.ofReal_ne_zero.mpr Real.pi_ne_zero

theorem twoPiI_spec (env : Env) :
    twoPiITree.Defined env ∧ twoPiITree.eval env = 2 * Real.pi * Complex.I := by
  obtain ⟨h2d, h2⟩ := negNatTree_spec 2 env
  have h2' : (negNatTree 2).eval env = -2 := by rw [h2]; norm_num
  have h20 : (negNatTree 2).eval env ≠ 0 := by rw [h2']; norm_num
  have hg : Complex.exp 1 - Complex.log ((negNatTree 2).eval env) ≠ 0 := by
    rw [h2']; refine guard_of_ne (ne_ee_of_norm_lt ?_)
    have : (2 : ℝ) < Real.exp (Real.exp 1) := by
      have h3 : (2 : ℝ) < Real.exp 1 := by have := Real.add_one_lt_exp (one_ne_zero); linarith
      linarith [e_lt_ee]
    simpa using this
  have hp0 : negPiITree.eval env ≠ 0 := by
    rw [negPiITree_eval]; exact mul_ne_zero (neg_ne_zero.mpr pi_ne) Complex.I_ne_zero
  exact ⟨mulTree_defined _ _ env h2d (negPiITree_defined env) h20 hp0 hg, by
    rw [twoPiITree, mulTree_eval _ _ env h20 hp0 hg, h2', negPiITree_eval]; ring⟩

theorem negTwoPiI_spec (env : Env) :
    negTwoPiITree.Defined env ∧ negTwoPiITree.eval env = -(2 * Real.pi * Complex.I) := by
  have hp0 : negPiITree.eval env ≠ 0 := by
    rw [negPiITree_eval]; exact mul_ne_zero (neg_ne_zero.mpr pi_ne) Complex.I_ne_zero
  exact ⟨mulTree_defined _ _ env (two_nine env).1 (negPiITree_defined env) (two_ne env) hp0
    (two_guard env), by
    rw [negTwoPiITree, mulTree_eval _ _ env (two_ne env) hp0 (two_guard env), two_eval,
      negPiITree_eval]; ring⟩

private theorem twoPiI_ne : (2 * Real.pi * Complex.I : ℂ) ≠ 0 :=
  mul_ne_zero (mul_ne_zero two_ne_zero pi_ne) Complex.I_ne_zero

/-- `i / 2π`, written as a real multiple of `i`. -/
noncomputable def dval : ℂ := ((1 / (2 * Real.pi) : ℝ) : ℂ) * Complex.I

private theorem dval_re : dval.re = 0 := by simp [dval]
private theorem dval_im : dval.im = 1 / (2 * Real.pi) := by simp [dval]

theorem d_spec (env : Env) : dTree.Defined env ∧ dTree.eval env = dval := by
  obtain ⟨hnd, hn⟩ := negTwoPiI_spec env
  have hn0 : negTwoPiITree.eval env ≠ 0 := by rw [hn]; exact neg_ne_zero.mpr twoPiI_ne
  have hg : Complex.exp 1 - Complex.log (negTwoPiITree.eval env) ≠ 0 := by
    rw [hn]; exact guard_of_ne (ne_ee_of_im (by simp [Real.pi_ne_zero]))
  refine ⟨reciprocalTree_defined _ env hnd hn0 hg, ?_⟩
  rw [dTree, reciprocalTree_eval _ env hn0 hg, hn]
  apply inv_eq_of_mul_eq_one_right
  apply Complex.ext <;> simp [dval, Complex.mul_re, Complex.mul_im] <;> field_simp
  ring

private theorem d_ne : dval ≠ 0 := by
  intro h; have := congrArg Complex.im h; rw [dval_im] at this; simp at this
  exact Real.pi_ne_zero this

theorem m_spec (env : Env) :
    mTree.Defined env ∧ mTree.eval env = -Complex.exp (-(2 * Real.pi * Complex.I) * liftK) := by
  obtain ⟨hnd, hn⟩ := negTwoPiI_spec env
  have hn0 : negTwoPiITree.eval env ≠ 0 := by rw [hn]; exact neg_ne_zero.mpr twoPiI_ne
  have hg : Complex.exp 1 - Complex.log (negTwoPiITree.eval env) ≠ 0 := by
    rw [hn]; exact guard_of_ne (ne_ee_of_im (by simp [Real.pi_ne_zero]))
  have hk : expKTree.eval env = liftK := by rw [expKTree, exp_eval, liftTree_exp]
  have hk0 : expKTree.eval env ≠ 0 := exp_ne _ env
  have hkd : expKTree.Defined env := exp_defined _ env (liftTree_defined env)
  have hmd := mulTree_defined _ _ env hnd hkd hn0 hk0 hg
  have hm := mulTree_eval _ _ env hn0 hk0 hg
  have h1 : negOneTree.eval env = -1 := negOneTree_eval env
  have h10 : negOneTree.eval env ≠ 0 := by rw [h1]; norm_num
  have h1g : Complex.exp 1 - Complex.log (negOneTree.eval env) ≠ 0 := by
    rw [h1]; exact guard_of_ne (ne_ee_of_norm_lt (by simpa using one_lt_ee))
  refine ⟨mulTree_defined _ _ env (negOneTree_defined env) (exp_defined _ env hmd) h10
    (exp_ne _ env) h1g, ?_⟩
  rw [mTree, mulTree_eval _ _ env h10 (exp_ne _ env) h1g, h1, exp_eval, hm, hn, hk]
  ring

private theorem kmx_eval (t : Tree) (env : Env) (x : ℝ) (hx : t.eval env = x) :
    (Tree.eml liftTree (.eml t .one)).eval env = liftK - x := kminus_eval t env x hx

theorem u_spec (t : Tree) (env : Env) (ht : t.Defined env) (x : ℝ) (hx : t.eval env = x) :
    (uTree t).Defined env ∧
      (uTree t).eval env = Complex.exp (2 * Real.pi * Complex.I * (liftK - x)) := by
  obtain ⟨hcd, hc⟩ := twoPiI_spec env
  have hc0 : twoPiITree.eval env ≠ 0 := by rw [hc]; exact twoPiI_ne
  have hg : Complex.exp 1 - Complex.log (twoPiITree.eval env) ≠ 0 := by
    rw [hc]; exact guard_of_ne (ne_ee_of_im (by simp [Real.pi_ne_zero]))
  have hk0 := kminus_ne t env x hx
  exact ⟨exp_defined _ env (mulTree_defined _ _ env hcd (kminus_defined t env ht) hc0 hk0 hg), by
    rw [uTree, exp_eval, mulTree_eval _ _ env hc0 hk0 hg, hc, kmx_eval t env x hx]⟩

theorem z_spec (t : Tree) (env : Env) (ht : t.Defined env) (x : ℝ) (hx : t.eval env = x) :
    (zTree t).Defined env ∧
      (zTree t).eval env = Complex.exp (((Real.pi - 2 * Real.pi * x : ℝ) : ℂ) * Complex.I) := by
  obtain ⟨hud, hu⟩ := u_spec t env ht x hx
  obtain ⟨hmd, hm⟩ := m_spec env
  have hu0 : (uTree t).eval env ≠ 0 := by rw [hu]; exact Complex.exp_ne_zero _
  have hm0 : mTree.eval env ≠ 0 := by rw [hm]; exact neg_ne_zero.mpr (Complex.exp_ne_zero _)
  have hug : Complex.exp 1 - Complex.log ((uTree t).eval env) ≠ 0 := by
    rw [hu]; refine guard_of_ne (ne_ee_of_norm_lt ?_)
    rw [Complex.norm_exp]
    have hre : (2 * Real.pi * Complex.I * (liftK - x)).re = -(2 * Real.pi * liftK.im) := by
      simp [Complex.mul_re, Complex.mul_im]
    rw [hre]
    have : Real.exp (-(2 * Real.pi * liftK.im)) < 1 :=
      by rw [← Real.exp_zero]; exact Real.exp_lt_exp.mpr (by
        have := liftK_im.1; have := Real.pi_pos; nlinarith)
    linarith [one_lt_ee]
  refine ⟨mulTree_defined _ _ env hud hmd hu0 hm0 hug, ?_⟩
  rw [zTree, mulTree_eval _ _ env hu0 hm0 hug, hu, hm]
  rw [show -Complex.exp (-(2 * Real.pi * Complex.I) * liftK) =
      Complex.exp (Real.pi * Complex.I) * Complex.exp (-(2 * Real.pi * Complex.I) * liftK) by
    rw [Complex.exp_pi_mul_I]; ring]
  rw [mul_left_comm, ← Complex.exp_add, ← Complex.exp_add]
  congr 1
  push_cast; ring

theorem toIocMod_fract (x : ℝ) :
    toIocMod (mul_pos two_pos Real.pi_pos) (-Real.pi) (Real.pi - 2 * Real.pi * x) =
      Real.pi - 2 * Real.pi * Int.fract x := by
  rw [toIocMod_eq_iff]
  have h0 := Int.fract_nonneg x
  have h1 := Int.fract_lt_one x
  have hp := Real.pi_pos
  refine ⟨⟨by nlinarith, by nlinarith⟩, -⌊x⌋, ?_⟩
  rw [Int.fract, zsmul_eq_mul]; push_cast; ring

theorem log_z (x : ℝ) :
    Complex.log (Complex.exp (((Real.pi - 2 * Real.pi * x : ℝ) : ℂ) * Complex.I)) =
      ((Real.pi - 2 * Real.pi * Int.fract x : ℝ) : ℂ) * Complex.I := by
  rw [Complex.log, Complex.norm_exp_ofReal_mul_I, Real.log_one, Complex.arg_exp_mul_I,
    toIocMod_fract]
  simp

theorem v_spec (t : Tree) (env : Env) (ht : t.Defined env) (x : ℝ) (hx : t.eval env = x) :
    (vTree t).Defined env ∧ (vTree t).eval env =
      Complex.exp 1 - ((Real.pi - 2 * Real.pi * Int.fract x : ℝ) : ℂ) * Complex.I := by
  obtain ⟨hzd, hz⟩ := z_spec t env ht x hx
  have hz0 : (zTree t).eval env ≠ 0 := by rw [hz]; exact Complex.exp_ne_zero _
  exact ⟨⟨trivial, hzd, hz0⟩, by
    rw [show (vTree t).eval env = Complex.exp 1 - Complex.log ((zTree t).eval env) from rfl, hz,
      log_z]⟩

private theorem e_div_lt : Real.exp 1 / (2 * Real.pi) < Real.pi := by
  have h1 := Real.exp_one_lt_d9
  have h2 := Real.pi_gt_three
  rw [div_lt_iff₀ (by positivity)]
  nlinarith

private theorem e_div_pos : 0 < Real.exp 1 / (2 * Real.pi) := by
  have := Real.pi_pos; positivity

/-- `A = 1/2 + ie/2π`. -/
noncomputable def aval : ℂ := ((2⁻¹ : ℝ) : ℂ) + ((Real.exp 1 / (2 * Real.pi) : ℝ) : ℂ) * Complex.I

private theorem aval_im : aval.im = Real.exp 1 / (2 * Real.pi) := by
  simp only [aval, Complex.add_im, Complex.mul_im, Complex.ofReal_re, Complex.ofReal_im,
    Complex.I_re, Complex.I_im]; ring

private theorem e_mul_dval : Complex.exp 1 * dval =
    ((Real.exp 1 / (2 * Real.pi) : ℝ) : ℂ) * Complex.I := by
  rw [cexp_one, dval]; push_cast; ring

theorem a_spec (env : Env) : aTree.Defined env ∧ aTree.eval env = aval := by
  obtain ⟨hdd, hd⟩ := d_spec env
  have hd0 : dTree.eval env ≠ 0 := by rw [hd]; exact d_ne
  have heg : Complex.exp 1 - Complex.log (eTree.eval env) ≠ 0 := by
    rw [eTree_eval]; refine guard_of_ne (ne_ee_of_norm_lt ?_)
    rw [cexp_one, Complex.norm_real, Real.norm_eq_abs, abs_of_pos (Real.exp_pos _)]
    exact e_lt_ee
  have he0 : eTree.eval env ≠ 0 := by rw [eTree_eval]; exact Complex.exp_ne_zero _
  have hed := mulTree_defined _ _ env (eTree_defined env) hdd he0 hd0 heg
  have hev := mulTree_eval _ _ env he0 hd0 heg
  obtain ⟨hhd, hh⟩ := half env
  have hhg : Complex.exp 1 - Complex.log ((Tree.eml halfTree .one).eval env) ≠ 0 := by
    rw [exp_eval, hh]; refine guard_of_ne (ne_ee_of_norm_lt ?_)
    rw [show (2⁻¹ : ℂ) = ((2⁻¹ : ℝ) : ℂ) by push_cast; ring, ← Complex.ofReal_exp,
      Complex.norm_real, Real.norm_eq_abs, abs_of_pos (Real.exp_pos _)]
    exact Real.exp_lt_exp.mpr (by have := Real.add_one_le_exp (1 : ℝ); norm_num at this ⊢; linarith)
  have hpd := mulTree_defined (.eml halfTree .one) (.eml (mulTree eTree dTree) .one) env
    (exp_defined _ env hhd) (exp_defined _ env hed)
    (exp_ne _ env) (exp_ne _ env) hhg
  have hpv := mulTree_eval (.eml halfTree .one) (.eml (mulTree eTree dTree) .one) env
    (exp_ne _ env) (exp_ne _ env) hhg
  have hp : (mulTree (.eml halfTree .one) (.eml (mulTree eTree dTree) .one)).eval env =
      Complex.exp aval := by
    rw [hpv, exp_eval, exp_eval, hh, hev, eTree_eval, hd, ← Complex.exp_add, e_mul_dval, aval]
    push_cast; ring_nf
  have hlw : Complex.log (Complex.exp aval) = aval :=
    log_exp_of_im (by rw [aval_im]; linarith [e_div_pos, Real.pi_pos])
      (by rw [aval_im]; exact e_div_lt.le)
  refine ⟨defined_logTree _ env hpd (by rw [hp]; exact Complex.exp_ne_zero _), ?_⟩
  rw [aTree, logTree_eval _ env ⟨by rw [hp]; exact Complex.exp_ne_zero _,
    by rw [hp, hlw, aval_im]; exact e_div_lt⟩, hp, hlw]

theorem frac_spec (t : Tree) (env : Env) (ht : t.Defined env) (x : ℝ) (hx : t.eval env = x) :
    (fracTree t).Defined env ∧ (fracTree t).eval env = ((Int.fract x : ℝ) : ℂ) := by
  obtain ⟨hvd, hv⟩ := v_spec t env ht x hx
  obtain ⟨hdd, hd⟩ := d_spec env
  obtain ⟨had, ha⟩ := a_spec env
  have hd0 : dTree.eval env ≠ 0 := by rw [hd]; exact d_ne
  have hdg : Complex.exp 1 - Complex.log (dTree.eval env) ≠ 0 := by
    have hi : dval.im ≠ 0 := by rw [dval_im]; have := Real.pi_pos; positivity
    rw [hd]; exact guard_of_ne (ne_ee_of_im hi)
  rw [cexp_one] at hv
  have hv0 : (vTree t).eval env ≠ 0 := by
    rw [hv]; intro h; have := congrArg Complex.re h
    simp only [Complex.sub_re, Complex.ofReal_re, Complex.mul_re, Complex.ofReal_im,
      Complex.I_re, Complex.I_im, Complex.zero_re] at this
    have := Real.exp_pos 1; linarith
  have hdv := mulTree_eval _ _ env hd0 hv0 hdg
  have hdvd := mulTree_defined _ _ env hdd hvd hd0 hv0 hdg
  have hdv' : (mulTree dTree (vTree t)).eval env =
      ((1 / 2 - Int.fract x : ℝ) : ℂ) + ((Real.exp 1 / (2 * Real.pi) : ℝ) : ℂ) * Complex.I := by
    rw [hdv, hd, hv]
    have := Real.pi_pos
    apply Complex.ext <;>
      simp only [Complex.mul_re, Complex.mul_im, dval_re, dval_im, Complex.sub_re,
        Complex.sub_im, Complex.ofReal_re, Complex.ofReal_im, Complex.I_re, Complex.I_im,
        Complex.add_re, Complex.add_im] <;> field_simp <;> ring
  have him : ((mulTree dTree (vTree t)).eval env).im = Real.exp 1 / (2 * Real.pi) := by
    rw [hdv']
    simp only [Complex.add_im, Complex.ofReal_im, Complex.mul_im, Complex.ofReal_re,
      Complex.I_re, Complex.I_im]; ring
  have ha0 : aTree.eval env ≠ 0 := by
    rw [ha]; intro h; have := congrArg Complex.re h
    simp only [aval, Complex.add_re, Complex.ofReal_re, Complex.mul_re, Complex.ofReal_im,
      Complex.I_re, Complex.I_im, Complex.zero_re] at this
    norm_num at this
  refine ⟨⟨defined_logTree _ env had ha0, exp_defined _ env hdvd, exp_ne _ env⟩, ?_⟩
  rw [show (fracTree t).eval env = Complex.exp ((logTree aTree).eval env) -
      Complex.log ((Tree.eml (mulTree dTree (vTree t)) .one).eval env) from rfl,
    exp_logTree_eval _ env ha0, exp_eval,
    log_exp_of_im (by rw [him]; linarith [e_div_pos, Real.pi_pos]) (by rw [him]; exact e_div_lt.le),
    ha, hdv', aval]
  push_cast; ring

/-- `fract x` for **every** real `x`. -/
theorem fract_real (env : Env) (x : ℝ) (hx : env 0 = x) :
    (fracTree xTree).Defined env ∧ (fracTree xTree).eval env = ((Int.fract x : ℝ) : ℂ) :=
  frac_spec xTree env trivial x hx

/-- `⌊x⌋` for **every** real `x`. -/
theorem floor_real (env : Env) (x : ℝ) (hx : env 0 = x) :
    (floorTree xTree).Defined env ∧ (floorTree xTree).eval env = ((⌊x⌋ : ℤ) : ℂ) := by
  obtain ⟨hfd, hf⟩ := fract_real env x hx
  obtain ⟨hd, hv⟩ := subTotal_spec xTree _ env trivial hfd x _ hx hf
  refine ⟨hd, ?_⟩
  rw [floorTree, hv, ← Complex.ofReal_intCast, ← Complex.ofReal_sub, Int.self_sub_fract]

end EML.Ladder
