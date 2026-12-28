import EML.RealArithmetic
import Mathlib.Algebra.Tropical.Basic
import Mathlib.Topology.Algebra.Order.LiminfLimsup

/-! # Tropical limits of EML trees

`lse T a b = T * log (exp (a / T) + exp (b / T))` is a single EML tree in the
leaves `T, a, b` (`lseTree`).  For `T > 0` it lies within `T * log 2` above
`max a b`, so it tends to `max a b` as `T → 0⁺`; with `b = 0` the limit is ReLU.
The same is proved for `n`-ary log-sum-exp (error `T * log n`) and for a whole
ReLU layer `x ↦ max (W x + b) 0`, again with an explicit EML tree per neuron.

The limit is of the family of trees evaluated at `T > 0`; at `T = 0` itself the
trees are undefined, and `eml` alone has no termwise tropical limit.
-/
namespace EML.Tropical

open EML EML.Arithmetic EML.RealArithmetic Filter Topology

/-! ## Log-sum-exp over the reals -/

/-- Temperature-`T` log-sum-exp of two numbers. -/
noncomputable def lse (T a b : ℝ) : ℝ := T * Real.log (Real.exp (a / T) + Real.exp (b / T))

/-- Temperature-`T` log-sum-exp of a finite family. -/
noncomputable def lseFin {ι : Type*} [Fintype ι] (T : ℝ) (a : ι → ℝ) : ℝ :=
  T * Real.log (∑ i, Real.exp (a i / T))

section Family
variable {ι : Type*} [Fintype ι] [Nonempty ι]

theorem sup_le_lseFin {T : ℝ} (hT : 0 < T) (a : ι → ℝ) :
    Finset.univ.sup' Finset.univ_nonempty a ≤ lseFin T a := by
  refine Finset.sup'_le _ _ fun i _ => ?_
  have h : Real.exp (a i / T) ≤ ∑ j, Real.exp (a j / T) :=
    Finset.single_le_sum (f := fun j => Real.exp (a j / T))
      (fun j _ => (Real.exp_pos _).le) (Finset.mem_univ i)
  have h2 := (Real.le_log_iff_exp_le ((Real.exp_pos _).trans_le h)).2 h
  rwa [div_le_iff₀' hT] at h2

theorem lseFin_le_sup_add {T : ℝ} (hT : 0 < T) (a : ι → ℝ) :
    lseFin T a ≤ Finset.univ.sup' Finset.univ_nonempty a + T * Real.log (Fintype.card ι) := by
  set m := Finset.univ.sup' Finset.univ_nonempty a
  have hle : ∑ i, Real.exp (a i / T) ≤ Fintype.card ι * Real.exp (m / T) := by
    refine (Finset.sum_le_card_nsmul _ _ (Real.exp (m / T)) fun i _ => ?_).trans_eq (by simp)
    exact Real.exp_le_exp.2
      (div_le_div_of_nonneg_right (Finset.le_sup' a (Finset.mem_univ i)) hT.le)
  have hpos : 0 < ∑ i, Real.exp (a i / T) :=
    Finset.sum_pos (fun i _ => Real.exp_pos _) Finset.univ_nonempty
  have hcard : (0 : ℝ) < Fintype.card ι := Nat.cast_pos.2 Fintype.card_pos
  calc lseFin T a ≤ T * Real.log (Fintype.card ι * Real.exp (m / T)) :=
        mul_le_mul_of_nonneg_left (Real.log_le_log hpos hle) hT.le
    _ = m + T * Real.log (Fintype.card ι) := by
        rw [Real.log_mul hcard.ne' (Real.exp_pos _).ne', Real.log_exp]
        field_simp
        ring

/-- `n`-ary dequantization: log-sum-exp tends to the maximum as `T → 0⁺`. -/
theorem tendsto_lseFin (a : ι → ℝ) :
    Tendsto (fun T => lseFin T a) (𝓝[>] 0) (𝓝 (Finset.univ.sup' Finset.univ_nonempty a)) := by
  set m := Finset.univ.sup' Finset.univ_nonempty a
  have hup : Tendsto (fun T : ℝ => m + T * Real.log (Fintype.card ι)) (𝓝[>] 0) (𝓝 m) := by
    have h : Continuous fun T : ℝ => m + T * Real.log (Fintype.card ι) := by fun_prop
    simpa using (h.tendsto 0).mono_left nhdsWithin_le_nhds
  refine tendsto_of_tendsto_of_tendsto_of_le_of_le' tendsto_const_nhds hup ?_ ?_
  · filter_upwards [self_mem_nhdsWithin] with T hT using sup_le_lseFin hT a
  · filter_upwards [self_mem_nhdsWithin] with T hT using lseFin_le_sup_add hT a

end Family

/-- Lower half of the sandwich. -/
theorem max_le_lse {T : ℝ} (hT : 0 < T) (a b : ℝ) : max a b ≤ lse T a b := by
  have ha := Real.exp_pos (a / T)
  have hb := Real.exp_pos (b / T)
  rw [lse, ← div_le_iff₀' hT, Real.le_log_iff_exp_le (by positivity)]
  rcases le_total a b with h | h
  · rw [max_eq_right h]; linarith
  · rw [max_eq_left h]; linarith

/-- Upper half of the sandwich. -/
theorem lse_le_max_add {T : ℝ} (hT : 0 < T) (a b : ℝ) :
    lse T a b ≤ max a b + T * Real.log 2 := by
  have key : Real.exp (a / T) + Real.exp (b / T) ≤ 2 * Real.exp (max a b / T) := by
    have h1 := Real.exp_le_exp.2 (div_le_div_of_nonneg_right (le_max_left a b) hT.le)
    have h2 := Real.exp_le_exp.2 (div_le_div_of_nonneg_right (le_max_right a b) hT.le)
    linarith
  calc lse T a b ≤ T * Real.log (2 * Real.exp (max a b / T)) :=
        mul_le_mul_of_nonneg_left (Real.log_le_log (by positivity) key) hT.le
    _ = max a b + T * Real.log 2 := by
        rw [Real.log_mul two_ne_zero (Real.exp_pos _).ne', Real.log_exp]
        field_simp
        ring

/-- The sandwich `max a b ≤ lse T a b ≤ max a b + T log 2` for `T > 0`. -/
theorem lse_sandwich {T : ℝ} (hT : 0 < T) (a b : ℝ) :
    max a b ≤ lse T a b ∧ lse T a b ≤ max a b + T * Real.log 2 :=
  ⟨max_le_lse hT a b, lse_le_max_add hT a b⟩

theorem abs_lse_sub_max_le {T : ℝ} (hT : 0 < T) (a b : ℝ) :
    |lse T a b - max a b| ≤ T * Real.log 2 := by
  rw [abs_of_nonneg (sub_nonneg.2 (max_le_lse hT a b))]
  linarith [lse_le_max_add hT a b]

/-- Maslov dequantization: `lse T a b → max a b` as `T → 0⁺`. -/
theorem tendsto_lse_max (a b : ℝ) :
    Tendsto (fun T => lse T a b) (𝓝[>] 0) (𝓝 (max a b)) := by
  have hup : Tendsto (fun T : ℝ => max a b + T * Real.log 2) (𝓝[>] 0) (𝓝 (max a b)) := by
    have h : Continuous fun T : ℝ => max a b + T * Real.log 2 := by fun_prop
    simpa using (h.tendsto 0).mono_left nhdsWithin_le_nhds
  refine tendsto_of_tendsto_of_tendsto_of_le_of_le' tendsto_const_nhds hup ?_ ?_
  · filter_upwards [self_mem_nhdsWithin] with T hT using max_le_lse hT a b
  · filter_upwards [self_mem_nhdsWithin] with T hT using lse_le_max_add hT a b

/-- Addition distributes over `lse T` exactly, as it does over `max`. -/
theorem lse_add_right {T : ℝ} (hT : T ≠ 0) (a b c : ℝ) :
    lse T (a + c) (b + c) = lse T a b + c := by
  have h : Real.exp ((a + c) / T) + Real.exp ((b + c) / T) =
      (Real.exp (a / T) + Real.exp (b / T)) * Real.exp (c / T) := by
    rw [add_div, add_div, Real.exp_add, Real.exp_add]; ring
  rw [lse, lse, h, Real.log_mul (by positivity) (Real.exp_pos _).ne', Real.log_exp]
  field_simp
  ring

/-- The limit is addition in Mathlib's (min-plus) `Tropical` over the order dual. -/
theorem max_eq_tropical_add (a b : ℝ) :
    OrderDual.ofDual (Tropical.untrop
      (Tropical.trop (OrderDual.toDual a) + Tropical.trop (OrderDual.toDual b))) = max a b := rfl

/-! ## ReLU -/

def relu (x : ℝ) : ℝ := max x 0

/-- Softplus at temperature `T`: `T * log (exp (x / T) + 1)`. -/
noncomputable def softplus (T x : ℝ) : ℝ := lse T x 0

theorem softplus_eq (T x : ℝ) : softplus T x = T * Real.log (Real.exp (x / T) + 1) := by
  simp [softplus, lse]

theorem abs_softplus_sub_relu_le {T : ℝ} (hT : 0 < T) (x : ℝ) :
    |softplus T x - relu x| ≤ T * Real.log 2 := abs_lse_sub_max_le hT x 0

theorem tendsto_softplus_relu (x : ℝ) :
    Tendsto (fun T => softplus T x) (𝓝[>] 0) (𝓝 (relu x)) := tendsto_lse_max x 0

/-- A layer `x ↦ σ (W x + b)` with `n` inputs and `m` neurons. -/
def layer {m n : ℕ} (σ : ℝ → ℝ) (W : Fin m → Fin n → ℝ) (b : Fin m → ℝ) (x : Fin n → ℝ) :
    Fin m → ℝ := fun j => σ (∑ i, W j i * x i + b j)

/-- The softplus layer is within `T log 2` of the ReLU layer, uniformly in the
input, the weights, the biases and the neuron. -/
theorem layer_error {m n : ℕ} {T : ℝ} (hT : 0 < T) (W : Fin m → Fin n → ℝ) (b : Fin m → ℝ)
    (x : Fin n → ℝ) (j : Fin m) :
    |layer (softplus T) W b x j - layer relu W b x j| ≤ T * Real.log 2 :=
  abs_softplus_sub_relu_le hT _

/-- Tropical ReLU layer: the softplus layer tends to the ReLU layer. -/
theorem tendsto_layer {m n : ℕ} (W : Fin m → Fin n → ℝ) (b : Fin m → ℝ) (x : Fin n → ℝ) :
    Tendsto (fun T => layer (softplus T) W b x) (𝓝[>] 0) (𝓝 (layer relu W b x)) :=
  tendsto_pi_nhds.2 fun _ => tendsto_softplus_relu _

/-! ## EML trees -/

/-- `t` is defined at `env` (no zero logarithm) with the real value `r`. -/
def HasReal (t : Tree) (env : Env) (r : ℝ) : Prop := t.Defined env ∧ t.eval env = (r : ℂ)

namespace HasReal
variable {t u v : Tree} {env : Env} {r s : ℝ}

theorem exp (h : HasReal t env r) : HasReal (expTree t) env (Real.exp r) :=
  ⟨expTree_defined t env h.1, by rw [expTree_eval, h.2, Complex.ofReal_exp]⟩

theorem log (h : HasReal t env r) (hr : 0 < r) : HasReal (logTree t) env (Real.log r) :=
  logTree_positiveReal_parts t env r h.1 h.2 hr

theorem add (hu : HasReal u env r) (hv : HasReal v env s) :
    HasReal (addRealTree u v) env (r + s) :=
  ⟨addRealTree_defined u v env r s hu.1 hv.1 hu.2 hv.2,
    addRealTree_eval u v env r s hu.1 hv.1 hu.2 hv.2⟩

/-- One-sided subtraction: five operations, no duplicated subtree, for `r ≠ 0`. -/
theorem sub (hu : HasReal u env r) (hv : HasReal v env s) (hr : r ≠ 0) :
    HasReal (subtractTree u v) env (r - s) := by
  have hu0 : u.eval env ≠ 0 := by rw [hu.2]; exact_mod_cast hr
  exact ⟨subtractTree_defined_of_real u v env hu.1 hv.1 hu0, by
    rw [subtractTree_eval_of_real u v env hu0 (by simp [hv.2]), hu.2, hv.2, Complex.ofReal_sub]⟩

theorem mul (hu : HasReal u env r) (hv : HasReal v env s) :
    HasReal (multiplyRealTree u v) env (r * s) :=
  ⟨multiplyRealTree_defined u v env r s hu.1 hv.1 hu.2 hv.2,
    multiplyRealTree_eval u v env r s hu.1 hv.1 hu.2 hv.2⟩

theorem mulPos (hu : HasReal u env r) (hv : HasReal v env s) (hr : 0 < r) (hs : 0 < s) :
    HasReal (multiplyPositiveTree u v) env (r * s) :=
  ⟨multiplyPositiveTree_defined u v env r s hu.1 hv.1 hu.2 hv.2 hr hs,
    multiplyPositiveTree_eval u v env r s hu.1 hv.1 hu.2 hv.2 hr hs⟩

theorem inv (h : HasReal t env r) (hr : 0 < r) :
    HasReal (reciprocalPositiveTree t) env (1 / r) :=
  ⟨reciprocalPositiveTree_defined t env r h.1 h.2 hr,
    reciprocalPositiveTree_eval t env r h.1 h.2 hr⟩

end HasReal

/-- `p * u` for `p > 0` and any real `u`, as `p * exp u - p * (exp u - u)`: both
products have positive factors.  `multiplyRealTree` handles both signs of `p`,
but nesting it makes `lseVarTree` about 1.8 million operations. -/
def scaleTree (p u : Tree) : Tree :=
  subtractTree (multiplyPositiveTree p (expTree u))
    (multiplyPositiveTree p (subtractTree (expTree u) u))

theorem HasReal.scale {p u : Tree} {env : Env} {r s : ℝ} (hp : HasReal p env r)
    (hu : HasReal u env s) (hr : 0 < r) : HasReal (scaleTree p u) env (r * s) := by
  have hpos : 0 < Real.exp s - s := by linarith [Real.add_one_le_exp s]
  have h := (hp.mulPos hu.exp hr (Real.exp_pos s)).sub
    (hp.mulPos (hu.exp.sub hu (Real.exp_pos s).ne') hr hpos)
    (mul_pos hr (Real.exp_pos s)).ne'
  rwa [show r * Real.exp s - r * (Real.exp s - s) = r * s by ring] at h

/-- The real number 0 as a tree: `log 1`. -/
def zeroTree : Tree := logTree .one

theorem zeroTree_hasReal (env : Env) : HasReal zeroTree env 0 := by
  have h : HasReal .one env 1 := ⟨trivial, by simp [Tree.eval]⟩
  simpa [zeroTree] using h.log one_pos

/-- `exp (a / T)`. -/
def boltzmannTree (T a : Tree) : Tree := expTree (scaleTree (reciprocalPositiveTree T) a)

/-- `T * log (exp (a / T) + exp (b / T))` as an EML tree. -/
def lseTree (T a b : Tree) : Tree :=
  scaleTree T (logTree (addRealTree (boltzmannTree T a) (boltzmannTree T b)))

/-- The tree is defined and has the value `lse T a b`, for every real `a, b`
(zero and negative included) and every `T > 0`. -/
theorem lseTree_hasReal {tT ta tb : Tree} {env : Env} {T a b : ℝ} (hT : 0 < T)
    (hT' : HasReal tT env T) (ha : HasReal ta env a) (hb : HasReal tb env b) :
    HasReal (lseTree tT ta tb) env (lse T a b) := by
  have hexp {t : Tree} {r : ℝ} (h : HasReal t env r) :
      HasReal (boltzmannTree tT t) env (Real.exp (r / T)) := by
    simpa [boltzmannTree, div_eq_inv_mul] using ((hT'.inv hT).scale h (one_div_pos.2 hT)).exp
  exact hT'.scale (((hexp ha).add (hexp hb)).log (by positivity)) hT

/-- Leaves `T = var 0`, `a = var 1`, `b = var 2`. -/
def lseVarTree : Tree := lseTree (.var 0) (.var 1) (.var 2)

/-- The environment `T, a, b` of `lseVarTree`. -/
def realEnv (T a b : ℝ) : Env := ![(T : ℂ), (a : ℂ), (b : ℂ)]

theorem lseVarTree_hasReal {T : ℝ} (hT : 0 < T) (a b : ℝ) :
    HasReal lseVarTree (realEnv T a b) (lse T a b) :=
  lseTree_hasReal hT ⟨trivial, rfl⟩ ⟨trivial, rfl⟩ ⟨trivial, rfl⟩

/-- One fixed EML tree whose values tend to `max a b` as its leaf `T → 0⁺`. -/
theorem tendsto_lseVarTree (a b : ℝ) :
    Tendsto (fun T : ℝ => lseVarTree.eval (realEnv T a b)) (𝓝[>] 0) (𝓝 ((max a b : ℝ) : ℂ)) := by
  refine ((Complex.continuous_ofReal.tendsto _).comp (tendsto_lse_max a b)).congr' ?_
  filter_upwards [self_mem_nhdsWithin] with T hT using (lseVarTree_hasReal hT a b).2.symm

/-- `∑ i, w i * x i + b` as a tree, for any trees `w i`, `x i`, `b`. -/
def affineTree : {n : ℕ} → (Fin n → Tree) → (Fin n → Tree) → Tree → Tree
  | 0, _, _, b => b
  | _ + 1, w, x, b =>
    addRealTree (multiplyRealTree (w 0) (x 0)) (affineTree (Fin.tail w) (Fin.tail x) b)

theorem affineTree_hasReal {env : Env} : {n : ℕ} → {tw tx : Fin n → Tree} → {tb : Tree} →
    {w x : Fin n → ℝ} → {b : ℝ} → (∀ i, HasReal (tw i) env (w i)) →
    (∀ i, HasReal (tx i) env (x i)) → HasReal tb env b →
    HasReal (affineTree tw tx tb) env (∑ i, w i * x i + b)
  | 0, _, _, _, _, _, _, _, _, hb => by simpa [affineTree] using hb
  | n + 1, _, _, _, _, _, _, hw, hx, hb => by
    rw [Fin.sum_univ_succ, add_assoc]
    exact ((hw 0).mul (hx 0)).add
      (affineTree_hasReal (fun i => hw i.succ) (fun i => hx i.succ) hb)

/-- One `n`-input softplus neuron as an EML tree. -/
def neuronTree {n : ℕ} (T : Tree) (w x : Fin n → Tree) (b : Tree) : Tree :=
  lseTree T (affineTree w x b) zeroTree

/-- EML ReLU layer: trees for the temperature, weights, inputs and biases give,
at each neuron, a defined tree whose value is within `T log 2` of ReLU. -/
theorem neuronTree_layer {m n : ℕ} {env : Env} {T : ℝ} (hT : 0 < T) {tT : Tree}
    {tW : Fin m → Fin n → Tree} {tx : Fin n → Tree} {tb : Fin m → Tree}
    {W : Fin m → Fin n → ℝ} {x : Fin n → ℝ} {b : Fin m → ℝ}
    (hT' : HasReal tT env T) (hW : ∀ j i, HasReal (tW j i) env (W j i))
    (hx : ∀ i, HasReal (tx i) env (x i)) (hb : ∀ j, HasReal (tb j) env (b j)) (j : Fin m) :
    HasReal (neuronTree tT (tW j) tx (tb j)) env (layer (softplus T) W b x j) ∧
      |layer (softplus T) W b x j - layer relu W b x j| ≤ T * Real.log 2 :=
  ⟨lseTree_hasReal hT hT' (affineTree_hasReal (hW j) hx (hb j)) (zeroTree_hasReal env),
    layer_error hT W b x j⟩

/-- Number of `eml` operations in a tree. -/
def gates : Tree → ℕ
  | .one => 0
  | .var _ => 0
  | .eml a b => gates a + gates b + 1

theorem gates_lseVarTree : gates lseVarTree = 2592 := by decide +kernel

end EML.Tropical
