import EML.Trigonometry

set_option maxHeartbeats 800000

/-! Euler constructions of sine and cosine on the certified interval [0,1]. -/
namespace EML.EulerTrig

open EML EML.Arithmetic EML.ComplexConstants EML.RealArithmetic EML.Trigonometry

def eulerExpTree (t : Tree) : Tree := .eml t .one
def expPlusTree : Tree := eulerExpTree ixTree
def expMinusTree : Tree := eulerExpTree (cNegateTree ixTree)
def halfTree : Tree := reciprocalPositiveTree twoTree
def negativeITree : Tree := cNegateTree iTree

def negativeIHalfTree : Tree :=
  eulerExpTree (subtractTree (logTree negativeITree) (logTree twoTree))

/-- `exp(log a + log b)` expressed through a guarded EML subtraction. -/
def productTree (a b : Tree) : Tree :=
  eulerExpTree (subtractTree (logTree a) (cNegateTree (logTree b)))

def sinTree : Tree :=
  subtractTree (productTree negativeIHalfTree expPlusTree)
    (productTree negativeIHalfTree expMinusTree)

def cosTree : Tree :=
  subtractTree (productTree halfTree expPlusTree)
    (cNegateTree (productTree halfTree expMinusTree))

private theorem ix_strip (env : Env) (x : ℝ) (hx : env 0 = (x : ℂ))
    (hx0 : 0 ≤ x) (hx1 : x ≤ 1) :
    -Real.pi < (ixTree.eval env).im ∧ (ixTree.eval env).im ≤ Real.pi := by
  rw [ixTree_eval env x hx hx0 hx1]
  simp only [Complex.mul_im, Complex.I_re, Complex.I_im,
    Complex.ofReal_re, Complex.ofReal_im, zero_mul, one_mul, zero_add]
  constructor
  · linarith [Real.pi_gt_three]
  · linarith [Real.pi_gt_three]

private theorem eulerExpTree_defined (t : Tree) (env : Env) (ht : t.Defined env) :
    (eulerExpTree t).Defined env := by
  change t.Defined env ∧ True ∧ Tree.one.eval env ≠ 0
  exact ⟨ht, trivial, by simp [Tree.eval]⟩

private theorem eulerExpTree_eval (t : Tree) (env : Env) :
    (eulerExpTree t).eval env = Complex.exp (t.eval env) := by
  simp [eulerExpTree, Tree.eval, EML.eml, Tree.one]

private theorem cTree_real_negative (env : Env) : (cTree.eval env).re < 0 := by
  rw [cTree_eval]
  norm_cast
  exact EML.PiDiscovery.neg_argument_lt_zero

private theorem cNegate_pureImag (t : Tree) (env : Env) (z : ℂ)
    (ht : t.Defined env) (he : t.eval env = z)
    (hstrip : -Real.pi < z.im ∧ z.im ≤ Real.pi) (hre : z.re = 0) :
    (cNegateTree t).Defined env ∧ (cNegateTree t).eval env = -z := by
  have hstripT : -Real.pi < (t.eval env).im ∧ (t.eval env).im ≤ Real.pi := by
    simpa [he] using hstrip
  have hsubEval := differenceTree_eval_strip cTree t env (cTree_ne_zero env)
    hstripT.1 hstripT.2
  have hsubNe : (subtractTree cTree t).eval env ≠ 0 := by
    rw [hsubEval, he]
    intro hz
    have hr := congrArg Complex.re hz
    simp [Complex.sub_re, hre] at hr
    exact (cTree_real_negative env).ne (by simp [hr])
  refine ⟨cNegateTree_defined t env ht hstripT hsubNe, ?_⟩
  rw [cNegateTree_eval t env hstripT hsubNe, he]

private theorem negativeITree_parts (env : Env) :
    negativeITree.Defined env ∧ negativeITree.eval env = -Complex.I := by
  have hstrip : -Real.pi < (Complex.I : ℂ).im ∧ (Complex.I : ℂ).im ≤ Real.pi := by
    simp only [Complex.I_im]
    constructor <;> linarith [Real.pi_gt_three]
  have hi := cNegate_pureImag iTree env Complex.I (iTree_defined env)
    (iTree_eval env) hstrip (by simp)
  exact hi

private theorem expPlus_parts (env : Env) (x : ℝ) (hx : env 0 = (x : ℂ))
    (hx0 : 0 ≤ x) (hx1 : x ≤ 1) :
    expPlusTree.Defined env ∧ expPlusTree.eval env = Complex.exp (Complex.I * (x : ℂ)) := by
  have hi := ixTree_defined env x hx hx0 hx1
  have hev := ixTree_eval env x hx hx0 hx1
  refine ⟨eulerExpTree_defined ixTree env hi, ?_⟩
  rw [expPlusTree, eulerExpTree_eval, hev]

private theorem expMinus_parts (env : Env) (x : ℝ) (hx : env 0 = (x : ℂ))
    (hx0 : 0 ≤ x) (hx1 : x ≤ 1) :
    expMinusTree.Defined env ∧ expMinusTree.eval env = Complex.exp (-Complex.I * (x : ℂ)) := by
  have hi := ixTree_defined env x hx hx0 hx1
  have hev := ixTree_eval env x hx hx0 hx1
  have hstrip := ix_strip env x hx hx0 hx1
  have hstripz : -Real.pi < (Complex.I * (x : ℂ)).im ∧
      (Complex.I * (x : ℂ)).im ≤ Real.pi := by simpa [hev] using hstrip
  have hneg := cNegate_pureImag ixTree env (Complex.I * (x : ℂ)) hi hev hstripz (by simp)
  have hexpD := eulerExpTree_defined (cNegateTree ixTree) env hneg.1
  refine ⟨by simpa [expMinusTree] using hexpD, ?_⟩
  rw [expMinusTree, eulerExpTree_eval, hneg.2]
  congr 1
  ring

private theorem logExpPlus_parts (env : Env) (x : ℝ) (hx : env 0 = (x : ℂ))
    (hx0 : 0 ≤ x) (hx1 : x ≤ 1) :
    (logTree expPlusTree).Defined env ∧
      (logTree expPlusTree).eval env = Complex.I * (x : ℂ) := by
  have hp := expPlus_parts env x hx hx0 hx1
  have him : (Complex.I * (x : ℂ)).im = x := by simp
  have hlo : -Real.pi < (Complex.I * (x : ℂ)).im := by rw [him]; linarith [Real.pi_gt_three]
  have hhi : (Complex.I * (x : ℂ)).im ≤ Real.pi := by rw [him]; linarith [Real.pi_gt_three]
  have hlog : Complex.log (Complex.exp (Complex.I * (x : ℂ))) =
      Complex.I * (x : ℂ) := Complex.log_exp hlo hhi
  have hcut : OffCut (expPlusTree.eval env) := by
    refine ⟨?_, ?_⟩
    · rw [hp.2]
      exact Complex.exp_ne_zero _
    · rw [hp.2, hlog, him]
      linarith [Real.pi_gt_three]
  exact ⟨defined_logTree expPlusTree env hp.1 (hcut.1), by
    rw [logTree_eval expPlusTree env hcut, hp.2, hlog]⟩

private theorem logExpMinus_parts (env : Env) (x : ℝ) (hx : env 0 = (x : ℂ))
    (hx0 : 0 ≤ x) (hx1 : x ≤ 1) :
    (logTree expMinusTree).Defined env ∧
      (logTree expMinusTree).eval env = -Complex.I * (x : ℂ) := by
  have hm := expMinus_parts env x hx hx0 hx1
  have him : (-Complex.I * (x : ℂ)).im = -x := by simp
  have hlo : -Real.pi < (-Complex.I * (x : ℂ)).im := by rw [him]; linarith [Real.pi_gt_three]
  have hhi : (-Complex.I * (x : ℂ)).im ≤ Real.pi := by rw [him]; linarith [Real.pi_gt_three]
  have hlog : Complex.log (Complex.exp (-Complex.I * (x : ℂ))) =
      -Complex.I * (x : ℂ) := Complex.log_exp hlo hhi
  have hcut : OffCut (expMinusTree.eval env) := by
    refine ⟨?_, ?_⟩
    · rw [hm.2]
      exact Complex.exp_ne_zero _
    · rw [hm.2, hlog, him]
      linarith [Real.pi_gt_three]
  exact ⟨defined_logTree expMinusTree env hm.1 hcut.1, by
    rw [logTree_eval expMinusTree env hcut, hm.2, hlog]⟩

private theorem logExpPlusNeg_parts (env : Env) (x : ℝ) (hx : env 0 = (x : ℂ))
    (hx0 : 0 ≤ x) (hx1 : x ≤ 1) :
    (cNegateTree (logTree expPlusTree)).Defined env ∧
      (cNegateTree (logTree expPlusTree)).eval env = -(Complex.I * (x : ℂ)) := by
  have hlog := logExpPlus_parts env x hx hx0 hx1
  have hstrip : -Real.pi < (Complex.I * (x : ℂ)).im ∧
      (Complex.I * (x : ℂ)).im ≤ Real.pi := by
    have hi : (Complex.I * (x : ℂ)).im = x := by simp
    rw [hi]
    constructor <;> linarith [Real.pi_gt_three]
  have hn := cNegate_pureImag (logTree expPlusTree) env
    (Complex.I * (x : ℂ)) hlog.1 hlog.2 hstrip (by simp)
  exact hn

private theorem logExpMinusNeg_parts (env : Env) (x : ℝ) (hx : env 0 = (x : ℂ))
    (hx0 : 0 ≤ x) (hx1 : x ≤ 1) :
    (cNegateTree (logTree expMinusTree)).Defined env ∧
      (cNegateTree (logTree expMinusTree)).eval env = -(-Complex.I * (x : ℂ)) := by
  have hlog := logExpMinus_parts env x hx hx0 hx1
  have hstrip : -Real.pi < (-Complex.I * (x : ℂ)).im ∧
      (-Complex.I * (x : ℂ)).im ≤ Real.pi := by
    have hi : (-Complex.I * (x : ℂ)).im = -x := by simp
    rw [hi]
    constructor <;> linarith [Real.pi_gt_three]
  have hn := cNegate_pureImag (logTree expMinusTree) env
    (-Complex.I * (x : ℂ)) hlog.1 hlog.2 hstrip (by simp)
  exact hn

private theorem product_parts (a b : Tree) (env : Env) (av bv : ℂ)
    (hlogA : (logTree a).Defined env)
    (hlogAEval : (logTree a).eval env = av)
    (hlogBEval : (logTree b).eval env = bv)
    (haNe : a.eval env ≠ 0) (hbNe : b.eval env ≠ 0)
    (hlogANe : (logTree a).eval env ≠ 0)
    (hnegB : (cNegateTree (logTree b)).Defined env)
    (hnegBEval : (cNegateTree (logTree b)).eval env = -bv)
    (hnegBStrip : -Real.pi < (-(bv)).im ∧ (-(bv)).im ≤ Real.pi) :
    (productTree a b).Defined env ∧
      (productTree a b).eval env = a.eval env * b.eval env := by
  have hsubD := differenceTree_defined (logTree a) (cNegateTree (logTree b)) env
    hlogA hnegB hlogANe
  have hnegBStrip' : -Real.pi < ((cNegateTree (logTree b)).eval env).im ∧
      ((cNegateTree (logTree b)).eval env).im ≤ Real.pi := by
    rw [hnegBEval]
    exact hnegBStrip
  have hsubE := differenceTree_eval_strip (logTree a) (cNegateTree (logTree b)) env
    hlogANe hnegBStrip'.1 hnegBStrip'.2
  have hexpD := eulerExpTree_defined
    (subtractTree (logTree a) (cNegateTree (logTree b))) env hsubD
  have hA : Complex.exp av = a.eval env := by
    rw [← hlogAEval]
    exact exp_logTree_eval a env haNe
  have hB : Complex.exp bv = b.eval env := by
    rw [← hlogBEval]
    exact exp_logTree_eval b env hbNe
  refine ⟨by simpa [productTree] using hexpD, ?_⟩
  rw [productTree, eulerExpTree_eval, hsubE, hlogAEval, hnegBEval]
  have harg : av - -bv = av + bv := by ring
  rw [harg, Complex.exp_add, hA, hB]

private theorem half_parts (env : Env) :
    halfTree.Defined env ∧ halfTree.eval env = ((1 / 2 : ℝ) : ℂ) := by
  have h := reciprocalPositiveTree_defined twoTree env 2
    (twoTree_defined env) (twoTree_eval env) (by norm_num)
  have he := reciprocalPositiveTree_eval twoTree env 2
    (twoTree_defined env) (twoTree_eval env) (by norm_num)
  exact ⟨by simpa [halfTree] using h, by simpa [halfTree] using he⟩

private theorem halfLog_parts (env : Env) :
    (logTree halfTree).Defined env ∧
      (logTree halfTree).eval env = ((Real.log (1 / 2 : ℝ) : ℝ) : ℂ) ∧
      (logTree halfTree).eval env ≠ 0 := by
  have hh := half_parts env
  have hl := logTree_positiveReal_parts halfTree env (1 / 2 : ℝ) hh.1 hh.2 (by norm_num)
  have hloglt : Real.log (1 / 2 : ℝ) < 0 := by
    apply Real.log_neg <;> norm_num
  refine ⟨hl.1, hl.2, ?_⟩
  rw [hl.2]
  exact Complex.ofReal_ne_zero.mpr hloglt.ne

private theorem negativeIHalf_parts (env : Env) :
    negativeIHalfTree.Defined env ∧
      negativeIHalfTree.eval env = -Complex.I * ((1 / 2 : ℝ) : ℂ) := by
  obtain ⟨hni, hnie⟩ := negativeITree_parts env
  have hlogIcut : OffCut (negativeITree.eval env) := by
    rw [hnie]
    change (-Complex.I) ≠ 0 ∧ (Complex.log (-Complex.I)).im < Real.pi
    rw [Complex.log_neg_I]
    constructor
    · exact neg_ne_zero.mpr Complex.I_ne_zero
    · simp
      linarith [Real.pi_pos]
  have hlogIdef := defined_logTree negativeITree env hni (by
    rw [hnie]
    exact neg_ne_zero.mpr Complex.I_ne_zero)
  have hlogIeval : (logTree negativeITree).eval env = Complex.log (-Complex.I) := by
    rw [logTree_eval negativeITree env hlogIcut, hnie]
  have hlog2strip : -Real.pi < (twoLogTree.eval env).im ∧
      (twoLogTree.eval env).im ≤ Real.pi := by
    rw [twoLogTree_eval]
    have him : (Complex.log (2 : ℂ)).im = 0 := by
      rw [← Complex.ofReal_ofNat 2, Complex.log_im,
        Complex.arg_ofReal_of_nonneg (by norm_num : (0 : ℝ) ≤ 2)]
    rw [him]
    constructor <;> linarith [Real.pi_pos]
  have hlog2neval : twoLogTree.eval env = Complex.log (2 : ℂ) := twoLogTree_eval env
  have hlogIne : (logTree negativeITree).eval env ≠ 0 := by
    rw [hlogIeval, Complex.log_neg_I]
    intro hz
    have him := congrArg Complex.im hz
    simp at him
    exact (ne_of_gt Real.pi_pos) (by linarith)
  have hsubd := differenceTree_defined (logTree negativeITree) twoLogTree env
    hlogIdef (twoLogTree_defined env) hlogIne
  have hsube := differenceTree_eval_strip (logTree negativeITree) twoLogTree env
    hlogIne hlog2strip.1 hlog2strip.2
  have hd := eulerExpTree_defined
    (subtractTree (logTree negativeITree) twoLogTree) env hsubd
  have hneN : negativeITree.eval env ≠ 0 := by
    rw [hnie]
    exact neg_ne_zero.mpr Complex.I_ne_zero
  have hne2 : twoTree.eval env ≠ 0 := by rw [twoTree_eval]; norm_num
  have hN := exp_logTree_eval negativeITree env hneN
  have h2 := exp_logTree_eval twoTree env hne2
  refine ⟨by simpa [negativeIHalfTree] using hd, ?_⟩
  change (eulerExpTree (differenceTree (logTree negativeITree) twoLogTree)).eval env =
    -Complex.I * ((1 / 2 : ℝ) : ℂ)
  rw [eulerExpTree_eval, hsube, Complex.exp_sub]
  change Complex.exp ((logTree negativeITree).eval env) /
      Complex.exp ((logTree twoTree).eval env) =
    -Complex.I * ((1 / 2 : ℝ) : ℂ)
  rw [hN, h2, hnie, twoTree_eval]
  field_simp

private theorem log_negI_half_formula :
    Complex.log (-Complex.I / 2) = (Real.log (1 / 2 : ℝ) : ℂ) -
      (Real.pi / 2 : ℂ) * Complex.I := by
  have h : -Complex.I / 2 = (-Complex.I) * ((1 / 2 : ℝ) : ℂ) := by norm_num; ring
  rw [h, Complex.log_mul_ofReal (1 / 2) (by norm_num) (-Complex.I)
    (neg_ne_zero.mpr Complex.I_ne_zero), Complex.log_neg_I]
  ring

private theorem negativeIHalfLog_parts (env : Env) :
    (logTree negativeIHalfTree).Defined env ∧
      (logTree negativeIHalfTree).eval env =
        (Real.log (1 / 2 : ℝ) : ℂ) - (Real.pi / 2 : ℂ) * Complex.I ∧
      (logTree negativeIHalfTree).eval env ≠ 0 := by
  have htree := negativeIHalf_parts env
  have hval : negativeIHalfTree.eval env = -Complex.I / 2 := by
    rw [htree.2]
    norm_num
    ring
  have hcut : OffCut (negativeIHalfTree.eval env) := by
    rw [hval]
    constructor
    · exact div_ne_zero (neg_ne_zero.mpr Complex.I_ne_zero) (by norm_num)
    · rw [log_negI_half_formula]
      simp only [Complex.sub_im, Complex.ofReal_im, Complex.mul_im,
        Complex.div_re, Complex.div_im, Complex.neg_re, Complex.neg_im,
        Complex.I_re, Complex.I_im]
      norm_num [Complex.div_re, Complex.div_im]
      linarith [Real.pi_pos]
  have hdef := defined_logTree negativeIHalfTree env htree.1 (by
    rw [hval]
    exact div_ne_zero (neg_ne_zero.mpr Complex.I_ne_zero) (by norm_num))
  have heval : (logTree negativeIHalfTree).eval env =
      (Real.log (1 / 2 : ℝ) : ℂ) - (Real.pi / 2 : ℂ) * Complex.I := by
    rw [logTree_eval negativeIHalfTree env hcut, hval, log_negI_half_formula]
  refine ⟨hdef, heval, ?_⟩
  rw [heval]
  intro hz
  have him := congrArg Complex.im hz
  simp only [Complex.sub_im, Complex.ofReal_im, Complex.mul_im,
    Complex.div_re, Complex.div_im, Complex.neg_re, Complex.neg_im,
    Complex.I_re, Complex.I_im] at him
  norm_num [Complex.div_re, Complex.div_im] at him
  have := Real.pi_pos
  linarith

private theorem phaseNegLogPlus_parts (env : Env) (x : ℝ)
    (hx : env 0 = (x : ℂ)) (hx0 : 0 ≤ x) (hx1 : x ≤ 1) :
    (cNegateTree (logTree expPlusTree)).Defined env ∧
      (cNegateTree (logTree expPlusTree)).eval env = -(Complex.I * (x : ℂ)) :=
  logExpPlusNeg_parts env x hx hx0 hx1

private theorem phaseNegLogMinus_parts (env : Env) (x : ℝ)
    (hx : env 0 = (x : ℂ)) (hx0 : 0 ≤ x) (hx1 : x ≤ 1) :
    (cNegateTree (logTree expMinusTree)).Defined env ∧
      (cNegateTree (logTree expMinusTree)).eval env = -(-Complex.I * (x : ℂ)) :=
  logExpMinusNeg_parts env x hx hx0 hx1

private theorem productPlus_parts (a : Tree) (env : Env) (x : ℝ)
    (_ha : a.Defined env) (hlogA : (logTree a).Defined env)
    (hlogAEval : (logTree a).eval env = (Real.log (1 / 2 : ℝ) : ℂ) -
      (Real.pi / 2 : ℂ) * Complex.I)
    (hlogANe : (logTree a).eval env ≠ 0) (haNe : a.eval env ≠ 0)
    (hx : env 0 = (x : ℂ)) (hx0 : 0 ≤ x) (hx1 : x ≤ 1) :
    (productTree a expPlusTree).Defined env ∧
      (productTree a expPlusTree).eval env = a.eval env * expPlusTree.eval env := by
  have hp := expPlus_parts env x hx hx0 hx1
  have hlp := logExpPlus_parts env x hx hx0 hx1
  have hnp := phaseNegLogPlus_parts env x hx hx0 hx1
  have hbNe : expPlusTree.eval env ≠ 0 := by
    rw [hp.2]
    exact Complex.exp_ne_zero _
  have hstrip : -Real.pi < (-(Complex.I * (x : ℂ))).im ∧
      (-(Complex.I * (x : ℂ))).im ≤ Real.pi := by
    have him : (-(Complex.I * (x : ℂ))).im = -x := by simp
    rw [him]
    constructor <;> linarith [Real.pi_gt_three]
  exact product_parts a expPlusTree env
    ((Real.log (1 / 2 : ℝ) : ℂ) - (Real.pi / 2 : ℂ) * Complex.I)
    (Complex.I * (x : ℂ)) hlogA hlogAEval hlp.2 haNe hbNe
    hlogANe hnp.1 hnp.2 hstrip

private theorem productMinus_parts (a : Tree) (env : Env) (x : ℝ)
    (_ha : a.Defined env) (hlogA : (logTree a).Defined env)
    (hlogAEval : (logTree a).eval env = (Real.log (1 / 2 : ℝ) : ℂ) -
      (Real.pi / 2 : ℂ) * Complex.I)
    (hlogANe : (logTree a).eval env ≠ 0) (haNe : a.eval env ≠ 0)
    (hx : env 0 = (x : ℂ)) (hx0 : 0 ≤ x) (hx1 : x ≤ 1) :
    (productTree a expMinusTree).Defined env ∧
      (productTree a expMinusTree).eval env = a.eval env * expMinusTree.eval env := by
  have hm := expMinus_parts env x hx hx0 hx1
  have hlm := logExpMinus_parts env x hx hx0 hx1
  have hnm := phaseNegLogMinus_parts env x hx hx0 hx1
  have hbNe : expMinusTree.eval env ≠ 0 := by
    rw [hm.2]
    exact Complex.exp_ne_zero _
  have hstrip : -Real.pi < (-(-Complex.I * (x : ℂ))).im ∧
      (-(-Complex.I * (x : ℂ))).im ≤ Real.pi := by
    have him : (-(-Complex.I * (x : ℂ))).im = x := by simp
    rw [him]
    constructor <;> linarith [Real.pi_gt_three]
  exact product_parts a expMinusTree env
    ((Real.log (1 / 2 : ℝ) : ℂ) - (Real.pi / 2 : ℂ) * Complex.I)
    (-Complex.I * (x : ℂ)) hlogA hlogAEval hlm.2 haNe hbNe
    hlogANe hnm.1 hnm.2 hstrip

private theorem productPlusHalf_parts (env : Env) (x : ℝ)
    (hx : env 0 = (x : ℂ)) (hx0 : 0 ≤ x) (hx1 : x ≤ 1) :
    (productTree halfTree expPlusTree).Defined env ∧
      (productTree halfTree expPlusTree).eval env = halfTree.eval env * expPlusTree.eval env := by
  have hh := half_parts env
  have hl := halfLog_parts env
  have hn : halfTree.eval env ≠ 0 := by rw [hh.2]; exact Complex.ofReal_ne_zero.mpr (by norm_num)
  have hp := expPlus_parts env x hx hx0 hx1
  have hlogp := logExpPlus_parts env x hx hx0 hx1
  have hnegp := phaseNegLogPlus_parts env x hx hx0 hx1
  have hpne : expPlusTree.eval env ≠ 0 := by rw [hp.2]; exact Complex.exp_ne_zero _
  exact product_parts halfTree expPlusTree env ((Real.log (1 / 2 : ℝ) : ℝ) : ℂ)
    (Complex.I * (x : ℂ)) hl.1 hl.2.1 hlogp.2 hn hpne hl.2.2 hnegp.1
    hnegp.2 (by
      have him : (-(Complex.I * (x : ℂ))).im = -x := by simp
      rw [him]
      constructor <;> linarith [Real.pi_gt_three])

private theorem productMinusHalf_parts (env : Env) (x : ℝ)
    (hx : env 0 = (x : ℂ)) (hx0 : 0 ≤ x) (hx1 : x ≤ 1) :
    (productTree halfTree expMinusTree).Defined env ∧
      (productTree halfTree expMinusTree).eval env = halfTree.eval env * expMinusTree.eval env := by
  have hh := half_parts env
  have hl := halfLog_parts env
  have hn : halfTree.eval env ≠ 0 := by rw [hh.2]; exact Complex.ofReal_ne_zero.mpr (by norm_num)
  have hm := expMinus_parts env x hx hx0 hx1
  have hlogm := logExpMinus_parts env x hx hx0 hx1
  have hnegm := phaseNegLogMinus_parts env x hx hx0 hx1
  have hmne : expMinusTree.eval env ≠ 0 := by rw [hm.2]; exact Complex.exp_ne_zero _
  exact product_parts halfTree expMinusTree env ((Real.log (1 / 2 : ℝ) : ℝ) : ℂ)
    (-Complex.I * (x : ℂ)) hl.1 hl.2.1 hlogm.2 hn hmne hl.2.2 hnegm.1
    hnegm.2 (by
      have him : (-(-Complex.I * (x : ℂ))).im = x := by simp
      rw [him]
      constructor <;> linarith [Real.pi_gt_three])

private theorem productPlusNegativeIHalf_parts (env : Env) (x : ℝ)
    (hx : env 0 = (x : ℂ)) (hx0 : 0 ≤ x) (hx1 : x ≤ 1) :
    (productTree negativeIHalfTree expPlusTree).Defined env ∧
      (productTree negativeIHalfTree expPlusTree).eval env =
        negativeIHalfTree.eval env * expPlusTree.eval env := by
  have hc := negativeIHalf_parts env
  have hl := negativeIHalfLog_parts env
  have hn : negativeIHalfTree.eval env ≠ 0 := by
    rw [hc.2]
    exact mul_ne_zero (neg_ne_zero.mpr Complex.I_ne_zero)
      (Complex.ofReal_ne_zero.mpr (by norm_num))
  exact productPlus_parts negativeIHalfTree env x hc.1 hl.1 hl.2.1 hl.2.2 hn
    hx hx0 hx1

private theorem productMinusNegativeIHalf_parts (env : Env) (x : ℝ)
    (hx : env 0 = (x : ℂ)) (hx0 : 0 ≤ x) (hx1 : x ≤ 1) :
    (productTree negativeIHalfTree expMinusTree).Defined env ∧
      (productTree negativeIHalfTree expMinusTree).eval env =
        negativeIHalfTree.eval env * expMinusTree.eval env := by
  have hc := negativeIHalf_parts env
  have hl := negativeIHalfLog_parts env
  have hn : negativeIHalfTree.eval env ≠ 0 := by
    rw [hc.2]
    exact mul_ne_zero (neg_ne_zero.mpr Complex.I_ne_zero)
      (Complex.ofReal_ne_zero.mpr (by norm_num))
  exact productMinus_parts negativeIHalfTree env x hc.1 hl.1 hl.2.1 hl.2.2 hn
    hx hx0 hx1

private theorem sine_euler_algebra (x : ℝ) :
    (-Complex.I / 2) * Complex.exp (Complex.I * (x : ℂ)) -
      (-Complex.I / 2) * Complex.exp (-Complex.I * (x : ℂ)) =
      (Real.sin x : ℂ) := by
  have hm : -Complex.I * (x : ℂ) = (-(x : ℂ)) * Complex.I := by ring
  rw [mul_comm Complex.I (x : ℂ), hm, Complex.exp_mul_I, Complex.exp_mul_I,
    Complex.cos_neg, Complex.sin_neg]
  apply Complex.ext
  · simp [Complex.mul_re, Complex.div_re, Complex.div_im]
    ring
  · simp [Complex.mul_re, Complex.mul_im, Complex.div_re, Complex.div_im]

private theorem cosine_euler_algebra (x : ℝ) :
    ((1 / 2 : ℝ) : ℂ) * Complex.exp (Complex.I * (x : ℂ)) +
      ((1 / 2 : ℝ) : ℂ) * Complex.exp (-Complex.I * (x : ℂ)) =
      (Real.cos x : ℂ) := by
  have hm : -Complex.I * (x : ℂ) = (-(x : ℂ)) * Complex.I := by ring
  rw [mul_comm Complex.I (x : ℂ), hm, Complex.exp_mul_I, Complex.exp_mul_I,
    Complex.cos_neg, Complex.sin_neg]
  apply Complex.ext
  · simp [Complex.mul_re, Complex.mul_im]
    ring
  · simp [Complex.mul_re, Complex.mul_im]

private theorem sinMinus_im (x : ℝ) :
    (((-Complex.I / 2) * Complex.exp (-Complex.I * (x : ℂ))).im) =
      -Real.cos x / 2 := by
  have hm : -Complex.I * (x : ℂ) = (-(x : ℂ)) * Complex.I := by ring
  rw [hm, Complex.exp_mul_I, Complex.cos_neg, Complex.sin_neg]
  simp [Complex.mul_im, Complex.div_re, Complex.div_im, Complex.cos_ofReal_re]
  ring

private theorem cosMinus_re (x : ℝ) :
    ((((1 / 2 : ℝ) : ℂ) * Complex.exp (-Complex.I * (x : ℂ))).re) =
      Real.cos x / 2 := by
  have hm : -Complex.I * (x : ℂ) = (-(x : ℂ)) * Complex.I := by ring
  rw [hm, Complex.exp_mul_I, Complex.cos_neg, Complex.sin_neg]
  simp [Complex.mul_re, Complex.cos_ofReal_re]
  ring

private theorem cosMinus_im (x : ℝ) :
    ((((1 / 2 : ℝ) : ℂ) * Complex.exp (-Complex.I * (x : ℂ))).im) =
      -Real.sin x / 2 := by
  have hm : -Complex.I * (x : ℂ) = (-(x : ℂ)) * Complex.I := by ring
  rw [hm, Complex.exp_mul_I, Complex.cos_neg, Complex.sin_neg]
  simp [Complex.mul_im, Complex.sin_ofReal_re]
  ring

private theorem negativeIHalf_eval_div (env : Env) :
    negativeIHalfTree.eval env = -Complex.I / 2 := by
  rw [(negativeIHalf_parts env).2]
  norm_num
  ring

private theorem cNegate_posRealParts (t : Tree) (env : Env) (z : ℂ)
    (ht : t.Defined env) (he : t.eval env = z)
    (hstrip : -Real.pi < z.im ∧ z.im ≤ Real.pi) (hzre : 0 < z.re) :
    (cNegateTree t).Defined env ∧ (cNegateTree t).eval env = -z := by
  have hstripT : -Real.pi < (t.eval env).im ∧ (t.eval env).im ≤ Real.pi := by
    simpa [he] using hstrip
  have hsubEval := differenceTree_eval_strip cTree t env (cTree_ne_zero env)
    hstripT.1 hstripT.2
  have hsubNe : (subtractTree cTree t).eval env ≠ 0 := by
    rw [hsubEval, he]
    intro hz
    have hr := congrArg Complex.re hz
    simp [Complex.sub_re] at hr
    linarith [cTree_real_negative env, hzre]
  refine ⟨cNegateTree_defined t env ht hstripT hsubNe, ?_⟩
  rw [cNegateTree_eval t env hstripT hsubNe, he]

private theorem productNegativeIHalfPlus_eval (env : Env) (x : ℝ)
    (hx : env 0 = (x : ℂ)) (hx0 : 0 ≤ x) (hx1 : x ≤ 1) :
    (productTree negativeIHalfTree expPlusTree).eval env =
      (-Complex.I / 2) * Complex.exp (Complex.I * (x : ℂ)) := by
  rw [(productPlusNegativeIHalf_parts env x hx hx0 hx1).2,
    negativeIHalf_eval_div, (expPlus_parts env x hx hx0 hx1).2]

private theorem productNegativeIHalfMinus_eval (env : Env) (x : ℝ)
    (hx : env 0 = (x : ℂ)) (hx0 : 0 ≤ x) (hx1 : x ≤ 1) :
    (productTree negativeIHalfTree expMinusTree).eval env =
      (-Complex.I / 2) * Complex.exp (-Complex.I * (x : ℂ)) := by
  rw [(productMinusNegativeIHalf_parts env x hx hx0 hx1).2,
    negativeIHalf_eval_div, (expMinus_parts env x hx hx0 hx1).2]

private theorem productHalfPlus_eval (env : Env) (x : ℝ)
    (hx : env 0 = (x : ℂ)) (hx0 : 0 ≤ x) (hx1 : x ≤ 1) :
    (productTree halfTree expPlusTree).eval env =
      ((1 / 2 : ℝ) : ℂ) * Complex.exp (Complex.I * (x : ℂ)) := by
  rw [(productPlusHalf_parts env x hx hx0 hx1).2, (half_parts env).2,
    (expPlus_parts env x hx hx0 hx1).2]

private theorem productHalfMinus_eval (env : Env) (x : ℝ)
    (hx : env 0 = (x : ℂ)) (hx0 : 0 ≤ x) (hx1 : x ≤ 1) :
    (productTree halfTree expMinusTree).eval env =
      ((1 / 2 : ℝ) : ℂ) * Complex.exp (-Complex.I * (x : ℂ)) := by
  rw [(productMinusHalf_parts env x hx hx0 hx1).2, (half_parts env).2,
    (expMinus_parts env x hx hx0 hx1).2]

private theorem sinRightStrip (env : Env) (x : ℝ)
    (hx : env 0 = (x : ℂ)) (hx0 : 0 ≤ x) (hx1 : x ≤ 1) :
    -Real.pi < ((productTree negativeIHalfTree expMinusTree).eval env).im ∧
      ((productTree negativeIHalfTree expMinusTree).eval env).im ≤ Real.pi := by
  rw [productNegativeIHalfMinus_eval env x hx hx0 hx1, sinMinus_im]
  constructor <;> nlinarith [Real.neg_one_le_cos x, Real.cos_le_one x, Real.pi_gt_three]

theorem sinTree_defined (env : Env) (x : ℝ) (hx : env 0 = (x : ℂ))
    (hx0 : 0 ≤ x) (hx1 : x ≤ 1) : sinTree.Defined env := by
  have hp := productPlusNegativeIHalf_parts env x hx hx0 hx1
  have hm := productMinusNegativeIHalf_parts env x hx hx0 hx1
  have hleftNe : (productTree negativeIHalfTree expPlusTree).eval env ≠ 0 := by
    rw [productNegativeIHalfPlus_eval env x hx hx0 hx1]
    exact mul_ne_zero (div_ne_zero (neg_ne_zero.mpr Complex.I_ne_zero) (by norm_num))
      (Complex.exp_ne_zero _)
  exact differenceTree_defined (productTree negativeIHalfTree expPlusTree)
    (productTree negativeIHalfTree expMinusTree) env hp.1 hm.1 hleftNe

theorem sinTree_eval (env : Env) (x : ℝ) (hx : env 0 = (x : ℂ))
    (hx0 : 0 ≤ x) (hx1 : x ≤ 1) : sinTree.eval env = (Real.sin x : ℂ) := by
  have hp := productPlusNegativeIHalf_parts env x hx hx0 hx1
  have hm := productMinusNegativeIHalf_parts env x hx hx0 hx1
  have hleftNe : (productTree negativeIHalfTree expPlusTree).eval env ≠ 0 := by
    rw [productNegativeIHalfPlus_eval env x hx hx0 hx1]
    exact mul_ne_zero (div_ne_zero (neg_ne_zero.mpr Complex.I_ne_zero) (by norm_num))
      (Complex.exp_ne_zero _)
  rw [sinTree, differenceTree_eval_strip
    (productTree negativeIHalfTree expPlusTree)
    (productTree negativeIHalfTree expMinusTree) env hleftNe]
  · rw [productNegativeIHalfPlus_eval env x hx hx0 hx1,
      productNegativeIHalfMinus_eval env x hx hx0 hx1]
    exact sine_euler_algebra x
  · exact (sinRightStrip env x hx hx0 hx1).1
  · exact (sinRightStrip env x hx hx0 hx1).2

private theorem cosPositive (x : ℝ) (hx0 : 0 ≤ x) (hx1 : x ≤ 1) :
    0 < Real.cos x := by
  apply Real.cos_pos_of_mem_Ioo
  constructor
  · linarith [hx0, Real.pi_pos]
  · nlinarith [hx1, Real.pi_gt_three]

private theorem cosMinusStrip (env : Env) (x : ℝ)
    (hx : env 0 = (x : ℂ)) (hx0 : 0 ≤ x) (hx1 : x ≤ 1) :
    -Real.pi < ((productTree halfTree expMinusTree).eval env).im ∧
      ((productTree halfTree expMinusTree).eval env).im ≤ Real.pi := by
  rw [productHalfMinus_eval env x hx hx0 hx1, cosMinus_im]
  constructor <;> nlinarith [Real.neg_one_le_sin x, Real.sin_le_one x, Real.pi_gt_three]

private theorem cosMinusRealPositive (env : Env) (x : ℝ)
    (hx : env 0 = (x : ℂ)) (hx0 : 0 ≤ x) (hx1 : x ≤ 1) :
    0 < ((productTree halfTree expMinusTree).eval env).re := by
  rw [productHalfMinus_eval env x hx hx0 hx1, cosMinus_re]
  exact div_pos (cosPositive x hx0 hx1) (by norm_num)

private theorem cNegateCosMinus_parts (env : Env) (x : ℝ)
    (hx : env 0 = (x : ℂ)) (hx0 : 0 ≤ x) (hx1 : x ≤ 1) :
    (cNegateTree (productTree halfTree expMinusTree)).Defined env ∧
      (cNegateTree (productTree halfTree expMinusTree)).eval env =
        -(productTree halfTree expMinusTree).eval env := by
  have hm := productMinusHalf_parts env x hx hx0 hx1
  exact cNegate_posRealParts (productTree halfTree expMinusTree) env
    ((productTree halfTree expMinusTree).eval env) hm.1 rfl
    (cosMinusStrip env x hx hx0 hx1) (cosMinusRealPositive env x hx hx0 hx1)

private theorem cosRightStrip (env : Env) (x : ℝ)
    (hx : env 0 = (x : ℂ)) (hx0 : 0 ≤ x) (hx1 : x ≤ 1) :
    -Real.pi < ((cNegateTree (productTree halfTree expMinusTree)).eval env).im ∧
      ((cNegateTree (productTree halfTree expMinusTree)).eval env).im ≤ Real.pi := by
  have hn := cNegateCosMinus_parts env x hx hx0 hx1
  rw [hn.2, productHalfMinus_eval env x hx hx0 hx1]
  simp only [Complex.neg_im]
  rw [cosMinus_im]
  constructor <;> nlinarith [Real.neg_one_le_sin x, Real.sin_le_one x, Real.pi_gt_three]

private theorem cosPlusNeZero (env : Env) (x : ℝ)
    (hx : env 0 = (x : ℂ)) (hx0 : 0 ≤ x) (hx1 : x ≤ 1) :
    (productTree halfTree expPlusTree).eval env ≠ 0 := by
  rw [productHalfPlus_eval env x hx hx0 hx1]
  apply mul_ne_zero
  · exact Complex.ofReal_ne_zero.mpr (by norm_num)
  · exact Complex.exp_ne_zero _

theorem cosTree_defined (env : Env) (x : ℝ) (hx : env 0 = (x : ℂ))
    (hx0 : 0 ≤ x) (hx1 : x ≤ 1) : cosTree.Defined env := by
  have hp := productPlusHalf_parts env x hx hx0 hx1
  have hm := cNegateCosMinus_parts env x hx hx0 hx1
  exact differenceTree_defined (productTree halfTree expPlusTree)
    (cNegateTree (productTree halfTree expMinusTree)) env hp.1 hm.1
    (cosPlusNeZero env x hx hx0 hx1)

theorem cosTree_eval (env : Env) (x : ℝ) (hx : env 0 = (x : ℂ))
    (hx0 : 0 ≤ x) (hx1 : x ≤ 1) : cosTree.eval env = (Real.cos x : ℂ) := by
  have hleftNe := cosPlusNeZero env x hx hx0 hx1
  rw [cosTree, differenceTree_eval_strip
    (productTree halfTree expPlusTree)
    (cNegateTree (productTree halfTree expMinusTree)) env hleftNe]
  · rw [productHalfPlus_eval env x hx hx0 hx1,
      (cNegateCosMinus_parts env x hx hx0 hx1).2,
      productHalfMinus_eval env x hx hx0 hx1]
    calc
      (((1 / 2 : ℝ) : ℂ) * Complex.exp (Complex.I * (x : ℂ))) -
        -(((1 / 2 : ℝ) : ℂ) * Complex.exp (-Complex.I * (x : ℂ))) =
        ((1 / 2 : ℝ) : ℂ) * Complex.exp (Complex.I * (x : ℂ)) +
          ((1 / 2 : ℝ) : ℂ) * Complex.exp (-Complex.I * (x : ℂ)) := by ring
      _ = (Real.cos x : ℂ) := cosine_euler_algebra x
  · exact (cosRightStrip env x hx hx0 hx1).1
  · exact (cosRightStrip env x hx hx0 hx1).2

#print axioms sinTree_eval
#print axioms cosTree_eval

end EML.EulerTrig
