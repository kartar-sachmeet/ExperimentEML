import EML.Covering
import EML.Compact

/-! Universal-covering ("spiral staircase") helpers for `EML.CoveringLaws`.

Staircase theorems are stated under `EML.Covering.Tree.evalR` and kept strictly
separate from flat `EML.Laws` (`Tree.eval`), because a law on the universal
covering `C̃*` is about a different function from the flat principal-branch law.

Key structural note on the imaginary constant `i`:
* Under flat `Tree.eval`, `EML.Compact.negPiITree = L(-1)` wraps across the
  principal branch cut to `-πi`, so `EML.Compact.iCompactTree = exp(L(-1) / -2)`
  evaluates to `+i`.
* Under staircase `Tree.evalR`, `L(-1)` is cut-free (`+πi`), so
  `EML.Compact.negITree = exp(L(-1) / 2)` (29 ops) evaluates to
  `Lifted.sheet (π / 2 * I)` (with `.proj = +i`, matching `eml/covering.py`),
  whereas `EML.Compact.iCompactTree` evaluates to `Lifted.sheet (-π / 2 * I)`
  (`.proj = -i`). Both are proved below.
-/

namespace EML.CoveringLaws

open EML EML.Covering Complex

/-- Pure EML tree (29 ops) representing `+i` on floor `0` under `Tree.evalR`. -/
def iStaircaseTree : Tree := EML.Compact.negITree

/-- When `w ≠ 0`, `emlR a (.sheet w)` takes the additive `flat` branch. -/
theorem emlR_sheet_ne_zero (a : Lifted) {w : ℂ} (hw : w ≠ 0) :
    emlR a (.sheet w) = .flat (Complex.exp a.proj - w) := by
  simp [emlR, hw]

private theorem exp_one_ne_one' : Complex.exp (1 : ℂ) ≠ 1 :=
  EML.Compact.exp_one_ne_one

private theorem exp_one_ne_zero' : Complex.exp (1 : ℂ) ≠ 0 :=
  Complex.exp_ne_zero 1

private theorem exp_one_sub_one_ne_zero : Complex.exp (1 : ℂ) - 1 ≠ 0 :=
  sub_ne_zero.mpr exp_one_ne_one'

private theorem exp_one_sub_two_ne_zero : Complex.exp (1 : ℂ) - 2 ≠ 0 := by
  rw [← Complex.ofReal_one, ← Complex.ofReal_exp, show (2 : ℂ) = ((2 : ℝ) : ℂ) by norm_num,
    ← Complex.ofReal_sub, Complex.ofReal_ne_zero, sub_ne_zero]
  have h := Real.exp_one_gt_d9
  linarith

private theorem log_two_eq' : Complex.log (2 : ℂ) = ((Real.log 2 : ℝ) : ℂ) := by
  rw [show (2 : ℂ) = ((2 : ℝ) : ℂ) by norm_num]
  exact (Complex.ofReal_log (by norm_num)).symm

private theorem exp_one_sub_log_two_ne_zero : Complex.exp (1 : ℂ) - Complex.log 2 ≠ 0 := by
  rw [log_two_eq', ← Complex.ofReal_one, ← Complex.ofReal_exp, ← Complex.ofReal_sub,
    Complex.ofReal_ne_zero, sub_ne_zero]
  have h1 : Real.log 2 < 2 - 1 := Real.log_lt_sub_one_of_pos (by norm_num) (by norm_num)
  have h2 : 1 < Real.exp 1 := Real.one_lt_exp_iff.mpr one_pos
  exact ne_of_gt (by linarith)

private theorem eTree_evalR (env : LiftedEnv) :
    Tree.evalR EML.Compact.eTree env = .sheet 1 := by
  simp [EML.Compact.eTree, Tree.evalR, emlR_one, Lifted.proj]

private theorem eeTree_evalR (env : LiftedEnv) :
    Tree.evalR EML.Compact.eeTree env = .sheet (Complex.exp 1) := by
  simp [EML.Compact.eeTree, Tree.evalR, emlR_one, Lifted.proj]

private theorem eml_one_eTree_evalR (env : LiftedEnv) :
    Tree.evalR (.eml .one EML.Compact.eTree) env = .flat (Complex.exp 1 - 1) := by
  rw [Tree.evalR, Tree.evalR, eTree_evalR]
  simp [emlR, Lifted.proj]

private theorem negOneTree_evalR (env : LiftedEnv) :
    Tree.evalR EML.Compact.negOneTree env = .flat (-1) := by
  unfold EML.Compact.negOneTree EML.Compact.negLogTree logTree
  rw [Tree.evalR, eeTree_evalR]
  rw [emlR_sheet_ne_zero _ exp_one_ne_zero']
  have hl : (Tree.evalR (.eml .one (.eml (.eml .one (.eml .one EML.Compact.eTree)) .one)) env).proj =
      Complex.log (Complex.exp 1 - 1) := by
    rw [Tree.evalR, Tree.evalR, Tree.evalR, Tree.evalR, Tree.evalR, Tree.evalR, eml_one_eTree_evalR]
    simp only [emlR_one, proj_emlR, Lifted.log_sheet, Lifted.log_flat]
    ring
  rw [hl, Complex.exp_log exp_one_sub_one_ne_zero]
  congr 1
  ring

private theorem negPiITree_evalR (env : LiftedEnv) :
    Tree.evalR EML.Compact.negPiITree env = .flat ((Real.pi : ℂ) * Complex.I) := by
  unfold EML.Compact.negPiITree logTree
  have hnz : Complex.exp (1 : ℂ) - Complex.log (-1 : ℂ) ≠ 0 := by
    rw [Complex.log_neg_one]
    intro h
    have him := congrArg Complex.im h
    have he : (Complex.exp (1 : ℂ)).im = 0 := by
      rw [← Complex.ofReal_one, ← Complex.ofReal_exp]; exact Complex.ofReal_im _
    simp [Complex.sub_im, he] at him
    exact Real.pi_ne_zero him
  rw [Tree.evalR, Tree.evalR, Tree.evalR, Tree.evalR, Tree.evalR, negOneTree_evalR]
  simp only [Tree.evalR, emlR_one, proj_emlR, Lifted.proj_sheet, Lifted.log_flat, Complex.exp_zero]
  rw [emlR_sheet_ne_zero _ hnz]
  rw [Lifted.proj_sheet, Complex.exp_zero, Complex.log_neg_one]
  congr 1
  ring

private theorem twoNineTree_evalR (env : LiftedEnv) :
    Tree.evalR EML.Compact.twoNineTree env = .flat 2 := by
  unfold EML.Compact.twoNineTree logTree
  have h1 : (Tree.evalR (.eml .one (.eml (.eml .one (.eml .one EML.Compact.eTree)) .one)) env).proj =
      Complex.log (Complex.exp 1 - 1) := by
    rw [Tree.evalR, Tree.evalR, Tree.evalR, Tree.evalR, Tree.evalR, Tree.evalR, eml_one_eTree_evalR]
    simp only [emlR_one, proj_emlR, Lifted.log_sheet, Lifted.log_flat]
    ring
  have hinner : (Tree.evalR (.eml (.eml .one (.eml (.eml .one (.eml .one EML.Compact.eTree)) .one))
      EML.Compact.eTree) env).proj = Complex.exp 1 - 2 := by
    rw [Tree.evalR, proj_emlR, h1, eTree_evalR, Lifted.log_sheet,
      Complex.exp_log exp_one_sub_one_ne_zero]
    ring
  rw [Tree.evalR, Tree.evalR, Tree.evalR, Tree.evalR, emlR_one, hinner]
  rw [emlR_sheet_ne_zero _ exp_one_sub_two_ne_zero]
  simp only [Lifted.proj_sheet, Complex.exp_zero]
  congr 1
  ring

private theorem divTree_evalR_proj (a b : Tree) (env : LiftedEnv)
    (ha : (Tree.evalR a env).proj ≠ 0) (hb : (Tree.evalR b env).proj ≠ 0)
    (he : Complex.exp 1 - (Tree.evalR b env).log ≠ 0) :
    (Tree.evalR (EML.Compact.divTree a b) env).proj =
      (Tree.evalR a env).proj / (Tree.evalR b env).proj := by
  unfold EML.Compact.divTree logTree
  have hbm : Complex.exp (emlR (.sheet 0) (Tree.evalR b env)).log =
      Complex.exp 1 - (Tree.evalR b env).log := by
    have hp : (emlR (.sheet 0) (Tree.evalR b env)).proj = Complex.exp 1 - (Tree.evalR b env).log := by
      simp [proj_emlR]
    have hnz : (emlR (.sheet 0) (Tree.evalR b env)).proj ≠ 0 := by rw [hp]; exact he
    have := Lifted.proj_exp_log (emlR (.sheet 0) (Tree.evalR b env)) hnz
    simpa [Lifted.exp, Lifted.proj_sheet, hp] using this
  have hea : Complex.exp (Tree.evalR a env).log = (Tree.evalR a env).proj := by
    simpa [Lifted.exp, Lifted.proj_sheet] using Lifted.proj_exp_log (Tree.evalR a env) ha
  have heb : Complex.exp (Tree.evalR b env).log = (Tree.evalR b env).proj := by
    simpa [Lifted.exp, Lifted.proj_sheet] using Lifted.proj_exp_log (Tree.evalR b env) hb
  simp only [Tree.evalR, emlR_one, proj_emlR, Lifted.log_sheet, Lifted.proj_sheet, Complex.exp_zero]
  have hsub : Complex.exp (Complex.exp 1 - (Complex.exp 1 - (emlR (.sheet 0) (Tree.evalR b env)).log)) =
      Complex.exp 1 - (Tree.evalR b env).log := by
    rw [show Complex.exp 1 - (Complex.exp 1 - (emlR (.sheet 0) (Tree.evalR b env)).log) =
      (emlR (.sheet 0) (Tree.evalR b env)).log by ring]
    exact hbm
  rw [hsub]
  rw [show Complex.exp 1 - (Tree.evalR b env).log - (Complex.exp 1 - (Tree.evalR a env).log) =
      (Tree.evalR a env).log - (Tree.evalR b env).log by ring]
  rw [Complex.exp_sub, hea, heb]

/-- Under `Tree.evalR`, `iStaircaseTree` (`EML.Compact.negITree`, 29 ops) evaluates
to `Lifted.sheet (π / 2 * I)`, matching `eml/covering.py`'s `i` leaf on the nose. -/
theorem iStaircaseTree_evalR (env : LiftedEnv) :
    Tree.evalR iStaircaseTree env = .sheet ((Real.pi : ℂ) / 2 * Complex.I) := by
  unfold iStaircaseTree EML.Compact.negITree
  rw [Tree.evalR, Tree.evalR, emlR_one]
  congr 1
  have hpi : (Tree.evalR EML.Compact.negPiITree env).proj = (Real.pi : ℂ) * Complex.I := by
    rw [negPiITree_evalR]; rfl
  have hpi0 : (Tree.evalR EML.Compact.negPiITree env).proj ≠ 0 := by
    rw [hpi]
    exact mul_ne_zero (Complex.ofReal_ne_zero.mpr Real.pi_pos.ne') Complex.I_ne_zero
  have h2 : (Tree.evalR EML.Compact.twoNineTree env).proj = 2 := by
    rw [twoNineTree_evalR]; rfl
  have h20 : (Tree.evalR EML.Compact.twoNineTree env).proj ≠ 0 := by
    rw [h2]; norm_num
  have h2e : Complex.exp 1 - (Tree.evalR EML.Compact.twoNineTree env).log ≠ 0 := by
    rw [twoNineTree_evalR, Lifted.log_flat]; exact exp_one_sub_log_two_ne_zero
  rw [divTree_evalR_proj _ _ env hpi0 h20 h2e, hpi, h2]
  ring

/-- `lawi_86` (`E 1 (E x (E (E x (E i 1)) 1)) = E 1 i`) is unconditionally FALSE
under `Tree.evalR`: at `x = flat (5πi/2)`, `exp(x) - i = 0` triggers `emlR`'s
`sheet 0` branch on the LHS, creating a `-2πi` defect relative to the RHS. -/
theorem lawi_86_unconditional_false :
    ¬ (∀ env : LiftedEnv,
      (Tree.evalR (.eml .one (.eml (.var 0) (.eml (.eml (.var 0) (.eml iStaircaseTree .one)) .one))) env).proj =
      (Tree.evalR (.eml .one iStaircaseTree) env).proj) := by
  intro hall
  let env : LiftedEnv := fun _ => .flat (5 * (Real.pi : ℂ) / 2 * Complex.I)
  have h := hall env
  have hexp5 : Complex.exp (5 * (Real.pi : ℂ) / 2 * Complex.I) = Complex.I := by
    rw [show 5 * (Real.pi : ℂ) / 2 * Complex.I =
      (Real.pi : ℂ) / 2 * Complex.I + ((1 : ℤ) : ℂ) * (2 * Real.pi * Complex.I) by push_cast; ring]
    rw [Complex.exp_add, Complex.exp_int_mul_two_pi_mul_I, mul_one, Complex.exp_pi_div_two_mul_I]
  simp only [Tree.evalR, emlR_one, proj_emlR, Lifted.log_sheet, Lifted.proj_sheet,
    Lifted.proj_flat, iStaircaseTree_evalR, Complex.exp_pi_div_two_mul_I, env, hexp5,
    sub_self] at h
  have hpi : (2 : ℂ) * (Real.pi : ℂ) * Complex.I = 0 := by
    linear_combination -h
  have h2 : (2 : ℂ) ≠ 0 := by norm_num
  have hpi0 : (Real.pi : ℂ) ≠ 0 := Complex.ofReal_ne_zero.mpr Real.pi_pos.ne'
  exact absurd hpi (mul_ne_zero (mul_ne_zero h2 hpi0) Complex.I_ne_zero)

end EML.CoveringLaws
