import EML.Arithmetic
import EML.ComplexConstants
import Mathlib.Data.Complex.ExponentialBounds

/-! Compact arithmetic gadgets found by meet-in-the-middle search over the
registry.  All of them rest on `exp_logTree_eval`: exponentiating the generated
logarithm recovers any nonzero input, even where the template itself differs
from the principal logarithm by a multiple of `2πi`.

The key gadget is `negLogTree t = eml(logTree(eml(1, t)), e^e) = -log t`.
Product, square and reciprocal are then global complex identities away from
finitely many excluded points; negation and addition need a strip condition
because they pass through `log (exp b)`. -/
namespace EML.Compact

open EML EML.Arithmetic

/-- `e^e = eml(eml(1, 1), 1)`, two operations. -/
def eeTree : Tree := .eml (.eml .one .one) .one

/-- `-log t`, seven operations plus `t`. -/
def negLogTree (t : Tree) : Tree := .eml (logTree (.eml .one t)) eeTree

/-- `1/t = exp(-log t)`, eight operations plus `t`. -/
def reciprocalTree (t : Tree) : Tree := .eml (negLogTree t) .one

/-- `a*b = exp(e - log(exp(e - log a - log b)))`, eight operations plus `a`, `b`. -/
def mulTree (a b : Tree) : Tree :=
  .eml (.eml .one (.eml (.eml (logTree (.eml .one a)) b) .one)) .one

def squareTree (t : Tree) : Tree := mulTree t t

/-- `-t = -log(exp t)`, eight operations plus `t`. -/
def negTree (t : Tree) : Tree := negLogTree (.eml t .one)

/-- `a + b = a - (-b)`, thirteen operations plus `a`, `b` when `b = 1`. -/
def addTree (a b : Tree) : Tree := differenceTree a (negTree b)

theorem eeTree_defined (env : Env) : eeTree.Defined env := by
  simp [eeTree, Tree.Defined, Tree.eval]

theorem eeTree_eval (env : Env) : eeTree.eval env = Complex.exp (Complex.exp 1) := by
  simp [eeTree, Tree.eval, EML.eml, Complex.log_one]

private theorem eml_one_defined (t : Tree) (env : Env)
    (ht : t.Defined env) (hnz : t.eval env ≠ 0) : (Tree.eml .one t).Defined env :=
  ⟨trivial, ht, hnz⟩

private theorem eml_one_eval (t : Tree) (env : Env) :
    (Tree.eml .one t).eval env = Complex.exp 1 - Complex.log (t.eval env) := rfl

theorem negLogTree_defined (t : Tree) (env : Env) (ht : t.Defined env)
    (hnz : t.eval env ≠ 0) (he : Complex.exp 1 - Complex.log (t.eval env) ≠ 0) :
    (negLogTree t).Defined env := by
  refine ⟨defined_logTree _ env (eml_one_defined t env ht hnz) he, eeTree_defined env, ?_⟩
  rw [eeTree_eval]; exact Complex.exp_ne_zero _

theorem negLogTree_eval (t : Tree) (env : Env)
    (he : Complex.exp 1 - Complex.log (t.eval env) ≠ 0) :
    (negLogTree t).eval env = -Complex.log (t.eval env) := by
  have h := exp_logTree_eval (.eml .one t) env he
  rw [eml_one_eval] at h
  rw [negLogTree, Tree.eval, EML.eml, h, eeTree_eval, log_exp_exp_one]
  ring

theorem reciprocalTree_defined (t : Tree) (env : Env) (ht : t.Defined env)
    (hnz : t.eval env ≠ 0) (he : Complex.exp 1 - Complex.log (t.eval env) ≠ 0) :
    (reciprocalTree t).Defined env :=
  ⟨negLogTree_defined t env ht hnz he, trivial, one_ne_zero⟩

theorem reciprocalTree_eval (t : Tree) (env : Env) (hnz : t.eval env ≠ 0)
    (he : Complex.exp 1 - Complex.log (t.eval env) ≠ 0) :
    (reciprocalTree t).eval env = (t.eval env)⁻¹ := by
  rw [reciprocalTree, Tree.eval, EML.eml, negLogTree_eval t env he]
  simp only [Tree.eval, Complex.log_one, sub_zero]
  rw [Complex.exp_neg, Complex.exp_log hnz]

theorem mulTree_defined (a b : Tree) (env : Env)
    (ha : a.Defined env) (hb : b.Defined env)
    (ha0 : a.eval env ≠ 0) (hb0 : b.eval env ≠ 0)
    (he : Complex.exp 1 - Complex.log (a.eval env) ≠ 0) :
    (mulTree a b).Defined env := by
  refine ⟨⟨trivial, ⟨⟨⟨defined_logTree _ env (eml_one_defined a env ha ha0) he, hb, hb0⟩,
    trivial, one_ne_zero⟩, ?_⟩⟩, trivial, one_ne_zero⟩
  simp [Tree.eval, EML.eml, Complex.log_one, Complex.exp_ne_zero]

theorem mulTree_eval (a b : Tree) (env : Env)
    (ha0 : a.eval env ≠ 0) (hb0 : b.eval env ≠ 0)
    (he : Complex.exp 1 - Complex.log (a.eval env) ≠ 0) :
    (mulTree a b).eval env = a.eval env * b.eval env := by
  have h := exp_logTree_eval (.eml .one a) env he
  rw [eml_one_eval] at h
  simp only [mulTree, Tree.eval, EML.eml, Complex.log_one, sub_zero, h]
  rw [Complex.exp_sub, Complex.exp_log (Complex.exp_ne_zero _), Complex.exp_sub,
    Complex.exp_sub, Complex.exp_log ha0, Complex.exp_log hb0]
  field_simp

theorem squareTree_eval (t : Tree) (env : Env) (hnz : t.eval env ≠ 0)
    (he : Complex.exp 1 - Complex.log (t.eval env) ≠ 0) :
    (squareTree t).eval env = t.eval env ^ 2 := by
  rw [squareTree, mulTree_eval t t env hnz hnz he, sq]

theorem negTree_eval (t : Tree) (env : Env)
    (hlo : -Real.pi < (t.eval env).im) (hhi : (t.eval env).im ≤ Real.pi)
    (he : Complex.exp 1 - t.eval env ≠ 0) :
    (negTree t).eval env = -t.eval env := by
  have hexp : (Tree.eml t .one).eval env = Complex.exp (t.eval env) := by
    simp [Tree.eval, EML.eml, Complex.log_one]
  have hlog : Complex.log (Complex.exp (t.eval env)) = t.eval env :=
    Complex.log_exp hlo hhi
  rw [negTree, negLogTree_eval _ env (by rw [hexp, hlog]; exact he), hexp, hlog]

theorem negTree_defined (t : Tree) (env : Env) (ht : t.Defined env)
    (hlo : -Real.pi < (t.eval env).im) (hhi : (t.eval env).im ≤ Real.pi)
    (he : Complex.exp 1 - t.eval env ≠ 0) :
    (negTree t).Defined env := by
  have hexp : (Tree.eml t .one).eval env = Complex.exp (t.eval env) := by
    simp [Tree.eval, EML.eml, Complex.log_one]
  refine negLogTree_defined _ env ⟨ht, trivial, one_ne_zero⟩ ?_ ?_
  · rw [hexp]; exact Complex.exp_ne_zero _
  · rw [hexp, Complex.log_exp hlo hhi]; exact he

theorem addTree_eval (a b : Tree) (env : Env) (ha0 : a.eval env ≠ 0)
    (hlo : -Real.pi < (b.eval env).im) (hhi : (b.eval env).im < Real.pi)
    (he : Complex.exp 1 - b.eval env ≠ 0) :
    (addTree a b).eval env = a.eval env + b.eval env := by
  have hn := negTree_eval b env hlo hhi.le he
  rw [addTree, differenceTree_eval_strip a _ env ha0
    (by rw [hn, Complex.neg_im]; linarith) (by rw [hn, Complex.neg_im]; linarith), hn]
  ring

/-! ## Global negation and addition

Variable work is pushed under `exp` through `mulTree`, so the only logarithm
that must be exact sees a constant.  Larger than the strip versions, but valid
off an analytic exceptional set with no strip condition. -/

def eTree : Tree := .eml .one .one

/-- `-1 = -log e`, eight operations. -/
def negOneTree : Tree := negLogTree eTree

/-- `-t = (-1) * t`, sixteen operations plus `t`. -/
def negGlobalTree (t : Tree) : Tree := mulTree negOneTree t

/-- `z + 1 = z - (-1)`. -/
def plusOneTree (z : Tree) : Tree := differenceTree z negOneTree

/-- `a + b = a * (b * a⁻¹ + 1)`, thirty-seven operations plus leaves. -/
def addGlobalTree (a b : Tree) : Tree :=
  mulTree a (plusOneTree (mulTree b (reciprocalTree a)))

theorem exp_one_ne_one : Complex.exp 1 ≠ 1 := by
  rw [← Complex.ofReal_one, ← Complex.ofReal_exp]
  exact_mod_cast (ne_of_gt (Real.one_lt_exp_iff.mpr one_pos))

theorem eTree_defined (env : Env) : eTree.Defined env := ⟨trivial, trivial, one_ne_zero⟩

theorem eTree_eval (env : Env) : eTree.eval env = Complex.exp 1 := by
  simp [eTree, Tree.eval, EML.eml, Complex.log_one]

private theorem negOne_guard (env : Env) :
    Complex.exp 1 - Complex.log (eTree.eval env) ≠ 0 := by
  rw [eTree_eval, log_exp_one, sub_ne_zero]; exact exp_one_ne_one

theorem negOneTree_defined (env : Env) : negOneTree.Defined env := by
  refine negLogTree_defined eTree env (eTree_defined env) ?_ (negOne_guard env)
  rw [eTree_eval]; exact Complex.exp_ne_zero _

theorem negOneTree_eval (env : Env) : negOneTree.eval env = -1 := by
  rw [negOneTree, negLogTree_eval eTree env (negOne_guard env), eTree_eval, log_exp_one]

private theorem negOne_ne_zero (env : Env) : negOneTree.eval env ≠ 0 := by
  rw [negOneTree_eval]; norm_num

private theorem negOne_mul_guard (env : Env) :
    Complex.exp 1 - Complex.log (negOneTree.eval env) ≠ 0 := by
  rw [negOneTree_eval, Complex.log_neg_one]
  intro h
  have him := congrArg Complex.im h
  have he : (Complex.exp (1 : ℂ)).im = 0 := by
    rw [← Complex.ofReal_one, ← Complex.ofReal_exp]; rfl
  simp [Complex.sub_im, he] at him
  exact Real.pi_ne_zero him

theorem negGlobalTree_defined (t : Tree) (env : Env) (ht : t.Defined env)
    (hnz : t.eval env ≠ 0) : (negGlobalTree t).Defined env :=
  mulTree_defined _ _ env (negOneTree_defined env) ht (negOne_ne_zero env) hnz
    (negOne_mul_guard env)

theorem negGlobalTree_eval (t : Tree) (env : Env) (hnz : t.eval env ≠ 0) :
    (negGlobalTree t).eval env = -t.eval env := by
  rw [negGlobalTree, mulTree_eval _ _ env (negOne_ne_zero env) hnz (negOne_mul_guard env),
    negOneTree_eval]
  ring

theorem plusOneTree_defined (z : Tree) (env : Env) (hz : z.Defined env)
    (hnz : z.eval env ≠ 0) : (plusOneTree z).Defined env :=
  differenceTree_defined z negOneTree env hz (negOneTree_defined env) hnz

theorem plusOneTree_eval (z : Tree) (env : Env) (hnz : z.eval env ≠ 0) :
    (plusOneTree z).eval env = z.eval env + 1 := by
  rw [plusOneTree, differenceTree_eval z negOneTree env hnz (by rw [negOneTree_eval]; simp),
    negOneTree_eval]
  ring

theorem addGlobalTree_spec (a b : Tree) (env : Env)
    (ha : a.Defined env) (hb : b.Defined env)
    (ha0 : a.eval env ≠ 0) (hb0 : b.eval env ≠ 0) (hab : a.eval env + b.eval env ≠ 0)
    (hea : Complex.exp 1 - Complex.log (a.eval env) ≠ 0)
    (heb : Complex.exp 1 - Complex.log (b.eval env) ≠ 0) :
    (addGlobalTree a b).Defined env ∧
      (addGlobalTree a b).eval env = a.eval env + b.eval env := by
  have hr := reciprocalTree_eval a env ha0 hea
  have hrd := reciprocalTree_defined a env ha ha0 hea
  have hr0 : (reciprocalTree a).eval env ≠ 0 := by rw [hr]; exact inv_ne_zero ha0
  have hm := mulTree_eval b (reciprocalTree a) env hb0 hr0 heb
  have hmd := mulTree_defined b (reciprocalTree a) env hb hrd hb0 hr0 heb
  have hm0 : (mulTree b (reciprocalTree a)).eval env ≠ 0 := by
    rw [hm, hr]; exact mul_ne_zero hb0 (inv_ne_zero ha0)
  have hp := plusOneTree_eval _ env hm0
  have hpd := plusOneTree_defined _ env hmd hm0
  have hp0 : (plusOneTree (mulTree b (reciprocalTree a))).eval env ≠ 0 := by
    rw [hp, hm, hr]
    intro h
    apply hab
    have : a.eval env * (b.eval env * (a.eval env)⁻¹ + 1) = 0 := by rw [h, mul_zero]
    rw [← this]; field_simp; ring
  refine ⟨mulTree_defined _ _ env ha hpd ha0 hp0 hea, ?_⟩
  rw [addGlobalTree, mulTree_eval _ _ env ha0 hp0 hea, hp, hm, hr]
  field_simp
  ring

/-! ## Instances on the input variables -/

def xTree : Tree := .var 0
def yTree : Tree := .var 1

/-- `x*y` in eight operations (seventeen symbols), valid for all complex
`x, y ≠ 0` with `x ≠ exp e`. -/
theorem mul_xy (env : Env) (hx : env 0 ≠ 0) (hy : env 1 ≠ 0)
    (he : Complex.exp 1 - Complex.log (env 0) ≠ 0) :
    (mulTree xTree yTree).Defined env ∧
      (mulTree xTree yTree).eval env = env 0 * env 1 :=
  ⟨mulTree_defined _ _ env trivial trivial hx hy he, mulTree_eval _ _ env hx hy he⟩

theorem square_x (env : Env) (hx : env 0 ≠ 0)
    (he : Complex.exp 1 - Complex.log (env 0) ≠ 0) :
    (squareTree xTree).Defined env ∧ (squareTree xTree).eval env = env 0 ^ 2 :=
  ⟨mulTree_defined _ _ env trivial trivial hx hx he, squareTree_eval _ env hx he⟩

theorem reciprocal_x (env : Env) (hx : env 0 ≠ 0)
    (he : Complex.exp 1 - Complex.log (env 0) ≠ 0) :
    (reciprocalTree xTree).Defined env ∧ (reciprocalTree xTree).eval env = (env 0)⁻¹ :=
  ⟨reciprocalTree_defined _ env trivial hx he, reciprocalTree_eval _ env hx he⟩

theorem neg_x (env : Env) (hlo : -Real.pi < (env 0).im) (hhi : (env 0).im ≤ Real.pi)
    (he : Complex.exp 1 - env 0 ≠ 0) :
    (negTree xTree).Defined env ∧ (negTree xTree).eval env = -env 0 :=
  ⟨negTree_defined _ env trivial hlo hhi he, negTree_eval _ env hlo hhi he⟩

/-- `x+1` in thirteen operations, valid for every complex `x ≠ 0`. -/
theorem x_plus_one (env : Env) (hx : env 0 ≠ 0) :
    (addTree xTree .one).eval env = env 0 + 1 := by
  have he : Complex.exp 1 - (Tree.one.eval env) ≠ 0 := by
    simp only [Tree.eval]
    rw [sub_ne_zero, ← Complex.exp_zero]
    intro h
    have := Complex.exp_eq_exp_iff_exists_int.mp h
    obtain ⟨n, hn⟩ := this
    have him := congrArg Complex.im hn
    have hre := congrArg Complex.re hn
    simp at hre him
  exact addTree_eval _ _ env hx (by simp [Tree.eval]; exact Real.pi_pos)
    (by simp [Tree.eval]; exact Real.pi_pos) he

/-- `-x` in sixteen operations, valid for every complex `x ≠ 0`. -/
theorem neg_x_global (env : Env) (hx : env 0 ≠ 0) :
    (negGlobalTree xTree).Defined env ∧ (negGlobalTree xTree).eval env = -env 0 :=
  ⟨negGlobalTree_defined _ env trivial hx, negGlobalTree_eval _ env hx⟩

/-- `x+y` in thirty-seven operations, valid off the analytic set
`x = 0`, `y = 0`, `x + y = 0`, `x = exp e`, `y = exp e`; no strip condition. -/
theorem add_xy_global (env : Env) (hx : env 0 ≠ 0) (hy : env 1 ≠ 0)
    (hxy : env 0 + env 1 ≠ 0)
    (hex : Complex.exp 1 - Complex.log (env 0) ≠ 0)
    (hey : Complex.exp 1 - Complex.log (env 1) ≠ 0) :
    (addGlobalTree xTree yTree).Defined env ∧
      (addGlobalTree xTree yTree).eval env = env 0 + env 1 :=
  addGlobalTree_spec _ _ env trivial trivial hx hy hxy hex hey

/-! ## Remaining Exp 6 sweep finds

Each is the cheapest global construction the Exp 6 sweep found.  For `1/e`
the sweep returned a variable-dependent tree; `invETree` is the same size and
uses no variable. -/

private theorem exp_tree_eval (t : Tree) (env : Env) :
    (Tree.eml t .one).eval env = Complex.exp (t.eval env) := by
  simp [Tree.eval, EML.eml, Complex.log_one]

private theorem exp_tree_defined (t : Tree) (env : Env) (ht : t.Defined env) :
    (Tree.eml t .one).Defined env := ⟨ht, trivial, one_ne_zero⟩

/-- `a / b = exp(e - log b) / exp(e - log a)`, eight operations plus leaves. -/
def divTree (a b : Tree) : Tree :=
  .eml (.eml (logTree (.eml .one b)) (.eml (.eml .one a) .one)) .one

theorem divTree_defined (a b : Tree) (env : Env) (ha : a.Defined env) (hb : b.Defined env)
    (ha0 : a.eval env ≠ 0) (hb0 : b.eval env ≠ 0)
    (he : Complex.exp 1 - Complex.log (b.eval env) ≠ 0) : (divTree a b).Defined env := by
  refine ⟨⟨defined_logTree _ env (eml_one_defined b env hb hb0) he,
    exp_tree_defined _ env (eml_one_defined a env ha ha0), ?_⟩, trivial, one_ne_zero⟩
  rw [exp_tree_eval]; exact Complex.exp_ne_zero _

theorem divTree_eval (a b : Tree) (env : Env) (ha0 : a.eval env ≠ 0) (hb0 : b.eval env ≠ 0)
    (he : Complex.exp 1 - Complex.log (b.eval env) ≠ 0) :
    (divTree a b).eval env = a.eval env / b.eval env := by
  have h := exp_logTree_eval (.eml .one b) env he
  rw [eml_one_eval] at h
  have hx : (Tree.eml (.eml .one a) .one).eval env =
      Complex.exp (Complex.exp 1 - Complex.log (a.eval env)) := by
    rw [exp_tree_eval, eml_one_eval]
  have hin : (Tree.eml (logTree (.eml .one b)) (.eml (.eml .one a) .one)).eval env =
      (Complex.exp 1 - Complex.log (b.eval env)) -
        Complex.log (Complex.exp (Complex.exp 1 - Complex.log (a.eval env))) := by
    rw [Tree.eval, EML.eml, h, hx]
  rw [divTree, Tree.eval, EML.eml, hin]
  simp only [Tree.eval, Complex.log_one, sub_zero]
  rw [Complex.exp_sub, Complex.exp_log (Complex.exp_ne_zero _), Complex.exp_sub,
    Complex.exp_sub, Complex.exp_log ha0, Complex.exp_log hb0]
  field_simp
  ring

/-- `exp(-t) = 1 / exp t`, nine operations plus `t`. -/
def expNegTree (t : Tree) : Tree := reciprocalTree (.eml t .one)

theorem expNegTree_defined (t : Tree) (env : Env) (ht : t.Defined env)
    (he : Complex.exp 1 - Complex.log (Complex.exp (t.eval env)) ≠ 0) :
    (expNegTree t).Defined env :=
  reciprocalTree_defined _ env (exp_tree_defined t env ht)
    (by rw [exp_tree_eval]; exact Complex.exp_ne_zero _) (by rw [exp_tree_eval]; exact he)

theorem expNegTree_eval (t : Tree) (env : Env)
    (he : Complex.exp 1 - Complex.log (Complex.exp (t.eval env)) ≠ 0) :
    (expNegTree t).eval env = Complex.exp (-t.eval env) := by
  rw [expNegTree, reciprocalTree_eval _ env (by rw [exp_tree_eval]; exact Complex.exp_ne_zero _)
    (by rw [exp_tree_eval]; exact he), exp_tree_eval, Complex.exp_neg]

/-- `1/e`, nine operations, no variable. -/
def invETree : Tree := reciprocalTree eTree

private theorem eTree_ne_zero (env : Env) : eTree.eval env ≠ 0 := by
  rw [eTree_eval]; exact Complex.exp_ne_zero _

theorem invETree_defined (env : Env) : invETree.Defined env :=
  reciprocalTree_defined _ env (eTree_defined env) (eTree_ne_zero env) (negOne_guard env)

theorem invETree_eval (env : Env) : invETree.eval env = (Complex.exp 1)⁻¹ := by
  rw [invETree, reciprocalTree_eval _ env (eTree_ne_zero env) (negOne_guard env), eTree_eval]

/-- `exp t + 1 = exp t - log(exp(-1))`, ten operations plus `t`. -/
def expPlusOneTree (t : Tree) : Tree := .eml t (.eml negOneTree .one)

theorem expPlusOneTree_defined (t : Tree) (env : Env) (ht : t.Defined env) :
    (expPlusOneTree t).Defined env :=
  ⟨ht, exp_tree_defined _ env (negOneTree_defined env),
    by rw [exp_tree_eval]; exact Complex.exp_ne_zero _⟩

theorem expPlusOneTree_eval (t : Tree) (env : Env) :
    (expPlusOneTree t).eval env = Complex.exp (t.eval env) + 1 := by
  rw [expPlusOneTree, Tree.eval, EML.eml, exp_tree_eval, negOneTree_eval,
    log_exp_of_real (by simp [RealValue])]
  ring

/-- `2 = 1 - (-1)`, thirteen operations. -/
def twoCompactTree : Tree := plusOneTree .one

theorem twoCompactTree_defined (env : Env) : twoCompactTree.Defined env :=
  plusOneTree_defined .one env trivial one_ne_zero

theorem twoCompactTree_eval (env : Env) : twoCompactTree.eval env = 2 := by
  rw [twoCompactTree, plusOneTree_eval _ env one_ne_zero]
  show (1 : ℂ) + 1 = 2
  norm_num

/-- `t - 2`, eighteen operations plus `t`. -/
def minusTwoTree (t : Tree) : Tree := differenceTree t twoCompactTree

theorem minusTwoTree_defined (t : Tree) (env : Env) (ht : t.Defined env)
    (hnz : t.eval env ≠ 0) : (minusTwoTree t).Defined env :=
  differenceTree_defined t _ env ht (twoCompactTree_defined env) hnz

theorem minusTwoTree_eval (t : Tree) (env : Env) (hnz : t.eval env ≠ 0) :
    (minusTwoTree t).eval env = t.eval env - 2 := by
  rw [minusTwoTree, differenceTree_eval t _ env hnz (by rw [twoCompactTree_eval]; simp),
    twoCompactTree_eval]

/-- `x/y` in eight operations, valid for all complex `x, y ≠ 0` with `y ≠ exp e`. -/
theorem div_xy (env : Env) (hx : env 0 ≠ 0) (hy : env 1 ≠ 0)
    (he : Complex.exp 1 - Complex.log (env 1) ≠ 0) :
    (divTree xTree yTree).Defined env ∧ (divTree xTree yTree).eval env = env 0 / env 1 :=
  ⟨divTree_defined _ _ env trivial trivial hx hy he, divTree_eval _ _ env hx hy he⟩

/-- `exp(-x)` in nine operations, valid for every complex `x ∉ e + 2πiℤ`. -/
theorem exp_neg_x (env : Env)
    (he : Complex.exp 1 - Complex.log (Complex.exp (env 0)) ≠ 0) :
    (expNegTree xTree).Defined env ∧ (expNegTree xTree).eval env = Complex.exp (-env 0) :=
  ⟨expNegTree_defined _ env trivial he, expNegTree_eval _ env he⟩

theorem inv_e (env : Env) : invETree.Defined env ∧ invETree.eval env = (Complex.exp 1)⁻¹ :=
  ⟨invETree_defined env, invETree_eval env⟩

/-- `exp(x) + 1` in ten operations, valid for every complex `x`. -/
theorem exp_x_plus_one (env : Env) :
    (expPlusOneTree xTree).Defined env ∧
      (expPlusOneTree xTree).eval env = Complex.exp (env 0) + 1 :=
  ⟨expPlusOneTree_defined _ env trivial, expPlusOneTree_eval _ env⟩

theorem two (env : Env) : twoCompactTree.Defined env ∧ twoCompactTree.eval env = 2 :=
  ⟨twoCompactTree_defined env, twoCompactTree_eval env⟩

/-- `x - 2` in eighteen operations, valid for every complex `x ≠ 0`. -/
theorem x_minus_two (env : Env) (hx : env 0 ≠ 0) :
    (minusTwoTree xTree).Defined env ∧ (minusTwoTree xTree).eval env = env 0 - 2 :=
  ⟨minusTwoTree_defined _ env trivial hx, minusTwoTree_eval _ env hx⟩

/-! ## Exp 7 spine-search records

Cheaper constructions found by the Exp 7 spine search (inverse search with an
exhaustive constant library).  `twoNineTree` replaces the thirteen-operation
`twoCompactTree`; everything built on `2` shrinks with it. -/

private theorem exp_one_im : (Complex.exp (1 : ℂ)).im = 0 := by
  rw [← Complex.ofReal_one, ← Complex.ofReal_exp]; exact Complex.ofReal_im _

private theorem eMinusOne_eval (env : Env) :
    (Tree.eml .one eTree).eval env = Complex.exp 1 - 1 := by
  rw [eml_one_eval, eTree_eval, log_exp_one]

private theorem eMinusOne_ne_zero (env : Env) : (Tree.eml .one eTree).eval env ≠ 0 := by
  rw [eMinusOne_eval, sub_ne_zero]; exact exp_one_ne_one

/-- `2 = e - log(exp(exp(log(e - 1)) - log e))`, nine operations. -/
def twoNineTree : Tree := .eml .one (.eml (.eml (logTree (.eml .one eTree)) eTree) .one)

theorem twoNineTree_defined (env : Env) : twoNineTree.Defined env := by
  refine ⟨trivial, exp_tree_defined _ env ⟨defined_logTree _ env
    (eml_one_defined _ env (eTree_defined env) (eTree_ne_zero env)) (eMinusOne_ne_zero env),
    eTree_defined env, eTree_ne_zero env⟩, ?_⟩
  rw [exp_tree_eval]; exact Complex.exp_ne_zero _

theorem twoNineTree_eval (env : Env) : twoNineTree.eval env = 2 := by
  have h := exp_logTree_eval (.eml .one eTree) env (eMinusOne_ne_zero env)
  rw [eMinusOne_eval] at h
  have hy : (Tree.eml (logTree (.eml .one eTree)) eTree).eval env = Complex.exp 1 - 2 := by
    rw [Tree.eval, EML.eml, h, eTree_eval, log_exp_one]; ring
  rw [twoNineTree, eml_one_eval, exp_tree_eval, hy,
    log_exp_of_real (by simp [RealValue, exp_one_im])]
  ring

private theorem twoNine_ne_zero (env : Env) : twoNineTree.eval env ≠ 0 := by
  rw [twoNineTree_eval]; norm_num

private theorem log_two_eq : Complex.log 2 = ((Real.log 2 : ℝ) : ℂ) := by
  have h : ((2 : ℝ) : ℂ) = 2 := by norm_num
  rw [← h]; exact (Complex.ofReal_log (by norm_num)).symm

private theorem log_two_guard : Complex.exp 1 - Complex.log 2 ≠ 0 := by
  rw [log_two_eq, ← Complex.ofReal_one, ← Complex.ofReal_exp, ← Complex.ofReal_sub,
    Complex.ofReal_ne_zero, sub_ne_zero]
  have h1 : Real.log 2 < 2 - 1 := Real.log_lt_sub_one_of_pos (by norm_num) (by norm_num)
  have h2 : 1 < Real.exp 1 := Real.one_lt_exp_iff.mpr one_pos
  exact ne_of_gt (by linarith)

private theorem twoNine_guard (env : Env) :
    Complex.exp 1 - Complex.log (twoNineTree.eval env) ≠ 0 := by
  rw [twoNineTree_eval]; exact log_two_guard

/-- `t - 1 = exp(log t) - log e`, five operations plus `t`. -/
def decTree (t : Tree) : Tree := .eml (logTree t) eTree

theorem decTree_defined (t : Tree) (env : Env) (ht : t.Defined env) (hnz : t.eval env ≠ 0) :
    (decTree t).Defined env :=
  ⟨defined_logTree t env ht hnz, eTree_defined env, eTree_ne_zero env⟩

theorem decTree_eval (t : Tree) (env : Env) (hnz : t.eval env ≠ 0) :
    (decTree t).eval env = t.eval env - 1 := by
  rw [decTree, Tree.eval, EML.eml, exp_logTree_eval t env hnz, eTree_eval, log_exp_one]

/-- `log 2`, twelve operations. -/
def lnTwoTree : Tree := logTree twoNineTree

/-- `1/2`, seventeen operations. -/
def halfTree : Tree := reciprocalTree twoNineTree

/-- `log t = -(-log t)`, exact on the whole principal branch including the
negative real axis: twenty-three operations plus `t`. -/
def lnTree (t : Tree) : Tree := mulTree negOneTree (negLogTree t)

theorem lnTree_spec (t : Tree) (env : Env) (ht : t.Defined env) (hnz : t.eval env ≠ 0)
    (h1 : Complex.log (t.eval env) ≠ 0)
    (he : Complex.exp 1 - Complex.log (t.eval env) ≠ 0) :
    (lnTree t).Defined env ∧ (lnTree t).eval env = Complex.log (t.eval env) := by
  have hn := negLogTree_eval t env he
  have hn0 : (negLogTree t).eval env ≠ 0 := by rw [hn]; exact neg_ne_zero.mpr h1
  refine ⟨mulTree_defined _ _ env (negOneTree_defined env) (negLogTree_defined t env ht hnz he)
    (negOne_ne_zero env) hn0 (negOne_mul_guard env), ?_⟩
  rw [lnTree, mulTree_eval _ _ env (negOne_ne_zero env) hn0 (negOne_mul_guard env),
    negOneTree_eval, hn]
  ring

theorem two_nine (env : Env) : twoNineTree.Defined env ∧ twoNineTree.eval env = 2 :=
  ⟨twoNineTree_defined env, twoNineTree_eval env⟩

/-- `x - 2` in ten operations, valid for every complex `x ≠ 0, 1`. -/
theorem x_minus_two_ten (env : Env) (hx : env 0 ≠ 0) (hx1 : env 0 ≠ 1) :
    (decTree (decTree xTree)).Defined env ∧ (decTree (decTree xTree)).eval env = env 0 - 2 := by
  have h1 : (decTree xTree).eval env = env 0 - 1 := decTree_eval _ env hx
  have h1z : (decTree xTree).eval env ≠ 0 := by rw [h1]; exact sub_ne_zero.mpr hx1
  refine ⟨decTree_defined _ env (decTree_defined _ env trivial hx) h1z, ?_⟩
  rw [decTree_eval _ env h1z, h1]; ring

theorem ln_two (env : Env) : lnTwoTree.Defined env ∧ lnTwoTree.eval env = Complex.log 2 := by
  have hcut : OffCut (twoNineTree.eval env) := by
    rw [twoNineTree_eval]
    refine ⟨by norm_num, ?_⟩
    rw [log_two_eq, Complex.ofReal_im]; exact Real.pi_pos
  refine ⟨defined_logTree _ env (twoNineTree_defined env) (twoNine_ne_zero env), ?_⟩
  rw [lnTwoTree, logTree_eval _ env hcut, twoNineTree_eval]

theorem half (env : Env) : halfTree.Defined env ∧ halfTree.eval env = 2⁻¹ := by
  refine ⟨reciprocalTree_defined _ env (twoNineTree_defined env) (twoNine_ne_zero env)
    (twoNine_guard env), ?_⟩
  rw [halfTree, reciprocalTree_eval _ env (twoNine_ne_zero env) (twoNine_guard env),
    twoNineTree_eval]

/-- `2x` in seventeen operations, valid for every complex `x ≠ 0`. -/
theorem two_x (env : Env) (hx : env 0 ≠ 0) :
    (mulTree twoNineTree xTree).Defined env ∧
      (mulTree twoNineTree xTree).eval env = 2 * env 0 := by
  refine ⟨mulTree_defined _ _ env (twoNineTree_defined env) trivial (twoNine_ne_zero env) hx
    (twoNine_guard env), ?_⟩
  rw [mulTree_eval twoNineTree xTree env (twoNine_ne_zero env) hx (twoNine_guard env),
    twoNineTree_eval]
  rfl

/-- `x/2` in seventeen operations, valid for every complex `x ≠ 0`. -/
theorem half_x (env : Env) (hx : env 0 ≠ 0) :
    (divTree xTree twoNineTree).Defined env ∧
      (divTree xTree twoNineTree).eval env = env 0 / 2 := by
  refine ⟨divTree_defined _ _ env trivial (twoNineTree_defined env) hx (twoNine_ne_zero env)
    (twoNine_guard env), ?_⟩
  rw [divTree_eval xTree twoNineTree env hx (twoNine_ne_zero env) (twoNine_guard env),
    twoNineTree_eval]
  rfl

/-- The principal logarithm in twenty-three operations, for every complex
`x ∉ {0, 1, exp e}` — including the negative real axis, where the
three-operation template `logTree` is off by `2πi`. -/
theorem ln_x (env : Env) (hx : env 0 ≠ 0) (h1 : Complex.log (env 0) ≠ 0)
    (he : Complex.exp 1 - Complex.log (env 0) ≠ 0) :
    (lnTree xTree).Defined env ∧ (lnTree xTree).eval env = Complex.log (env 0) :=
  lnTree_spec _ env trivial hx h1 he

/-! ## Exp 7 compositions of certified gadgets -/

/-- `t^3 = t * t^2`, sixteen operations plus three copies of `t`. -/
def cubeTree (t : Tree) : Tree := mulTree t (squareTree t)

/-- `exp(t log t)` (principal `t^t`), thirty-two operations plus `t`. -/
def powSelfTree (t : Tree) : Tree := .eml (mulTree t (lnTree t)) .one

/-- `exp(log t / 2)` (principal square root), forty-one operations plus `t`. -/
def sqrtTree (t : Tree) : Tree := .eml (divTree (lnTree t) twoNineTree) .one

/-- `x^3` in sixteen operations, valid for every complex `x ≠ 0, exp e`. -/
theorem x_cubed (env : Env) (hx : env 0 ≠ 0) (he : Complex.exp 1 - Complex.log (env 0) ≠ 0) :
    (cubeTree xTree).Defined env ∧ (cubeTree xTree).eval env = env 0 ^ 3 := by
  have hs := squareTree_eval xTree env hx he
  have hs0 : (squareTree xTree).eval env ≠ 0 := by rw [hs]; exact pow_ne_zero 2 hx
  refine ⟨mulTree_defined _ _ env trivial (mulTree_defined _ _ env trivial trivial hx hx he)
    hx hs0 he, ?_⟩
  rw [cubeTree, mulTree_eval xTree (squareTree xTree) env hx hs0 he, hs]
  show env 0 * env 0 ^ 2 = env 0 ^ 3
  ring

private theorem ln_spec_x (env : Env) (hx : env 0 ≠ 0) (h1 : Complex.log (env 0) ≠ 0)
    (he : Complex.exp 1 - Complex.log (env 0) ≠ 0) :
    (lnTree xTree).Defined env ∧ (lnTree xTree).eval env = Complex.log (env 0) :=
  lnTree_spec _ env trivial hx h1 he

/-- Principal `x^x = exp(x log x)` in thirty-two operations, for every complex
`x ∉ {0, 1, exp e}`, negative real axis included. -/
theorem x_pow_x (env : Env) (hx : env 0 ≠ 0) (h1 : Complex.log (env 0) ≠ 0)
    (he : Complex.exp 1 - Complex.log (env 0) ≠ 0) :
    (powSelfTree xTree).Defined env ∧
      (powSelfTree xTree).eval env = env 0 ^ env 0 := by
  obtain ⟨hd, hl⟩ := ln_spec_x env hx h1 he
  have hl0 : (lnTree xTree).eval env ≠ 0 := by rw [hl]; exact h1
  refine ⟨⟨mulTree_defined _ _ env trivial hd hx hl0 he, trivial, one_ne_zero⟩, ?_⟩
  rw [powSelfTree, exp_tree_eval, mulTree_eval xTree (lnTree xTree) env hx hl0 he, hl,
    Complex.cpow_def_of_ne_zero hx]
  show Complex.exp (env 0 * Complex.log (env 0)) = Complex.exp (Complex.log (env 0) * env 0)
  rw [mul_comm]

/-- Principal `sqrt x = x^(1/2)` in forty-one operations, for every complex
`x ∉ {0, 1, exp e}`, negative real axis included. -/
theorem sqrt_x (env : Env) (hx : env 0 ≠ 0) (h1 : Complex.log (env 0) ≠ 0)
    (he : Complex.exp 1 - Complex.log (env 0) ≠ 0) :
    (sqrtTree xTree).Defined env ∧
      (sqrtTree xTree).eval env = env 0 ^ (1 / 2 : ℂ) := by
  obtain ⟨hd, hl⟩ := ln_spec_x env hx h1 he
  have hl0 : (lnTree xTree).eval env ≠ 0 := by rw [hl]; exact h1
  refine ⟨⟨divTree_defined _ _ env hd (twoNineTree_defined env) hl0 (twoNine_ne_zero env)
    (twoNine_guard env), trivial, one_ne_zero⟩, ?_⟩
  rw [sqrtTree, exp_tree_eval,
    divTree_eval (lnTree xTree) twoNineTree env hl0 (twoNine_ne_zero env) (twoNine_guard env),
    hl, twoNineTree_eval, Complex.cpow_def_of_ne_zero hx]
  ring_nf

/-- Principal `log(x + 1)` in thirty-six operations, for every complex `x` with
`x ≠ 0, -1`, `log(x + 1) ≠ e`, the cut `x < -1` included. -/
theorem ln_x_plus_one (env : Env) (hx : env 0 ≠ 0) (hx1 : env 0 + 1 ≠ 0)
    (he : Complex.exp 1 - Complex.log (env 0 + 1) ≠ 0) :
    (lnTree (plusOneTree xTree)).Defined env ∧
      (lnTree (plusOneTree xTree)).eval env = Complex.log (env 0 + 1) := by
  have hp := plusOneTree_eval xTree env hx
  have hl1 : Complex.log (env 0 + 1) ≠ 0 := by
    intro h
    have := Complex.exp_log hx1
    rw [h, Complex.exp_zero] at this
    exact hx (by linear_combination -this)
  have := lnTree_spec (plusOneTree xTree) env (plusOneTree_defined _ env trivial hx)
    (by rw [hp]; exact hx1) (by rw [hp]; exact hl1) (by rw [hp]; exact he)
  rwa [hp] at this

/-! ## Real-line addition

On real inputs every logarithm of an exponential is exact, so addition needs
far fewer operations than the global `addGlobalTree`. -/

/-- `a + b = e - log(exp(e - log(exp b) - log(exp a)))`, nine operations plus
leaves; exact for real `a, b` with `b ≠ e`. -/
def addRealTree (a b : Tree) : Tree :=
  .eml .one (.eml (.eml (logTree (.eml .one (.eml b .one))) (.eml a .one)) .one)

theorem addRealTree_spec (a b : Tree) (env : Env) (ha : a.Defined env) (hb : b.Defined env)
    (har : (a.eval env).im = 0) (hbr : (b.eval env).im = 0)
    (hbe : b.eval env ≠ Complex.exp 1) :
    (addRealTree a b).Defined env ∧ (addRealTree a b).eval env = a.eval env + b.eval env := by
  have hlb : Complex.log (Complex.exp (b.eval env)) = b.eval env := log_exp_of_real hbr
  have hla : Complex.log (Complex.exp (a.eval env)) = a.eval env := log_exp_of_real har
  have hw : (Tree.eml .one (.eml b .one)).eval env = Complex.exp 1 - b.eval env := by
    rw [eml_one_eval, exp_tree_eval, hlb]
  have hw0 : (Tree.eml .one (.eml b .one)).eval env ≠ 0 := by
    rw [hw, sub_ne_zero]; exact fun h => hbe h.symm
  have h := exp_logTree_eval _ env hw0
  rw [hw] at h
  have hin : (Tree.eml (logTree (.eml .one (.eml b .one))) (.eml a .one)).eval env =
      Complex.exp 1 - b.eval env - a.eval env := by
    rw [Tree.eval, EML.eml, h, exp_tree_eval, hla]
  have hreal : RealValue (Complex.exp 1 - b.eval env - a.eval env) := by
    simp [RealValue, exp_one_im, har, hbr]
  refine ⟨⟨trivial, exp_tree_defined _ env ⟨defined_logTree _ env
      (eml_one_defined _ env (exp_tree_defined b env hb)
        (by rw [exp_tree_eval]; exact Complex.exp_ne_zero _)) hw0,
      exp_tree_defined a env ha, by rw [exp_tree_eval]; exact Complex.exp_ne_zero _⟩,
    by rw [exp_tree_eval]; exact Complex.exp_ne_zero _⟩, ?_⟩
  rw [addRealTree, eml_one_eval, exp_tree_eval, hin, log_exp_of_real hreal]
  ring

/-- `x + y` in nine operations (nineteen symbols) for all real `x, y` with
`y ≠ e`. -/
theorem add_xy_real (env : Env) (hx : (env 0).im = 0) (hy : (env 1).im = 0)
    (hye : env 1 ≠ Complex.exp 1) :
    (addRealTree xTree yTree).Defined env ∧
      (addRealTree xTree yTree).eval env = env 0 + env 1 :=
  addRealTree_spec _ _ env trivial trivial hx hy hye

/-- `x + 1` in nine operations for all real `x`. -/
theorem x_plus_one_real (env : Env) (hx : (env 0).im = 0) :
    (addRealTree xTree .one).Defined env ∧
      (addRealTree xTree .one).eval env = env 0 + 1 :=
  addRealTree_spec _ _ env trivial trivial hx (by simp [Tree.eval])
    (by show (1 : ℂ) ≠ Complex.exp 1; exact exp_one_ne_one.symm)

/-! ## Hyperbolic functions (compositions of certified gadgets)

`sinh t = (exp(2t) - 1) / (2 exp t)`, `cosh t = (exp(2t) + 1) / (2 exp t)`,
`tanh t = (exp(2t) - 1) / (exp(2t) + 1)`; `exp(2t) - 1 = eml(2t, e)` is exact. -/

private theorem twoMul_eval (t : Tree) (env : Env) (ht0 : t.eval env ≠ 0) :
    (mulTree twoNineTree t).eval env = 2 * t.eval env := by
  rw [mulTree_eval twoNineTree t env (twoNine_ne_zero env) ht0 (twoNine_guard env),
    twoNineTree_eval]

private theorem twoMul_defined (t : Tree) (env : Env) (ht : t.Defined env)
    (ht0 : t.eval env ≠ 0) : (mulTree twoNineTree t).Defined env :=
  mulTree_defined _ _ env (twoNineTree_defined env) ht (twoNine_ne_zero env) ht0
    (twoNine_guard env)

/-- `exp(2t) - 1`, nineteen operations plus `t`. -/
def expTwoMinusOneTree (t : Tree) : Tree := .eml (mulTree twoNineTree t) eTree

/-- `exp(2t) + 1`, twenty-seven operations plus `t`. -/
def expTwoPlusOneTree (t : Tree) : Tree := expPlusOneTree (mulTree twoNineTree t)

/-- `2 exp t`, eighteen operations plus `t`. -/
def twoExpTree (t : Tree) : Tree := mulTree twoNineTree (.eml t .one)

def sinhTree (t : Tree) : Tree := divTree (expTwoMinusOneTree t) (twoExpTree t)
def coshTree (t : Tree) : Tree := divTree (expTwoPlusOneTree t) (twoExpTree t)
def tanhTree (t : Tree) : Tree := divTree (expTwoMinusOneTree t) (expTwoPlusOneTree t)

private theorem em1_eval (t : Tree) (env : Env) (ht0 : t.eval env ≠ 0) :
    (expTwoMinusOneTree t).eval env = Complex.exp (2 * t.eval env) - 1 := by
  rw [expTwoMinusOneTree, Tree.eval, EML.eml, twoMul_eval t env ht0, eTree_eval, log_exp_one]

private theorem em1_defined (t : Tree) (env : Env) (ht : t.Defined env) (ht0 : t.eval env ≠ 0) :
    (expTwoMinusOneTree t).Defined env :=
  ⟨twoMul_defined t env ht ht0, eTree_defined env, eTree_ne_zero env⟩

private theorem ep1_eval (t : Tree) (env : Env) (ht0 : t.eval env ≠ 0) :
    (expTwoPlusOneTree t).eval env = Complex.exp (2 * t.eval env) + 1 := by
  rw [expTwoPlusOneTree, expPlusOneTree_eval, twoMul_eval t env ht0]

private theorem ep1_defined (t : Tree) (env : Env) (ht : t.Defined env) (ht0 : t.eval env ≠ 0) :
    (expTwoPlusOneTree t).Defined env :=
  expPlusOneTree_defined _ env (twoMul_defined t env ht ht0)

private theorem twoExp_eval (t : Tree) (env : Env) :
    (twoExpTree t).eval env = 2 * Complex.exp (t.eval env) := by
  rw [twoExpTree, twoMul_eval _ env (by rw [exp_tree_eval]; exact Complex.exp_ne_zero _),
    exp_tree_eval]

private theorem twoExp_defined (t : Tree) (env : Env) (ht : t.Defined env) :
    (twoExpTree t).Defined env :=
  twoMul_defined _ env (exp_tree_defined t env ht)
    (by rw [exp_tree_eval]; exact Complex.exp_ne_zero _)

private theorem twoExp_ne_zero (t : Tree) (env : Env) : (twoExpTree t).eval env ≠ 0 := by
  rw [twoExp_eval]; exact mul_ne_zero two_ne_zero (Complex.exp_ne_zero _)

private theorem exp_two_mul (z : ℂ) : Complex.exp (2 * z) = Complex.exp z * Complex.exp z := by
  rw [two_mul, Complex.exp_add]

theorem sinh_spec (t : Tree) (env : Env) (ht : t.Defined env) (ht0 : t.eval env ≠ 0)
    (hs : Complex.exp (2 * t.eval env) - 1 ≠ 0)
    (he : Complex.exp 1 - Complex.log (2 * Complex.exp (t.eval env)) ≠ 0) :
    (sinhTree t).Defined env ∧ (sinhTree t).eval env = Complex.sinh (t.eval env) := by
  have ha := em1_eval t env ht0
  have hb := twoExp_eval t env
  have ha0 : (expTwoMinusOneTree t).eval env ≠ 0 := by rw [ha]; exact hs
  have hbe : Complex.exp 1 - Complex.log ((twoExpTree t).eval env) ≠ 0 := by rw [hb]; exact he
  refine ⟨divTree_defined _ _ env (em1_defined t env ht ht0) (twoExp_defined t env ht) ha0
    (twoExp_ne_zero t env) hbe, ?_⟩
  rw [sinhTree, divTree_eval _ _ env ha0 (twoExp_ne_zero t env) hbe, ha, hb, Complex.sinh,
    exp_two_mul, Complex.exp_neg]
  have := Complex.exp_ne_zero (t.eval env)
  field_simp
  ring_nf
  simp

theorem cosh_spec (t : Tree) (env : Env) (ht : t.Defined env) (ht0 : t.eval env ≠ 0)
    (hc : Complex.exp (2 * t.eval env) + 1 ≠ 0)
    (he : Complex.exp 1 - Complex.log (2 * Complex.exp (t.eval env)) ≠ 0) :
    (coshTree t).Defined env ∧ (coshTree t).eval env = Complex.cosh (t.eval env) := by
  have ha := ep1_eval t env ht0
  have hb := twoExp_eval t env
  have ha0 : (expTwoPlusOneTree t).eval env ≠ 0 := by rw [ha]; exact hc
  have hbe : Complex.exp 1 - Complex.log ((twoExpTree t).eval env) ≠ 0 := by rw [hb]; exact he
  refine ⟨divTree_defined _ _ env (ep1_defined t env ht ht0) (twoExp_defined t env ht) ha0
    (twoExp_ne_zero t env) hbe, ?_⟩
  rw [coshTree, divTree_eval _ _ env ha0 (twoExp_ne_zero t env) hbe, ha, hb, Complex.cosh,
    exp_two_mul, Complex.exp_neg]
  have := Complex.exp_ne_zero (t.eval env)
  field_simp
  ring_nf
  simp

theorem tanh_spec (t : Tree) (env : Env) (ht : t.Defined env) (ht0 : t.eval env ≠ 0)
    (hs : Complex.exp (2 * t.eval env) - 1 ≠ 0) (hc : Complex.exp (2 * t.eval env) + 1 ≠ 0)
    (he : Complex.exp 1 - Complex.log (Complex.exp (2 * t.eval env) + 1) ≠ 0) :
    (tanhTree t).Defined env ∧ (tanhTree t).eval env = Complex.tanh (t.eval env) := by
  have ha := em1_eval t env ht0
  have hb := ep1_eval t env ht0
  have ha0 : (expTwoMinusOneTree t).eval env ≠ 0 := by rw [ha]; exact hs
  have hb0 : (expTwoPlusOneTree t).eval env ≠ 0 := by rw [hb]; exact hc
  have hbe : Complex.exp 1 - Complex.log ((expTwoPlusOneTree t).eval env) ≠ 0 := by
    rw [hb]; exact he
  refine ⟨divTree_defined _ _ env (em1_defined t env ht ht0) (ep1_defined t env ht ht0) ha0
    hb0 hbe, ?_⟩
  rw [tanhTree, divTree_eval _ _ env ha0 hb0 hbe, ha, hb, Complex.tanh, Complex.sinh,
    Complex.cosh, Complex.exp_neg]
  rw [exp_two_mul] at hc ⊢
  have he0 := Complex.exp_ne_zero (t.eval env)
  have hc' : Complex.exp (t.eval env) + (Complex.exp (t.eval env))⁻¹ ≠ 0 := by
    intro h
    apply hc
    have : Complex.exp (t.eval env) * (Complex.exp (t.eval env) + (Complex.exp (t.eval env))⁻¹)
        = 0 := by rw [h, mul_zero]
    rw [← this]; field_simp
  field_simp

/-- `sinh x` in forty-five operations, for complex `x ∉ iπℤ` with `log(2eˣ) ≠ e`. -/
theorem sinh_x (env : Env) (hx : env 0 ≠ 0) (hs : Complex.exp (2 * env 0) - 1 ≠ 0)
    (he : Complex.exp 1 - Complex.log (2 * Complex.exp (env 0)) ≠ 0) :
    (sinhTree xTree).Defined env ∧ (sinhTree xTree).eval env = Complex.sinh (env 0) :=
  sinh_spec _ env trivial hx hs he

/-- `cosh x` in fifty-three operations, for complex `x ≠ 0`, `cosh x ≠ 0`, `log(2eˣ) ≠ e`. -/
theorem cosh_x (env : Env) (hx : env 0 ≠ 0) (hc : Complex.exp (2 * env 0) + 1 ≠ 0)
    (he : Complex.exp 1 - Complex.log (2 * Complex.exp (env 0)) ≠ 0) :
    (coshTree xTree).Defined env ∧ (coshTree xTree).eval env = Complex.cosh (env 0) :=
  cosh_spec _ env trivial hx hc he

/-- `tanh x` in fifty-four operations. -/
theorem tanh_x (env : Env) (hx : env 0 ≠ 0) (hs : Complex.exp (2 * env 0) - 1 ≠ 0)
    (hc : Complex.exp (2 * env 0) + 1 ≠ 0)
    (he : Complex.exp 1 - Complex.log (Complex.exp (2 * env 0) + 1) ≠ 0) :
    (tanhTree xTree).Defined env ∧ (tanhTree xTree).eval env = Complex.tanh (env 0) :=
  tanh_spec _ env trivial hx hs hc he

/-! ## Exp 7 exact-minimal constants

Smallest trees found by the exhaustive constant enumeration (50-digit
re-check); Lean certifies their values, the enumeration their minimality. -/

/-- `-e^e = -log(exp(e^e))`, ten operations. -/
def negEETree : Tree := negLogTree (.eml eeTree .one)

private theorem ee_im : (Complex.exp (Complex.exp 1)).im = 0 := by
  rw [← Complex.ofReal_one, ← Complex.ofReal_exp, ← Complex.ofReal_exp]; exact Complex.ofReal_im _

private theorem negEE_guard (env : Env) :
    Complex.exp 1 - Complex.log ((Tree.eml eeTree .one).eval env) ≠ 0 := by
  rw [exp_tree_eval, eeTree_eval, log_exp_of_real (by simp [RealValue, ee_im])]
  intro h
  have h' := congrArg Complex.re h
  rw [Complex.sub_re, Complex.zero_re, sub_eq_zero, ← Complex.ofReal_one, ← Complex.ofReal_exp,
    ← Complex.ofReal_exp, Complex.ofReal_re, Complex.ofReal_re] at h'
  have : Real.exp 1 < Real.exp (Real.exp 1) :=
    Real.exp_lt_exp.mpr (by linarith [Real.add_one_le_exp (1 : ℝ)])
  linarith

theorem negEETree_defined (env : Env) : negEETree.Defined env :=
  negLogTree_defined _ env (exp_tree_defined _ env (eeTree_defined env))
    (by rw [exp_tree_eval]; exact Complex.exp_ne_zero _) (negEE_guard env)

theorem negEETree_eval (env : Env) : negEETree.eval env = -Complex.exp (Complex.exp 1) := by
  rw [negEETree, negLogTree_eval _ env (negEE_guard env), exp_tree_eval, eeTree_eval,
    log_exp_of_real (by simp [RealValue, ee_im])]

/-- `-log 2 = e - log(e^e - log(exp(-e^e)))`, fourteen operations. -/
def negLnTwoTree : Tree := .eml .one (.eml eTree (.eml negEETree .one))

private theorem twoEE_eval (env : Env) :
    (Tree.eml eTree (.eml negEETree .one)).eval env = 2 * Complex.exp (Complex.exp 1) := by
  rw [Tree.eval, EML.eml, eTree_eval, exp_tree_eval, negEETree_eval,
    log_exp_of_real (by simp [RealValue, ee_im])]
  ring

private theorem log_twoEE :
    Complex.log (2 * Complex.exp (Complex.exp 1)) = Complex.log 2 + Complex.exp 1 := by
  have hpos : (0 : ℝ) < 2 * Real.exp (Real.exp 1) := by positivity
  have hc : (2 : ℂ) * Complex.exp (Complex.exp 1) = ((2 * Real.exp (Real.exp 1) : ℝ) : ℂ) := by
    push_cast; rw [← Complex.ofReal_one, ← Complex.ofReal_exp, ← Complex.ofReal_exp]
  rw [hc, ← Complex.ofReal_log hpos.le, Real.log_mul (by norm_num) (Real.exp_pos _).ne',
    Real.log_exp, log_two_eq]
  push_cast
  rw [← Complex.ofReal_one, ← Complex.ofReal_exp]

theorem negLnTwoTree_defined (env : Env) : negLnTwoTree.Defined env := by
  refine ⟨trivial, ⟨eTree_defined env, exp_tree_defined _ env (negEETree_defined env),
    by rw [exp_tree_eval]; exact Complex.exp_ne_zero _⟩, ?_⟩
  rw [twoEE_eval]; exact mul_ne_zero two_ne_zero (Complex.exp_ne_zero _)

theorem negLnTwoTree_eval (env : Env) : negLnTwoTree.eval env = -Complex.log 2 := by
  rw [negLnTwoTree, eml_one_eval, twoEE_eval, log_twoEE]; ring

/-- `1/2 = exp(-log 2)`, fifteen operations (exact minimum by enumeration). -/
def halfFifteenTree : Tree := .eml negLnTwoTree .one

theorem half_fifteen (env : Env) :
    halfFifteenTree.Defined env ∧ halfFifteenTree.eval env = 2⁻¹ := by
  refine ⟨exp_tree_defined _ env (negLnTwoTree_defined env), ?_⟩
  rw [halfFifteenTree, exp_tree_eval, negLnTwoTree_eval, Complex.exp_neg,
    Complex.exp_log two_ne_zero]

theorem neg_ln_two (env : Env) :
    negLnTwoTree.Defined env ∧ negLnTwoTree.eval env = -Complex.log 2 :=
  ⟨negLnTwoTree_defined env, negLnTwoTree_eval env⟩

/-- `e - k`: `e - 1 = eml(1, e)`, then `k - 1` applications of `decTree`. -/
def eMinusTree : Nat → Tree
  | 0 => eTree
  | 1 => .eml .one eTree
  | k + 2 => decTree (eMinusTree (k + 1))

private theorem e_ne_nat (k : Nat) : Complex.exp 1 - (k : ℂ) ≠ 0 := by
  rw [← Complex.ofReal_one, ← Complex.ofReal_exp, ← Complex.ofReal_natCast, ← Complex.ofReal_sub,
    Complex.ofReal_ne_zero, sub_ne_zero]
  have h1 := Real.exp_one_gt_d9
  have h2 := Real.exp_one_lt_d9
  intro h
  rcases Nat.lt_or_ge k 3 with hk | hk
  · interval_cases k <;> simp at h <;> linarith
  · have : (3 : ℝ) ≤ k := by exact_mod_cast hk
    linarith

theorem eMinusTree_spec (k : Nat) (env : Env) :
    (eMinusTree k).Defined env ∧ (eMinusTree k).eval env = Complex.exp 1 - k := by
  induction k using Nat.strong_induction_on with
  | _ k ih =>
    match k, ih with
    | 0, _ => exact ⟨eTree_defined env, by rw [eMinusTree, eTree_eval]; simp⟩
    | 1, _ => exact ⟨eml_one_defined _ env (eTree_defined env) (eTree_ne_zero env),
        by rw [eMinusTree, eMinusOne_eval]; simp⟩
    | k + 2, ih =>
      obtain ⟨hd, hv⟩ := ih (k + 1) (by omega)
      have h0 : (eMinusTree (k + 1)).eval env ≠ 0 := by rw [hv]; exact e_ne_nat (k + 1)
      refine ⟨decTree_defined _ env hd h0, ?_⟩
      rw [eMinusTree, decTree_eval _ env h0, hv]; push_cast; ring

/-- The natural number `k = e - log(exp(e - k))`, `5k - 1` operations for `k ≥ 1`. -/
def natTree (k : Nat) : Tree := .eml .one (.eml (eMinusTree k) .one)

theorem natTree_spec (k : Nat) (env : Env) :
    (natTree k).Defined env ∧ (natTree k).eval env = k := by
  obtain ⟨hd, hv⟩ := eMinusTree_spec k env
  refine ⟨⟨trivial, exp_tree_defined _ env hd, by rw [exp_tree_eval]; exact Complex.exp_ne_zero _⟩, ?_⟩
  rw [natTree, eml_one_eval, exp_tree_eval, hv,
    log_exp_of_real (by simp [RealValue, exp_one_im])]
  ring

/-- `3` in fourteen and `4` in nineteen operations (both exact minima by enumeration). -/
theorem three_fourteen (env : Env) : (natTree 3).Defined env ∧ (natTree 3).eval env = 3 := by
  simpa using natTree_spec 3 env

theorem four_nineteen (env : Env) : (natTree 4).Defined env ∧ (natTree 4).eval env = 4 := by
  simpa using natTree_spec 4 env

/-- `-k = exp(log(e - k)) - log(e^e)`, `5k + 3` operations (`k ≥ 1`); minimal
for `k = 1, 2` by enumeration. -/
def negNatTree (k : Nat) : Tree := .eml (logTree (eMinusTree k)) eeTree

theorem negNatTree_spec (k : Nat) (env : Env) :
    (negNatTree k).Defined env ∧ (negNatTree k).eval env = -(k : ℂ) := by
  obtain ⟨hd, hv⟩ := eMinusTree_spec k env
  have h0 : (eMinusTree k).eval env ≠ 0 := by rw [hv]; exact e_ne_nat k
  refine ⟨⟨defined_logTree _ env hd h0, eeTree_defined env,
    by rw [eeTree_eval]; exact Complex.exp_ne_zero _⟩, ?_⟩
  rw [negNatTree, Tree.eval, EML.eml, exp_logTree_eval _ env h0, hv, eeTree_eval,
    log_exp_exp_one]
  ring

/-- `t + k = t - (-k)`, `5k + 8` operations plus `t`. -/
def plusNatTree (t : Tree) (k : Nat) : Tree := differenceTree t (negNatTree k)

theorem plusNatTree_spec (t : Tree) (k : Nat) (env : Env) (ht : t.Defined env)
    (hnz : t.eval env ≠ 0) :
    (plusNatTree t k).Defined env ∧ (plusNatTree t k).eval env = t.eval env + k := by
  obtain ⟨hd, hv⟩ := negNatTree_spec k env
  refine ⟨differenceTree_defined t _ env ht hd hnz, ?_⟩
  rw [plusNatTree, differenceTree_eval t _ env hnz (by rw [hv]; simp), hv]
  ring

/-- `x + 2` in eighteen operations, valid for every complex `x ≠ 0`. -/
theorem x_plus_two (env : Env) (hx : env 0 ≠ 0) :
    (plusNatTree xTree 2).Defined env ∧ (plusNatTree xTree 2).eval env = env 0 + 2 := by
  simpa using plusNatTree_spec xTree 2 env trivial hx

/-! ## Powers from repeated logarithms (found by the Exp 7 exhaustive search)

`p ↦ eml(log p, t) = p - log t` turns `e - log t` into `e - n log t`, and
`exp(e - log(exp(e - n log t))) = t^n` because the outer `exp` absorbs the
branch of the inner `log`.  `t^n` costs `4n` operations. -/

/-- `e - (k + 1) log t`. -/
def eMinusLogsTree (t : Tree) : Nat → Tree
  | 0 => .eml .one t
  | k + 1 => .eml (logTree (eMinusLogsTree t k)) t

theorem eMinusLogsTree_spec (t : Tree) (env : Env) (ht : t.Defined env)
    (hnz : t.eval env ≠ 0) : ∀ k : Nat,
    (∀ j < k, Complex.exp 1 - ((j : ℂ) + 1) * Complex.log (t.eval env) ≠ 0) →
    (eMinusLogsTree t k).Defined env ∧
      (eMinusLogsTree t k).eval env = Complex.exp 1 - ((k : ℂ) + 1) * Complex.log (t.eval env)
  | 0, _ => ⟨eml_one_defined t env ht hnz, by rw [eMinusLogsTree, eml_one_eval]; ring⟩
  | k + 1, h => by
    obtain ⟨hd, hv⟩ := eMinusLogsTree_spec t env ht hnz k (fun j hj => h j (by omega))
    have h0 : (eMinusLogsTree t k).eval env ≠ 0 := by rw [hv]; exact h k (by omega)
    refine ⟨⟨defined_logTree _ env hd h0, ht, hnz⟩, ?_⟩
    rw [eMinusLogsTree, Tree.eval, EML.eml, exp_logTree_eval _ env h0, hv]
    push_cast; ring

/-- `t^(k + 1)` in `4(k + 1)` operations plus copies of `t`. -/
def powTree (t : Tree) (k : Nat) : Tree :=
  .eml (.eml .one (.eml (eMinusLogsTree t k) .one)) .one

theorem powTree_spec (t : Tree) (env : Env) (ht : t.Defined env) (hnz : t.eval env ≠ 0)
    (k : Nat) (h : ∀ j < k, Complex.exp 1 - ((j : ℂ) + 1) * Complex.log (t.eval env) ≠ 0) :
    (powTree t k).Defined env ∧ (powTree t k).eval env = t.eval env ^ (k + 1) := by
  obtain ⟨hd, hv⟩ := eMinusLogsTree_spec t env ht hnz k h
  refine ⟨⟨⟨trivial, exp_tree_defined _ env hd,
    by rw [exp_tree_eval]; exact Complex.exp_ne_zero _⟩, trivial, one_ne_zero⟩, ?_⟩
  rw [powTree, exp_tree_eval, eml_one_eval, exp_tree_eval, hv, Complex.exp_sub,
    Complex.exp_log (Complex.exp_ne_zero _), Complex.exp_sub,
    show ((k : ℂ) + 1) * Complex.log (t.eval env) =
      ((k + 1 : ℕ) : ℂ) * Complex.log (t.eval env) by push_cast; ring,
    Complex.exp_nat_mul, Complex.exp_log hnz]
  have := pow_ne_zero (k + 1) hnz
  have := Complex.exp_ne_zero (Complex.exp 1)
  field_simp

/-- `x^3` in twelve operations, valid for every complex `x ≠ 0` with
`log x ≠ e` and `2 log x ≠ e`. -/
theorem x_cubed_twelve (env : Env) (hx : env 0 ≠ 0)
    (h1 : Complex.exp 1 - Complex.log (env 0) ≠ 0)
    (h2 : Complex.exp 1 - 2 * Complex.log (env 0) ≠ 0) :
    (powTree xTree 2).Defined env ∧ (powTree xTree 2).eval env = env 0 ^ 3 := by
  have := powTree_spec xTree env trivial hx 2 (by
    intro j hj
    interval_cases j
    · simpa using h1
    · norm_num; exact h2)
  simpa using this

#print axioms neg_x_global
#print axioms add_xy_global
#print axioms mul_xy
#print axioms square_x
#print axioms reciprocal_x
#print axioms neg_x
#print axioms x_plus_one
#print axioms div_xy
#print axioms exp_neg_x
#print axioms inv_e
#print axioms exp_x_plus_one
#print axioms two
#print axioms x_minus_two
#print axioms two_nine
#print axioms x_minus_two_ten
#print axioms ln_two
#print axioms half
#print axioms two_x
#print axioms half_x
#print axioms ln_x
#print axioms x_cubed
#print axioms x_pow_x
#print axioms sqrt_x
#print axioms ln_x_plus_one
#print axioms add_xy_real
#print axioms x_plus_one_real
#print axioms sinh_x
#print axioms cosh_x
#print axioms tanh_x
#print axioms neg_ln_two
#print axioms half_fifteen
#print axioms natTree_spec
#print axioms three_fourteen
#print axioms four_nineteen
#print axioms negNatTree_spec
#print axioms plusNatTree_spec
#print axioms x_plus_two
#print axioms powTree_spec
#print axioms x_cubed_twelve
/-! ## `i` and `π` from `L(-1) = -πi`

`w = L(-1)` is `-πi` in eleven operations.  Dividing by `2` or `-2` and
exponentiating gives `-i` (29) and `i` (33); `π = w / (-i)` (48).  The
October `iTree` and `piTree` (`EML.ComplexConstants`) use 75 and 126. -/

private theorem logTree_eval_congr (a b : Tree) (env : Env) (h : a.eval env = b.eval env) :
    (logTree a).eval env = (logTree b).eval env := by
  simp only [logTree, Tree.eval, h]

/-- `-πi = L(-1)`, eleven operations. -/
def negPiITree : Tree := logTree negOneTree

theorem negPiITree_defined (env : Env) : negPiITree.Defined env :=
  defined_logTree _ env (negOneTree_defined env) (by rw [negOneTree_eval]; norm_num)

theorem negPiITree_eval (env : Env) : negPiITree.eval env = -Real.pi * Complex.I := by
  rw [negPiITree, logTree_eval_congr negOneTree minusOneTree env
    (by rw [negOneTree_eval, minusOneTree_eval])]
  exact EML.ComplexConstants.wTree_eval env

private theorem negPiI_ne_zero (env : Env) : negPiITree.eval env ≠ 0 := by
  rw [negPiITree_eval]
  exact mul_ne_zero (neg_ne_zero.mpr (Complex.ofReal_ne_zero.mpr Real.pi_pos.ne'))
    Complex.I_ne_zero

/-- `-i = exp(-πi / 2)`, twenty-nine operations. -/
def negITree : Tree := .eml (divTree negPiITree twoNineTree) .one

theorem negITree_defined (env : Env) : negITree.Defined env :=
  exp_tree_defined _ env (divTree_defined _ _ env (negPiITree_defined env)
    (twoNineTree_defined env) (negPiI_ne_zero env) (twoNine_ne_zero env) (twoNine_guard env))

theorem negITree_eval (env : Env) : negITree.eval env = -Complex.I := by
  rw [negITree, exp_tree_eval, divTree_eval _ _ env (negPiI_ne_zero env) (twoNine_ne_zero env)
    (twoNine_guard env), negPiITree_eval, twoNineTree_eval]
  rw [show -(Real.pi : ℂ) * Complex.I / 2 = -((Real.pi : ℂ) / 2) * Complex.I by ring]
  simpa [neg_div] using Complex.exp_neg_pi_div_two_mul_I

private theorem negI_ne_zero (env : Env) : negITree.eval env ≠ 0 := by
  rw [negITree_eval]; exact neg_ne_zero.mpr Complex.I_ne_zero

private theorem negTwo_eval (env : Env) : (negNatTree 2).eval env = -2 := by
  rw [(negNatTree_spec 2 env).2]; norm_num

private theorem negTwo_guard (env : Env) :
    Complex.exp 1 - Complex.log ((negNatTree 2).eval env) ≠ 0 := by
  rw [negTwo_eval]
  intro h
  have him := congrArg Complex.im h
  have harg : Complex.arg (-2 : ℂ) = Real.pi := by
    simpa using Complex.arg_ofReal_of_neg (show (-2 : ℝ) < 0 by norm_num)
  rw [Complex.sub_im, exp_one_im, Complex.log_im, harg] at him
  simp [Real.pi_ne_zero] at him

/-- `i = exp(-πi / -2)`, thirty-three operations. -/
def iCompactTree : Tree := .eml (divTree negPiITree (negNatTree 2)) .one

theorem i_thirty_three (env : Env) :
    iCompactTree.Defined env ∧ iCompactTree.eval env = Complex.I := by
  have h2 : (negNatTree 2).eval env ≠ 0 := by rw [negTwo_eval]; norm_num
  refine ⟨exp_tree_defined _ env (divTree_defined _ _ env (negPiITree_defined env)
    (negNatTree_spec 2 env).1 (negPiI_ne_zero env) h2 (negTwo_guard env)), ?_⟩
  rw [iCompactTree, exp_tree_eval, divTree_eval _ _ env (negPiI_ne_zero env) h2
    (negTwo_guard env), negPiITree_eval, negTwo_eval]
  rw [show -(Real.pi : ℂ) * Complex.I / -2 = (Real.pi : ℂ) / 2 * Complex.I by ring]
  exact Complex.exp_pi_div_two_mul_I

theorem neg_i_twenty_nine (env : Env) :
    negITree.Defined env ∧ negITree.eval env = -Complex.I :=
  ⟨negITree_defined env, negITree_eval env⟩

private theorem negI_guard (env : Env) :
    Complex.exp 1 - Complex.log (negITree.eval env) ≠ 0 := by
  rw [negITree_eval, Complex.log_neg_I]
  intro h
  have him := congrArg Complex.im h
  rw [Complex.sub_im, exp_one_im] at him
  simp [Real.pi_ne_zero] at him

/-- `π = -πi / -i`, forty-eight operations. -/
def piCompactTree : Tree := divTree negPiITree negITree

theorem pi_forty_eight (env : Env) :
    piCompactTree.Defined env ∧ piCompactTree.eval env = (Real.pi : ℂ) := by
  refine ⟨divTree_defined _ _ env (negPiITree_defined env) (negITree_defined env)
    (negPiI_ne_zero env) (negI_ne_zero env) (negI_guard env), ?_⟩
  rw [piCompactTree, divTree_eval _ _ env (negPiI_ne_zero env) (negI_ne_zero env)
    (negI_guard env), negPiITree_eval, negITree_eval]
  field_simp

#print axioms neg_i_twenty_nine
#print axioms i_thirty_three
#print axioms pi_forty_eight
end EML.Compact
