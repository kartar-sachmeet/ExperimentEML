import EML.Ladder
import Mathlib.Analysis.SpecialFunctions.Gamma.Beta
import Mathlib.Data.Complex.ExponentialBounds

/-! # Rung 7: the factorial and the Gamma function

`Γ` is not an elementary function (Hölder: it satisfies no algebraic
differential equation), so no single finite EML tree computes `x!` for every
`x`.  It is the limit of a certified family of finite trees: Euler's
(Gauss's) product

  `Γ(s) = lim_{n→∞} n^s · n! / (s (s+1) ⋯ (s+n))`

is Mathlib's `Complex.GammaSeq`, and `gammaSeqTree t n` evaluates to
`GammaSeq s n` exactly.  So the family converges to `Γ(s)`, and at
`s = m + 1` to `m!`.

The side conditions exclude a countable set of `s`: the poles `s ∈ -ℕ`, and
the points where some gadget argument equals `e^e`
(`n^s = e^e` or `s(s+1)⋯(s+n) = e^e` for some `n`). -/

namespace EML.LadderGamma

open EML EML.Arithmetic EML.Compact EML.Ladder Filter Topology

/-- `t (t+1) ⋯ (t+n)`. -/
def prodTree (t : Tree) : ℕ → Tree
  | 0 => t
  | n + 1 => mulTree (prodTree t n) (plusNatTree t (n + 1))

/-- `n^t · n! / (t (t+1) ⋯ (t+n))`. -/
def gammaSeqTree (t : Tree) (n : ℕ) : Tree :=
  divTree (mulTree (.eml (mulTree t (logTree (natTree n))) .one) (natTree n.factorial))
    (prodTree t n)

theorem prod_spec (t : Tree) (env : Env) (ht : t.Defined env) (s : ℂ) (hs : t.eval env = s)
    (h0 : ∀ j : ℕ, s + j ≠ 0)
    (hg : ∀ j : ℕ, ∏ i ∈ Finset.range (j + 1), (s + i) ≠ Complex.exp (Complex.exp 1)) :
    ∀ n, (prodTree t n).Defined env ∧
      (prodTree t n).eval env = ∏ j ∈ Finset.range (n + 1), (s + j) := by
  have ht0 : t.eval env ≠ 0 := by rw [hs]; simpa using h0 0
  intro n
  induction n with
  | zero => exact ⟨ht, by simp [prodTree, hs]⟩
  | succ n ih =>
    obtain ⟨hd, hv⟩ := ih
    obtain ⟨hpd, hpv⟩ := plusNatTree_spec t (n + 1) env ht ht0
    have hP0 : (prodTree t n).eval env ≠ 0 := by
      rw [hv, Finset.prod_ne_zero_iff]; intro j _; exact h0 j
    have hq0 : (plusNatTree t (n + 1)).eval env ≠ 0 := by rw [hpv, hs]; exact h0 (n + 1)
    have hgP : Complex.exp 1 - Complex.log ((prodTree t n).eval env) ≠ 0 := by
      rw [hv]; exact guard_of_ne (hg n)
    refine ⟨mulTree_defined _ _ env hd hpd hP0 hq0 hgP, ?_⟩
    rw [prodTree, mulTree_eval _ _ env hP0 hq0 hgP, hv, hpv, hs]
    exact (Finset.prod_range_succ (fun j => s + (j : ℂ)) (n + 1)).symm

theorem gammaSeq_spec (t : Tree) (env : Env) (ht : t.Defined env) (s : ℂ) (hs : t.eval env = s)
    (h0 : ∀ j : ℕ, s + j ≠ 0)
    (hg : ∀ j : ℕ, ∏ i ∈ Finset.range (j + 1), (s + i) ≠ Complex.exp (Complex.exp 1))
    (hp : ∀ n : ℕ, 2 ≤ n → (n : ℂ) ^ s ≠ Complex.exp (Complex.exp 1))
    (n : ℕ) (hn : 2 ≤ n) :
    (gammaSeqTree t n).Defined env ∧ (gammaSeqTree t n).eval env = Complex.GammaSeq s n := by
  have ht0 : t.eval env ≠ 0 := by rw [hs]; simpa using h0 0
  have hse : s ≠ Complex.exp (Complex.exp 1) := by simpa using hg 0
  obtain ⟨hnd, hnv⟩ := natTree_spec n env
  have hnpos : (0 : ℝ) < n := by exact_mod_cast (by omega : 0 < n)
  have hn0 : (natTree n).eval env ≠ 0 := by rw [hnv]; exact_mod_cast hnpos.ne'
  have hlog : Complex.log ((natTree n).eval env) = ((Real.log n : ℝ) : ℂ) := by
    rw [hnv, show ((n : ℕ) : ℂ) = ((n : ℝ) : ℂ) by norm_cast, Complex.ofReal_log hnpos.le]
  have hl := logTree_eval (natTree n) env ⟨hn0, by rw [hlog, Complex.ofReal_im]; exact Real.pi_pos⟩
  have hld := defined_logTree _ env hnd hn0
  have hl0 : (logTree (natTree n)).eval env ≠ 0 := by
    rw [hl, hlog]
    exact_mod_cast Real.log_ne_zero_of_pos_of_ne_one hnpos (by exact_mod_cast (by omega : n ≠ 1))
  have hsg : Complex.exp 1 - Complex.log (t.eval env) ≠ 0 := by rw [hs]; exact guard_of_ne hse
  have hm := mulTree_eval _ _ env ht0 hl0 hsg
  have hmd := mulTree_defined _ _ env ht hld ht0 hl0 hsg
  have hpow : (Tree.eml (mulTree t (logTree (natTree n))) .one).eval env = (n : ℂ) ^ s := by
    rw [exp_eval, hm, hl, hnv, hs, Complex.cpow_def_of_ne_zero (by exact_mod_cast hnpos.ne'),
      mul_comm]
  obtain ⟨hfd, hfv⟩ := natTree_spec n.factorial env
  have hf0 : (natTree n.factorial).eval env ≠ 0 := by
    rw [hfv]; exact_mod_cast (Nat.factorial_pos n).ne'
  have hpw0 : (Tree.eml (mulTree t (logTree (natTree n))) .one).eval env ≠ 0 := exp_ne _ env
  have hpg : Complex.exp 1 - Complex.log ((Tree.eml (mulTree t (logTree (natTree n))) .one).eval
      env) ≠ 0 := by rw [hpow]; exact guard_of_ne (hp n hn)
  have hN := mulTree_eval _ _ env hpw0 hf0 hpg
  have hNd := mulTree_defined _ _ env (exp_defined _ env hmd) hfd hpw0 hf0 hpg
  have hN0 : (mulTree (.eml (mulTree t (logTree (natTree n))) .one) (natTree n.factorial)).eval
      env ≠ 0 := by rw [hN]; exact mul_ne_zero hpw0 hf0
  obtain ⟨hPd, hPv⟩ := prod_spec t env ht s hs h0 hg n
  have hP0 : (prodTree t n).eval env ≠ 0 := by
    rw [hPv, Finset.prod_ne_zero_iff]; intro j _; exact h0 j
  have hPg : Complex.exp 1 - Complex.log ((prodTree t n).eval env) ≠ 0 := by
    rw [hPv]; exact guard_of_ne (hg n)
  refine ⟨divTree_defined _ _ env hNd hPd hN0 hP0 hPg, ?_⟩
  rw [gammaSeqTree, divTree_eval _ _ env hN0 hP0 hPg, hN, hpow, hfv, hPv, Complex.GammaSeq]

/-- The certified tree family converges to `Γ(s)`. -/
theorem gamma_limit (t : Tree) (env : Env) (ht : t.Defined env) (s : ℂ) (hs : t.eval env = s)
    (h0 : ∀ j : ℕ, s + j ≠ 0)
    (hg : ∀ j : ℕ, ∏ i ∈ Finset.range (j + 1), (s + i) ≠ Complex.exp (Complex.exp 1))
    (hp : ∀ n : ℕ, 2 ≤ n → (n : ℂ) ^ s ≠ Complex.exp (Complex.exp 1)) :
    Tendsto (fun n => (gammaSeqTree t n).eval env) atTop (𝓝 (Complex.Gamma s)) :=
  (Complex.GammaSeq_tendsto_Gamma s).congr'
    (eventually_atTop.mpr ⟨2, fun n hn => (gammaSeq_spec t env ht s hs h0 hg hp n hn).2.symm⟩)

/-- `x!` as the limit of certified trees in the input `x` (`s = x + 1`). -/
theorem factorial_limit (env : Env) (m : ℕ)
    (hg : ∀ j : ℕ, ∏ i ∈ Finset.range (j + 1), ((m + 1 : ℂ) + i) ≠ Complex.exp (Complex.exp 1))
    (hp : ∀ n : ℕ, 2 ≤ n → (n : ℂ) ^ (m + 1 : ℂ) ≠ Complex.exp (Complex.exp 1)) :
    Tendsto (fun n => (gammaSeqTree (natTree (m + 1)) n).eval env) atTop
      (𝓝 (m.factorial : ℂ)) := by
  have h := gamma_limit (natTree (m + 1)) env (natTree_spec (m + 1) env).1 (m + 1)
    (by rw [(natTree_spec (m + 1) env).2]; push_cast; ring)
    (fun j => by
      have : (0 : ℝ) < (m : ℝ) + 1 + j := by positivity
      intro h; apply this.ne'; exact_mod_cast h)
    hg hp
  rwa [Complex.Gamma_nat_eq_factorial] at h

/-! ## Self-similarity: where Γ cancels

`Γ` is not elementary, but its functional equations relate values at
`z`, `z + 1` and `1 - z`, and some combinations collapse to elementary
functions.  The reflection formula `Γ(z)Γ(1 - z) = π / sin(πz)` gives a
**finite** EML circuit for `1 / (Γ(z)Γ(1 - z)) = sin(πz)/π`. -/

/-- `sin(πz)/π`. -/
def invReflTree (t : Tree) : Tree := divTree (sinZTree (mulTree piCompactTree t)) piCompactTree

theorem invRefl_spec (t : Tree) (env : Env) (ht : t.Defined env) (z : ℂ) (hz : t.eval env = z)
    (h0 : z ≠ 0) (hs : Complex.sin (Real.pi * z) ≠ 0)
    (he : 2 * Complex.exp (Real.pi * z * Complex.I) ≠ Complex.exp (Complex.exp 1)) :
    (invReflTree t).Defined env ∧
      (invReflTree t).eval env = (Complex.Gamma z * Complex.Gamma (1 - z))⁻¹ := by
  obtain ⟨hpd, hp⟩ := pi_forty_eight env
  have hp0 : piCompactTree.eval env ≠ 0 := by rw [hp]; exact_mod_cast Real.pi_ne_zero
  have hpi_ee : (Real.pi : ℂ) ≠ Complex.exp (Complex.exp 1) := by
    refine ne_ee_of_norm_lt ?_
    rw [Complex.norm_real, Real.norm_eq_abs, abs_of_pos Real.pi_pos]
    have h1 := Real.pi_lt_d2
    have h2 := Real.add_one_le_exp (Real.exp 1)
    have h3 : (2.7 : ℝ) < Real.exp 1 := by have := Real.exp_one_gt_d9; norm_num at this ⊢; linarith
    linarith
  have hpg : Complex.exp 1 - Complex.log (piCompactTree.eval env) ≠ 0 := by
    rw [hp]; exact guard_of_ne hpi_ee
  have ht0 : t.eval env ≠ 0 := by rw [hz]; exact h0
  have hm := mulTree_eval _ _ env hp0 ht0 hpg
  have hmd := mulTree_defined _ _ env hpd ht hp0 ht0 hpg
  have hmv : (mulTree piCompactTree t).eval env = Real.pi * z := by rw [hm, hp, hz]
  have hm0 : (mulTree piCompactTree t).eval env ≠ 0 := by
    rw [hmv]; exact mul_ne_zero (by exact_mod_cast Real.pi_ne_zero) h0
  obtain ⟨hsd, hsv⟩ := sinZ_spec _ env hmd hm0 (by rw [hmv]; exact hs) (by rw [hmv]; exact he)
  have hs0 : (sinZTree (mulTree piCompactTree t)).eval env ≠ 0 := by rw [hsv, hmv]; exact hs
  refine ⟨divTree_defined _ _ env hsd hpd hs0 hp0 hpg, ?_⟩
  rw [invReflTree, divTree_eval _ _ env hs0 hp0 hpg, hsv, hmv, hp,
    Complex.Gamma_mul_Gamma_one_sub, inv_div]

/-! ## Γ as a finite recurrent circuit

No finite acyclic tree equals `Γ` on an interval (Hölder: `Γ` satisfies no
algebraic differential equation; every EML tree does).  But `Γ(s+1) = sΓ(s)`
makes `Γ` self-similar, and its Euler product unfolds from a **fixed** step:

  `P_{n+1} = P_n · ((n+1)/n)^s / (1 + s/(n+1))`,   `P_1 = 1/(s(s+1))`,

with `P_n = GammaSeq s n → Γ(s)`.  `stepTree` is one finite EML tree in
`(s, n, P) = (x, y, z)`; feeding its output back as `P` (a register, in
hardware) and counting `n` gives `Γ`: a finite tree with a back-edge, the same
shape as the `fix` trees of `EML.Rational`. -/

/-- `e^e` lies strictly between 15 and 16, so it is no natural number. -/
theorem ee_bounds : 15 < Real.exp (Real.exp 1) ∧ Real.exp (Real.exp 1) < 16 := by
  have l2 := Real.log_two_lt_d9
  have l2' := Real.log_two_gt_d9
  have e1 := Real.exp_one_gt_d9
  have e2 := Real.exp_one_lt_d9
  have h16 : Real.log 16 = 4 * Real.log 2 := by
    rw [show (16 : ℝ) = 2 ^ 4 by norm_num, Real.log_pow]; norm_num
  have h15 : Real.log 15 ≤ Real.log 16 - 1 / 16 := by
    have := Real.log_le_sub_one_of_pos (show (0 : ℝ) < 15 / 16 by norm_num)
    rw [Real.log_div (by norm_num) (by norm_num)] at this
    linarith
  constructor
  · rw [← Real.exp_log (show (0 : ℝ) < 15 by norm_num)]
    exact Real.exp_lt_exp.mpr (by linarith)
  · rw [← Real.exp_log (show (0 : ℝ) < 16 by norm_num)]
    exact Real.exp_lt_exp.mpr (by linarith)

theorem nat_ne_ee (n : ℕ) : (n : ℂ) ≠ Complex.exp (Complex.exp 1) := by
  rw [show Complex.exp (Complex.exp 1) = ((Real.exp (Real.exp 1) : ℝ) : ℂ) by
    rw [← Complex.ofReal_one, ← Complex.ofReal_exp, ← Complex.ofReal_exp]]
  intro h
  have h' : (n : ℝ) = Real.exp (Real.exp 1) := by exact_mod_cast h
  obtain ⟨h1, h2⟩ := ee_bounds
  rw [← h'] at h1 h2
  have : (15 : ℕ) < n := by exact_mod_cast h1
  have : n < (16 : ℕ) := by exact_mod_cast h2
  omega

/-- `(n+1)/n`. -/
def ratioTree : Tree := divTree (plusOneTree yTree) yTree

/-- `P · ((n+1)/n)^s / (1 + s/(n+1))` in the variables `(s, n, P) = (x, y, z)`. -/
def gammaStepTree : Tree :=
  divTree (mulTree (.var 2) (.eml (mulTree xTree (logTree ratioTree)) .one))
    (plusOneTree (divTree xTree (plusOneTree yTree)))

/-- The environment `(s, n, P)`. -/
def stepEnv (s : ℂ) (n : ℕ) (P : ℂ) : Env := ![s, (n : ℂ), P]

theorem gammaSeq_ne_zero (s : ℂ) (h0 : ∀ j : ℕ, s + j ≠ 0) (n : ℕ) (hn : 1 ≤ n) :
    Complex.GammaSeq s n ≠ 0 := by
  rw [Complex.GammaSeq]
  refine div_ne_zero (mul_ne_zero ?_ (by exact_mod_cast (Nat.factorial_pos n).ne')) ?_
  · rw [Complex.cpow_def_of_ne_zero (by exact_mod_cast (by omega : n ≠ 0))]
    exact Complex.exp_ne_zero _
  · rw [Finset.prod_ne_zero_iff]; intro j _; exact h0 j

theorem gammaSeq_succ (s : ℂ) (h0 : ∀ j : ℕ, s + j ≠ 0) (n : ℕ) (hn : 1 ≤ n) :
    Complex.GammaSeq s (n + 1) = Complex.GammaSeq s n *
      (((n + 1 : ℝ) / n : ℝ) : ℂ) ^ s / (1 + s / (n + 1)) := by
  have hn0 : (n : ℝ) ≠ 0 := by exact_mod_cast (by omega : n ≠ 0)
  have hpos : (0 : ℝ) < n := by exact_mod_cast (by omega : 0 < n)
  have hmul : (((n + 1 : ℝ) / n : ℝ) : ℂ) * ((n : ℝ) : ℂ) = ((n + 1 : ℕ) : ℂ) := by
    rw [← Complex.ofReal_mul, div_mul_cancel₀ _ hn0]; push_cast; ring
  have hsplit : ((n + 1 : ℕ) : ℂ) ^ s = (((n + 1 : ℝ) / n : ℝ) : ℂ) ^ s * ((n : ℕ) : ℂ) ^ s := by
    rw [← hmul, Complex.mul_cpow_ofReal_nonneg (by positivity) hpos.le]; push_cast; ring
  have hne : ((n : ℂ) + 1) ≠ 0 := by exact_mod_cast (Nat.succ_ne_zero n)
  have hP : ∏ j ∈ Finset.range (n + 1), (s + j) ≠ 0 := by
    rw [Finset.prod_ne_zero_iff]; intro j _; exact h0 j
  have hsn : s + ((n + 1 : ℕ) : ℂ) ≠ 0 := h0 (n + 1)
  push_cast at hsn
  simp only [Complex.GammaSeq]
  rw [Finset.prod_range_succ, Nat.factorial_succ, hsplit]
  generalize (((n + 1 : ℝ) / n : ℝ) : ℂ) ^ s = A
  generalize ((n : ℕ) : ℂ) ^ s = B
  generalize ∏ j ∈ Finset.range (n + 1), (s + j) = Q at hP ⊢
  rw [show (1 : ℂ) + s / (n + 1) = (s + (n + 1)) / (n + 1) by field_simp; ring]
  push_cast
  field_simp
  ring

theorem gammaStep_spec (s : ℂ) (n : ℕ) (hn : 1 ≤ n) (h0 : ∀ j : ℕ, s + j ≠ 0)
    (hse : s ≠ Complex.exp (Complex.exp 1))
    (hPe : Complex.GammaSeq s n ≠ Complex.exp (Complex.exp 1))
    (hqe : 1 + s / (n + 1) ≠ Complex.exp (Complex.exp 1)) :
    gammaStepTree.Defined (stepEnv s n (Complex.GammaSeq s n)) ∧
      gammaStepTree.eval (stepEnv s n (Complex.GammaSeq s n)) = Complex.GammaSeq s (n + 1) := by
  set env := stepEnv s n (Complex.GammaSeq s n)
  have ex : xTree.eval env = s := rfl
  have ey : yTree.eval env = n := rfl
  have ez : (Tree.var 2).eval env = Complex.GammaSeq s n := rfl
  have hpos : (0 : ℝ) < n := by exact_mod_cast (by omega : 0 < n)
  have hy0 : yTree.eval env ≠ 0 := by rw [ey]; exact_mod_cast hpos.ne'
  have hs0 : xTree.eval env ≠ 0 := by rw [ex]; simpa using h0 0
  -- n + 1
  have hp1 := plusOneTree_eval yTree env hy0
  have hp1d := plusOneTree_defined yTree env trivial hy0
  have hp10 : (plusOneTree yTree).eval env ≠ 0 := by
    rw [hp1, ey]; exact_mod_cast Nat.succ_ne_zero n
  -- (n + 1)/n
  have hyg : Complex.exp 1 - Complex.log (yTree.eval env) ≠ 0 := by
    rw [ey]; exact guard_of_ne (nat_ne_ee n)
  have hr := divTree_eval _ _ env hp10 hy0 hyg
  have hrd := divTree_defined (plusOneTree yTree) yTree env hp1d trivial hp10 hy0 hyg
  have hrv : ratioTree.eval env = (((n + 1 : ℝ) / n : ℝ) : ℂ) := by
    rw [ratioTree, hr, hp1, ey]; push_cast; ring
  have hrpos : (0 : ℝ) < (n + 1) / n := by positivity
  have hr1 : ((n + 1 : ℝ) / n) ≠ 1 := by
    rw [ne_eq, div_eq_one_iff_eq hpos.ne']; linarith
  have hrlog : Complex.log (ratioTree.eval env) = (Real.log ((n + 1) / n) : ℂ) := by
    rw [hrv, Complex.ofReal_log hrpos.le]
  have hr0 : ratioTree.eval env ≠ 0 := by rw [hrv]; exact_mod_cast hrpos.ne'
  have hld := defined_logTree ratioTree env hrd hr0
  have hl := logTree_eval ratioTree env ⟨hr0, by rw [hrlog, Complex.ofReal_im]; exact Real.pi_pos⟩
  have hl0 : (logTree ratioTree).eval env ≠ 0 := by
    rw [hl, hrlog]; exact_mod_cast Real.log_ne_zero_of_pos_of_ne_one hrpos hr1
  have hsg : Complex.exp 1 - Complex.log (xTree.eval env) ≠ 0 := by rw [ex]; exact guard_of_ne hse
  have hm := mulTree_eval _ _ env hs0 hl0 hsg
  have hmd := mulTree_defined xTree (logTree ratioTree) env trivial hld hs0 hl0 hsg
  have hpow : (Tree.eml (mulTree xTree (logTree ratioTree)) .one).eval env =
      (((n + 1 : ℝ) / n : ℝ) : ℂ) ^ s := by
    rw [exp_eval, hm, hl, hrv, ex, Complex.cpow_def_of_ne_zero (by exact_mod_cast hrpos.ne'),
      mul_comm]
  -- P · r^s
  have hP0 : (Tree.var 2).eval env ≠ 0 := by rw [ez]; exact gammaSeq_ne_zero s h0 n hn
  have hPg : Complex.exp 1 - Complex.log ((Tree.var 2).eval env) ≠ 0 := by
    rw [ez]; exact guard_of_ne hPe
  have hw0 : (Tree.eml (mulTree xTree (logTree ratioTree)) .one).eval env ≠ 0 := exp_ne _ env
  have hN := mulTree_eval _ _ env hP0 hw0 hPg
  have hNd := mulTree_defined (.var 2) (.eml (mulTree xTree (logTree ratioTree)) .one) env trivial
    (exp_defined _ env hmd) hP0 hw0 hPg
  have hN0 : (mulTree (.var 2) (.eml (mulTree xTree (logTree ratioTree)) .one)).eval env ≠ 0 := by
    rw [hN]; exact mul_ne_zero hP0 hw0
  -- 1 + s/(n+1)
  have hn1g : Complex.exp 1 - Complex.log ((plusOneTree yTree).eval env) ≠ 0 := by
    rw [hp1, ey]; exact guard_of_ne (by exact_mod_cast nat_ne_ee (n + 1))
  have hq := divTree_eval _ _ env hs0 hp10 hn1g
  have hqd := divTree_defined xTree (plusOneTree yTree) env trivial hp1d hs0 hp10 hn1g
  have hqv : (divTree xTree (plusOneTree yTree)).eval env = s / (n + 1) := by
    rw [hq, ex, hp1, ey]
  have hq0 : (divTree xTree (plusOneTree yTree)).eval env ≠ 0 := by
    rw [hqv]; exact div_ne_zero (by simpa using h0 0) (by exact_mod_cast Nat.succ_ne_zero n)
  have hD := plusOneTree_eval _ env hq0
  have hDd := plusOneTree_defined _ env hqd hq0
  have hDv : (plusOneTree (divTree xTree (plusOneTree yTree))).eval env = 1 + s / (n + 1) := by
    rw [hD, hqv]; ring
  have hD0 : (plusOneTree (divTree xTree (plusOneTree yTree))).eval env ≠ 0 := by
    rw [hDv]
    intro h
    apply h0 (n + 1)
    have hne : ((n : ℂ) + 1) ≠ 0 := by exact_mod_cast (Nat.succ_ne_zero n)
    field_simp at h
    push_cast; linear_combination h
  have hDg : Complex.exp 1 - Complex.log ((plusOneTree (divTree xTree (plusOneTree yTree))).eval
      env) ≠ 0 := by rw [hDv]; exact guard_of_ne hqe
  refine ⟨divTree_defined _ _ env hNd hDd hN0 hD0 hDg, ?_⟩
  rw [gammaStepTree, divTree_eval _ _ env hN0 hD0 hDg, hN, ez, hpow, hDv,
    gammaSeq_succ s h0 n hn]

/-- The orbit of the step circuit from `P_1 = GammaSeq s 1`. -/
noncomputable def gammaOrbit (s : ℂ) : ℕ → ℂ
  | 0 => Complex.GammaSeq s 1
  | k + 1 => gammaStepTree.eval (stepEnv s (k + 1) (gammaOrbit s k))

/-- Iterating one finite EML tree converges to `Γ(s)`. -/
theorem gamma_recurrent (s : ℂ) (h0 : ∀ j : ℕ, s + j ≠ 0)
    (hse : s ≠ Complex.exp (Complex.exp 1))
    (hPe : ∀ n : ℕ, 1 ≤ n → Complex.GammaSeq s n ≠ Complex.exp (Complex.exp 1))
    (hqe : ∀ n : ℕ, 1 + s / (n + 1) ≠ Complex.exp (Complex.exp 1)) :
    (∀ k, gammaOrbit s k = Complex.GammaSeq s (k + 1)) ∧
      Filter.Tendsto (gammaOrbit s) Filter.atTop (𝓝 (Complex.Gamma s)) := by
  have horb : ∀ k, gammaOrbit s k = Complex.GammaSeq s (k + 1) := by
    intro k
    induction k with
    | zero => rfl
    | succ k ih =>
      rw [gammaOrbit, ih]
      exact (gammaStep_spec s (k + 1) (by omega) h0 hse (hPe (k + 1) (by omega))
        (by exact_mod_cast hqe (k + 1))).2
  refine ⟨horb, ?_⟩
  have h := (Complex.GammaSeq_tendsto_Gamma s).comp (Filter.tendsto_add_atTop_nat 1)
  exact h.congr (fun k => (horb k).symm)

end EML.LadderGamma
