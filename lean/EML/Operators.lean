import EML.Basic
import Mathlib.Analysis.SpecialFunctions.Complex.LogDeriv
import Mathlib.Analysis.SpecialFunctions.ExpDeriv
import Mathlib.Analysis.Calculus.Deriv.Mul

/-! Operators acting on EML trees: the derivative of a tree, the canonical
commutation relation, the Weyl relation and the oscillator ground state
(`eml/operators.py`, `experiments/quantum_operators.py`).

A *state* is a tree read as a function of its first variable `z = x₀`, the other
variables held fixed.  Operators act on states: multiplication by `z` (`X`),
`d/dz` (`D`, momentum `P = -i D`), translation and modulation.

* `Tree.deval` is the derivative rule the Python side uses,
  `d eml(a, b) = exp a · a' - b' / b`; `hasDerivAt_eval` proves it is the
  derivative wherever every `log` argument lies in the slit plane (`SmoothAt`).
  The rule never mentions a branch: `1 / b` is the same on every branch.
* `ccr`: `[X, D] t = -t`, i.e. `[X, P] = i`, for every smooth tree.
* `weyl`: translation by `a` and modulation by `b` commute up to `exp (-i a b)`.
* `ground_state`: `(z + d/dz) exp (-z²/2) = 0`, the annihilation operator kills
  the Gaussian (`exp (-z²/2)` is the tree `eml (-z²/2) 1`).
-/
namespace EML.Operators

open EML Complex

/-- The environment with `x₀` set to `z`. -/
def at0 (env : Env) (z : ℂ) : Env := Function.update env 0 z

/-- Every `log` argument met while evaluating the tree lies in the slit plane. -/
def SmoothAt : Tree → Env → Prop
  | .one, _ => True
  | .var _, _ => True
  | .eml a b, env => SmoothAt a env ∧ SmoothAt b env ∧ b.eval env ∈ slitPlane

/-- The derivative rule with respect to `x₀`: `d eml(a, b) = exp a · a' - b' / b`. -/
noncomputable def deval : Tree → Env → ℂ
  | .one, _ => 0
  | .var i, _ => if i = 0 then 1 else 0
  | .eml a b, env => exp (a.eval env) * deval a env - deval b env / b.eval env

theorem hasDerivAt_eval (t : Tree) (env : Env) (z : ℂ) (h : SmoothAt t (at0 env z)) :
    HasDerivAt (fun w => t.eval (at0 env w)) (deval t (at0 env z)) z := by
  induction t with
  | one => simpa [Tree.eval, deval] using hasDerivAt_const z (1 : ℂ)
  | var i =>
      by_cases hi : i = 0
      · subst hi
        simpa [Tree.eval, deval, at0] using hasDerivAt_id z
      · simpa [Tree.eval, deval, at0, Function.update_of_ne hi, hi] using
          hasDerivAt_const z (env i)
  | eml a b iha ihb =>
      rcases h with ⟨ha, hb, hs⟩
      have hA := iha ha
      have hB := ihb hb
      have := (hA.cexp).sub (hB.clog hs)
      simpa [Tree.eval, deval, EML.eml, div_eq_mul_inv, mul_comm] using this

/-- The canonical commutation relation on trees: `z (d/dz) t - (d/dz)(z t) = -t`,
so with `P = -i d/dz`, `[X, P] t = i t`. -/
theorem ccr (t : Tree) (env : Env) (z : ℂ) (h : SmoothAt t (at0 env z)) :
    z * deriv (fun w => t.eval (at0 env w)) z
      - deriv (fun w => w * t.eval (at0 env w)) z = -(t.eval (at0 env z)) := by
  have hd := hasDerivAt_eval t env z h
  have hm := (hasDerivAt_id' z).mul hd
  rw [hd.deriv, hm.deriv]
  ring

theorem ccr_momentum (t : Tree) (env : Env) (z : ℂ) (h : SmoothAt t (at0 env z)) :
    z * (-I * deriv (fun w => t.eval (at0 env w)) z)
      - (-I * deriv (fun w => w * t.eval (at0 env w)) z) = I * t.eval (at0 env z) := by
  have := ccr t env z h
  linear_combination (-I) * this

/-- Translation `(T_a f)(z) = f (z - a)` and modulation `(M_b f)(z) = exp(i b z) f z`. -/
def translate (a : ℂ) (f : ℂ → ℂ) : ℂ → ℂ := fun z => f (z - a)
noncomputable def modulate (b : ℂ) (f : ℂ → ℂ) : ℂ → ℂ := fun z => exp (I * b * z) * f z

/-- The Weyl relation: `T_a M_b = exp(-i a b) M_b T_a`. -/
theorem weyl (a b : ℂ) (f : ℂ → ℂ) :
    translate a (modulate b f) = fun z => exp (-(I * a * b)) * modulate b (translate a f) z := by
  funext z
  simp only [translate, modulate]
  rw [← mul_assoc, ← Complex.exp_add]
  congr 2
  ring

/-- The modulation phase is one EML gate: `exp(i b z) = eml (i b z) 1`. -/
theorem phase_is_gate (w : ℂ) : exp w = EML.eml w 1 := by
  simp [EML.eml]

/-- The oscillator ground state `exp(-z²/2)` is annihilated by `z + d/dz`. -/
theorem ground_state (z : ℂ) :
    z * exp (-(z ^ 2) / 2) + deriv (fun w => exp (-(w ^ 2) / 2)) z = 0 := by
  have h : HasDerivAt (fun w : ℂ => -(w ^ 2) / 2) (-z) z := by
    have := ((hasDerivAt_pow 2 z).neg).div_const 2
    convert this using 1
    ring
  rw [h.cexp.deriv]
  ring

end EML.Operators
