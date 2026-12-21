import EML.Compact

/-! Exp 8: shared helpers for the generated basis-rule files `EML.Laws.Part*`. -/

namespace EML.Laws

theorem exp_one_im' : (Complex.exp 1).im = 0 := by
  rw [← Complex.ofReal_one, ← Complex.ofReal_exp]; exact Complex.ofReal_im _

/-- The macro leaf `i` is the certified 33-node tree `iCompactTree`. -/
theorem iC_eval (env : Env) : EML.Compact.iCompactTree.eval env = Complex.I :=
  (EML.Compact.i_thirty_three env).2

theorem iC_defined (env : Env) : EML.Compact.iCompactTree.Defined env :=
  (EML.Compact.i_thirty_three env).1

/-- Side conditions of `Complex.log_exp`: linear facts about imaginary parts. -/
macro "eml_bound" : tactic => `(tactic| first
  | assumption
  | linarith [Real.pi_pos]
  | (simp only [Complex.sub_im, Complex.add_im, Complex.neg_im, exp_one_im', Complex.one_im,
      Complex.exp_im, Complex.exp_re, Real.sin_zero, Real.cos_zero, mul_zero, mul_one,
      sub_zero, zero_sub, neg_neg, neg_zero, Complex.zero_im, *]; linarith [Real.pi_pos])
  | (simp [Complex.sub_im, exp_one_im', Complex.exp_im, *]; done)
  | (simp [Complex.sub_im, exp_one_im', Complex.exp_im, *]; linarith [Real.pi_pos]))

/-- Jumping-compiler conjugate-space cancellation: `exp(eml c (eml (eml c u) 1)) = u`
globally off `u = 0`, requiring no branch-cut/imaginary-part guard. -/
theorem exp_eml_log_gadget (c u : ℂ) (hu : u ≠ 0) :
    Complex.exp (EML.eml c (EML.eml (EML.eml c u) 1)) = u := by
  simp only [EML.eml, Complex.log_one, sub_zero]
  rw [Complex.exp_sub, Complex.exp_log (Complex.exp_ne_zero _),
      Complex.exp_sub, Complex.exp_log hu]
  field_simp [Complex.exp_ne_zero]

/-- Applying `eml` after the conjugate `exp-log` gadget eliminates the gadget in one rewrite. -/
theorem eml_exp_log_gadget (c u b : ℂ) (hu : u ≠ 0) :
    EML.eml (EML.eml c (EML.eml (EML.eml c u) 1)) b = u - Complex.log b := by
  change Complex.exp (EML.eml c (EML.eml (EML.eml c u) 1)) - Complex.log b = u - Complex.log b
  rw [exp_eml_log_gadget c u hu]

/-- Conjugate base normalization: inside `eml(..., b)`, the gadget's base `c` is arbitrary. -/
theorem eml_gadget_base_swap (c d u b : ℂ) (hu : u ≠ 0) :
    EML.eml (EML.eml c (EML.eml (EML.eml c u) 1)) b =
    EML.eml (EML.eml d (EML.eml (EML.eml d u) 1)) b := by
  rw [eml_exp_log_gadget c u b hu, eml_exp_log_gadget d u b hu]

/-- Right-commutativity of Log subtraction under the conjugate gadget. -/
theorem eml_gadget_right_comm (c d a u v : ℂ) (hu : EML.eml a u ≠ 0) (hv : EML.eml a v ≠ 0) :
    EML.eml (EML.eml c (EML.eml (EML.eml c (EML.eml a u)) 1)) v =
    EML.eml (EML.eml d (EML.eml (EML.eml d (EML.eml a v)) 1)) u := by
  rw [eml_exp_log_gadget c (EML.eml a u) v hu, eml_exp_log_gadget d (EML.eml a v) u hv]
  simp only [EML.eml]
  ring

/-- Strip-guarded `Log(exp u) = u` via the base-1 gadget. -/
theorem eml_log_exp_strip (u : ℂ) (hlo : -Real.pi < u.im) (hhi : u.im < Real.pi) :
    EML.eml 1 (EML.eml (EML.eml 1 (EML.eml u 1)) 1) = u := by
  exact EML.log_template_exp u ⟨hlo, hhi⟩

/-- Real numbers have real exponentials (`(exp z).im = 0` when `z.im = 0`). -/
theorem exp_im_zero_of_im_zero (z : ℂ) (hz : z.im = 0) : (Complex.exp z).im = 0 := by
  rw [Complex.exp_im, hz, Real.sin_zero, mul_zero]

/-- Boundary-sheet identity at `Im z = -π`: `log(exp z) = z + 2πi`. -/
theorem log_exp_neg_pi (z : ℂ) (hz : z.im = -Real.pi) :
    Complex.log (Complex.exp z) = z + 2 * Real.pi * Complex.I := by
  have h1 : Complex.exp z = Complex.exp (z + 2 * Real.pi * Complex.I) := by
    rw [Complex.exp_add, Complex.exp_two_pi_mul_I, mul_one]
  rw [h1, Complex.log_exp]
  · simp [hz, Real.pi_pos]
  · simp [hz]; linarith

/-- `eml u 1 = exp u` is real whenever `(exp u).im = 0`. -/
theorem eml_one_im_zero (u : ℂ) (hu : (Complex.exp u).im = 0) :
    (EML.eml u 1).im = 0 := by
  simp [EML.eml, Complex.log_one, hu]

/-- Even when `v < 0` gives `eml u v` an imaginary part of `-π`,
`exp (eml u v) = exp (exp u) / v` is still real whenever `(exp u).im = 0` and `v.im = 0`. -/
theorem exp_eml_im_zero (u v : ℂ) (hv : v ≠ 0)
    (hu : (Complex.exp u).im = 0) (hvi : v.im = 0) :
    (Complex.exp (EML.eml u v)).im = 0 := by
  rw [EML.eml, Complex.exp_sub, Complex.exp_log hv]
  have h1 : (Complex.exp (Complex.exp u)).im = 0 := exp_im_zero_of_im_zero _ hu
  rw [Complex.div_im, h1, hvi]
  ring

/-- Zero-winding theorem: if `exp a = exp b` and `|Im(a - b)| < 2π`, then `a = b`.
Instantly upgrades any `exp`-lifted (`mod 2πi`) identity to an exact identity whenever
the outer imaginary-part difference stays strictly inside `(-2π, 2π)`. -/
theorem eq_of_exp_eq_of_im_sub_lt (a b : ℂ)
    (hexp : Complex.exp a = Complex.exp b)
    (hlo : -(2 * Real.pi) < (a - b).im)
    (hhi : (a - b).im < 2 * Real.pi) : a = b := by
  obtain ⟨n, hn⟩ := Complex.exp_eq_exp_iff_exists_int.mp hexp
  have him : (a - b).im = (n : ℝ) * (2 * Real.pi) := by
    have hsub : a - b = (n : ℂ) * (2 * Real.pi * Complex.I) := by
      rw [hn]; ring
    rw [hsub]
    simp [Complex.mul_im, Complex.ofReal_re, Complex.ofReal_im, mul_comm, mul_left_comm]
  rw [him] at hlo hhi
  have hpi : (0 : ℝ) < 2 * Real.pi := by linarith [Real.pi_pos]
  have hn_gt : (-1 : ℝ) < (n : ℝ) := by nlinarith
  have hn_lt : (n : ℝ) < 1 := by nlinarith
  have hn_zero : n = 0 := by
    have h1 : (-1 : ℤ) < n := by exact_mod_cast hn_gt
    have h2 : n < (1 : ℤ) := by exact_mod_cast hn_lt
    omega
  rw [hn, hn_zero]
  simp

/-- Automatic strict `(-2π, 2π)` bound for `eml a b - eml c d` whenever `(exp a).im = (exp c).im`.
Because `-π < Im(log b) ≤ π` and `-π < Im(log d) ≤ π`, their difference is strictly in `(-2π, 2π)`. -/
theorem eml_eq_of_exp_eq_of_exp_im_eq (a b c d : ℂ)
    (hexp : Complex.exp (EML.eml a b) = Complex.exp (EML.eml c d))
    (him : (Complex.exp a).im = (Complex.exp c).im) :
    EML.eml a b = EML.eml c d := by
  apply eq_of_exp_eq_of_im_sub_lt _ _ hexp
  · have h1 := Complex.neg_pi_lt_log_im d
    have h2 := Complex.log_im_le_pi b
    simp only [EML.eml, Complex.sub_im, him]
    linarith
  · have h1 := Complex.log_im_le_pi d
    have h2 := Complex.neg_pi_lt_log_im b
    simp only [EML.eml, Complex.sub_im, him]
    linarith

/-- Zero-winding upgrade when LHS is `eml a b` with `(exp a).im = 0` and RHS `y` is real (`y.im = 0`). -/
theorem eml_eq_val_of_exp_eq_of_im_zero (a b y : ℂ)
    (hexp : Complex.exp (EML.eml a b) = Complex.exp y)
    (ha : (Complex.exp a).im = 0) (hy : y.im = 0) :
    EML.eml a b = y := by
  apply eq_of_exp_eq_of_im_sub_lt _ _ hexp
  · have h1 := Complex.log_im_le_pi b
    have hpi := Real.pi_pos
    simp only [EML.eml, Complex.sub_im, ha, hy]
    linarith
  · have h1 := Complex.neg_pi_lt_log_im b
    have hpi := Real.pi_pos
    simp only [EML.eml, Complex.sub_im, ha, hy]
    linarith

/-- Symmetric zero-winding upgrade when LHS `y` is real and RHS is `eml c d` with `(exp c).im = 0`. -/
theorem val_eq_eml_of_exp_eq_of_im_zero (y c d : ℂ)
    (hexp : Complex.exp y = Complex.exp (EML.eml c d))
    (hy : y.im = 0) (hc : (Complex.exp c).im = 0) :
    y = EML.eml c d :=
  (eml_eq_val_of_exp_eq_of_im_zero c d y hexp.symm hc hy).symm

/-- Real-exponent `eml a (eml w 1) = exp a - w` whenever `w.im = 0`.
Eliminates inner `Log(exp w)` sites even when `w` is a negative real obtained from `exp(eml u v)` with `v < 0`. -/
theorem eml_log_exp_im_zero (a w : ℂ) (hw : w.im = 0) :
    EML.eml a (EML.eml w 1) = Complex.exp a - w := by
  simp only [EML.eml, Complex.log_one, sub_zero]
  rw [Complex.log_exp]
  · linarith [Real.pi_pos]
  · linarith [Real.pi_pos]

/-- Exact top-level exponential unfolding `exp(eml a b) = exp(exp a) / b` for `b ≠ 0`,
leaving `a` and `b` folded so inner `eml` rewrite lemmas remain intact. -/
theorem exp_eml_eq_div (a b : ℂ) (hb : b ≠ 0) :
    Complex.exp (EML.eml a b) = Complex.exp (Complex.exp a) / b := by
  rw [EML.eml, Complex.exp_sub, Complex.exp_log hb]

/-- Fast O(depth) realness prover for `(exp t).im = 0`, `(eml u 1).im = 0`, and `v ≠ 0`
guards using `with_reducible` (never unfolds `Complex.exp`) + `tauto` for `hl`/`hr` projections. -/
macro "eml_im_zero_once" : tactic => `(tactic| first
  | with_reducible exact exp_one_im'
  | with_reducible exact Complex.one_im
  | exact one_ne_zero
  | with_reducible assumption
  | with_reducible apply eml_one_im_zero
  | with_reducible apply exp_eml_im_zero
  | with_reducible apply exp_im_zero_of_im_zero
  | tauto)

macro "eml_im_zero" : tactic => `(tactic| focus (repeat eml_im_zero_once))

-- ------------------------------------------------------------------ DAG + Macro O(1) Proof Helpers
-- Transparent `abbrev`s so DAG-compressed theorems are definitionally equal to raw `Tree.eml` laws,
-- while `mExp_eval / mSub_eval / mGadgEml_eval` collapse macro gadgets in O(1) without AST blowup!

abbrev mExp (a : Tree) : Tree := Tree.eml a Tree.one
abbrev mLog1 (u : Tree) : Tree := Tree.eml Tree.one (Tree.eml (Tree.eml Tree.one u) Tree.one)
abbrev mGadg (c u : Tree) : Tree := Tree.eml c (Tree.eml (Tree.eml c u) Tree.one)
abbrev mSub (u v : Tree) : Tree := Tree.eml (mLog1 u) v
abbrev mGadgEml (c u v : Tree) : Tree := Tree.eml (mGadg c u) v

theorem mExp_eval (a : Tree) (env : Env) :
    (mExp a).eval env = Complex.exp (a.eval env) := by
  simp only [mExp, Tree.eval, EML.eml, Complex.log_one, sub_zero]

theorem mSub_eval (u v : Tree) (env : Env) (hu : u.eval env ≠ 0) :
    (mSub u v).eval env = u.eval env - Complex.log (v.eval env) := by
  simpa only [mSub, mLog1, Tree.eval] using eml_exp_log_gadget 1 (u.eval env) (v.eval env) hu

theorem mGadgEml_eval (c u v : Tree) (env : Env) (hu : u.eval env ≠ 0) :
    (mGadgEml c u v).eval env = u.eval env - Complex.log (v.eval env) := by
  simpa only [mGadgEml, mGadg, Tree.eval] using eml_exp_log_gadget (c.eval env) (u.eval env) (v.eval env) hu

theorem exp_mLog1_eval (u : Tree) (env : Env) (hu : u.eval env ≠ 0) :
    Complex.exp ((mLog1 u).eval env) = u.eval env := by
  simpa only [mLog1, Tree.eval] using exp_eml_log_gadget 1 (u.eval env) hu

theorem exp_mGadg_eval (c u : Tree) (env : Env) (hu : u.eval env ≠ 0) :
    Complex.exp ((mGadg c u).eval env) = u.eval env := by
  simpa only [mGadg, Tree.eval] using exp_eml_log_gadget (c.eval env) (u.eval env) hu

theorem mLog1_u_ne_zero {u : Tree} {env : Env} (h : (mLog1 u).Defined env) : u.eval env ≠ 0 :=
  h.2.1.1.2.2

theorem mGadg_u_ne_zero {c u : Tree} {env : Env} (h : (mGadg c u).Defined env) : u.eval env ≠ 0 :=
  h.2.1.1.2.2

theorem mSub_u_ne_zero {u v : Tree} {env : Env} (h : (mSub u v).Defined env) : u.eval env ≠ 0 :=
  h.1.2.1.1.2.2

theorem mGadgEml_u_ne_zero {c u v : Tree} {env : Env} (h : (mGadgEml c u v).Defined env) : u.eval env ≠ 0 :=
  h.1.2.1.1.2.2

end EML.Laws
