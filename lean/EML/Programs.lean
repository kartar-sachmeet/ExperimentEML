import EML.Substitution
import EML.Transformer
import EML.RH
import Mathlib.NumberTheory.Harmonic.Int
import Mathlib.NumberTheory.Divisors

/-! # Apply programs: one EML step map, iterated

A **program** is a step `σ : Fin 3 → Tree` (a simultaneous substitution: slot
`i` of the next state is the tree `σ i` in the current state), an initial
state `init` (trees in the input variables) and a `readout` tree.  Its
meaning is the iteration of the step's evaluation; its **flat form** is the
single tree obtained by substituting the step into itself `n` times.

* `eval_flat`: the flat tree evaluates to the iterated semantics;
* `binPow_eq`: composing by squaring (`F^(2m) = F^m ∘ F^m`, the `O(log n)`
  apply description of `eml/apply.py`) builds *the same tree* as `n` single
  substitutions;
* `flat_defined`: the flat tree is defined (no zero `Log` argument) when the
  initial state, every step along the run and the readout are.

Instances: the harmonic numbers and the divisor sum `σ(n)`, the latter
through the floor indicator `⌊n/d⌋ - ⌊(n-1)/d⌋ = [d ∣ n]`; together they give
Lagarias's `L_n = H_n + exp(H_n) log H_n - σ(n)` as one fixed-size step per
sum and an iteration count.  `rh_program_iff` proves that "every program value
`L_n`, `n ≥ 1`, is `≥ 0`" is **equivalent** to `LagariasCriterion` (with
Mathlib's `σ` and `harmonic`).  Lagarias (2002) proved that criterion
equivalent to the Riemann hypothesis; that theorem is not formalized here,
and RH is of course not proved. -/

namespace EML.Programs

open EML EML.Arithmetic EML.Compact EML.Ladder EML.Transformer EML.RealArithmetic

abbrev Subst := Fin 3 → Tree

def idS : Subst := fun i => .var i

/-- `comp σ τ`: first `τ`, then `σ` (substitute `τ` into `σ`). -/
def comp (σ τ : Subst) : Subst := fun i => (σ i).subst τ

theorem subst_idS (t : Tree) : t.subst idS = t := by
  induction t with
  | one => rfl
  | var i => rfl
  | eml a b iha ihb => simp [Tree.subst, iha, ihb]

theorem comp_assoc (σ τ ρ : Subst) : comp (comp σ τ) ρ = comp σ (comp τ ρ) := by
  funext i
  exact subst_comp τ ρ (σ i)

@[simp] theorem idS_comp (τ : Subst) : comp idS τ = τ := rfl

@[simp] theorem comp_idS (σ : Subst) : comp σ idS = σ := by
  funext i
  simp [comp, subst_idS]

/-- `σ^n` by `n` single substitutions. -/
def powS (σ : Subst) : ℕ → Subst
  | 0 => idS
  | n + 1 => comp σ (powS σ n)

theorem powS_add (σ : Subst) (a b : ℕ) : powS σ (a + b) = comp (powS σ a) (powS σ b) := by
  induction a with
  | zero => simp [powS]
  | succ a ih =>
      rw [show a + 1 + b = (a + b) + 1 by omega, powS, ih, powS, comp_assoc]

/-- `σ^n` by squaring: `O(log n)` compositions (the apply description). -/
def binPow (σ : Subst) (n : ℕ) : Subst :=
  if n = 0 then idS
  else if n % 2 = 0 then comp (binPow σ (n / 2)) (binPow σ (n / 2))
  else comp σ (binPow σ (n - 1))
termination_by n
decreasing_by all_goals omega

theorem binPow_eq (σ : Subst) (n : ℕ) : binPow σ n = powS σ n := by
  induction n using Nat.strong_induction_on with
  | _ n ih =>
    rw [binPow]
    split_ifs with h0 h2
    · subst h0; rfl
    · have e : n / 2 + n / 2 = n := by omega
      rw [ih (n / 2) (by omega), ← powS_add, e]
    · rw [ih (n - 1) (by omega)]
      obtain ⟨m, rfl⟩ : ∃ m, n = m + 1 := ⟨n - 1, by omega⟩
      simp [powS]

/-- One step of the semantics: evaluate every slot's tree in the current state. -/
noncomputable def stepEnv (σ : Subst) (env : Env) : Env := fun i => (σ i).eval env

theorem eval_powS (σ : Subst) (n : ℕ) (env : Env) (i : Fin 3) :
    (powS σ n i).eval env = ((stepEnv σ)^[n] env) i := by
  induction n generalizing i with
  | zero => rfl
  | succ n ih =>
      rw [Function.iterate_succ_apply']
      change ((σ i).subst (powS σ n)).eval env = _
      rw [eval_subst]
      congr 1
      funext j
      exact ih j

theorem defined_powS (σ : Subst) (n : ℕ) (env : Env)
    (h : ∀ k < n, ∀ i, (σ i).Defined ((stepEnv σ)^[k] env)) :
    ∀ i, (powS σ n i).Defined env := by
  induction n with
  | zero => intro i; trivial
  | succ n ih =>
      intro i
      apply defined_subst
      · exact ih (fun k hk => h k (by omega))
      · have he : (fun j => (powS σ n j).eval env) = (stepEnv σ)^[n] env := by
          funext j; exact eval_powS σ n env j
        rw [he]
        exact h n (by omega) i

structure Program where
  step : Subst
  init : Subst
  readout : Tree

/-- The state after `n` steps, as trees in the inputs. -/
def Program.state (p : Program) (n : ℕ) : Subst := comp (powS p.step n) p.init

/-- The flat tree: the readout of the `n`-th state. -/
def Program.flat (p : Program) (n : ℕ) : Tree := p.readout.subst (p.state n)

/-- The same tree, described by composing by squaring. -/
def Program.flatBin (p : Program) (n : ℕ) : Tree := p.readout.subst (comp (binPow p.step n) p.init)

theorem Program.flatBin_eq (p : Program) (n : ℕ) : p.flatBin n = p.flat n := by
  simp [Program.flatBin, Program.flat, Program.state, binPow_eq]

/-- The iterated semantics: the state after `n` steps, as values. -/
noncomputable def Program.run (p : Program) (n : ℕ) (env : Env) : Env :=
  (stepEnv p.step)^[n] (stepEnv p.init env)

theorem Program.eval_state (p : Program) (n : ℕ) (env : Env) (i : Fin 3) :
    (p.state n i).eval env = p.run n env i := by
  change ((powS p.step n i).subst p.init).eval env = _
  rw [eval_subst]
  exact eval_powS p.step n _ i

theorem Program.eval_flat (p : Program) (n : ℕ) (env : Env) :
    (p.flat n).eval env = p.readout.eval (p.run n env) := by
  rw [Program.flat, eval_subst]
  congr 1
  funext i
  exact p.eval_state n env i

theorem Program.flat_defined (p : Program) (n : ℕ) (env : Env)
    (hi : ∀ i, (p.init i).Defined env)
    (hs : ∀ k < n, ∀ i, (p.step i).Defined (p.run k env))
    (hr : p.readout.Defined (p.run n env)) :
    (p.flat n).Defined env := by
  apply defined_subst
  · intro i
    apply defined_subst
    · exact hi
    · exact defined_powS p.step n _ hs i
  · have he : (fun i => (p.state n i).eval env) = p.run n env := by
      funext i; exact p.eval_state n env i
    rw [he]
    exact hr

/-! ### Instance 1: harmonic numbers, state `(k + 1, H_k)` -/

/-- `1 - 1`. -/
def zeroT : Tree := subTotalTree .one .one

theorem zeroT_spec (env : Env) : zeroT.Defined env ∧ zeroT.eval env = ((0 : ℝ) : ℂ) := by
  have h := subTotal_spec .one .one env trivial trivial 1 1 (by simp [Tree.eval]) (by simp [Tree.eval])
  refine ⟨h.1, ?_⟩
  rw [zeroT, h.2]
  simp

def hStep : Subst := ![addTotalTree (.var 0) .one, addTotalTree (.var 1) (reciprocalPositiveTree (.var 0)),
  .var 2]

def hInit : Subst := ![.one, zeroT, .var 2]

def harmonicProg : Program := ⟨hStep, hInit, .var 1⟩

theorem hStep_spec (k h : ℝ) (e : ℂ) (hk : 0 < k) :
    (∀ i, (hStep i).Defined ![(k : ℂ), (h : ℂ), e]) ∧
      stepEnv hStep ![(k : ℂ), (h : ℂ), e] = ![((k + 1 : ℝ) : ℂ), ((h + 1 / k : ℝ) : ℂ), e] := by
  set S : Env := ![(k : ℂ), (h : ℂ), e]
  have hx0 : (Tree.var 0).eval S = (k : ℂ) := rfl
  have hx1 : (Tree.var 1).eval S = (h : ℂ) := rfl
  have hrd := reciprocalPositiveTree_defined (.var 0) S k trivial hx0 hk
  have hrv := reciprocalPositiveTree_eval (.var 0) S k trivial hx0 hk
  have ha := addTotal_spec (.var 0) .one S trivial trivial k 1 hx0 (by simp [Tree.eval])
  have hb := addTotal_spec (.var 1) _ S trivial hrd h (1 / k) hx1 hrv
  refine ⟨fun i => ?_, ?_⟩
  · fin_cases i
    · exact ha.1
    · exact hb.1
    · trivial
  · funext i
    fin_cases i
    · show (addTotalTree (.var 0) .one).eval S = _
      rw [ha.2]; simp
    · show (addTotalTree (.var 1) (reciprocalPositiveTree (.var 0))).eval S = _
      rw [hb.2]; simp
    · rfl

theorem harmonic_run (n : ℕ) (env : Env) :
    harmonicProg.run n env = ![(((n : ℝ) + 1 : ℝ) : ℂ), (((harmonic n : ℚ) : ℝ) : ℂ), env 2] := by
  induction n with
  | zero =>
      funext i
      fin_cases i <;> simp [Program.run, harmonicProg, stepEnv, hInit, Tree.eval, (zeroT_spec env).2]
  | succ n ih =>
      have hs : harmonicProg.run (n + 1) env = stepEnv hStep (harmonicProg.run n env) := by
        simp only [Program.run, Function.iterate_succ_apply']; rfl
      rw [hs, ih, (hStep_spec _ _ _ (by positivity)).2]
      funext i
      fin_cases i
      · simp
      · simp [harmonic_succ]
      · rfl

theorem harmonic_defined (n : ℕ) (env : Env) : ∀ i, (hStep i).Defined (harmonicProg.run n env) := by
  rw [harmonic_run]
  exact (hStep_spec _ _ _ (by positivity)).1

/-! ### Instance 2: the divisor sum, state `(d, Σ_{e < d} e [e ∣ n], n)` -/

theorem floor_spec (t : Tree) (env : Env) (ht : t.Defined env) (x : ℝ) (hx : t.eval env = x) :
    (floorTree t).Defined env ∧ (floorTree t).eval env = ((⌊x⌋ : ℤ) : ℂ) := by
  obtain ⟨hfd, hf⟩ := frac_spec t env ht x hx
  obtain ⟨hd, hv⟩ := subTotal_spec t _ env ht hfd x _ hx hf
  refine ⟨hd, ?_⟩
  rw [floorTree, hv, ← Complex.ofReal_intCast, ← Complex.ofReal_sub, Int.self_sub_fract]

/-- `t / d` with `d` in slot 0. -/
def quotT (t : Tree) : Tree := mulTotalTree t (reciprocalPositiveTree (.var 0))

/-- `⌊n/d⌋ - ⌊(n-1)/d⌋` with `d` in slot 0 and `n` in slot 2: `[d ∣ n]`. -/
def indT : Tree :=
  subTotalTree (floorTree (quotT (.var 2))) (floorTree (quotT (subTotalTree (.var 2) .one)))

def sStep : Subst := ![addTotalTree (.var 0) .one, addTotalTree (.var 1) (mulTotalTree (.var 0) indT), .var 2]

def sInit : Subst := ![.one, zeroT, .var 2]

def sigmaProg : Program := ⟨sStep, sInit, .var 1⟩

/-- The indicator as reals. -/
noncomputable def indR (d N : ℝ) : ℝ := ((⌊N * (1 / d)⌋ : ℤ) : ℝ) - ((⌊(N - 1) * (1 / d)⌋ : ℤ) : ℝ)

theorem sStep_spec (d a N : ℝ) (hd : 0 < d) :
    (∀ i, (sStep i).Defined ![(d : ℂ), (a : ℂ), (N : ℂ)]) ∧
      stepEnv sStep ![(d : ℂ), (a : ℂ), (N : ℂ)] =
        ![((d + 1 : ℝ) : ℂ), ((a + d * indR d N : ℝ) : ℂ), (N : ℂ)] := by
  set S : Env := ![(d : ℂ), (a : ℂ), (N : ℂ)]
  have hx0 : (Tree.var 0).eval S = (d : ℂ) := rfl
  have hx1 : (Tree.var 1).eval S = (a : ℂ) := rfl
  have hx2 : (Tree.var 2).eval S = (N : ℂ) := rfl
  have hrd := reciprocalPositiveTree_defined (.var 0) S d trivial hx0 hd
  have hrv := reciprocalPositiveTree_eval (.var 0) S d trivial hx0 hd
  have hq1 := mulTotal_spec (.var 2) _ S N (1 / d) trivial hrd hx2 hrv
  have hf1 := floor_spec _ S hq1.1 _ hq1.2
  have hs := subTotal_spec (.var 2) .one S trivial trivial N 1 hx2 (by simp [Tree.eval])
  have hq2 := mulTotal_spec _ _ S (N - 1) (1 / d) hs.1 hrd (by rw [hs.2]; push_cast; ring) hrv
  have hf2 := floor_spec _ S hq2.1 _ hq2.2
  have hi := subTotal_spec _ _ S hf1.1 hf2.1 ((⌊N * (1 / d)⌋ : ℤ) : ℝ) ((⌊(N - 1) * (1 / d)⌋ : ℤ) : ℝ)
    (by rw [hf1.2]; push_cast; rfl) (by rw [hf2.2]; push_cast; rfl)
  have hm := mulTotal_spec (.var 0) indT S d (indR d N) trivial hi.1 hx0 (by simp only [indT, quotT]; rw [hi.2, indR]; push_cast; ring)
  have hb := addTotal_spec (.var 1) _ S trivial hm.1 a _ hx1 hm.2
  have ha := addTotal_spec (.var 0) .one S trivial trivial d 1 hx0 (by simp [Tree.eval])
  refine ⟨fun i => ?_, ?_⟩
  · fin_cases i
    · exact ha.1
    · exact hb.1
    · trivial
  · funext i
    fin_cases i
    · show (addTotalTree (.var 0) .one).eval S = _
      rw [ha.2]; simp
    · show (addTotalTree (.var 1) (mulTotalTree (.var 0) indT)).eval S = _
      rw [hb.2]; push_cast; ring
    · rfl

/-- `⌊n/d⌋ - ⌊(n-1)/d⌋ = [d ∣ n]` for naturals `n, d ≥ 1`. -/
theorem indR_nat (n d : ℕ) (hn : 1 ≤ n) :
    indR (d : ℝ) (n : ℝ) = if d ∣ n then 1 else 0 := by
  obtain ⟨m, rfl⟩ : ∃ m, n = m + 1 := ⟨n - 1, by omega⟩
  have fl : ∀ k : ℕ, ⌊(k : ℝ) * (1 / (d : ℝ))⌋ = ((k / d : ℕ) : ℤ) := by
    intro k
    have e : (k : ℝ) * (1 / (d : ℝ)) = (((k : ℚ) / d : ℚ) : ℝ) := by push_cast; ring
    rw [e, Rat.floor_cast, Rat.floor_natCast_div_natCast]
    norm_cast
  have e : ((m + 1 : ℕ) : ℝ) - 1 = (m : ℝ) := by push_cast; ring
  rw [indR, e, fl, fl, Nat.succ_div]
  split_ifs <;> push_cast <;> ring

/-- The partial divisor sum `Σ_{e ≤ k} e [e ∣ n]`. -/
noncomputable def partialSigma (n k : ℕ) : ℝ := ∑ e ∈ Finset.range (k + 1), if e ∣ n then (e : ℝ) else 0

theorem partialSigma_succ (n k : ℕ) :
    partialSigma n (k + 1) = partialSigma n k + if k + 1 ∣ n then ((k : ℝ) + 1) else 0 := by
  rw [partialSigma, partialSigma, Finset.sum_range_succ]
  push_cast
  rfl

theorem sigma_run (n : ℕ) (hn : 1 ≤ n) (env : Env) (h2 : env 2 = (n : ℂ)) (k : ℕ) :
    sigmaProg.run k env = ![(((k : ℝ) + 1 : ℝ) : ℂ), ((partialSigma n k : ℝ) : ℂ), (((n : ℝ)) : ℂ)] := by
  induction k with
  | zero =>
      funext i
      fin_cases i <;> simp [Program.run, sigmaProg, stepEnv, sInit, Tree.eval, (zeroT_spec env).2,
        partialSigma, h2]
  | succ k ih =>
      have hs : sigmaProg.run (k + 1) env = stepEnv sStep (sigmaProg.run k env) := by
        simp only [Program.run, Function.iterate_succ_apply']; rfl
      rw [hs, ih, (sStep_spec _ _ _ (by positivity)).2]
      have hi := indR_nat n (k + 1) hn
      push_cast at hi
      funext i
      fin_cases i
      · simp
      · show ((partialSigma n k + ((k : ℝ) + 1) * indR ((k : ℝ) + 1) (n : ℝ) : ℝ) : ℂ) =
            ((partialSigma n (k + 1) : ℝ) : ℂ)
        rw [hi, partialSigma_succ]
        split_ifs <;> push_cast <;> ring
      · rfl

theorem sigma_defined (n : ℕ) (hn : 1 ≤ n) (env : Env) (h2 : env 2 = (n : ℂ)) (k : ℕ) :
    ∀ i, (sStep i).Defined (sigmaProg.run k env) := by
  rw [sigma_run n hn env h2]
  exact (sStep_spec _ _ _ (by positivity)).1

theorem partialSigma_eq (n : ℕ) (hn : 1 ≤ n) :
    partialSigma n n = ((ArithmeticFunction.sigma 1 n : ℕ) : ℝ) := by
  rw [partialSigma, ArithmeticFunction.sigma_one_apply, ← Nat.filter_dvd_eq_divisors (by omega),
    Finset.sum_filter]
  push_cast
  rfl

/-! ### Lagarias's `L_n` as two programs and one readout -/

/-- `H + exp(H)·log(H) - s` with `H` in slot 0 and `s` in slot 1. -/
def lagReadout : Tree :=
  subTotalTree (addTotalTree (.var 0) (mulTotalTree (.eml (.var 0) .one) (logTree (.var 0)))) (.var 1)

theorem lagReadout_spec (H s : ℝ) (e : ℂ) (hH : 0 < H) :
    lagReadout.Defined ![(H : ℂ), (s : ℂ), e] ∧
      lagReadout.eval ![(H : ℂ), (s : ℂ), e] = ((H + Real.exp H * Real.log H - s : ℝ) : ℂ) := by
  set S : Env := ![(H : ℂ), (s : ℂ), e]
  have hx0 : (Tree.var 0).eval S = (H : ℂ) := rfl
  have hx1 : (Tree.var 1).eval S = (s : ℂ) := rfl
  have hl := logTree_positiveReal_parts (.var 0) S H trivial hx0 hH
  have he : (Tree.eml (.var 0) .one).eval S = ((Real.exp H : ℝ) : ℂ) := by
    rw [exp_eval, hx0, Complex.ofReal_exp]
  have hm := mulTotal_spec (.eml (.var 0) .one) (logTree (.var 0)) S _ _
    (exp_defined (.var 0) S trivial) hl.1 he hl.2
  have ha := addTotal_spec (.var 0) _ S trivial hm.1 H _ hx0 hm.2
  have hsub := subTotal_spec _ (.var 1) S ha.1 trivial (H + Real.exp H * Real.log H) s
    (by rw [ha.2]; push_cast; ring) hx1
  refine ⟨hsub.1, ?_⟩
  rw [lagReadout, hsub.2]
  push_cast
  ring

/-- `L_n`: the readout applied to the harmonic and divisor-sum programs, each
run `n` steps; the only input is `n` (slot 2). -/
def lagariasProgramTree (n : ℕ) : Tree :=
  lagReadout.subst ![harmonicProg.flat n, sigmaProg.flat n, .var 2]

theorem harmonic_flat (n : ℕ) (env : Env) :
    (harmonicProg.flat n).Defined env ∧
      (harmonicProg.flat n).eval env = (((harmonic n : ℚ) : ℝ) : ℂ) := by
  refine ⟨harmonicProg.flat_defined n env ?_ (fun k _ => harmonic_defined k env) trivial, ?_⟩
  · intro i; fin_cases i
    · trivial
    · exact (zeroT_spec env).1
    · trivial
  · rw [Program.eval_flat, harmonic_run]; rfl

theorem sigma_flat (n : ℕ) (hn : 1 ≤ n) (env : Env) (h2 : env 2 = (n : ℂ)) :
    (sigmaProg.flat n).Defined env ∧
      (sigmaProg.flat n).eval env = (((ArithmeticFunction.sigma 1 n : ℕ) : ℝ) : ℂ) := by
  refine ⟨sigmaProg.flat_defined n env ?_ (fun k _ => sigma_defined n hn env h2 k) trivial, ?_⟩
  · intro i; fin_cases i
    · trivial
    · exact (zeroT_spec env).1
    · trivial
  · rw [Program.eval_flat, sigma_run n hn env h2, ← partialSigma_eq n hn]; rfl

/-- **The program computes Lagarias's `L_n`**, exactly, for every `n ≥ 1`. -/
theorem lagarias_program (n : ℕ) (hn : 1 ≤ n) (env : Env) (h2 : env 2 = (n : ℂ)) :
    (lagariasProgramTree n).Defined env ∧
      (lagariasProgramTree n).eval env =
        (((harmonic n : ℝ) + Real.exp (harmonic n) * Real.log (harmonic n)
          - ((ArithmeticFunction.sigma 1 n : ℕ) : ℝ) : ℝ) : ℂ) := by
  obtain ⟨hhd, hhv⟩ := harmonic_flat n env
  obtain ⟨hsd, hsv⟩ := sigma_flat n hn env h2
  have hpos : (0 : ℝ) < (harmonic n : ℝ) := by exact_mod_cast harmonic_pos (by omega)
  have hvals : (fun i => (![harmonicProg.flat n, sigmaProg.flat n, Tree.var 2] i).eval env) =
      ![(((harmonic n : ℚ) : ℝ) : ℂ), (((ArithmeticFunction.sigma 1 n : ℕ) : ℝ) : ℂ), env 2] := by
    funext i; fin_cases i
    · exact hhv
    · exact hsv
    · rfl
  obtain ⟨hrd, hrv⟩ := lagReadout_spec (harmonic n : ℝ) (((ArithmeticFunction.sigma 1 n : ℕ) : ℝ)) (env 2) hpos
  refine ⟨?_, ?_⟩
  · apply defined_subst
    · intro i; fin_cases i
      · exact hhd
      · exact hsd
      · trivial
    · rw [hvals]; exact hrd
  · rw [lagariasProgramTree, eval_subst, hvals, hrv]

/-- RH in program form: every `L_n`, `n ≥ 1`, computed by the program with
input `n`, is a nonnegative real. -/
def RH_program : Prop :=
  ∀ n : ℕ, 1 ≤ n → 0 ≤ ((lagariasProgramTree n).eval (fun _ => (n : ℂ))).re

/-- **The program form is equivalent to Lagarias's criterion** (Mathlib's `σ`
and `harmonic`).  With Lagarias (2002), not formalized here, both are
equivalent to the Riemann hypothesis. -/
theorem rh_program_iff : RH_program ↔ EML.RH.LagariasCriterion := by
  unfold RH_program EML.RH.LagariasCriterion
  refine forall_congr' fun n => imp_congr_right fun hn => ?_
  rw [(lagarias_program n hn (fun _ => (n : ℂ)) rfl).2, Complex.ofReal_re, sub_nonneg]

/-- The same statement for the description by squaring (`flatBin`): it is the
same tree. -/
theorem lagarias_program_bin (n : ℕ) :
    lagReadout.subst ![harmonicProg.flatBin n, sigmaProg.flatBin n, .var 2] = lagariasProgramTree n := by
  simp [Program.flatBin_eq, lagariasProgramTree]

#print axioms rh_program_iff
#print axioms lagarias_program
#print axioms binPow_eq
#print axioms Program.eval_flat

end EML.Programs
