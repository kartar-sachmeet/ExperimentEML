import EML.Ladder
import EML.RealArithmetic

/-! # Transformer math as EML trees: GELU (tanh form)

The tanh approximation used by GPT-2 and BERT,
`GELU(x) = x/2 · (1 + tanh(k(x + α x³)))`, `k = √(2/π)`, `α = 0.044715`,
is elementary.  Since `1 + tanh u = 2 / (1 + e^{-2u})`, it is
`x / (1 + e^{-2k(x + α x³)})`, which the certified gadgets compute without a
`tanh` tree: `geluTree x c a` with constant trees `c = -2k` and `a = α`.

The theorem is stated for any constant trees with those values (the
dictionary compiles them with binary integer circuits); the structure is
proved for every real `x ≠ 0` off the gadget guards (`GELU(0) = 0`). -/

namespace EML.Transformer

open EML EML.Arithmetic EML.Compact EML.Ladder

/-- `x / (exp(c · x · (1 + a · x²)) + 1)`. -/
def geluTree (x c a : Tree) : Tree :=
  divTree x (expPlusOneTree (mulTree c (mulTree x (plusOneTree (mulTree a (squareTree x))))))

theorem one_add_tanh (u : ℂ) (h : Complex.exp (-2 * u) + 1 ≠ 0) :
    1 + Complex.tanh u = 2 / (Complex.exp (-2 * u) + 1) := by
  have he := Complex.exp_ne_zero u
  have h2 : Complex.exp (-2 * u) = (Complex.exp u)⁻¹ ^ 2 := by
    rw [← Complex.exp_neg, ← Complex.exp_nat_mul]; push_cast; ring_nf
  rw [h2] at h ⊢
  have hc : Complex.exp u + (Complex.exp u)⁻¹ ≠ 0 := by
    intro hc; apply h
    have : (Complex.exp u)⁻¹ ^ 2 + 1 = (Complex.exp u)⁻¹ * (Complex.exp u + (Complex.exp u)⁻¹) := by
      field_simp; ring
    rw [this, hc, mul_zero]
  have h3 : 1 + Complex.exp u ^ 2 ≠ 0 := by
    intro h3; apply hc
    have : Complex.exp u + (Complex.exp u)⁻¹ = (1 + Complex.exp u ^ 2) / Complex.exp u := by
      field_simp; ring
    rw [this, h3, zero_div]
  rw [Complex.tanh_eq_sinh_div_cosh, Complex.sinh, Complex.cosh, Complex.exp_neg]
  generalize Complex.exp u = E at *
  have h4 : E ^ 2 + 1 ≠ 0 := by rwa [add_comm]
  have h5 : E ^ 2 + E ^ 4 ≠ 0 := by
    rw [show E ^ 2 + E ^ 4 = E ^ 2 * (1 + E ^ 2) by ring]
    exact mul_ne_zero (pow_ne_zero 2 he) h3
  rw [div_div_div_cancel_right₀ (two_ne_zero), eq_div_iff h, one_add_div hc]
  field_simp
  ring_nf
  rw [show E ^ 2 * (E ^ 2 + E ^ 4)⁻¹ * 2 + E ^ 4 * (E ^ 2 + E ^ 4)⁻¹ * 2 =
      (E ^ 2 + E ^ 4) * (E ^ 2 + E ^ 4)⁻¹ * 2 by ring, mul_inv_cancel₀ h5, one_mul]

theorem gelu_spec (x c a : Tree) (env : Env) (hx : x.Defined env) (hc : c.Defined env)
    (ha : a.Defined env) (r k α : ℝ) (hr : x.eval env = r) (hcv : c.eval env = -2 * k)
    (hav : a.eval env = α) (hr0 : r ≠ 0) (hk0 : k ≠ 0) (hα : 0 < α)
    (hre : (r : ℂ) ≠ Complex.exp (Complex.exp 1))
    (hae : (α : ℂ) ≠ Complex.exp (Complex.exp 1))
    (hce : ((-2 * k : ℝ) : ℂ) ≠ Complex.exp (Complex.exp 1))
    (hde : Complex.exp (((-2 * k * (r * (1 + α * r ^ 2))) : ℝ)) + 1 ≠
      Complex.exp (Complex.exp 1)) :
    (geluTree x c a).Defined env ∧
      (geluTree x c a).eval env = ((r / 2 * (1 + Real.tanh (k * (r + α * r ^ 3))) : ℝ) : ℂ) := by
  have hx0 : x.eval env ≠ 0 := by rw [hr]; exact_mod_cast hr0
  have hxg : Complex.exp 1 - Complex.log (x.eval env) ≠ 0 := by rw [hr]; exact guard_of_ne hre
  -- x²
  have hsq : (squareTree x).eval env = ((r ^ 2 : ℝ) : ℂ) := by
    rw [squareTree_eval x env hx0 hxg, hr]; push_cast; ring
  have hsqd : (squareTree x).Defined env := mulTree_defined x x env hx hx hx0 hx0 hxg
  have hsq0 : (squareTree x).eval env ≠ 0 := by rw [hsq]; exact_mod_cast pow_ne_zero 2 hr0
  -- α x²
  have ha0 : a.eval env ≠ 0 := by rw [hav]; exact_mod_cast hα.ne'
  have hag : Complex.exp 1 - Complex.log (a.eval env) ≠ 0 := by rw [hav]; exact guard_of_ne hae
  have hm1 := mulTree_eval a (squareTree x) env ha0 hsq0 hag
  have hm1d := mulTree_defined a (squareTree x) env ha hsqd ha0 hsq0 hag
  have hm1v : (mulTree a (squareTree x)).eval env = ((α * r ^ 2 : ℝ) : ℂ) := by
    rw [hm1, hav, hsq]; push_cast; ring
  have hm10 : (mulTree a (squareTree x)).eval env ≠ 0 := by
    rw [hm1v]; exact_mod_cast mul_ne_zero hα.ne' (pow_ne_zero 2 hr0)
  -- 1 + α x²
  have hp := plusOneTree_eval _ env hm10
  have hpd := plusOneTree_defined _ env hm1d hm10
  have hpos : 0 < 1 + α * r ^ 2 := by positivity
  have hpv : (plusOneTree (mulTree a (squareTree x))).eval env = ((1 + α * r ^ 2 : ℝ) : ℂ) := by
    rw [hp, hm1v]; push_cast; ring
  have hp0 : (plusOneTree (mulTree a (squareTree x))).eval env ≠ 0 := by
    rw [hpv]; exact_mod_cast hpos.ne'
  -- x (1 + α x²)
  have hm2 := mulTree_eval x _ env hx0 hp0 hxg
  have hm2d := mulTree_defined x _ env hx hpd hx0 hp0 hxg
  have hm2v : (mulTree x (plusOneTree (mulTree a (squareTree x)))).eval env =
      ((r * (1 + α * r ^ 2) : ℝ) : ℂ) := by rw [hm2, hr, hpv]; push_cast; ring
  have hm20 : (mulTree x (plusOneTree (mulTree a (squareTree x)))).eval env ≠ 0 := by
    rw [hm2v]; exact_mod_cast mul_ne_zero hr0 hpos.ne'
  -- c · x (1 + α x²)
  have hc0 : c.eval env ≠ 0 := by rw [hcv]; exact_mod_cast mul_ne_zero (by norm_num) hk0
  have hcg : Complex.exp 1 - Complex.log (c.eval env) ≠ 0 := by
    rw [hcv]; exact guard_of_ne (by exact_mod_cast hce)
  have hm3 := mulTree_eval c _ env hc0 hm20 hcg
  have hm3d := mulTree_defined c _ env hc hm2d hc0 hm20 hcg
  have hm3v : (mulTree c (mulTree x (plusOneTree (mulTree a (squareTree x))))).eval env =
      ((-2 * k * (r * (1 + α * r ^ 2)) : ℝ) : ℂ) := by rw [hm3, hcv, hm2v]; push_cast; ring
  -- exp(...) + 1, then x / that
  have hD := expPlusOneTree_eval (mulTree c (mulTree x (plusOneTree (mulTree a (squareTree x))))) env
  have hDd := expPlusOneTree_defined _ env hm3d
  rw [hm3v] at hD
  have hDpos : 0 < Real.exp (-2 * k * (r * (1 + α * r ^ 2))) + 1 := by positivity
  have hD0 : (expPlusOneTree (mulTree c (mulTree x (plusOneTree (mulTree a
      (squareTree x)))))).eval env ≠ 0 := by
    rw [hD, ← Complex.ofReal_exp]; exact_mod_cast hDpos.ne'
  have hDg : Complex.exp 1 - Complex.log ((expPlusOneTree (mulTree c (mulTree x (plusOneTree
      (mulTree a (squareTree x)))))).eval env) ≠ 0 := by rw [hD]; exact guard_of_ne hde
  refine ⟨divTree_defined _ _ env hx hDd hx0 hD0 hDg, ?_⟩
  rw [geluTree, divTree_eval _ _ env hx0 hD0 hDg, hD, hr]
  set u : ℝ := k * (r + α * r ^ 3)
  have hu : ((-2 * k * (r * (1 + α * r ^ 2)) : ℝ) : ℂ) = -2 * (u : ℂ) := by
    simp only [u]; push_cast; ring
  have hden : Complex.exp (-2 * (u : ℂ)) + 1 ≠ 0 := by
    rw [← hu, ← Complex.ofReal_exp]; exact_mod_cast hDpos.ne'
  rw [hu]
  push_cast
  rw [← Complex.ofReal_tanh, Complex.ofReal_tanh, one_add_tanh _ hden]
  field_simp

/-! Total real arithmetic for zeros and constant layer-normalization inputs.
The positive decomposition is the one used by `RealArithmetic`; the lifted
sum/difference recipes avoid its very large cancelling exponential values. -/

def positiveProductTotalTree (a b : Tree) : Tree :=
  .eml (addTotalTree (logTree a) (logTree b)) .one

def mulTotalTree (a b : Tree) : Tree :=
  let p := Tree.eml a .one
  let r := Tree.eml b .one
  let q := subTotalTree p a
  let s := subTotalTree r b
  addTotalTree (subTotalTree (subTotalTree (positiveProductTotalTree p r)
    (positiveProductTotalTree p s)) (positiveProductTotalTree q r))
    (positiveProductTotalTree q s)

def positiveQuotientTotalTree (a b : Tree) : Tree :=
  .eml (subTotalTree (logTree a) (logTree b)) .one

def divPositiveTotalTree (a b : Tree) : Tree :=
  let p := Tree.eml a .one
  let q := subTotalTree p a
  subTotalTree (positiveQuotientTotalTree p b) (positiveQuotientTotalTree q b)

def sqrtPositiveTotalTree (a half : Tree) : Tree :=
  .eml (mulTotalTree half (logTree a)) .one

/-- The exact half constant supplied by Python's rational circuit builder. -/
theorem rationalHalf_spec (env : Env) :
    (divTree .one twoNineTree).Defined env ∧
      (divTree .one twoNineTree).eval env = ((1 / 2 : ℝ) : ℂ) := by
  have h2 : twoNineTree.eval env ≠ 0 := by rw [twoNineTree_eval]; norm_num
  have hg : Complex.exp 1 - Complex.log (twoNineTree.eval env) ≠ 0 := by
    rw [twoNineTree_eval]
    apply guard_of_ne
    have he : Complex.exp (Complex.exp 1) = (Real.exp (Real.exp 1) : ℂ) := by
      rw [← Complex.ofReal_one, ← Complex.ofReal_exp, ← Complex.ofReal_exp]
    rw [he]
    have hp : (2 : ℝ) < Real.exp (Real.exp 1) := by
      have := Real.exp_one_gt_d9
      have := Real.add_one_le_exp (Real.exp 1)
      linarith
    exact_mod_cast hp.ne
  refine ⟨divTree_defined _ _ env trivial (twoNineTree_defined env)
    (by norm_num [Tree.eval]) h2 hg, ?_⟩
  rw [divTree_eval _ _ env (by norm_num [Tree.eval]) h2 hg, twoNineTree_eval]
  norm_num [Tree.eval]

private theorem exp_parts (a : Tree) (env : Env) (x : ℝ)
    (ha : a.Defined env) (hx : a.eval env = (x : ℂ)) :
    (Tree.eml a .one).Defined env ∧
      (Tree.eml a .one).eval env = ((Real.exp x : ℝ) : ℂ) := by
  exact ⟨exp_defined a env ha, by rw [exp_eval, hx, Complex.ofReal_exp]⟩

private theorem add_parts (a b : Tree) (env : Env) (x y : ℝ)
    (ha : a.Defined env) (hb : b.Defined env)
    (hx : a.eval env = (x : ℂ)) (hy : b.eval env = (y : ℂ)) :
    (addTotalTree a b).Defined env ∧
      (addTotalTree a b).eval env = ((x + y : ℝ) : ℂ) := by
  simpa only [Complex.ofReal_add] using addTotal_spec a b env ha hb x y hx hy

private theorem sub_parts (a b : Tree) (env : Env) (x y : ℝ)
    (ha : a.Defined env) (hb : b.Defined env)
    (hx : a.eval env = (x : ℂ)) (hy : b.eval env = (y : ℂ)) :
    (subTotalTree a b).Defined env ∧
      (subTotalTree a b).eval env = ((x - y : ℝ) : ℂ) := by
  simpa only [Complex.ofReal_sub] using subTotal_spec a b env ha hb x y hx hy

theorem positiveProductTotal_spec (a b : Tree) (env : Env) (x y : ℝ)
    (ha : a.Defined env) (hb : b.Defined env)
    (hx : a.eval env = (x : ℂ)) (hy : b.eval env = (y : ℂ))
    (hxp : 0 < x) (hyp : 0 < y) :
    (positiveProductTotalTree a b).Defined env ∧
      (positiveProductTotalTree a b).eval env = ((x * y : ℝ) : ℂ) := by
  have hlx := RealArithmetic.logTree_positiveReal_parts a env x ha hx hxp
  have hly := RealArithmetic.logTree_positiveReal_parts b env y hb hy hyp
  have hs := add_parts _ _ env _ _ hlx.1 hly.1 hlx.2 hly.2
  have he := exp_parts _ env _ hs.1 hs.2
  simpa only [positiveProductTotalTree, Real.exp_add, Real.exp_log hxp,
    Real.exp_log hyp] using he

theorem mulTotal_spec (a b : Tree) (env : Env) (x y : ℝ)
    (ha : a.Defined env) (hb : b.Defined env)
    (hx : a.eval env = (x : ℂ)) (hy : b.eval env = (y : ℂ)) :
    (mulTotalTree a b).Defined env ∧
      (mulTotalTree a b).eval env = ((x * y : ℝ) : ℂ) := by
  have hp := exp_parts a env x ha hx
  have hr := exp_parts b env y hb hy
  have hq := sub_parts _ a env _ x hp.1 ha hp.2 hx
  have hs := sub_parts _ b env _ y hr.1 hb hr.2 hy
  have hqp : 0 < Real.exp x - x := by linarith [Real.add_one_le_exp x]
  have hsp : 0 < Real.exp y - y := by linarith [Real.add_one_le_exp y]
  have hpr := positiveProductTotal_spec _ _ env _ _ hp.1 hr.1 hp.2 hr.2
    (Real.exp_pos x) (Real.exp_pos y)
  have hps := positiveProductTotal_spec _ _ env _ _ hp.1 hs.1 hp.2 hs.2
    (Real.exp_pos x) hsp
  have hqr := positiveProductTotal_spec _ _ env _ _ hq.1 hr.1 hq.2 hr.2
    hqp (Real.exp_pos y)
  have hqs := positiveProductTotal_spec _ _ env _ _ hq.1 hs.1 hq.2 hs.2 hqp hsp
  have hd1 := sub_parts _ _ env _ _ hpr.1 hps.1 hpr.2 hps.2
  have hd2 := sub_parts _ _ env _ _ hd1.1 hqr.1 hd1.2 hqr.2
  have hout := add_parts _ _ env _ _ hd2.1 hqs.1 hd2.2 hqs.2
  refine ⟨hout.1, ?_⟩
  change (addTotalTree _ _).eval env = _
  rw [hout.2]
  congr 1
  ring

theorem positiveQuotientTotal_spec (a b : Tree) (env : Env) (x y : ℝ)
    (ha : a.Defined env) (hb : b.Defined env)
    (hx : a.eval env = (x : ℂ)) (hy : b.eval env = (y : ℂ))
    (hxp : 0 < x) (hyp : 0 < y) :
    (positiveQuotientTotalTree a b).Defined env ∧
      (positiveQuotientTotalTree a b).eval env = ((x / y : ℝ) : ℂ) := by
  have hlx := RealArithmetic.logTree_positiveReal_parts a env x ha hx hxp
  have hly := RealArithmetic.logTree_positiveReal_parts b env y hb hy hyp
  have hs := sub_parts _ _ env _ _ hlx.1 hly.1 hlx.2 hly.2
  have he := exp_parts _ env _ hs.1 hs.2
  simpa only [positiveQuotientTotalTree, Real.exp_sub, Real.exp_log hxp,
    Real.exp_log hyp] using he

theorem divPositiveTotal_spec (a b : Tree) (env : Env) (x y : ℝ)
    (ha : a.Defined env) (hb : b.Defined env)
    (hx : a.eval env = (x : ℂ)) (hy : b.eval env = (y : ℂ)) (hyp : 0 < y) :
    (divPositiveTotalTree a b).Defined env ∧
      (divPositiveTotalTree a b).eval env = ((x / y : ℝ) : ℂ) := by
  have hp := exp_parts a env x ha hx
  have hq := sub_parts _ a env _ x hp.1 ha hp.2 hx
  have hqp : 0 < Real.exp x - x := by linarith [Real.add_one_le_exp x]
  have hpd := positiveQuotientTotal_spec _ b env _ y hp.1 hb hp.2 hy
    (Real.exp_pos x) hyp
  have hqd := positiveQuotientTotal_spec _ b env _ y hq.1 hb hq.2 hy hqp hyp
  have hout := sub_parts _ _ env _ _ hpd.1 hqd.1 hpd.2 hqd.2
  refine ⟨hout.1, ?_⟩
  change (subTotalTree _ _).eval env = _
  rw [hout.2]
  congr 1
  ring

theorem sqrtPositiveTotal_spec (a half : Tree) (env : Env) (x : ℝ)
    (ha : a.Defined env) (hh : half.Defined env)
    (hx : a.eval env = (x : ℂ)) (hhv : half.eval env = (1 / 2 : ℝ))
    (hxp : 0 < x) :
    (sqrtPositiveTotalTree a half).Defined env ∧
      (sqrtPositiveTotalTree a half).eval env = ((Real.sqrt x : ℝ) : ℂ) := by
  have hl := RealArithmetic.logTree_positiveReal_parts a env x ha hx hxp
  have hm := mulTotal_spec _ _ env (1 / 2) _ hh hl.1 hhv hl.2
  have he := exp_parts _ env _ hm.1 hm.2
  have hsqrt : Real.exp ((1 / 2 : ℝ) * Real.log x) = Real.sqrt x := by
    rw [Real.sqrt_eq_rpow, Real.rpow_def_of_pos hxp]
    congr 1
    ring
  simpa only [sqrtPositiveTotalTree, hsqrt] using he

/-- The total recipe also used by Python. Unlike `geluTree`, it admits `x = 0`. -/
def geluTotalTree (x c a : Tree) : Tree :=
  divPositiveTotalTree x (expPlusOneTree (mulTotalTree c
    (mulTotalTree x (addTotalTree .one (mulTotalTree a (mulTotalTree x x))))))

theorem geluTotal_spec (x c a : Tree) (env : Env) (r k α : ℝ)
    (hx : x.Defined env) (hc : c.Defined env) (ha : a.Defined env)
    (hr : x.eval env = (r : ℂ)) (hcv : c.eval env = ((-2 * k : ℝ) : ℂ))
    (hav : a.eval env = (α : ℂ)) :
    (geluTotalTree x c a).Defined env ∧
      (geluTotalTree x c a).eval env =
        ((r / 2 * (1 + Real.tanh (k * (r + α * r ^ 3))) : ℝ) : ℂ) := by
  have hsq := mulTotal_spec x x env r r hx hx hr hr
  have hm1 := mulTotal_spec a _ env α _ ha hsq.1 hav hsq.2
  have hp := add_parts Tree.one _ env 1 _ trivial hm1.1 (by rfl) hm1.2
  have hm2 := mulTotal_spec x _ env r _ hx hp.1 hr hp.2
  have hm3 := mulTotal_spec c _ env (-2 * k) _ hc hm2.1 hcv hm2.2
  have hm3v : (mulTotalTree c (mulTotalTree x
      (addTotalTree .one (mulTotalTree a (mulTotalTree x x))))).eval env =
      ((-2 * k * (r * (1 + α * r ^ 2)) : ℝ) : ℂ) := by
    rw [hm3.2]; congr 1; ring
  have hd := expPlusOneTree_defined _ env hm3.1
  have hv := expPlusOneTree_eval (mulTotalTree c (mulTotalTree x
    (addTotalTree .one (mulTotalTree a (mulTotalTree x x))))) env
  rw [hm3v, ← Complex.ofReal_exp, ← Complex.ofReal_one, ← Complex.ofReal_add] at hv
  have hpos : 0 < Real.exp (-2 * k * (r * (1 + α * r ^ 2))) + 1 := by positivity
  have hdiv := divPositiveTotal_spec x _ env r _ hx hd hr hv hpos
  refine ⟨hdiv.1, ?_⟩
  rw [show (geluTotalTree x c a).eval env =
      ((r / (Real.exp (-2 * k * (r * (1 + α * r ^ 2))) + 1) : ℝ) : ℂ) from hdiv.2]
  set u : ℝ := k * (r + α * r ^ 3)
  have hu : ((-2 * k * (r * (1 + α * r ^ 2)) : ℝ) : ℂ) = -2 * (u : ℂ) := by
    simp only [u]; push_cast; ring
  have hden : Complex.exp (-2 * (u : ℂ)) + 1 ≠ 0 := by
    rw [← hu, ← Complex.ofReal_exp]; exact_mod_cast hpos.ne'
  push_cast
  push_cast at hu
  rw [hu, one_add_tanh _ hden]
  field_simp

end EML.Transformer
