import EML.Basic
import EML.Symmetry

/-! Universal-covering ("spiral staircase") semantics for EML trees.

In the flat punctured plane `ℂ \ {0}`, going once around zero returns to the same
point and forgets the total angle turned, so `Complex.log (Complex.exp w)` jumps by
`2πi · K(w)` across the negative real axis.

Lifting onto the universal cover `C̃* ≅ ℝ_{>0} × ℝ ≅ ℂ` (stored in log-polar
coordinates `w = u + iθ` with modulus `e^u` and unwrapped total angle `θ`) makes
`exp` and `Log` global inverses with no branch cut. Because addition/subtraction
does not lift canonically to the multiplicative group `C̃*`, the exact core algebra
is two-sorted:

  * `Lifted.sheet w` — a point `(e^{Re w}, Im w)` on the spiral staircase `C̃*`,
    with covering projection `π (sheet w) = exp w`;
  * `Lifted.flat z`  — a point `z` in the flat additive plane `ℂ`, with `π (flat z) = z`.

Pure exponentials `eml(a, 1)` stay on the staircase (`sheet a.proj`), where `Log`
reads `w` back globally without wrapping. Genuine additive mixtures `eml(a, b)`
with `b ≠ 1` return `flat (exp a.proj - b.log)`; a branch cut can only enter when a
`flat` additive value is subsequently fed into `Log`.

This module is strictly additive: `EML.Basic` and all existing Lean proofs remain
untouched, and `evalR_proj_eq_eval` proves that flat `Tree.eval` is the exact
principal-strip (`NoSheetWrap`) restriction of `Tree.evalR`.
-/
namespace EML.Covering

open EML Complex
open scoped Classical

/-- Two-sorted value over the universal covering `π : C̃* → ℂ^× ↪ ℂ`.
`sheet w` stores log-polar coordinates `(ln r, θ)` on the Riemann surface of `Log`
without wrapping `θ`; `flat z` stores an additive complex value in `ℂ`. -/
inductive Lifted where
  | sheet (w : ℂ)
  | flat (z : ℂ)

namespace Lifted

/-- Covering projection `π : Lifted → ℂ`. -/
noncomputable def proj : Lifted → ℂ
  | .sheet w => Complex.exp w
  | .flat z => z

/-- Principal section `σ : ℂ^× → C̃*` landing on floor `0` (`-π < θ ≤ π`). -/
noncomputable def principalSection (z : ℂ) : Lifted :=
  .sheet (Complex.log z)

/-- Deck-group action of `π₁(ℂ^×) ≅ ℤ` on the spiral staircase (`θ ↦ θ + 2πk`).
Flat additive values have no sheet label and are left fixed. -/
noncomputable def deck (k : ℤ) : Lifted → Lifted
  | .sheet w => .sheet (w + (k : ℂ) * (2 * Real.pi * I))
  | .flat z => .flat z

/-- Lifted logarithm: exact and cut-free on `sheet w`; principal branch on `flat z`. -/
noncomputable def log : Lifted → ℂ
  | .sheet w => w
  | .flat z => Complex.log z

/-- Lifted exponential: lands directly on the staircase at unwrapped coordinates `a.proj`. -/
noncomputable def exp (a : Lifted) : Lifted :=
  .sheet a.proj

/-- Lifted multiplication on the staircase (`(r₁, θ₁) · (r₂, θ₂) = (r₁r₂, θ₁ + θ₂)`),
zero cocycle defect. -/
noncomputable def mul (a b : Lifted) : Lifted :=
  .sheet (a.log + b.log)

/-- Lifted multiplicative inverse on the staircase (`(r, θ)⁻¹ = (r⁻¹, -θ)`). -/
noncomputable def inv (a : Lifted) : Lifted :=
  .sheet (-a.log)

@[simp] theorem proj_sheet (w : ℂ) : (Lifted.sheet w).proj = Complex.exp w := rfl
@[simp] theorem proj_flat (z : ℂ) : (Lifted.flat z).proj = z := rfl
@[simp] theorem log_sheet (w : ℂ) : (Lifted.sheet w).log = w := rfl
@[simp] theorem log_flat (z : ℂ) : (Lifted.flat z).log = Complex.log z := rfl
@[simp] theorem exp_eq (a : Lifted) : Lifted.exp a = .sheet a.proj := rfl

/-- Deck transformations preserve the flat projection `π`. -/
@[simp] theorem proj_deck (k : ℤ) (x : Lifted) : (x.deck k).proj = x.proj := by
  cases x with
  | sheet w =>
      simp only [deck, proj, Complex.exp_add, Complex.exp_int_mul_two_pi_mul_I, mul_one]
  | flat z => rfl

/-- `deck` is a genuine additive `ℤ`-action on `Lifted`. -/
theorem deck_zero (x : Lifted) : x.deck 0 = x := by
  cases x with
  | sheet w => simp [deck]
  | flat z => rfl

theorem deck_add (m n : ℤ) (x : Lifted) : (x.deck m).deck n = x.deck (m + n) := by
  cases x with
  | sheet w =>
      simp only [deck, Int.cast_add]
      congr 1
      ring
  | flat z => rfl

/-- Moving `k` floors up the staircase shifts `Lifted.log` by exactly `+2πik`. -/
theorem log_deck (k : ℤ) (w : ℂ) :
    ((Lifted.sheet w).deck k).log = w + (k : ℂ) * (2 * Real.pi * I) := rfl

/-- Global left inverse: `Log(exp(a)) = π(a)` for every `a : Lifted`, with no strip guard. -/
@[simp] theorem log_exp_global (a : Lifted) : (Lifted.exp a).log = a.proj := rfl

/-- Global right inverse on projections: `π(exp(Log(x))) = π(x)` for `π(x) ≠ 0`. -/
theorem proj_exp_log (x : Lifted) (hx : x.proj ≠ 0) :
    (Lifted.exp (.flat x.log)).proj = x.proj := by
  cases x with
  | sheet w => rfl
  | flat z => exact Complex.exp_log hx

/-- Principal section is a right inverse to `π` on `ℂ^×`. -/
theorem proj_principalSection (z : ℂ) (hz : z ≠ 0) : (Lifted.principalSection z).proj = z :=
  Complex.exp_log hz

/-- Zero multiplicative cocycle on the staircase: `Log(a · b) = Log(a) + Log(b)` globally. -/
theorem log_mul_global (a b : Lifted) : (Lifted.mul a b).log = a.log + b.log := rfl

theorem proj_mul (a b : Lifted) (ha : a.proj ≠ 0) (hb : b.proj ≠ 0) :
    (Lifted.mul a b).proj = a.proj * b.proj := by
  have ea : Complex.exp a.log = a.proj := proj_exp_log a ha
  have eb : Complex.exp b.log = b.proj := proj_exp_log b hb
  calc
    (Lifted.mul a b).proj = Complex.exp (a.log + b.log) := rfl
    _ = Complex.exp a.log * Complex.exp b.log := Complex.exp_add _ _
    _ = a.proj * b.proj := by rw [ea, eb]

/-- Zero inversion cocycle on the staircase: `Log(a⁻¹) = -Log(a)` globally (even on `(-∞, 0)`). -/
theorem log_inv_global (a : Lifted) : (Lifted.inv a).log = -a.log := rfl

/-- Exact bridge between staircase `Log` and principal flat `Complex.log`: they differ
by an integer multiple of `2πi` (the Corless-Jeffrey unwinding floor `K(w)`). -/
theorem sheet_log_eq_flat_log_add_int (w : ℂ) :
    ∃ k : ℤ, (Lifted.sheet w).log = Complex.log (Lifted.sheet w).proj + (k : ℂ) * (2 * Real.pi * I) := by
  have h : Complex.exp w = Complex.exp (Complex.log (Complex.exp w)) :=
    (Complex.exp_log (Complex.exp_ne_zero w)).symm
  rcases Complex.exp_eq_exp_iff_exists_int.mp h with ⟨k, hk⟩
  exact ⟨k, by simpa [Lifted.log, Lifted.proj] using hk⟩

/-- On the principal strip `-π < Im w ≤ π`, staircase `Log` equals flat `Complex.log` on the nose. -/
theorem sheet_log_eq_flat_log_of_strip {w : ℂ} (hlo : -Real.pi < w.im) (hhi : w.im ≤ Real.pi) :
    (Lifted.sheet w).log = Complex.log (Lifted.sheet w).proj := by
  simp [Lifted.log, Lifted.proj, Complex.log_exp hlo hhi]

end Lifted

/-! ## Lifted EML operator and tree semantics -/

/-- Lifted EML operator: `emlR a (sheet 0) = sheet a.proj` stays on the spiral staircase;
any non-zero logarithm subtracts into the flat additive plane `ℂ`. -/
noncomputable def emlR (a b : Lifted) : Lifted :=
  match b with
  | .sheet w => if w = 0 then .sheet a.proj else .flat (Complex.exp a.proj - w)
  | .flat z => .flat (Complex.exp a.proj - Complex.log z)

@[simp] theorem emlR_one (a : Lifted) : emlR a (.sheet 0) = .sheet a.proj := by
  simp [emlR]

/-- Unconditional projection law for `emlR`: no branch or non-zero hypotheses needed. -/
@[simp] theorem proj_emlR (a b : Lifted) :
    (emlR a b).proj = Complex.exp a.proj - b.log := by
  cases b with
  | sheet w =>
      by_cases hw : w = 0
      · simp [emlR, hw, Lifted.proj, Lifted.log]
      · simp [emlR, hw, Lifted.proj, Lifted.log]
  | flat z =>
      simp [emlR, Lifted.proj, Lifted.log]

/-- Left-slot deck invariance: deck shifts in the left argument of `emlR` vanish immediately. -/
theorem emlR_deck_left (k : ℤ) (a b : Lifted) :
    emlR (a.deck k) b = emlR a b := by
  cases b with
  | sheet w => simp [emlR, Lifted.proj_deck]
  | flat z => simp [emlR, Lifted.proj_deck]

/-- Left-slot flat periodicity: shifting `a.proj` by `2πik` leaves `(emlR a b).proj` invariant. -/
theorem proj_emlR_periodic_left (k : ℤ) (z : ℂ) (b : Lifted) :
    (emlR (.flat (z + (k : ℂ) * (2 * Real.pi * I))) b).proj = (emlR (.flat z) b).proj := by
  simp only [proj_emlR, Lifted.proj_flat, Complex.exp_add, Complex.exp_int_mul_two_pi_mul_I, mul_one]

/-- **Global logarithm template without `OffCut` or `InStrip`**:
`L(x) = eml(1, eml(eml(1, x), 1))` recovers `x.log` for *every* `x : Lifted` on *every* sheet. -/
theorem log_template_global (x : Lifted) :
    (emlR (.sheet 0) (emlR (emlR (.sheet 0) x) (.sheet 0))).proj = x.log := by
  rw [emlR_one, proj_emlR, Lifted.log_sheet, proj_emlR]
  ring

/-- **Global generalized lift collapse without `real-line` or `OffCut` guards**:
`R(y, x) = eml(y, eml(eml(y, x), 1))` equals `x.log` for *every* complex `y` and *every* sheet `x`.
In the flat plane, `R(y, x) = L(x)` failed off the real line whenever `Im(exp y - log x)` left `(-π, π]`.
On the staircase, all 660+ "real-line" lift laws collapse to this single unconditional identity. -/
theorem lift_collapse_global (y x : Lifted) :
    (emlR y (emlR (emlR y x) (.sheet 0))).proj = x.log := by
  rw [emlR_one, proj_emlR, Lifted.log_sheet, proj_emlR]
  ring

/-- Concrete check at `x = -1` on the principal sheet (`size 1, angle +π`):
unlike flat `Basic.Tree.eval` (which wraps `-e^e` to `+iπ` and returns `-iπ`),
the staircase remembers that `B = eml(e - iπ, 1)` arrived through `-π` and returns `+iπ`. -/
theorem log_template_at_neg_one :
    let x : Lifted := .sheet (Real.pi * I)
    x.proj = -1 ∧ (emlR (.sheet 0) (emlR (emlR (.sheet 0) x) (.sheet 0))).proj = Real.pi * I := by
  refine ⟨?_, ?_⟩
  · simp [Lifted.proj, Complex.exp_pi_mul_I]
  · rw [log_template_global]; rfl

/-- **Global `L(exp(w)) = w` without `InStrip`**: holds for every `w : ℂ`, on every floor. -/
theorem log_template_exp_global (w : ℂ) :
    (emlR (.sheet 0) (emlR (emlR (.sheet 0) (emlR (.flat w) (.sheet 0))) (.sheet 0))).proj = w := by
  rw [log_template_global]
  simp [emlR_one, Lifted.log, Lifted.proj]

/-- Deck covariance of the `L` template: moving `x` up `k` floors adds `2πik` to `L(x)`. -/
theorem log_template_deck (k : ℤ) (w : ℂ) :
    (emlR (.sheet 0) (emlR (emlR (.sheet 0) ((Lifted.sheet w).deck k)) (.sheet 0))).proj =
      w + (k : ℂ) * (2 * Real.pi * I) := by
  rw [log_template_global]
  rfl

/-- Left-whiskering strictification: feeding `L(x.deck k)` into the left slot of `emlR`
kills the floor difference globally. -/
theorem emlR_left_log_template_deck (k : ℤ) (w : ℂ) (c : Lifted) :
    (emlR (.flat (emlR (.sheet 0) (emlR (emlR (.sheet 0) ((Lifted.sheet w).deck k)) (.sheet 0))).proj) c).proj =
      (emlR (.flat (emlR (.sheet 0) (emlR (emlR (.sheet 0) (.sheet w)) (.sheet 0))).proj) c).proj := by
  rw [log_template_deck, log_template_global]
  exact proj_emlR_periodic_left k w c

/-! ## Tree evaluator and zero-rerun transfer theorem -/

abbrev LiftedEnv := Fin 3 → Lifted

/-- Flat environment obtained by projecting every variable via `π`. -/
noncomputable def projEnv (env : LiftedEnv) : Env :=
  fun i => (env i).proj

/-- Evaluate an `EML.Tree` in the two-sorted covering semantics. -/
noncomputable def Tree.evalR : Tree → LiftedEnv → Lifted
  | .one, _ => .sheet 0
  | .var i, env => env i
  | .eml a b, env => emlR (Tree.evalR a env) (Tree.evalR b env)

/-- No `Log` on a staircase value `sheet w` in `t` leaves the principal strip `-π < Im w ≤ π`.
Variables used only in left slots are unconstrained and may sit on any floor. -/
def NoSheetWrap : Tree → LiftedEnv → Prop
  | .one, _ => True
  | .var _, _ => True
  | .eml a b, env =>
      NoSheetWrap a env ∧ NoSheetWrap b env ∧
      (∀ w, Tree.evalR b env = .sheet w → -Real.pi < w.im ∧ w.im ≤ Real.pi)

/-- **Zero-Rerun Transfer Theorem**: whenever no staircase `Log` leaves the principal strip,
`π(t.evalR env)` equals the existing flat `t.eval (projEnv env)` on the nose.
Every previously proved Lean identity in `EML.Basic` / `EML.Laws*` therefore transfers
without re-proving or re-running any historical discovery. -/
theorem evalR_proj_eq_eval (t : Tree) (env : LiftedEnv) (h : NoSheetWrap t env) :
    (Tree.evalR t env).proj = t.eval (projEnv env) := by
  induction t with
  | one =>
      simp [Tree.evalR, Tree.eval, Lifted.proj]
  | var i =>
      rfl
  | eml a b iha ihb =>
      rcases h with ⟨ha, hb, hwrap⟩
      have hpa := iha ha
      have hpb := ihb hb
      simp only [Tree.evalR, Tree.eval, proj_emlR, EML.eml, hpa]
      congr 1
      cases hbr : Tree.evalR b env with
      | flat z =>
          have hz : z = b.eval (projEnv env) := by
            simpa [hbr, Lifted.proj] using hpb
          simp [Lifted.log, hz]
      | sheet w =>
          rcases hwrap w hbr with ⟨hlo, hhi⟩
          have hw : Complex.exp w = b.eval (projEnv env) := by
            simpa [hbr, Lifted.proj] using hpb
          rw [Lifted.log_sheet, ← hw, Complex.log_exp hlo hhi]

/-- Tree-level form of `log_template_global`: `L(var 0)` evaluates to `(env 0).log` globally. -/
def logTemplateTree : Tree :=
  .eml .one (.eml (.eml .one (.var 0)) .one)

theorem logTemplateTree_evalR (env : LiftedEnv) :
    (Tree.evalR logTemplateTree env).proj = (env 0).log := by
  simp [logTemplateTree, Tree.evalR, log_template_global]

end EML.Covering
