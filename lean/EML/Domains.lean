import EML.Basic

namespace EML

/-- The three-operation EML encoding of the principal logarithm. -/
def logTree (t : Tree) : Tree :=
  .eml .one (.eml (.eml .one t) .one)

/-- The template is defined precisely when its argument subtree is defined
and its value is nonzero. -/
theorem defined_logTree (t : Tree) (env : Env)
    (ht : t.Defined env) (hnz : t.eval env ≠ 0) :
    (logTree t).Defined env := by
  simp [logTree, Tree.Defined, Tree.eval, eml, Complex.log_one, ht, hnz]

theorem logTree_defined_iff (t : Tree) (env : Env) :
    (logTree t).Defined env ↔ t.Defined env ∧ t.eval env ≠ 0 := by
  simp [logTree, Tree.Defined, Tree.eval, eml, Complex.log_one]

/-- On the principal-log domain, the EML template evaluates to `Complex.log`. -/
theorem eval_logTree (t : Tree) (env : Env)
    (hcut : OffCut (t.eval env)) :
    (logTree t).eval env = Complex.log (t.eval env) := by
  exact log_template (t.eval env) hcut.2

theorem logTree_eval (t : Tree) (env : Env)
    (hcut : OffCut (t.eval env)) :
    (logTree t).eval env = Complex.log (t.eval env) :=
  eval_logTree t env hcut

/-- A real complex number strictly greater than one. -/
def RealGtOne (z : ℂ) : Prop := z.im = 0 ∧ 1 < z.re

def PositiveReal (z : ℂ) : Prop := z.im = 0 ∧ 0 < z.re

/-- A complex value known to be real, with no sign assumption. -/
def RealValue (z : ℂ) : Prop := z.im = 0

/-- A real value strictly greater than `exp 1`. -/
def RealGtExpOne (z : ℂ) : Prop := z.im = 0 ∧ Real.exp 1 < z.re

theorem log_exp_of_real {z : ℂ} (hz : RealValue z) :
    Complex.log (Complex.exp z) = z := by
  change z.im = 0 at hz
  exact Complex.log_exp (by rw [hz]; exact neg_lt_zero.mpr Real.pi_pos)
    (by rw [hz]; exact le_of_lt Real.pi_pos)

theorem positiveReal_of_realGtOne {z : ℂ} (hz : RealGtOne z) : PositiveReal z :=
  ⟨hz.1, by linarith [hz.2]⟩

theorem positiveReal_of_realGtExpOne {z : ℂ} (hz : RealGtExpOne z) : PositiveReal z :=
  ⟨hz.1, by have h : 0 < Real.exp 1 := Real.exp_pos 1; linarith [hz.2]⟩

theorem realGtOne_of_realGtExpOne {z : ℂ} (hz : RealGtExpOne z) : RealGtOne z :=
  ⟨hz.1, by have h : 1 < Real.exp 1 := Real.one_lt_exp_iff.mpr (by norm_num); linarith [hz.2]⟩

theorem positiveReal_exp_of_real {z : ℂ} (hz : RealValue z) :
    PositiveReal (Complex.exp z) := by
  change z.im = 0 at hz
  have hz' : z = (z.re : ℝ) := by
    apply Complex.ext <;> simp [RealValue, hz]
  rw [hz', ← Complex.ofReal_exp]
  exact ⟨by simp, Real.exp_pos _⟩

theorem realGtOne_exp_of_positiveReal {z : ℂ} (hz : PositiveReal z) :
    RealGtOne (Complex.exp z) := by
  have hz' : z = (z.re : ℝ) := by
    apply Complex.ext <;> simp [hz.1]
  rw [hz', ← Complex.ofReal_exp]
  exact ⟨by simp, by rw [Complex.ofReal_re]; exact Real.one_lt_exp_iff.mpr hz.2⟩

theorem realGtExpOne_exp_of_realGtOne {z : ℂ} (hz : RealGtOne z) :
    RealGtExpOne (Complex.exp z) := by
  have hz' : z = (z.re : ℝ) := by
    apply Complex.ext <;> simp [hz.1]
  rw [hz', ← Complex.ofReal_exp]
  exact ⟨by simp, by rw [Complex.ofReal_re]; exact Real.exp_lt_exp.mpr hz.2⟩

theorem realGtOne_log_of_realGtExpOne {z : ℂ} (hz : RealGtExpOne z) :
    RealGtOne (Complex.log z) := by
  have hz' : z = (z.re : ℝ) := by
    apply Complex.ext <;> simp [hz.1]
  rw [hz']
  rw [← Complex.ofReal_log (le_of_lt (by have h := Real.exp_pos 1; linarith [hz.2]))]
  refine ⟨by simp, ?_⟩
  rw [Complex.ofReal_re]
  exact (Real.lt_log_iff_exp_lt (by have h := Real.exp_pos 1; linarith [hz.2])).2 hz.2

theorem offCut_of_realGtOne {z : ℂ} (hz : RealGtOne z) : OffCut z := by
  refine ⟨?_, ?_⟩
  · intro hzero
    have : z.re = 0 := by simpa using congrArg Complex.re hzero
    linarith [hz.2]
  · rw [Complex.log_im]
    rw [show z = (z.re : ℝ) by
      apply Complex.ext
      · simp
      · simp [hz.1]]
    rw [Complex.arg_ofReal_of_nonneg (le_of_lt (by linarith [hz.2]))]
    exact Real.pi_pos

theorem realGtOne_offCut {z : ℂ} (hz : RealGtOne z) : OffCut z :=
  offCut_of_realGtOne hz

theorem positiveReal_log_of_realGtOne {z : ℂ} (hz : RealGtOne z) :
    PositiveReal (Complex.log z) := by
  have hz' : z = (z.re : ℝ) := by
    apply Complex.ext
    · simp
    · simp [hz.1]
  rw [hz']
  rw [← Complex.ofReal_log (le_of_lt (by linarith [hz.2]))]
  constructor
  · simp
  · rw [Complex.ofReal_re]
    exact Real.log_pos (by linarith [hz.2])

theorem offCut_of_positiveReal {z : ℂ} (hz : PositiveReal z) : OffCut z := by
  refine ⟨?_, ?_⟩
  · intro hzero
    have : z.re = 0 := by simpa using congrArg Complex.re hzero
    linarith [hz.2]
  · rw [Complex.log_im]
    rw [show z = (z.re : ℝ) by
      apply Complex.ext
      · simp
      · simp [hz.1]]
    rw [Complex.arg_ofReal_of_nonneg (le_of_lt hz.2)]
    exact Real.pi_pos

theorem real_log_of_positiveReal {z : ℂ} (hz : PositiveReal z) :
    (Complex.log z).im = 0 := by
  have hz' : z = (z.re : ℝ) := by
    apply Complex.ext
    · simp
    · simp [hz.1]
  rw [hz']
  rw [← Complex.ofReal_log (le_of_lt hz.2)]
  simp

theorem real_eml_of_real_of_positive {a b : ℂ} (ha : RealValue a)
    (hb : PositiveReal b) : (eml a b).im = 0 := by
  change a.im = 0 at ha
  rw [eml, Complex.sub_im]
  rw [Complex.exp_im]
  rw [real_log_of_positiveReal hb]
  simp [ha]

theorem offCut_log_of_realGtOne {z : ℂ} (hz : RealGtOne z) :
    OffCut (Complex.log z) :=
  offCut_of_positiveReal (positiveReal_log_of_realGtOne hz)

/-- Definedness of the logarithm template, in the form convenient for a
structural traversal of intermediate expressions. -/
theorem defined_logTree_of_offCut (t : Tree) (env : Env)
    (ht : t.Defined env) (hcut : OffCut (t.eval env)) :
    (logTree t).Defined env :=
  defined_logTree t env ht hcut.1

end EML
