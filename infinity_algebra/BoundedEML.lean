import Mathlib.Analysis.SpecialFunctions.Exp

-- Pointwise inner node of the depth-two probe. Its logarithm exists
-- for every real gap. Any lift of that node obeys the same modulus test.
theorem innerUnit (d r : ℝ) (hr : 0 < r) :
    (d : ℂ) + (r : ℂ) * Complex.I ≠ 0 := by
  intro h
  have hi := congrArg Complex.im h
  simp at hi
  exact hr.ne' hi

theorem probeGap (d r : ℝ) (hr : 0 < r)
    (a b : ℂ) (ha : Complex.exp a = (r : ℂ) * Complex.I)
    (hb : Complex.exp b = (d : ℂ) + (r : ℂ) * Complex.I)
    (hd : r * Real.exp 1 ≤ |d|) : (a - b).re ≤ -1 := by
  have h : Real.exp (a.re + 1) ≤ Real.exp b.re := by
    rw [Real.exp_add, ← Complex.norm_exp, ← Complex.norm_exp, ha, hb, norm_mul,
        Complex.norm_I, mul_one, Complex.norm_real, Real.norm_eq_abs, abs_of_pos hr]
    apply le_trans hd
    simpa using Complex.abs_re_le_norm ((d : ℂ) + (r : ℂ) * Complex.I)
  have hh := Real.exp_le_exp.mp h
  rw [Complex.sub_re, sub_le_iff_le_add, neg_add_eq_sub]
  exact le_sub_iff_add_le.mpr hh

-- w is the log consumed by the final node. If it is not the
-- induced lift, recovery still holds after one more exponential.
theorem recoverModulo (a h w : ℂ)
    (hw : Complex.exp w = Complex.exp (Complex.exp a - h)) :
    Complex.exp (Complex.exp a - w) = Complex.exp h := by
  rw [Complex.exp_sub, hw, Complex.exp_sub, div_div_eq_mul_div,
      mul_div_cancel_left₀ _ (Complex.exp_ne_zero _)]

theorem recoverInduced (a h : ℂ) :
    Complex.exp a - (Complex.exp a - h) = h := sub_sub_cancel _ _

-- For f = t exp(exp(-t²)) and g = t the inner value at f is
-- -exp(-t²) + i exp(-t²-1). The estimate holds on every sheet.
theorem gaussianProbeGap (t : ℝ) (a b : ℂ)
    (ha : Complex.exp a = (Real.exp (-(t^2) - 1) : ℂ) * Complex.I)
    (hb : Complex.exp b = (↑(-Real.exp (-(t^2))) : ℂ) +
        (Real.exp (-(t^2) - 1) : ℂ) * Complex.I) :
    (a - b).re ≤ -1 := by
  apply probeGap (-Real.exp (-(t^2))) (Real.exp (-(t^2) - 1))
    (Real.exp_pos _) a b ha hb
  rw [← Real.exp_add, sub_add_cancel, abs_neg, abs_of_pos (Real.exp_pos _)]
