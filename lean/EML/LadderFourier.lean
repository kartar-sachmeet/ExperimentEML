import EML.Ladder
import Mathlib.Analysis.Fourier.ZMod
import Mathlib.Analysis.SpecialFunctions.Gaussian.FourierTransform

/-! # Rung 8: the Fourier transform

The Fourier transform maps functions to functions, so it is not one EML tree;
it acts on trees.  Three certified instances:

* **Discrete on `ℤ/2`.** Mathlib's `ZMod.dft` of the sample `(x, y)` is
  `(x + y, x - y)`: the total addition and subtraction trees of rung 1, for
  every real `x, y`.
* **Discrete on `ℤ/4` (multiplication-free over all of `ℂ⁴`).** Quarter turns
  `±i` on `z = r + i m` are coordinate swaps `(∓m, ±r)` requiring **zero**
  multiplications, so all four complex bins of `ZMod.dft (N := 4)` are built
  solely from `addTotalTree` and `subTotalTree`.  Every real and imaginary
  output tree is `Defined` on **all** of `ℂ⁴`—including exact zero
  cancellations such as `(1, -1, 0, 0)` and `(1, 1, 1, 1)` where compact
  complex addition hits a zero-logarithm singularity (`EML.RH.divisorT_three_two_undefined`).
* **Continuous.** The EML tree `G(x) = exp(-π x²)` is a fixed point of
  Mathlib's Fourier integral `Real.fourierIntegral`:
  `𝓕[x ↦ G(x)](ξ) = G(ξ)`.  `G` is undefined at `x = 0`, `x = e^e` and
  `πx² = e` (gadget guards), a finite set, so the integral does not see it.

No tree-to-tree Fourier transform exists in general: the transform of an
elementary function is usually not elementary (Liouville), and equality of
the results is undecidable (Richardson).  Certified transform pairs, like this
one, are what the language can hold. -/

namespace EML.LadderFourier

open EML EML.Arithmetic EML.Compact EML.Ladder MeasureTheory

/-! ## Discrete Fourier transform on `ℤ/2` -/

theorem stdAddChar_neg_one : (ZMod.stdAddChar (-(1 * 1) : ZMod 2) : ℂ) = -1 := by
  have h : (-(1 * 1) : ZMod 2) = ((-1 : ℤ) : ZMod 2) := by decide
  rw [h, ZMod.stdAddChar_coe]
  push_cast
  rw [show 2 * (Real.pi : ℂ) * Complex.I * -1 / 2 = -(Real.pi * Complex.I) by ring,
    Complex.exp_neg, Complex.exp_pi_mul_I]
  norm_num

/-- `DFT₂(x, y) = (x + y, x - y)` for every real `x, y`, as EML trees. -/
theorem dft_two (env : Env) (x y : ℝ) (hx : env 0 = x) (hy : env 1 = y) :
    (addTotalTree xTree yTree).eval env = ZMod.dft (N := 2) (![(x : ℂ), (y : ℂ)] : ZMod 2 → ℂ) 0 ∧
      (subTotalTree xTree yTree).eval env = ZMod.dft (N := 2) (![(x : ℂ), (y : ℂ)] : ZMod 2 → ℂ) 1 := by
  have huniv : (Finset.univ : Finset (ZMod 2)) = {0, 1} := by decide
  have h01 : (0 : ZMod 2) ≠ 1 := by decide
  refine ⟨?_, ?_⟩
  · rw [(add_xy_total env x y hx hy).2, ZMod.dft_apply_zero, huniv, Finset.sum_pair h01]
    rfl
  · rw [(sub_xy_total env x y hx hy).2, ZMod.dft_apply, huniv, Finset.sum_pair h01,
      stdAddChar_neg_one]
    simp only [zero_mul, neg_zero, AddChar.map_zero_eq_one, one_smul, smul_eq_mul]
    show (x : ℂ) - y = 1 * x + -1 * y
    ring

/-! ## Multiplication-free Discrete Fourier transform on `ℤ/4` over all of `ℂ⁴` -/

theorem stdAddChar_zmod4_one : (ZMod.stdAddChar (1 : ZMod 4) : ℂ) = Complex.I := by
  have h : (1 : ZMod 4) = ((1 : ℤ) : ZMod 4) := by decide
  rw [h, ZMod.stdAddChar_coe]
  push_cast
  rw [show 2 * (Real.pi : ℂ) * Complex.I * 1 / 4 = ((Real.pi / 2 : ℝ) : ℂ) * Complex.I by
    push_cast; ring, Complex.exp_mul_I]
  rw [← Complex.ofReal_cos, ← Complex.ofReal_sin, Real.cos_pi_div_two, Real.sin_pi_div_two]
  simp

theorem stdAddChar_zmod4_two : (ZMod.stdAddChar (2 : ZMod 4) : ℂ) = -1 := by
  have h : (2 : ZMod 4) = ((2 : ℤ) : ZMod 4) := by decide
  rw [h, ZMod.stdAddChar_coe]
  push_cast
  rw [show 2 * (Real.pi : ℂ) * Complex.I * 2 / 4 = (Real.pi : ℂ) * Complex.I by ring,
    Complex.exp_pi_mul_I]

theorem stdAddChar_zmod4_three : (ZMod.stdAddChar (3 : ZMod 4) : ℂ) = -Complex.I := by
  have h : (3 : ZMod 4) = ((-1 : ℤ) : ZMod 4) := by decide
  rw [h, ZMod.stdAddChar_coe]
  push_cast
  rw [show 2 * (Real.pi : ℂ) * Complex.I * -1 / 4 = -(((Real.pi / 2 : ℝ) : ℂ) * Complex.I) by
    push_cast; ring, Complex.exp_neg, Complex.exp_mul_I]
  rw [← Complex.ofReal_cos, ← Complex.ofReal_sin, Real.cos_pi_div_two, Real.sin_pi_div_two]
  simp [Complex.inv_I]

private theorem sum_zmod4 (g : ZMod 4 → ℂ) :
    (∑ j : ZMod 4, g j) = g 0 + g 1 + g 2 + g 3 := by
  have huniv : (Finset.univ : Finset (ZMod 4)) = {0, 1, 2, 3} := by decide
  rw [huniv, Finset.sum_insert (by decide), Finset.sum_insert (by decide),
    Finset.sum_insert (by decide), Finset.sum_singleton]
  ring

theorem zmod4_dft_eval (z₀ z₁ z₂ z₃ : ℂ) :
    let f : ZMod 4 → ℂ := ![z₀, z₁, z₂, z₃]
    ZMod.dft (N := 4) f 0 = (z₀ + z₂) + (z₁ + z₃) ∧
    ZMod.dft (N := 4) f 1 = (z₀ - z₂) - Complex.I * (z₁ - z₃) ∧
    ZMod.dft (N := 4) f 2 = (z₀ + z₂) - (z₁ + z₃) ∧
    ZMod.dft (N := 4) f 3 = (z₀ - z₂) + Complex.I * (z₁ - z₃) := by
  dsimp only
  refine ⟨?_, ?_, ?_, ?_⟩
  · rw [ZMod.dft_apply_zero, sum_zmod4]; dsimp; ring
  · rw [ZMod.dft_apply, sum_zmod4]
    have c0 : (-((0 : ZMod 4) * 1) : ZMod 4) = 0 := by decide
    have c1 : (-((1 : ZMod 4) * 1) : ZMod 4) = 3 := by decide
    have c2 : (-((2 : ZMod 4) * 1) : ZMod 4) = 2 := by decide
    have c3 : (-((3 : ZMod 4) * 1) : ZMod 4) = 1 := by decide
    rw [c0, c1, c2, c3, AddChar.map_zero_eq_one, stdAddChar_zmod4_three,
      stdAddChar_zmod4_two, stdAddChar_zmod4_one]
    simp only [smul_eq_mul]; dsimp; ring
  · rw [ZMod.dft_apply, sum_zmod4]
    have c0 : (-((0 : ZMod 4) * 2) : ZMod 4) = 0 := by decide
    have c1 : (-((1 : ZMod 4) * 2) : ZMod 4) = 2 := by decide
    have c2 : (-((2 : ZMod 4) * 2) : ZMod 4) = 0 := by decide
    have c3 : (-((3 : ZMod 4) * 2) : ZMod 4) = 2 := by decide
    rw [c0, c1, c2, c3, AddChar.map_zero_eq_one, stdAddChar_zmod4_two]
    simp only [smul_eq_mul]; dsimp; ring
  · rw [ZMod.dft_apply, sum_zmod4]
    have c0 : (-((0 : ZMod 4) * 3) : ZMod 4) = 0 := by decide
    have c1 : (-((1 : ZMod 4) * 3) : ZMod 4) = 1 := by decide
    have c2 : (-((2 : ZMod 4) * 3) : ZMod 4) = 2 := by decide
    have c3 : (-((3 : ZMod 4) * 3) : ZMod 4) = 3 := by decide
    rw [c0, c1, c2, c3, AddChar.map_zero_eq_one, stdAddChar_zmod4_one,
      stdAddChar_zmod4_two, stdAddChar_zmod4_three]
    simp only [smul_eq_mul]; dsimp; ring

/-- Multiplication-free `DFT₄` real/imaginary coordinate EML trees using only `addTotalTree`
and `subTotalTree` (defined on all of `ℝ⁸ ≅ ℂ⁴` with zero excluded points). -/
def dft4Re0Tree (xr₀ xr₁ xr₂ xr₃ : Tree) : Tree :=
  addTotalTree (addTotalTree xr₀ xr₂) (addTotalTree xr₁ xr₃)

def dft4Im0Tree (xi₀ xi₁ xi₂ xi₃ : Tree) : Tree :=
  addTotalTree (addTotalTree xi₀ xi₂) (addTotalTree xi₁ xi₃)

def dft4Re1Tree (xr₀ xr₂ xi₁ xi₃ : Tree) : Tree :=
  addTotalTree (subTotalTree xr₀ xr₂) (subTotalTree xi₁ xi₃)

def dft4Im1Tree (xr₁ xr₃ xi₀ xi₂ : Tree) : Tree :=
  subTotalTree (subTotalTree xi₀ xi₂) (subTotalTree xr₁ xr₃)

def dft4Re2Tree (xr₀ xr₁ xr₂ xr₃ : Tree) : Tree :=
  subTotalTree (addTotalTree xr₀ xr₂) (addTotalTree xr₁ xr₃)

def dft4Im2Tree (xi₀ xi₁ xi₂ xi₃ : Tree) : Tree :=
  subTotalTree (addTotalTree xi₀ xi₂) (addTotalTree xi₁ xi₃)

def dft4Re3Tree (xr₀ xr₂ xi₁ xi₃ : Tree) : Tree :=
  subTotalTree (subTotalTree xr₀ xr₂) (subTotalTree xi₁ xi₃)

def dft4Im3Tree (xr₁ xr₃ xi₀ xi₂ : Tree) : Tree :=
  addTotalTree (subTotalTree xi₀ xi₂) (subTotalTree xr₁ xr₃)

private theorem add4_total_spec (a b c d : Tree) (env : Env)
    (ha : a.Defined env) (hb : b.Defined env) (hc : c.Defined env) (hd : d.Defined env)
    (va vb vc vd : ℝ)
    (hva : a.eval env = va) (hvb : b.eval env = vb) (hvc : c.eval env = vc) (hvd : d.eval env = vd) :
    (addTotalTree (addTotalTree a c) (addTotalTree b d)).Defined env ∧
      (addTotalTree (addTotalTree a c) (addTotalTree b d)).eval env = ((va + vc + (vb + vd) : ℝ) : ℂ) := by
  obtain ⟨hd1, he1⟩ := addTotal_spec a c env ha hc va vc hva hvc
  obtain ⟨hd2, he2⟩ := addTotal_spec b d env hb hd vb vd hvb hvd
  obtain ⟨hd3, he3⟩ := addTotal_spec _ _ env hd1 hd2 (va + vc) (vb + vd)
    (by rw [he1]; push_cast; ring) (by rw [he2]; push_cast; ring)
  exact ⟨hd3, by rw [he3]; push_cast; ring⟩

private theorem sub_add_total_spec (a b c d : Tree) (env : Env)
    (ha : a.Defined env) (hb : b.Defined env) (hc : c.Defined env) (hd : d.Defined env)
    (va vb vc vd : ℝ)
    (hva : a.eval env = va) (hvb : b.eval env = vb) (hvc : c.eval env = vc) (hvd : d.eval env = vd) :
    (subTotalTree (addTotalTree a c) (addTotalTree b d)).Defined env ∧
      (subTotalTree (addTotalTree a c) (addTotalTree b d)).eval env = ((va + vc - (vb + vd) : ℝ) : ℂ) := by
  obtain ⟨hd1, he1⟩ := addTotal_spec a c env ha hc va vc hva hvc
  obtain ⟨hd2, he2⟩ := addTotal_spec b d env hb hd vb vd hvb hvd
  obtain ⟨hd3, he3⟩ := subTotal_spec _ _ env hd1 hd2 (va + vc) (vb + vd)
    (by rw [he1]; push_cast; ring) (by rw [he2]; push_cast; ring)
  exact ⟨hd3, by rw [he3]; push_cast; ring⟩

private theorem add_sub_total_spec (a c b d : Tree) (env : Env)
    (ha : a.Defined env) (hc : c.Defined env) (hb : b.Defined env) (hd : d.Defined env)
    (va vc vb vd : ℝ)
    (hva : a.eval env = va) (hvc : c.eval env = vc) (hvb : b.eval env = vb) (hvd : d.eval env = vd) :
    (addTotalTree (subTotalTree a c) (subTotalTree b d)).Defined env ∧
      (addTotalTree (subTotalTree a c) (subTotalTree b d)).eval env = ((va - vc + (vb - vd) : ℝ) : ℂ) := by
  obtain ⟨hd1, he1⟩ := subTotal_spec a c env ha hc va vc hva hvc
  obtain ⟨hd2, he2⟩ := subTotal_spec b d env hb hd vb vd hvb hvd
  obtain ⟨hd3, he3⟩ := addTotal_spec _ _ env hd1 hd2 (va - vc) (vb - vd)
    (by rw [he1]; push_cast; ring) (by rw [he2]; push_cast; ring)
  exact ⟨hd3, by rw [he3]; push_cast; ring⟩

private theorem sub_sub_total_spec (a c b d : Tree) (env : Env)
    (ha : a.Defined env) (hc : c.Defined env) (hb : b.Defined env) (hd : d.Defined env)
    (va vc vb vd : ℝ)
    (hva : a.eval env = va) (hvc : c.eval env = vc) (hvb : b.eval env = vb) (hvd : d.eval env = vd) :
    (subTotalTree (subTotalTree a c) (subTotalTree b d)).Defined env ∧
      (subTotalTree (subTotalTree a c) (subTotalTree b d)).eval env = ((va - vc - (vb - vd) : ℝ) : ℂ) := by
  obtain ⟨hd1, he1⟩ := subTotal_spec a c env ha hc va vc hva hvc
  obtain ⟨hd2, he2⟩ := subTotal_spec b d env hb hd vb vd hvb hvd
  obtain ⟨hd3, he3⟩ := subTotal_spec _ _ env hd1 hd2 (va - vc) (vb - vd)
    (by rw [he1]; push_cast; ring) (by rw [he2]; push_cast; ring)
  exact ⟨hd3, by rw [he3]; push_cast; ring⟩

/-- Total multiplication-free `DFT₄` over **all** of `ℂ⁴`: every real and imaginary
coordinate tree is `Defined` (zero excluded points, including `0` and `e^e`) and
reconstructs `ZMod.dft (N := 4)` at every frequency bin `k ∈ {0, 1, 2, 3}`. -/
theorem dft_four_complex (env : Env)
    (xr₀ xr₁ xr₂ xr₃ xi₀ xi₁ xi₂ xi₃ : Tree)
    (hxr₀ : xr₀.Defined env) (hxr₁ : xr₁.Defined env) (hxr₂ : xr₂.Defined env) (hxr₃ : xr₃.Defined env)
    (hxi₀ : xi₀.Defined env) (hxi₁ : xi₁.Defined env) (hxi₂ : xi₂.Defined env) (hxi₃ : xi₃.Defined env)
    (r₀ r₁ r₂ r₃ m₀ m₁ m₂ m₃ : ℝ)
    (vr₀ : xr₀.eval env = r₀) (vr₁ : xr₁.eval env = r₁) (vr₂ : xr₂.eval env = r₂) (vr₃ : xr₃.eval env = r₃)
    (vi₀ : xi₀.eval env = m₀) (vi₁ : xi₁.eval env = m₁) (vi₂ : xi₂.eval env = m₂) (vi₃ : xi₃.eval env = m₃) :
    let f : ZMod 4 → ℂ := ![r₀ + m₀ * Complex.I, r₁ + m₁ * Complex.I,
                            r₂ + m₂ * Complex.I, r₃ + m₃ * Complex.I]
    ((dft4Re0Tree xr₀ xr₁ xr₂ xr₃).Defined env ∧ (dft4Im0Tree xi₀ xi₁ xi₂ xi₃).Defined env ∧
      (dft4Re0Tree xr₀ xr₁ xr₂ xr₃).eval env + (dft4Im0Tree xi₀ xi₁ xi₂ xi₃).eval env * Complex.I =
        ZMod.dft (N := 4) f 0) ∧
    ((dft4Re1Tree xr₀ xr₂ xi₁ xi₃).Defined env ∧ (dft4Im1Tree xr₁ xr₃ xi₀ xi₂).Defined env ∧
      (dft4Re1Tree xr₀ xr₂ xi₁ xi₃).eval env + (dft4Im1Tree xr₁ xr₃ xi₀ xi₂).eval env * Complex.I =
        ZMod.dft (N := 4) f 1) ∧
    ((dft4Re2Tree xr₀ xr₁ xr₂ xr₃).Defined env ∧ (dft4Im2Tree xi₀ xi₁ xi₂ xi₃).Defined env ∧
      (dft4Re2Tree xr₀ xr₁ xr₂ xr₃).eval env + (dft4Im2Tree xi₀ xi₁ xi₂ xi₃).eval env * Complex.I =
        ZMod.dft (N := 4) f 2) ∧
    ((dft4Re3Tree xr₀ xr₂ xi₁ xi₃).Defined env ∧ (dft4Im3Tree xr₁ xr₃ xi₀ xi₂).Defined env ∧
      (dft4Re3Tree xr₀ xr₂ xi₁ xi₃).eval env + (dft4Im3Tree xr₁ xr₃ xi₀ xi₂).eval env * Complex.I =
        ZMod.dft (N := 4) f 3) := by
  dsimp only
  obtain ⟨hF0, hF1, hF2, hF3⟩ := zmod4_dft_eval
    (r₀ + m₀ * Complex.I) (r₁ + m₁ * Complex.I) (r₂ + m₂ * Complex.I) (r₃ + m₃ * Complex.I)
  obtain ⟨dr0, er0⟩ := add4_total_spec xr₀ xr₁ xr₂ xr₃ env hxr₀ hxr₁ hxr₂ hxr₃ r₀ r₁ r₂ r₃ vr₀ vr₁ vr₂ vr₃
  obtain ⟨di0, ei0⟩ := add4_total_spec xi₀ xi₁ xi₂ xi₃ env hxi₀ hxi₁ hxi₂ hxi₃ m₀ m₁ m₂ m₃ vi₀ vi₁ vi₂ vi₃
  obtain ⟨dr1, er1⟩ := add_sub_total_spec xr₀ xr₂ xi₁ xi₃ env hxr₀ hxr₂ hxi₁ hxi₃ r₀ r₂ m₁ m₃ vr₀ vr₂ vi₁ vi₃
  obtain ⟨di1, ei1⟩ := sub_sub_total_spec xi₀ xi₂ xr₁ xr₃ env hxi₀ hxi₂ hxr₁ hxr₃ m₀ m₂ r₁ r₃ vi₀ vi₂ vr₁ vr₃
  obtain ⟨dr2, er2⟩ := sub_add_total_spec xr₀ xr₁ xr₂ xr₃ env hxr₀ hxr₁ hxr₂ hxr₃ r₀ r₁ r₂ r₃ vr₀ vr₁ vr₂ vr₃
  obtain ⟨di2, ei2⟩ := sub_add_total_spec xi₀ xi₁ xi₂ xi₃ env hxi₀ hxi₁ hxi₂ hxi₃ m₀ m₁ m₂ m₃ vi₀ vi₁ vi₂ vi₃
  obtain ⟨dr3, er3⟩ := sub_sub_total_spec xr₀ xr₂ xi₁ xi₃ env hxr₀ hxr₂ hxi₁ hxi₃ r₀ r₂ m₁ m₃ vr₀ vr₂ vi₁ vi₃
  obtain ⟨di3, ei3⟩ := add_sub_total_spec xi₀ xi₂ xr₁ xr₃ env hxi₀ hxi₂ hxr₁ hxr₃ m₀ m₂ r₁ r₃ vi₀ vi₂ vr₁ vr₃
  refine ⟨⟨dr0, di0, ?_⟩, ⟨dr1, di1, ?_⟩, ⟨dr2, di2, ?_⟩, ⟨dr3, di3, ?_⟩⟩
  · rw [dft4Re0Tree, dft4Im0Tree, er0, ei0, hF0]; push_cast; ring
  · rw [dft4Re1Tree, dft4Im1Tree, er1, ei1, hF1]; push_cast
    have hI2 : Complex.I ^ 2 = -1 := Complex.I_sq
    linear_combination ((m₁ : ℂ) - m₃) * hI2
  · rw [dft4Re2Tree, dft4Im2Tree, er2, ei2, hF2]; push_cast; ring
  · rw [dft4Re3Tree, dft4Im3Tree, er3, ei3, hF3]; push_cast
    have hI2 : Complex.I ^ 2 = -1 := Complex.I_sq
    linear_combination (-(m₁ : ℂ) + m₃) * hI2

/-- Core 3-variable `{1, x, y, z}` specialization of `DFT₄(1, x, y, z)` for `by rfl` Python binding:
defined for **every** real `(x, y, z)` (including `(x, y, z) = (-1, 0, 0)` DC cancellation and
`(1, 1, 1)` non-DC roots-of-unity cancellation). -/
theorem dft_four_real_1xyz (env : Env) (x y z : ℝ)
    (hx : env 0 = x) (hy : env 1 = y) (hz : env 2 = z) :
    let f : ZMod 4 → ℂ := ![(1 : ℂ), (x : ℂ), (y : ℂ), (z : ℂ)]
    (dft4Re0Tree .one xTree yTree (.var 2)).Defined env ∧
    (dft4Re0Tree .one xTree yTree (.var 2)).eval env = ZMod.dft (N := 4) f 0 ∧
    (subTotalTree .one yTree).Defined env ∧
    (subTotalTree (.var 2) xTree).Defined env ∧
    (subTotalTree .one yTree).eval env + (subTotalTree (.var 2) xTree).eval env * Complex.I =
      ZMod.dft (N := 4) f 1 ∧
    (dft4Re2Tree .one xTree yTree (.var 2)).Defined env ∧
    (dft4Re2Tree .one xTree yTree (.var 2)).eval env = ZMod.dft (N := 4) f 2 ∧
    (subTotalTree xTree (.var 2)).Defined env ∧
    (subTotalTree .one yTree).eval env + (subTotalTree xTree (.var 2)).eval env * Complex.I =
      ZMod.dft (N := 4) f 3 := by
  dsimp only
  obtain ⟨hF0, hF1, hF2, hF3⟩ := zmod4_dft_eval (1 : ℂ) (x : ℂ) (y : ℂ) (z : ℂ)
  have h1 : (Tree.one).eval env = ((1 : ℝ) : ℂ) := by simp [Tree.eval]
  obtain ⟨d0, e0⟩ := add4_total_spec .one xTree yTree (.var 2) env trivial trivial trivial trivial
    1 x y z h1 hx hy hz
  obtain ⟨d2, e2⟩ := sub_add_total_spec .one xTree yTree (.var 2) env trivial trivial trivial trivial
    1 x y z h1 hx hy hz
  obtain ⟨d1r, e1r⟩ := subTotal_spec .one yTree env trivial trivial 1 y h1 hy
  obtain ⟨d1i, e1i⟩ := subTotal_spec (.var 2) xTree env trivial trivial z x hz hx
  obtain ⟨d3i, e3i⟩ := subTotal_spec xTree (.var 2) env trivial trivial x z hx hz
  refine ⟨d0, ?_, d1r, d1i, ?_, d2, ?_, d3i, ?_⟩
  · rw [dft4Re0Tree, e0, hF0]; push_cast; ring
  · rw [e1r, e1i, hF1]; push_cast; ring
  · rw [dft4Re2Tree, e2, hF2]; push_cast; ring
  · rw [e1r, e3i, hF3]; push_cast; ring

/-- Regression 1 (exact DC cancellation `(1, -1, 0, 0)`): `DFT₄(1, -1, 0, 0) = (0, 1 + i, 2, 1 - i)`
with every EML tree defined through exact `0`. -/
theorem dft_four_dc_cancel (env : Env)
    (hx : env 0 = (-1 : ℝ)) (hy : env 1 = (0 : ℝ)) (hz : env 2 = (0 : ℝ)) :
    (dft4Re0Tree .one xTree yTree (.var 2)).Defined env ∧
    (dft4Re0Tree .one xTree yTree (.var 2)).eval env = 0 ∧
    ZMod.dft (N := 4) (![(1 : ℂ), -1, 0, 0] : ZMod 4 → ℂ) 0 = 0 ∧
    ZMod.dft (N := 4) (![(1 : ℂ), -1, 0, 0] : ZMod 4 → ℂ) 1 = 1 + Complex.I ∧
    ZMod.dft (N := 4) (![(1 : ℂ), -1, 0, 0] : ZMod 4 → ℂ) 2 = 2 ∧
    ZMod.dft (N := 4) (![(1 : ℂ), -1, 0, 0] : ZMod 4 → ℂ) 3 = 1 - Complex.I := by
  have hspec := dft_four_real_1xyz env (-1) 0 0 hx hy hz
  obtain ⟨h0, h1, h2, h3⟩ := zmod4_dft_eval (1 : ℂ) (-1) 0 0
  have hcast : (![(1 : ℂ), ((-1 : ℝ) : ℂ), ((0 : ℝ) : ℂ), ((0 : ℝ) : ℂ)] : ZMod 4 → ℂ) =
      ![(1 : ℂ), -1, 0, 0] := by push_cast; rfl
  refine ⟨hspec.1, ?_, ?_, ?_, ?_, ?_⟩
  · rw [hspec.2.1, hcast, h0]; ring
  · rw [h0]; ring
  · rw [h1]; ring
  · rw [h2]; ring
  · rw [h3]; ring

/-- Regression 2 (roots-of-unity sum `(1, 1, 1, 1)`): `DFT₄(1, 1, 1, 1) = (4, 0, 0, 0)`
with every EML tree defined on all cancelling non-DC modes. -/
theorem dft_four_ones (env : Env)
    (hx : env 0 = (1 : ℝ)) (hy : env 1 = (1 : ℝ)) (hz : env 2 = (1 : ℝ)) :
    (dft4Re2Tree .one xTree yTree (.var 2)).Defined env ∧
    (dft4Re2Tree .one xTree yTree (.var 2)).eval env = 0 ∧
    ZMod.dft (N := 4) (![(1 : ℂ), 1, 1, 1] : ZMod 4 → ℂ) 0 = 4 ∧
    ZMod.dft (N := 4) (![(1 : ℂ), 1, 1, 1] : ZMod 4 → ℂ) 1 = 0 ∧
    ZMod.dft (N := 4) (![(1 : ℂ), 1, 1, 1] : ZMod 4 → ℂ) 2 = 0 ∧
    ZMod.dft (N := 4) (![(1 : ℂ), 1, 1, 1] : ZMod 4 → ℂ) 3 = 0 := by
  have hspec := dft_four_real_1xyz env 1 1 1 hx hy hz
  obtain ⟨h0, h1, h2, h3⟩ := zmod4_dft_eval (1 : ℂ) 1 1 1
  have hcast : (![(1 : ℂ), ((1 : ℝ) : ℂ), ((1 : ℝ) : ℂ), ((1 : ℝ) : ℂ)] : ZMod 4 → ℂ) =
      ![(1 : ℂ), 1, 1, 1] := by push_cast; rfl
  refine ⟨hspec.2.2.2.2.2.1, ?_, ?_, ?_, ?_, ?_⟩
  · rw [hspec.2.2.2.2.2.2.1, hcast, h2]; ring
  · rw [h0]; norm_num
  · rw [h1]; ring
  · rw [h2]; ring
  · rw [h3]; ring

/-- Regression 3 (unit impulse at index 1 `(0, 1, 0, 0)`): `DFT₄(0, 1, 0, 0) = (1, -i, -1, i)`,
certifying the `∓i` quarter-turn sign and bin order against Mathlib's `ZMod.dft`. -/
theorem dft_four_impulse1 :
    ZMod.dft (N := 4) (![(0 : ℂ), 1, 0, 0] : ZMod 4 → ℂ) 0 = 1 ∧
    ZMod.dft (N := 4) (![(0 : ℂ), 1, 0, 0] : ZMod 4 → ℂ) 1 = -Complex.I ∧
    ZMod.dft (N := 4) (![(0 : ℂ), 1, 0, 0] : ZMod 4 → ℂ) 2 = -1 ∧
    ZMod.dft (N := 4) (![(0 : ℂ), 1, 0, 0] : ZMod 4 → ℂ) 3 = Complex.I := by
  obtain ⟨h0, h1, h2, h3⟩ := zmod4_dft_eval (0 : ℂ) 1 0 0
  exact ⟨by rw [h0]; ring, by rw [h1]; ring, by rw [h2]; ring, by rw [h3]; ring⟩

/-! ## The Gaussian is its own Fourier transform -/

/-- `G(x) = exp(-π x²) = 1 / exp(π · x²)`. -/
def gaussTree : Tree := expNegTree (mulTree piCompactTree (squareTree xTree))

private theorem pi_lt_ee : Real.pi < Real.exp (Real.exp 1) := by
  have h1 := Real.pi_lt_d2
  have h2 := Real.add_one_le_exp (Real.exp 1)
  have h3 : (2.7 : ℝ) < Real.exp 1 := by have := Real.exp_one_gt_d9; norm_num at this ⊢; linarith
  linarith

theorem gauss_spec (x : ℝ) (h0 : x ≠ 0) (he : x ≠ Real.exp (Real.exp 1))
    (hq : Real.pi * x ^ 2 ≠ Real.exp 1) :
    gaussTree.Defined (fun _ => (x : ℂ)) ∧
      gaussTree.eval (fun _ => (x : ℂ)) = Complex.exp (-Real.pi * 1 * (x : ℂ) ^ 2) := by
  set env : Env := fun _ => (x : ℂ)
  have ex : xTree.eval env = x := rfl
  have hee : Complex.exp (Complex.exp 1) = ((Real.exp (Real.exp 1) : ℝ) : ℂ) := by
    rw [← Complex.ofReal_one, ← Complex.ofReal_exp, ← Complex.ofReal_exp]
  have hx0 : xTree.eval env ≠ 0 := by rw [ex]; exact_mod_cast h0
  have hxg : Complex.exp 1 - Complex.log (xTree.eval env) ≠ 0 :=
    guard_of_ne (by rw [ex, hee]; exact_mod_cast he)
  have hsq := squareTree_eval xTree env hx0 hxg
  have hsqd : (squareTree xTree).Defined env := mulTree_defined _ _ env trivial trivial hx0 hx0 hxg
  have hsq0 : (squareTree xTree).eval env ≠ 0 := by
    rw [hsq, ex]; exact pow_ne_zero 2 (by exact_mod_cast h0)
  obtain ⟨hpd, hp⟩ := pi_forty_eight env
  have hp0 : piCompactTree.eval env ≠ 0 := by rw [hp]; exact_mod_cast Real.pi_ne_zero
  have hpg : Complex.exp 1 - Complex.log (piCompactTree.eval env) ≠ 0 := by
    rw [hp]; refine guard_of_ne (ne_ee_of_norm_lt ?_)
    rw [Complex.norm_real, Real.norm_eq_abs, abs_of_pos Real.pi_pos]; exact pi_lt_ee
  have hm : (mulTree piCompactTree (squareTree xTree)).eval env = ((Real.pi * x ^ 2 : ℝ) : ℂ) := by
    rw [mulTree_eval _ _ env hp0 hsq0 hpg, hp, hsq, ex]; push_cast; ring
  have hmd := mulTree_defined _ _ env hpd hsqd hp0 hsq0 hpg
  have hg : Complex.exp 1 - Complex.log (Complex.exp ((mulTree piCompactTree
      (squareTree xTree)).eval env)) ≠ 0 := by
    rw [hm, ← Complex.ofReal_exp, log_ofReal_exp, show Complex.exp 1 = ((Real.exp 1 : ℝ) : ℂ) by
      rw [← Complex.ofReal_one, ← Complex.ofReal_exp]]
    exact_mod_cast sub_ne_zero.mpr (Ne.symm hq)
  refine ⟨expNegTree_defined _ env hmd hg, ?_⟩
  rw [gaussTree, expNegTree_eval _ env hg, hm]
  push_cast; ring_nf

/-- `𝓕[exp(-π x²)] = exp(-π ξ²)`, with both sides EML trees. -/
theorem gauss_fourier_fixed (ξ : ℝ) (h0 : ξ ≠ 0) (he : ξ ≠ Real.exp (Real.exp 1))
    (hq : Real.pi * ξ ^ 2 ≠ Real.exp 1) :
    Real.fourierIntegral (fun x : ℝ => gaussTree.eval (fun _ => (x : ℂ))) ξ =
      gaussTree.eval (fun _ => (ξ : ℂ)) := by
  set r := Real.sqrt (Real.exp 1 / Real.pi)
  have hnull : volume ({0, Real.exp (Real.exp 1), r, -r} : Set ℝ) = 0 :=
    Set.Finite.measure_zero (Set.toFinite _) volume
  have hae : (fun x : ℝ => gaussTree.eval (fun _ => (x : ℂ))) =ᵐ[volume]
      (fun x : ℝ => Complex.exp (-Real.pi * 1 * (x : ℂ) ^ 2)) := by
    filter_upwards [measure_zero_iff_ae_nmem.mp hnull] with x hx
    simp only [Set.mem_insert_iff, Set.mem_singleton_iff, not_or] at hx
    refine (gauss_spec x hx.1 hx.2.1 (fun h => ?_)).2
    have hx2 : x ^ 2 = Real.exp 1 / Real.pi := by
      field_simp; linarith [h]
    have habs : |x| = r := by rw [← Real.sqrt_sq_eq_abs, hx2]
    rcases (abs_eq (Real.sqrt_nonneg _)).mp habs with h' | h'
    · exact hx.2.2.1 h'
    · exact hx.2.2.2 h'
  have hF : Real.fourierIntegral (fun x : ℝ => gaussTree.eval (fun _ => (x : ℂ))) ξ =
      Real.fourierIntegral (fun x : ℝ => Complex.exp (-Real.pi * 1 * (x : ℂ) ^ 2)) ξ := by
    rw [Real.fourierIntegral_real_eq, Real.fourierIntegral_real_eq]
    exact integral_congr_ae (hae.mono fun x hx => by simp only [hx])
  rw [hF, fourierIntegral_gaussian_pi (b := 1) (by simp), (gauss_spec ξ h0 he hq).2]
  simp

end EML.LadderFourier

#print axioms EML.LadderFourier.dft_four_complex
#print axioms EML.LadderFourier.dft_four_real_1xyz
#print axioms EML.LadderFourier.dft_four_dc_cancel
#print axioms EML.LadderFourier.dft_four_ones
#print axioms EML.LadderFourier.dft_four_impulse1
