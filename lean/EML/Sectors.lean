import EML.Basic

/-! Analytic guards for `R(a,x) = eml(a, eml(eml(a,x),1))`.

The principal-log strip is open at -pi and closed at pi. These endpoints
become a closed lower and open upper bound on `Arg x`. This file proves
the value under each integer-shifted window, together with definedness.
The Python interval union in `eml/sectors.py` is tested separately.
-/
namespace EML.Sectors

def liftTree (a x : Tree) : Tree := .eml a (.eml (.eml a x) .one)

theorem liftTree_defined (a x : Tree) (env : Env)
    (ha : a.Defined env) (hx : x.Defined env) (hx0 : x.eval env ≠ 0) :
    (liftTree a x).Defined env := by
  refine ⟨ha, ⟨⟨⟨ha, hx, hx0⟩, trivial, one_ne_zero⟩, ?_⟩⟩
  simp [Tree.eval, eml, Complex.exp_ne_zero]

theorem liftTree_eval_shift (a x : Tree) (env : Env) (k : ℤ)
    (hlo : -Real.pi < (Complex.exp (a.eval env) - Complex.log (x.eval env) -
      (k : ℂ) * (2 * Real.pi * Complex.I)).im)
    (hhi : (Complex.exp (a.eval env) - Complex.log (x.eval env) -
      (k : ℂ) * (2 * Real.pi * Complex.I)).im ≤ Real.pi) :
    (liftTree a x).eval env = Complex.log (x.eval env) +
      (k : ℂ) * (2 * Real.pi * Complex.I) := by
  let z := Complex.exp (a.eval env) - Complex.log (x.eval env)
  let p : ℂ := (k : ℂ) * (2 * Real.pi * Complex.I)
  have hp : Complex.exp p = 1 := by
    exact Complex.exp_eq_one_iff.mpr ⟨k, rfl⟩
  have he : Complex.exp (z - p) = Complex.exp z := by
    rw [Complex.exp_sub, hp, div_one]
  have hl : Complex.log (Complex.exp z) = z - p := by
    rw [← he]
    exact Complex.log_exp hlo hhi
  simp only [liftTree, Tree.eval, eml, Complex.log_one, sub_zero]
  change Complex.exp (a.eval env) - Complex.log (Complex.exp z) = _
  rw [hl]
  dsimp [z, p]
  ring

theorem liftTree_eval_sector (a x : Tree) (env : Env) (k : ℤ)
    (hlo : (Complex.exp (a.eval env)).im - Real.pi - (k : ℝ) * (2 * Real.pi) ≤
      (Complex.log (x.eval env)).im)
    (hhi : (Complex.log (x.eval env)).im <
      (Complex.exp (a.eval env)).im + Real.pi - (k : ℝ) * (2 * Real.pi)) :
    (liftTree a x).eval env = Complex.log (x.eval env) +
      (k : ℂ) * (2 * Real.pi * Complex.I) := by
  apply liftTree_eval_shift
  all_goals simp [Complex.sub_im, Complex.mul_im, Complex.mul_re]
  all_goals linarith

theorem liftTree_eq_of_shared_window (a b x : Tree) (env : Env) (k : ℤ)
    (ha_lo : -Real.pi < (Complex.exp (a.eval env) - Complex.log (x.eval env) -
      (k : ℂ) * (2 * Real.pi * Complex.I)).im)
    (ha_hi : (Complex.exp (a.eval env) - Complex.log (x.eval env) -
      (k : ℂ) * (2 * Real.pi * Complex.I)).im ≤ Real.pi)
    (hb_lo : -Real.pi < (Complex.exp (b.eval env) - Complex.log (x.eval env) -
      (k : ℂ) * (2 * Real.pi * Complex.I)).im)
    (hb_hi : (Complex.exp (b.eval env) - Complex.log (x.eval env) -
      (k : ℂ) * (2 * Real.pi * Complex.I)).im ≤ Real.pi) :
    (liftTree a x).eval env = (liftTree b x).eval env := by
  rw [liftTree_eval_shift a x env k ha_lo ha_hi,
    liftTree_eval_shift b x env k hb_lo hb_hi]

/-- Correct half-open endpoints for the example `a = i`, `b = 1`.
The lower endpoint is INCLUDED; the negative real axis is EXCLUDED. -/
theorem sine_sector (a x : Tree) (env : Env) (ha : a.eval env = Complex.I)
    (hlo : Real.sin 1 - Real.pi ≤ (Complex.log (x.eval env)).im)
    (hhi : (Complex.log (x.eval env)).im < Real.pi) :
    (liftTree a x).eval env = (liftTree .one x).eval env := by
  have hsin : 0 < Real.sin 1 :=
    Real.sin_pos_of_pos_of_lt_pi (by norm_num) (by linarith [Real.two_le_pi])
  have hea : (Complex.exp (a.eval env)).im = Real.sin 1 := by
    rw [ha, Complex.exp_im]
    simp
  have heb : (Complex.exp (Tree.one.eval env)).im = 0 := by
    simp [Tree.eval, Complex.exp_im]
  have hla := liftTree_eval_sector a x env 0
    (by simpa [hea] using hlo) (by simp only [hea, Int.cast_zero, zero_mul, sub_zero]; linarith)
  have hlb := liftTree_eval_sector .one x env 0
    (by simp only [heb, Int.cast_zero, zero_mul, sub_zero, zero_sub]; linarith)
    (by simpa [heb] using hhi)
  rw [hla, hlb]

end EML.Sectors
