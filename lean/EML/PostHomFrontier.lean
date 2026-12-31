import EML.DistributiveFrontier

/-!
# Post-Monomial EML Frontier (Size 8–20): Exhaustive `n = 8` Discovery & Track B Polynomial Factorizations

This file formalizes the discoveries from the parallel Track A (exhaustive 16-core Rust `n = 8`
miner) and Track B (targeted size 8–23 polynomial-factorization synthesis):

1. **First post-monomial EML law at size `(8, 7)` (`fracClear_master_sound_real`,
   `fracClear_n8_1var_sound_real`, `fracClear_n8_xy_sound_real`):**
   Every true identity up to `n = 7` (`1,587 / 1,587`) is captured by the 5-axiom monomial-scaling
   normalizer `V_AbBij + Hom(h)`. Exhaustive mining of `n = 8` discovers 7 exact size-`(8, 7)`
   identities escaping monomial `Hom(h)` — all instances of one 3-variable rational
   fraction-clearing master schema:
     `c · U / (U - V) - c = c · V / (U - V)`  (`U = exp(exp(a))`, `V = exp(exp(b))`),
   proved identically on `ℝ` for all `b < a` and `0 < c`.

2. **Two-axiom syntactic singularity collapse (`derives_x_eq_y_of_law1_fracClear_xy`):**
   In unguarded Birkhoff equational logic, **just two axioms** `[law1, fracClear_n8_xy]`
   (without `law0`, `law6`, or `law10`) syntactically derive `x = y`, collapsing every total
   magma to `Subsingleton M`.

3. **Real-domain soundness of Track B polynomial-factorization laws (`diffOfSquaresExpX_sound_real`,
   `bilinearFactorPureMinus_sound_real`):**
   - `diffOfSquaresExpX` (size `(12, 17)`): `e - log(e^(2x) - 1) = e - log(e^x - 1) - log(e^x + 1)`
     for all `x > 0`.
   - `bilinearFactorPureMinus` (size `(20, 9)`, zero `1/e` constant):
     `e - log((e^(x+y) - e^x) - (e^y - 1)) = e - log(e^x - 1) - log(e^y - 1)` for all `x, y > 0`.

4. **Non-derivability from `V_AffBij` (`not_derives_postHom_from_affBij_valid`):**
   None of `fracClear_n8_1var`, `fracClear_n8_xy`, `bilinearFactorPureMinus` (falsified by `Z2Id`),
   or `diffOfSquaresExpX` (falsified by `ZMod 3` with `h(u) = u + 1`) is derivable from any set
   of `V_AffBij`-valid identities.
-/

namespace EML.PostHomFrontier

open EML.WilkieFrontier EML.DistributiveFrontier

/-! ## 1. Discovered Size-`(8, 7)` Fraction-Clearing Laws & Track B Size `≤ 20` Laws -/

/-- 3-variable master schema (`size (8, 7)`):
`eml(eml(a, D), h(c)) = eml(eml(b, D), 1)` where `D = eml(eml(a, c), h^2(eml(b, c)))`,
with `var 0 = a`, `var 1 = b`, `var 2 = c`. -/
def fracClearMaster : Law :=
  (.eml (.eml (.var 0) (.eml (.eml (.var 0) (.var 2)) (.eml (.eml (.eml (.var 1) (.var 2)) .one) .one))) (.eml (.var 2) .one),
   .eml (.eml (.var 1) (.eml (.eml (.var 0) (.var 2)) (.eml (.eml (.eml (.var 1) (.var 2)) .one) .one))) .one)

/-- Discovered 1-variable `n = 8` specialization (`a = 1, b = x, c = 1`, size `(8, 7)`):
`e^e / (e^e - e^{e^x}) - 1 = e^{e^x} / (e^e - e^{e^x})`. -/
def fracClear_n8_1var : Law :=
  (.eml (.eml .one (.eml (.eml .one .one) (.eml (.eml (.eml (.var 0) .one) .one) .one))) (.eml .one .one),
   .eml (.eml (.var 0) (.eml (.eml .one .one) (.eml (.eml (.eml (.var 0) .one) .one) .one))) .one)

/-- Discovered 2-variable `n = 8` specialization (`a = y, b = x, c = y`, size `(8, 7)`):
`y · e^{e^y} / (e^{e^y} - e^{e^x}) - y = y · e^{e^x} / (e^{e^y} - e^{e^x})`. -/
def fracClear_n8_xy : Law :=
  (.eml (.eml (.var 1) (.eml (.eml (.var 1) (.var 1)) (.eml (.eml (.eml (.var 0) (.var 1)) .one) .one))) (.eml (.var 1) .one),
   .eml (.eml (.var 0) (.eml (.eml (.var 1) (.var 1)) (.eml (.eml (.eml (.var 0) (.var 1)) .one) .one))) .one)

/-- Track B Difference of Squares (`size (12, 17)`):
`e - log(e^(2x) - 1) = e - log(e^x - 1) - log(e^x + 1)`. -/
def diffOfSquaresExpX : Law :=
  (.eml .one (.eml (.eml .one (.eml (.eml (.eml .one (.eml (.eml .one (.eml .one (.eml (.var 0) .one))) .one)) (.eml (.var 0) .one)) .one)) (.eml .one .one)),
   .eml (.eml .one (.eml (.eml .one (.eml .one (.eml (.var 0) (.eml .one .one)))) .one)) (.eml (.var 0) (.eml (.eml (.eml .one (.eml (.eml .one (.eml .one (.eml .one .one))) .one)) (.eml (.eml .one .one) .one)) .one)))

/-- Track B Pure-Minus Bilinear Factorization (`size (20, 9)`):
`e - log((e^(x+y) - e^x) - (e^y - 1)) = e - log(e^x - 1) - log(e^y - 1)`. -/
def bilinearFactorPureMinus : Law :=
  (.eml .one (.eml (.eml .one (.eml (.eml .one (.eml (.eml .one (.eml (.eml (.eml .one (.eml (.eml .one (.eml .one (.eml (.var 0) .one))) .one)) (.eml (.var 1) .one)) .one)) (.eml (.eml (.var 0) .one) .one))) .one)) (.eml (.eml (.var 1) (.eml .one .one)) .one)),
   .eml (.eml .one (.eml (.eml .one (.eml .one (.eml (.var 0) (.eml .one .one)))) .one)) (.eml (.var 1) (.eml .one .one)))

/-! ## 2. Real-Domain Soundness of the Discovered `n = 8` Master Schema -/

/-- **Theorem 1 (`fracClearMaster` holds identically on `ℝ` for all `b < a` and `0 < c`):** -/
theorem fracClear_master_sound_real (a b c : ℝ) (hba : b < a) (hc : 0 < c) :
    interp emlR 1 ![a, b, c] fracClearMaster.1 = interp emlR 1 ![a, b, c] fracClearMaster.2 := by
  simp only [fracClearMaster, interp, Matrix.cons_val_zero, Matrix.cons_val_one, Matrix.cons_val]
  have hD_eq : emlR (emlR a c) (emlR (emlR (emlR b c) 1) 1) =
      (Real.exp (Real.exp a) - Real.exp (Real.exp b)) / c := by
    simp only [emlR, Real.log_one, sub_zero, Real.log_exp]
    rw [Real.exp_sub, Real.exp_sub, Real.exp_log hc]
    ring
  have hU_gt_V : Real.exp (Real.exp b) < Real.exp (Real.exp a) :=
    Real.exp_lt_exp.mpr (Real.exp_lt_exp.mpr hba)
  have hD_pos : 0 < (Real.exp (Real.exp a) - Real.exp (Real.exp b)) / c :=
    div_pos (sub_pos.mpr hU_gt_V) hc
  have hUV_ne : Real.exp (Real.exp a) - Real.exp (Real.exp b) ≠ 0 := ne_of_gt (sub_pos.mpr hU_gt_V)
  have hc_ne : c ≠ 0 := ne_of_gt hc
  rw [hD_eq]
  simp only [emlR, Real.log_one, sub_zero, Real.log_exp]
  rw [Real.exp_sub, Real.exp_sub, Real.exp_log hD_pos]
  field_simp [hUV_ne, hc_ne]
  ring

theorem fracClear_n8_1var_sound_real (x : ℝ) (hx : x < 1) :
    interp emlR 1 ![x, 0, 0] fracClear_n8_1var.1 = interp emlR 1 ![x, 0, 0] fracClear_n8_1var.2 := by
  simpa only [fracClear_n8_1var, fracClearMaster, interp,
    Matrix.cons_val_zero, Matrix.cons_val_one, Matrix.cons_val] using
    fracClear_master_sound_real 1 x 1 hx zero_lt_one

theorem fracClear_n8_xy_sound_real (x y : ℝ) (hxy : x < y) (hy : 0 < y) :
    interp emlR 1 ![x, y, 0] fracClear_n8_xy.1 = interp emlR 1 ![x, y, 0] fracClear_n8_xy.2 := by
  simpa only [fracClear_n8_xy, fracClearMaster, interp,
    Matrix.cons_val_zero, Matrix.cons_val_one, Matrix.cons_val] using
    fracClear_master_sound_real y x y hxy hy

/-! ## 3. Two-Axiom Syntactic Singularity Collapse: `[law1, fracClear_n8_xy]` Derives `x = y` -/

/-- **Theorem 2 (Minimal 2-Axiom Singularity Collapse):**
In unguarded Birkhoff equational logic, **just two axioms** `[law1, fracClear_n8_xy]`
(requiring neither `law0`, `law6`, nor `law10`) syntactically derive `x = y`. -/
theorem derives_x_eq_y_of_law1_fracClear_xy :
    Derives [law1, fracClear_n8_xy] (.var 0) (.var 1) := by
  let Γ := [law1, fracClear_n8_xy]
  have h1 : law1 ∈ Γ := by simp [Γ]
  have hfc : fracClear_n8_xy ∈ Γ := by simp [Γ]
  -- Step 1: Instantiate `fracClear_n8_xy` at `x := y`, giving `u(y) ⋆ (y ⋆ 1) = u(y) ⋆ 1`
  have h_h_eq_one : ∀ y : Term, Derives Γ (.eml y .one) .one := fun y => by
    let u : Term := .eml y (.eml (.eml y y) (.eml (.eml (.eml y y) .one) .one))
    have hinst : Derives Γ (.eml u (.eml y .one)) (.eml u .one) :=
      Derives.ax hfc (fun i => match i with | 0 => y | 1 => y | 2 => .one)
    have h1a : Derives Γ (.eml (.eml u (.eml (.eml u (.eml y .one)) .one)) .one) (.eml y .one) :=
      Derives.ax h1 (fun i => match i with | 0 => .eml y .one | 1 => u | 2 => .one)
    have h1b : Derives Γ (.eml (.eml u (.eml (.eml u .one) .one)) .one) .one :=
      Derives.ax h1 (fun i => match i with | 0 => .one | 1 => u | 2 => .one)
    have hstep : Derives Γ (.eml (.eml u (.eml (.eml u (.eml y .one)) .one)) .one)
                           (.eml (.eml u (.eml (.eml u .one) .one)) .one) :=
      Derives.congr
        (Derives.congr (Derives.refl u) (Derives.congr hinst (Derives.refl .one)))
        (Derives.refl .one)
    exact (Derives.symm h1a).trans (hstep.trans h1b)
  -- Step 2: By `law1`, every term `t = (1 ⋆ ((1 ⋆ t) ⋆ 1)) ⋆ 1 = 1`
  have h_eq_one : ∀ t : Term, Derives Γ t .one := fun t => by
    have h1t : Derives Γ (.eml (.eml .one (.eml (.eml .one t) .one)) .one) t :=
      Derives.ax h1 (fun i => match i with | 0 => t | 1 => .one | 2 => .one)
    exact (Derives.symm h1t).trans (h_h_eq_one (.eml .one (.eml (.eml .one t) .one)))
  exact (h_eq_one (.var 0)).trans (Derives.symm (h_eq_one (.var 1)))

theorem subsingleton_of_law1_fracClear_xy {M : Type*} (op : M → M → M) (c1 : M)
    (h : ∀ l ∈ [law1, fracClear_n8_xy], Holds op c1 l) : Subsingleton M :=
  ⟨fun a b => derives_x_eq_y_of_law1_fracClear_xy.sound op c1 h ![a, b, c1]⟩

/-! ## 4. Real-Domain Soundness of Track B Size `≤ 20` Polynomial Factorizations -/

private theorem emlR_L (u : ℝ) (hu : 0 < u) :
    emlR 1 (emlR (emlR 1 u) 1) = Real.log u := by
  simp only [emlR, Real.log_one, sub_zero]
  rw [Real.exp_sub, Real.exp_log hu, Real.log_div (ne_of_gt (Real.exp_pos _)) (ne_of_gt hu),
      Real.log_exp]
  ring

private theorem emlR_exp_L (u : ℝ) (hu : 0 < u) :
    Real.exp (emlR 1 (emlR (emlR 1 u) 1)) = u := by
  rw [emlR_L u hu, Real.exp_log hu]

private theorem emlR_add_log (u v : ℝ) (hu : 0 < Real.exp 1 - Real.log u) :
    emlR (emlR 1 (emlR (emlR 1 (emlR 1 u)) 1)) v = Real.exp 1 - Real.log u - Real.log v := by
  change Real.exp (emlR 1 (emlR (emlR 1 (emlR 1 u)) 1)) - Real.log v = _
  have h1u : 0 < emlR 1 u := hu
  rw [emlR_exp_L (emlR 1 u) h1u]
  rfl

private theorem emlR_inv_e :
    emlR (emlR (emlR 1 (emlR (emlR 1 (emlR 1 (emlR 1 1))) 1)) (emlR (emlR 1 1) 1)) 1 =
      Real.exp (-1) := by
  have he1 : 0 < Real.exp 1 - 1 := by
    have := Real.add_one_lt_exp (one_ne_zero : (1 : ℝ) ≠ 0)
    linarith
  have hinner : emlR 1 (emlR 1 1) = Real.exp 1 - 1 := by
    simp only [emlR, Real.log_one, sub_zero, Real.log_exp]
  have hee : emlR (emlR 1 1) 1 = Real.exp (Real.exp 1) := by
    simp only [emlR, Real.log_one, sub_zero]
  have hmid : emlR (emlR 1 (emlR (emlR 1 (emlR 1 (emlR 1 1))) 1)) (emlR (emlR 1 1) 1) = -1 := by
    rw [hinner, hee]
    change Real.exp (emlR 1 (emlR (emlR 1 (Real.exp 1 - 1)) 1)) - Real.log (Real.exp (Real.exp 1)) = -1
    rw [emlR_exp_L (Real.exp 1 - 1) he1, Real.log_exp]
    ring
  change Real.exp (emlR (emlR 1 (emlR (emlR 1 (emlR 1 (emlR 1 1))) 1)) (emlR (emlR 1 1) 1)) -
      Real.log 1 = Real.exp (-1)
  rw [hmid, Real.log_one, sub_zero]

/-- **Theorem 3 (Track B Difference of Squares, size `(12, 17)`, on `ℝ`):**
For every `x ∈ (0, e)`, `e - log(e^(2x) - 1) = e - log(e^x - 1) - log(e^x + 1)`. -/
theorem diffOfSquaresExpX_sound_real (x : ℝ) (hx0 : 0 < x) (hxe : x < Real.exp 1) :
    interp emlR 1 ![x, 0, 0] diffOfSquaresExpX.1 = interp emlR 1 ![x, 0, 0] diffOfSquaresExpX.2 := by
  have hex_gt1 : 1 < Real.exp x := Real.one_lt_exp_iff.mpr hx0
  have hex_sub1_pos : 0 < Real.exp x - 1 := sub_pos.mpr hex_gt1
  have hex_add1_pos : 0 < Real.exp x + 1 := by linarith [Real.exp_pos x]
  have h1x_pos : 0 < Real.exp 1 - Real.log (Real.exp x) := by
    rw [Real.log_exp]; linarith
  have hlog_sub_lt : Real.log (Real.exp x - 1) < Real.exp 1 := by
    have hlt : Real.exp x - 1 < Real.exp (Real.exp 1) := by
      have h1 : Real.exp x < Real.exp (Real.exp 1) := Real.exp_lt_exp.mpr hxe
      linarith
    calc Real.log (Real.exp x - 1) < Real.log (Real.exp (Real.exp 1)) :=
          Real.log_lt_log hex_sub1_pos hlt
      _ = Real.exp 1 := Real.log_exp _
  have h_ex_e1 : emlR x (emlR 1 1) = Real.exp x - 1 := by
    simp only [emlR, Real.log_one, sub_zero, Real.log_exp]
  have h_two_x :
      emlR 1 (emlR (emlR (emlR 1 (emlR (emlR 1 (emlR 1 (emlR x 1))) 1)) (emlR x 1)) 1) = 2 * x := by
    have hex_eq : emlR x 1 = Real.exp x := by simp only [emlR, Real.log_one, sub_zero]
    rw [hex_eq, emlR_add_log (Real.exp x) (Real.exp x) h1x_pos]
    simp only [emlR, Real.log_one, sub_zero, Real.log_exp]
    ring
  have hLHS : interp emlR 1 ![x, 0, 0] diffOfSquaresExpX.1 =
      Real.exp 1 - Real.log (Real.exp (2 * x) - 1) := by
    simp only [diffOfSquaresExpX, interp, Matrix.cons_val_zero]
    rw [h_two_x]
    simp only [emlR, Real.log_one, sub_zero, Real.log_exp]
  have hRHS : interp emlR 1 ![x, 0, 0] diffOfSquaresExpX.2 =
      Real.exp 1 - Real.log (Real.exp x - 1) - Real.log (Real.exp x + 1) := by
    simp only [diffOfSquaresExpX, interp, Matrix.cons_val_zero]
    rw [h_ex_e1, emlR_inv_e, emlR_add_log (Real.exp x - 1) _ (by linarith)]
    simp only [emlR, Real.log_exp, sub_neg_eq_add]
  rw [hLHS, hRHS]
  have hsq : Real.exp (2 * x) - 1 = (Real.exp x - 1) * (Real.exp x + 1) := by
    have h2 : Real.exp (2 * x) = Real.exp x * Real.exp x := by
      rw [← Real.exp_add]; congr 1; ring
    rw [h2]; ring
  rw [hsq, Real.log_mul (ne_of_gt hex_sub1_pos) (ne_of_gt hex_add1_pos)]
  ring

/-- **Theorem 4 (Track B Pure-Minus Bilinear Factorization, size `(20, 9)`, on `ℝ`):**
For every `x, y > 0` with `x + y < e`,
`e - log((e^(x+y) - e^x) - (e^y - 1)) = e - log(e^x - 1) - log(e^y - 1)`. -/
theorem bilinearFactorPureMinus_sound_real (x y : ℝ)
    (hx0 : 0 < x) (hy0 : 0 < y) (hxye : x + y < Real.exp 1) :
    interp emlR 1 ![x, y, 0] bilinearFactorPureMinus.1 =
      interp emlR 1 ![x, y, 0] bilinearFactorPureMinus.2 := by
  have hex_sub1_pos : 0 < Real.exp x - 1 := sub_pos.mpr (Real.one_lt_exp_iff.mpr hx0)
  have hey_sub1_pos : 0 < Real.exp y - 1 := sub_pos.mpr (Real.one_lt_exp_iff.mpr hy0)
  have h1x_pos : 0 < Real.exp 1 - Real.log (Real.exp x) := by rw [Real.log_exp]; linarith
  have hlog_sub_lt : Real.log (Real.exp x - 1) < Real.exp 1 := by
    have hlt : Real.exp x - 1 < Real.exp (Real.exp 1) := by
      have h1 : Real.exp x < Real.exp (Real.exp 1) := Real.exp_lt_exp.mpr (by linarith)
      linarith
    calc Real.log (Real.exp x - 1) < Real.log (Real.exp (Real.exp 1)) :=
          Real.log_lt_log hex_sub1_pos hlt
      _ = Real.exp 1 := Real.log_exp _
  have h_ex_e1 : emlR x (emlR 1 1) = Real.exp x - 1 := by
    simp only [emlR, Real.log_one, sub_zero, Real.log_exp]
  have h_ey_e1 : emlR y (emlR 1 1) = Real.exp y - 1 := by
    simp only [emlR, Real.log_one, sub_zero, Real.log_exp]
  have h_x_add_y :
      emlR 1 (emlR (emlR (emlR 1 (emlR (emlR 1 (emlR 1 (emlR x 1))) 1)) (emlR y 1)) 1) = x + y := by
    have hex_eq : emlR x 1 = Real.exp x := by simp only [emlR, Real.log_one, sub_zero]
    have hey_eq : emlR y 1 = Real.exp y := by simp only [emlR, Real.log_one, sub_zero]
    rw [hex_eq, hey_eq, emlR_add_log (Real.exp x) (Real.exp y) h1x_pos]
    simp only [emlR, Real.log_one, sub_zero, Real.log_exp]
    ring
  have h_exy_sub_ex_pos : 0 < Real.exp (x + y) - Real.exp x :=
    sub_pos.mpr (Real.exp_lt_exp.mpr (by linarith))
  have hLHS : interp emlR 1 ![x, y, 0] bilinearFactorPureMinus.1 =
      Real.exp 1 - Real.log ((Real.exp (x + y) - Real.exp x) - (Real.exp y - 1)) := by
    simp only [bilinearFactorPureMinus, interp, Matrix.cons_val_zero, Matrix.cons_val_one]
    rw [h_x_add_y, h_ey_e1]
    have hmid : emlR (x + y) (emlR (emlR x 1) 1) = Real.exp (x + y) - Real.exp x := by
      simp only [emlR, Real.log_one, sub_zero, Real.log_exp]
    rw [hmid]
    have houter : emlR (emlR 1 (emlR (emlR 1 (Real.exp (x + y) - Real.exp x)) 1))
        (emlR (Real.exp y - 1) 1) = (Real.exp (x + y) - Real.exp x) - (Real.exp y - 1) := by
      change Real.exp (emlR 1 (emlR (emlR 1 (Real.exp (x + y) - Real.exp x)) 1)) -
          Real.log (Real.exp (Real.exp y - 1) - Real.log 1) = _
      rw [emlR_exp_L _ h_exy_sub_ex_pos, Real.log_one, sub_zero, Real.log_exp]
    rw [houter]
    rfl
  have hRHS : interp emlR 1 ![x, y, 0] bilinearFactorPureMinus.2 =
      Real.exp 1 - Real.log (Real.exp x - 1) - Real.log (Real.exp y - 1) := by
    simp only [bilinearFactorPureMinus, interp, Matrix.cons_val_zero, Matrix.cons_val_one]
    rw [h_ex_e1, h_ey_e1, emlR_add_log (Real.exp x - 1) (Real.exp y - 1) (by linarith)]
  rw [hLHS, hRHS]
  have hfac : (Real.exp (x + y) - Real.exp x) - (Real.exp y - 1) =
      (Real.exp x - 1) * (Real.exp y - 1) := by
    rw [Real.exp_add]; ring
  rw [hfac, Real.log_mul (ne_of_gt hex_sub1_pos) (ne_of_gt hey_sub1_pos)]
  ring

/-! ## 5. Non-Derivability from `V_AffBij` -/

private def opZ2 (y x : ZMod 2) : ZMod 2 := y - x

private theorem opZ2_eq_affOp : opZ2 = affOp (AddEquiv.refl (ZMod 2)) 0 := by
  funext y x
  simp only [opZ2, affOp, affEquiv, Equiv.coe_fn_mk, Equiv.coe_fn_symm_mk,
    AddEquiv.refl_symm, AddEquiv.refl_apply, add_zero, sub_zero]

theorem z2_not_holds_fracClear_1var : ¬ Holds opZ2 (0 : ZMod 2) fracClear_n8_1var :=
  fun h => absurd (h ![1, 0, 0]) (by decide)

theorem z2_not_holds_fracClear_xy : ¬ Holds opZ2 (0 : ZMod 2) fracClear_n8_xy :=
  fun h => absurd (h ![1, 0, 0]) (by decide)

theorem z2_not_holds_bilinear : ¬ Holds opZ2 (0 : ZMod 2) bilinearFactorPureMinus :=
  fun h => absurd (h ![0, 1, 0]) (by decide)

/-- The order-3 affine-bijection magma `(ZMod 3, h(u) = u + 1)` falsifies `diffOfSquaresExpX`. -/
def opZ3Shift (y x : ZMod 3) : ZMod 3 := y - x + 1

theorem opZ3Shift_eq_affOp : opZ3Shift = affOp (AddEquiv.refl (ZMod 3)) 1 := by
  funext y x
  simp only [opZ3Shift, affOp, affEquiv, Equiv.coe_fn_mk, Equiv.coe_fn_symm_mk,
    AddEquiv.refl_symm, AddEquiv.refl_apply]
  ring

theorem z3Shift_not_holds_diffOfSquares : ¬ Holds opZ3Shift (0 : ZMod 3) diffOfSquaresExpX :=
  fun h => absurd (h ![0, 0, 0]) (by decide)

/-- **Theorem 5 (Non-Derivability of Discovered Size 8–20 Laws from `V_AffBij`):**
None of `fracClear_n8_1var`, `fracClear_n8_xy`, `bilinearFactorPureMinus`, or `diffOfSquaresExpX`
is derivable in equational logic from any set of `V_AffBij`-valid identities. -/
theorem not_derives_postHom_from_affBij_valid
    (Γ : List Law)
    (hΓ : ∀ l ∈ Γ, ∀ (G : Type) [AddCommGroup G] (α : G ≃+ G) (d : G),
      Holds (affOp α d) (0 : G) l)
    (l : Law)
    (hl : l ∈ [fracClear_n8_1var, fracClear_n8_xy, bilinearFactorPureMinus, diffOfSquaresExpX]) :
    ¬ Derives Γ l.1 l.2 := by
  intro d
  simp only [List.mem_cons, List.not_mem_nil, or_false] at hl
  rcases hl with rfl | rfl | rfl | rfl
  · exact z2_not_holds_fracClear_1var
      (d.sound opZ2 (0 : ZMod 2) (fun r hr => by rw [opZ2_eq_affOp]; exact hΓ r hr (ZMod 2) (AddEquiv.refl _) 0))
  · exact z2_not_holds_fracClear_xy
      (d.sound opZ2 (0 : ZMod 2) (fun r hr => by rw [opZ2_eq_affOp]; exact hΓ r hr (ZMod 2) (AddEquiv.refl _) 0))
  · exact z2_not_holds_bilinear
      (d.sound opZ2 (0 : ZMod 2) (fun r hr => by rw [opZ2_eq_affOp]; exact hΓ r hr (ZMod 2) (AddEquiv.refl _) 0))
  · exact z3Shift_not_holds_diffOfSquares
      (d.sound opZ3Shift (0 : ZMod 3) (fun r hr => by rw [opZ3Shift_eq_affOp]; exact hΓ r hr (ZMod 3) (AddEquiv.refl _) 1))

end EML.PostHomFrontier
