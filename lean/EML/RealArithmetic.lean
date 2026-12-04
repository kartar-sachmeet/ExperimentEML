import EML.Arithmetic

/-! Global, zero-safe real arithmetic templates.  Their guards are supplied
by positive exponential intermediates, so the input values may be zero. -/
namespace EML.RealArithmetic

open EML EML.Arithmetic

def expTree (t : Tree) : Tree := .eml t .one

def negateRealTree (v : Tree) : Tree :=
  subtractTree (subtractTree (expTree v) v) (expTree v)

def addRealTree (u v : Tree) : Tree :=
  subtractTree (expTree u) (subtractTree (subtractTree (expTree u) u) v)

def subtractRealTree (u v : Tree) : Tree := addRealTree u (negateRealTree v)

def multiplyPositiveTree (p q : Tree) : Tree :=
  expTree (addRealTree (logTree p) (logTree q))

def multiplyRealTree (u v : Tree) : Tree :=
  let pu := expTree u
  let qu := subtractTree pu u
  let pv := expTree v
  let qv := subtractTree pv v
  addRealTree
    (subtractRealTree (subtractRealTree (multiplyPositiveTree pu pv)
      (multiplyPositiveTree pu qv)) (multiplyPositiveTree qu pv))
    (multiplyPositiveTree qu qv)

def reciprocalPositiveTree (q : Tree) : Tree :=
  expTree (negateRealTree (logTree q))

def dividePositiveTree (p q : Tree) : Tree :=
  multiplyPositiveTree p (reciprocalPositiveTree q)

theorem expTree_defined (t : Tree) (env : Env) (ht : t.Defined env) :
    (expTree t).Defined env := by
  change t.Defined env ∧ True ∧ (Tree.one.eval env) ≠ 0
  exact ⟨ht, trivial, by simp [Tree.eval]⟩

theorem expTree_eval (t : Tree) (env : Env) :
    (expTree t).eval env = Complex.exp (t.eval env) := by
  simp [expTree, Tree.eval, EML.eml, Tree.one]

/-- Reusable subtraction facts for real-valued trees. -/
theorem subtractTree_defined_of_real (a b : Tree) (env : Env)
    (ha : a.Defined env) (hb : b.Defined env) (haNe : a.eval env ≠ 0) :
    (subtractTree a b).Defined env :=
  differenceTree_defined a b env ha hb haNe

theorem subtractTree_eval_of_real (a b : Tree) (env : Env)
    (haNe : a.eval env ≠ 0) (hbReal : (b.eval env).im = 0) :
    (subtractTree a b).eval env = a.eval env - b.eval env :=
  differenceTree_eval a b env haNe hbReal

private theorem expTree_real (t : Tree) (env : Env) (r : ℝ)
    (ht : t.Defined env) (he : t.eval env = (r : ℂ)) :
    (expTree t).Defined env ∧ (expTree t).eval env = (Real.exp r : ℂ) := by
  refine ⟨expTree_defined t env ht, ?_⟩
  rw [expTree_eval, he, ← Complex.ofReal_exp]

private theorem difference_real (a b : Tree) (env : Env) (x y : ℝ)
    (ha : a.Defined env) (hb : b.Defined env)
    (haEval : a.eval env = (x : ℂ)) (hbEval : b.eval env = (y : ℂ))
    (haNe : a.eval env ≠ 0) :
    (subtractTree a b).Defined env ∧
      (subtractTree a b).eval env = ((x - y : ℝ) : ℂ) := by
  have hd := subtractTree_defined_of_real a b env ha hb haNe
  have he := subtractTree_eval_of_real a b env haNe (by rw [hbEval]; simp)
  refine ⟨hd, ?_⟩
  rw [he, haEval, hbEval, ← Complex.ofReal_sub]

private theorem exp_arg_minus_self (t : Tree) (env : Env) (r : ℝ)
    (ht : t.Defined env) (he : t.eval env = (r : ℂ)) :
    (subtractTree (expTree t) t).Defined env ∧
      (subtractTree (expTree t) t).eval env = ((Real.exp r - r : ℝ) : ℂ) ∧
      0 < Real.exp r - r := by
  have hexp := expTree_real t env r ht he
  have hpos : 0 < Real.exp r - r := by
    have h := Real.add_one_le_exp r
    linarith
  have hne : (expTree t).eval env ≠ 0 := by
    rw [hexp.2]
    exact Complex.ofReal_ne_zero.mpr (ne_of_gt (Real.exp_pos r))
  have hd := difference_real (expTree t) t env (Real.exp r) r
    hexp.1 ht hexp.2 he hne
  exact ⟨hd.1, hd.2, hpos⟩

theorem negateRealTree_defined (v : Tree) (env : Env) (r : ℝ)
    (hv : v.Defined env) (he : v.eval env = (r : ℂ)) :
    (negateRealTree v).Defined env := by
  have hpos := exp_arg_minus_self v env r hv he
  have hexp := expTree_real v env r hv he
  have houter := difference_real (subtractTree (expTree v) v) (expTree v)
    env (Real.exp r - r) (Real.exp r) hpos.1 hexp.1 hpos.2.1 hexp.2
    (by rw [hpos.2.1]; exact Complex.ofReal_ne_zero.mpr (ne_of_gt hpos.2.2))
  exact houter.1

theorem negateRealTree_eval (v : Tree) (env : Env) (r : ℝ)
    (hv : v.Defined env) (he : v.eval env = (r : ℂ)) :
    (negateRealTree v).eval env = ((-r : ℝ) : ℂ) := by
  have hpos := exp_arg_minus_self v env r hv he
  have hexp := expTree_real v env r hv he
  have hne : ((Real.exp r - r : ℝ) : ℂ) ≠ 0 :=
    Complex.ofReal_ne_zero.mpr (ne_of_gt hpos.2.2)
  have houter := difference_real (subtractTree (expTree v) v) (expTree v)
    env (Real.exp r - r) (Real.exp r) hpos.1 hexp.1 hpos.2.1 hexp.2
    (by rw [hpos.2.1]; exact hne)
  rw [negateRealTree, houter.2]
  congr 1
  ring

private theorem add_parts (u v : Tree) (env : Env) (x y : ℝ)
    (hu : u.Defined env) (hv : v.Defined env)
    (heu : u.eval env = (x : ℂ)) (hev : v.eval env = (y : ℂ)) :
    (addRealTree u v).Defined env ∧
      (addRealTree u v).eval env = ((x + y : ℝ) : ℂ) := by
  have hexp := expTree_real u env x hu heu
  have hpos := exp_arg_minus_self u env x hu heu
  have hposNe : (subtractTree (expTree u) u).eval env ≠ 0 := by
    rw [hpos.2.1]
    exact Complex.ofReal_ne_zero.mpr (ne_of_gt hpos.2.2)
  have hinner := difference_real (subtractTree (expTree u) u) v env
    (Real.exp x - x) y hpos.1 hv hpos.2.1 hev hposNe
  have houterNe : (expTree u).eval env ≠ 0 := by
    rw [hexp.2]
    exact Complex.ofReal_ne_zero.mpr (ne_of_gt (Real.exp_pos x))
  have houter := difference_real (expTree u)
    (subtractTree (subtractTree (expTree u) u) v) env
    (Real.exp x) (Real.exp x - x - y) hexp.1 hinner.1 hexp.2 hinner.2 houterNe
  refine ⟨by simpa [addRealTree] using houter.1, ?_⟩
  rw [addRealTree, houter.2]
  congr 1
  ring

theorem addRealTree_defined (u v : Tree) (env : Env) (x y : ℝ)
    (hu : u.Defined env) (hv : v.Defined env)
    (heu : u.eval env = (x : ℂ)) (hev : v.eval env = (y : ℂ)) :
    (addRealTree u v).Defined env :=
  (add_parts u v env x y hu hv heu hev).1

theorem addRealTree_eval (u v : Tree) (env : Env) (x y : ℝ)
    (hu : u.Defined env) (hv : v.Defined env)
    (heu : u.eval env = (x : ℂ)) (hev : v.eval env = (y : ℂ)) :
    (addRealTree u v).eval env = ((x + y : ℝ) : ℂ) :=
  (add_parts u v env x y hu hv heu hev).2

private theorem logTree_positive_real (p : Tree) (env : Env) (r : ℝ)
    (hp : p.Defined env) (he : p.eval env = (r : ℂ)) (hr : 0 < r) :
    (logTree p).Defined env ∧ (logTree p).eval env = ((Real.log r : ℝ) : ℂ) := by
  have hpositive : PositiveReal (p.eval env) := by
    rw [he]
    exact ⟨by simp, by simpa using hr⟩
  have hcut := offCut_of_positiveReal hpositive
  have hdefined := defined_logTree p env hp hcut.1
  have heval := logTree_eval p env hcut
  rw [he, ← Complex.ofReal_log (le_of_lt hr)] at heval
  exact ⟨hdefined, heval⟩

/-- The generated logarithm of a positive real tree is defined and evaluates
to the ordinary real logarithm. -/
theorem logTree_positiveReal_parts (p : Tree) (env : Env) (r : ℝ)
    (hp : p.Defined env) (he : p.eval env = (r : ℂ)) (hr : 0 < r) :
    (logTree p).Defined env ∧ (logTree p).eval env = ((Real.log r : ℝ) : ℂ) :=
  logTree_positive_real p env r hp he hr

private theorem positiveProduct_parts (p q : Tree) (env : Env) (r s : ℝ)
    (hp : p.Defined env) (hq : q.Defined env)
    (hep : p.eval env = (r : ℂ)) (heq : q.eval env = (s : ℂ))
    (hr : 0 < r) (hs : 0 < s) :
    (multiplyPositiveTree p q).Defined env ∧
      (multiplyPositiveTree p q).eval env = ((r * s : ℝ) : ℂ) := by
  have hlp := logTree_positive_real p env r hp hep hr
  have hlq := logTree_positive_real q env s hq heq hs
  have hadd := add_parts (logTree p) (logTree q) env (Real.log r) (Real.log s)
    hlp.1 hlq.1 hlp.2 hlq.2
  have hexp := expTree_real (addRealTree (logTree p) (logTree q)) env
    (Real.log r + Real.log s) hadd.1 hadd.2
  refine ⟨by simpa [multiplyPositiveTree] using hexp.1, ?_⟩
  rw [multiplyPositiveTree, hexp.2, Real.exp_add,
    Real.exp_log hr, Real.exp_log hs]

theorem multiplyPositiveTree_defined (p q : Tree) (env : Env) (r s : ℝ)
    (hp : p.Defined env) (hq : q.Defined env)
    (hep : p.eval env = (r : ℂ)) (heq : q.eval env = (s : ℂ))
    (hr : 0 < r) (hs : 0 < s) :
    (multiplyPositiveTree p q).Defined env :=
  (positiveProduct_parts p q env r s hp hq hep heq hr hs).1

theorem multiplyPositiveTree_eval (p q : Tree) (env : Env) (r s : ℝ)
    (hp : p.Defined env) (hq : q.Defined env)
    (hep : p.eval env = (r : ℂ)) (heq : q.eval env = (s : ℂ))
    (hr : 0 < r) (hs : 0 < s) :
    (multiplyPositiveTree p q).eval env = ((r * s : ℝ) : ℂ) :=
  (positiveProduct_parts p q env r s hp hq hep heq hr hs).2

private theorem subtract_parts (u v : Tree) (env : Env) (x y : ℝ)
    (hu : u.Defined env) (hv : v.Defined env)
    (heu : u.eval env = (x : ℂ)) (hev : v.eval env = (y : ℂ)) :
    (subtractRealTree u v).Defined env ∧
      (subtractRealTree u v).eval env = ((x - y : ℝ) : ℂ) := by
  have hnegd := negateRealTree_defined v env y hv hev
  have hnege := negateRealTree_eval v env y hv hev
  have hadd := add_parts u (negateRealTree v) env x (-y) hu hnegd heu hnege
  refine ⟨by simpa [subtractRealTree] using hadd.1, ?_⟩
  rw [subtractRealTree, hadd.2]
  congr 1

theorem subtractRealTree_defined (u v : Tree) (env : Env) (x y : ℝ)
    (hu : u.Defined env) (hv : v.Defined env)
    (heu : u.eval env = (x : ℂ)) (hev : v.eval env = (y : ℂ)) :
    (subtractRealTree u v).Defined env :=
  (subtract_parts u v env x y hu hv heu hev).1

theorem subtractRealTree_eval (u v : Tree) (env : Env) (x y : ℝ)
    (hu : u.Defined env) (hv : v.Defined env)
    (heu : u.eval env = (x : ℂ)) (hev : v.eval env = (y : ℂ)) :
    (subtractRealTree u v).eval env = ((x - y : ℝ) : ℂ) :=
  (subtract_parts u v env x y hu hv heu hev).2

private theorem multiplyReal_parts (u v : Tree) (env : Env) (x y : ℝ)
    (hu : u.Defined env) (hv : v.Defined env)
    (heu : u.eval env = (x : ℂ)) (hev : v.eval env = (y : ℂ)) :
    (multiplyRealTree u v).Defined env ∧
      (multiplyRealTree u v).eval env = ((x * y : ℝ) : ℂ) := by
  let pu := expTree u
  let qu := subtractTree pu u
  let pv := expTree v
  let qv := subtractTree pv v
  have hpu := expTree_real u env x hu heu
  have hpv := expTree_real v env y hv hev
  have hqu := exp_arg_minus_self u env x hu heu
  have hqv := exp_arg_minus_self v env y hv hev
  have hpp := positiveProduct_parts pu pv env (Real.exp x) (Real.exp y)
    hpu.1 hpv.1 hpu.2 hpv.2 (Real.exp_pos x) (Real.exp_pos y)
  have hpq := positiveProduct_parts pu qv env (Real.exp x) (Real.exp y - y)
    hpu.1 hqv.1 hpu.2 hqv.2.1 (Real.exp_pos x) hqv.2.2
  have hqp := positiveProduct_parts qu pv env (Real.exp x - x) (Real.exp y)
    hqu.1 hpv.1 hqu.2.1 hpv.2 hqu.2.2 (Real.exp_pos y)
  have hqq := positiveProduct_parts qu qv env (Real.exp x - x) (Real.exp y - y)
    hqu.1 hqv.1 hqu.2.1 hqv.2.1 hqu.2.2 hqv.2.2
  let t1 := subtractRealTree (multiplyPositiveTree pu pv) (multiplyPositiveTree pu qv)
  let t2 := subtractRealTree t1 (multiplyPositiveTree qu pv)
  have ht1 := subtract_parts (multiplyPositiveTree pu pv) (multiplyPositiveTree pu qv)
    env (Real.exp x * Real.exp y) (Real.exp x * (Real.exp y - y)) hpp.1 hpq.1 hpp.2 hpq.2
  have ht2 := subtract_parts t1 (multiplyPositiveTree qu pv) env
    (Real.exp x * Real.exp y - Real.exp x * (Real.exp y - y))
    ((Real.exp x - x) * Real.exp y) ht1.1 hqp.1 ht1.2 hqp.2
  have hout := add_parts t2 (multiplyPositiveTree qu qv) env
    (Real.exp x * Real.exp y - Real.exp x * (Real.exp y - y) -
      (Real.exp x - x) * Real.exp y)
    ((Real.exp x - x) * (Real.exp y - y)) ht2.1 hqq.1 ht2.2 hqq.2
  refine ⟨by simpa [multiplyRealTree, pu, qu, pv, qv, t1, t2] using hout.1, ?_⟩
  change (addRealTree t2 (multiplyPositiveTree qu qv)).eval env = ((x * y : ℝ) : ℂ)
  rw [hout.2]
  apply congrArg (fun z : ℝ => (z : ℂ))
  ring

theorem multiplyRealTree_defined (u v : Tree) (env : Env) (x y : ℝ)
    (hu : u.Defined env) (hv : v.Defined env)
    (heu : u.eval env = (x : ℂ)) (hev : v.eval env = (y : ℂ)) :
    (multiplyRealTree u v).Defined env :=
  (multiplyReal_parts u v env x y hu hv heu hev).1

theorem multiplyRealTree_eval (u v : Tree) (env : Env) (x y : ℝ)
    (hu : u.Defined env) (hv : v.Defined env)
    (heu : u.eval env = (x : ℂ)) (hev : v.eval env = (y : ℂ)) :
    (multiplyRealTree u v).eval env = ((x * y : ℝ) : ℂ) :=
  (multiplyReal_parts u v env x y hu hv heu hev).2

private theorem reciprocalPositive_parts (q : Tree) (env : Env) (s : ℝ)
    (hq : q.Defined env) (heq : q.eval env = (s : ℂ)) (hs : 0 < s) :
    (reciprocalPositiveTree q).Defined env ∧
      (reciprocalPositiveTree q).eval env = ((1 / s : ℝ) : ℂ) ∧ 0 < 1 / s := by
  have hlog := logTree_positive_real q env s hq heq hs
  have hnegd := negateRealTree_defined (logTree q) env (Real.log s) hlog.1 hlog.2
  have hnege := negateRealTree_eval (logTree q) env (Real.log s) hlog.1 hlog.2
  have hexp := expTree_real (negateRealTree (logTree q)) env (-Real.log s) hnegd hnege
  have hval : Real.exp (-Real.log s) = 1 / s := by
    rw [Real.exp_neg, Real.exp_log hs]
    simp [one_div]
  refine ⟨by simpa [reciprocalPositiveTree] using hexp.1, ?_, div_pos one_pos hs⟩
  rw [reciprocalPositiveTree, hexp.2, hval]

theorem reciprocalPositiveTree_defined (q : Tree) (env : Env) (s : ℝ)
    (hq : q.Defined env) (heq : q.eval env = (s : ℂ)) (hs : 0 < s) :
    (reciprocalPositiveTree q).Defined env :=
  (reciprocalPositive_parts q env s hq heq hs).1

theorem reciprocalPositiveTree_eval (q : Tree) (env : Env) (s : ℝ)
    (hq : q.Defined env) (heq : q.eval env = (s : ℂ)) (hs : 0 < s) :
    (reciprocalPositiveTree q).eval env = ((1 / s : ℝ) : ℂ) :=
  (reciprocalPositive_parts q env s hq heq hs).2.1

private theorem dividePositive_parts (p q : Tree) (env : Env) (r s : ℝ)
    (hp : p.Defined env) (hq : q.Defined env)
    (hep : p.eval env = (r : ℂ)) (heq : q.eval env = (s : ℂ))
    (hr : 0 < r) (hs : 0 < s) :
    (dividePositiveTree p q).Defined env ∧
      (dividePositiveTree p q).eval env = ((r / s : ℝ) : ℂ) := by
  have hrec := reciprocalPositive_parts q env s hq heq hs
  have hmul := positiveProduct_parts p (reciprocalPositiveTree q) env r (1 / s)
    hp hrec.1 hep hrec.2.1 hr hrec.2.2
  refine ⟨by simpa [dividePositiveTree] using hmul.1, ?_⟩
  rw [dividePositiveTree, hmul.2]
  congr 1
  field_simp

theorem dividePositiveTree_defined (p q : Tree) (env : Env) (r s : ℝ)
    (hp : p.Defined env) (hq : q.Defined env)
    (hep : p.eval env = (r : ℂ)) (heq : q.eval env = (s : ℂ))
    (hr : 0 < r) (hs : 0 < s) :
    (dividePositiveTree p q).Defined env :=
  (dividePositive_parts p q env r s hp hq hep heq hr hs).1

theorem dividePositiveTree_eval (p q : Tree) (env : Env) (r s : ℝ)
    (hp : p.Defined env) (hq : q.Defined env)
    (hep : p.eval env = (r : ℂ)) (heq : q.eval env = (s : ℂ))
    (hr : 0 < r) (hs : 0 < s) :
    (dividePositiveTree p q).eval env = ((r / s : ℝ) : ℂ) :=
  (dividePositive_parts p q env r s hp hq hep heq hr hs).2

theorem addRealTree_leftZero_eval (u v : Tree) (env : Env) (s : ℝ)
    (hu : u.Defined env) (hv : v.Defined env)
    (heu : u.eval env = (0 : ℂ)) (hev : v.eval env = (s : ℂ)) :
    (addRealTree u v).eval env = (s : ℂ) := by
  simpa using addRealTree_eval u v env 0 s hu hv heu hev

theorem addRealTree_rightZero_eval (u v : Tree) (env : Env) (r : ℝ)
    (hu : u.Defined env) (hv : v.Defined env)
    (heu : u.eval env = (r : ℂ)) (hev : v.eval env = (0 : ℂ)) :
    (addRealTree u v).eval env = (r : ℂ) := by
  simpa using addRealTree_eval u v env r 0 hu hv heu hev

theorem multiplyRealTree_leftZero_eval (u v : Tree) (env : Env) (s : ℝ)
    (hu : u.Defined env) (hv : v.Defined env)
    (heu : u.eval env = (0 : ℂ)) (hev : v.eval env = (s : ℂ)) :
    (multiplyRealTree u v).eval env = (0 : ℂ) := by
  simpa using multiplyRealTree_eval u v env 0 s hu hv heu hev

theorem multiplyRealTree_rightZero_eval (u v : Tree) (env : Env) (r : ℝ)
    (hu : u.Defined env) (hv : v.Defined env)
    (heu : u.eval env = (r : ℂ)) (hev : v.eval env = (0 : ℂ)) :
    (multiplyRealTree u v).eval env = (0 : ℂ) := by
  simpa using multiplyRealTree_eval u v env r 0 hu hv heu hev

#print axioms negateRealTree_eval
#print axioms addRealTree_eval
#print axioms multiplyPositiveTree_eval
#print axioms multiplyRealTree_eval
#print axioms dividePositiveTree_eval

end EML.RealArithmetic
