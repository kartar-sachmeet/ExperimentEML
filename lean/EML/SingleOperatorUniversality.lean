import EML.Compact

/-! The known swapped EML operator preserves every tree and domain under
recursive reflection. The quotient candidate has a separate obstruction:
every defined closed tree over `1` evaluates to zero or one. -/

namespace EML.SingleOperatorUniversality

open EML EML.Arithmetic EML.Compact

noncomputable def swapped (x y : ℂ) : ℂ := Complex.exp y - Complex.log x

def mirror : Tree → Tree
  | .one => .one
  | .var i => .var i
  | .eml a b => .eml (mirror b) (mirror a)

noncomputable def swapEval : Tree → Env → ℂ
  | .one, _ => 1
  | .var i, env => env i
  | .eml a b, env => swapped (swapEval a env) (swapEval b env)

def swapDefined : Tree → Env → Prop
  | .one, _ => True
  | .var _, _ => True
  | .eml a b, env => swapDefined a env ∧ swapDefined b env ∧ swapEval a env ≠ 0

def gates : Tree → Nat
  | .one | .var _ => 0
  | .eml a b => gates a + gates b + 1

theorem mirror_gates (t : Tree) : gates (mirror t) = gates t := by
  induction t with
  | one => rfl
  | var => rfl
  | eml a b ha hb => simp [mirror, gates, ha, hb, Nat.add_comm]

theorem mirror_mirror (t : Tree) : mirror (mirror t) = t := by
  induction t with
  | one => rfl
  | var => rfl
  | eml a b ha hb => simp [mirror, ha, hb]

theorem mirror_eval (t : Tree) (env : Env) : swapEval (mirror t) env = t.eval env := by
  induction t with
  | one => rfl
  | var => rfl
  | eml a b ha hb => simp [mirror, swapEval, Tree.eval, swapped, EML.eml, ha, hb]

theorem mirror_defined (t : Tree) (env : Env) :
    swapDefined (mirror t) env ↔ t.Defined env := by
  induction t with
  | one => rfl
  | var => rfl
  | eml a b ha hb => simp [mirror, swapDefined, Tree.Defined, ha, hb, mirror_eval, and_left_comm]

theorem swapped_exp (env : Env) (t : Tree) (ht : t.Defined env) :
    swapDefined (mirror (.eml t .one)) env ∧
      swapEval (mirror (.eml t .one)) env = Complex.exp (t.eval env) := by
  rw [mirror_defined, mirror_eval]
  exact ⟨⟨ht, trivial, one_ne_zero⟩, by simp [Tree.eval, EML.eml]⟩

theorem swapped_ln (env : Env) (t : Tree) (ht : t.Defined env) (h : OffCut (t.eval env)) :
    swapDefined (mirror (logTree t)) env ∧
      swapEval (mirror (logTree t)) env = Complex.log (t.eval env) := by
  rw [mirror_defined, mirror_eval]
  exact ⟨defined_logTree t env ht h.1, eval_logTree t env h⟩

theorem neg_eight_domain (env : Env) (t : Tree) (ht : t.Defined env) :
    ((negTree t).Defined env ∧ (negTree t).eval env = -t.eval env) ↔
      (-Real.pi < (t.eval env).im ∧ (t.eval env).im ≤ Real.pi ∧
        t.eval env ≠ Complex.exp 1) := by
  let z := t.eval env
  have hexp : (Tree.eml t .one).eval env = Complex.exp z := by simp [Tree.eval, EML.eml, z]
  have hinner : (Tree.eml .one (.eml t .one)).eval env =
      Complex.exp 1 - Complex.log (Complex.exp z) := by
    rw [Tree.eval, EML.eml, Tree.eval, hexp]
  constructor
  · rintro ⟨hd, hv⟩
    have hw : (Tree.eml .one (.eml t .one)).eval env ≠ 0 :=
      ((logTree_defined_iff _ env).mp hd.1).2
    have hguard : Complex.exp 1 - Complex.log ((Tree.eml t .one).eval env) ≠ 0 := by
      rw [hexp, ← hinner]
      exact hw
    rw [negTree, negLogTree_eval _ env hguard, hexp, neg_inj] at hv
    refine ⟨?_, ?_, ?_⟩
    · rw [← hv]
      exact Complex.neg_pi_lt_log_im _
    · rw [← hv]
      exact Complex.log_im_le_pi _
    · intro he
      exact hguard (by rw [hexp, hv, he, sub_self])
  · rintro ⟨hlo, hhi, he⟩
    exact ⟨negTree_defined t env ht hlo hhi (sub_ne_zero.mpr (Ne.symm he)),
      negTree_eval t env hlo hhi (sub_ne_zero.mpr (Ne.symm he))⟩

theorem neg_witness_sizes :
    gates (negTree (.var 0)) = 8 ∧ gates (negGlobalTree (.var 0)) = 16 := by
  decide

theorem swapped_neg (env : Env) (t : Tree) (ht : t.Defined env) :
    (swapDefined (mirror (negTree t)) env ∧ swapEval (mirror (negTree t)) env = -t.eval env) ↔
      (-Real.pi < (t.eval env).im ∧ (t.eval env).im ≤ Real.pi ∧
        t.eval env ≠ Complex.exp 1) := by
  rw [mirror_defined, mirror_eval, neg_eight_domain env t ht]

theorem neg_sixteen_domain (env : Env) (t : Tree) (ht : t.Defined env) :
    ((negGlobalTree t).Defined env ∧ (negGlobalTree t).eval env = -t.eval env) ↔
      t.eval env ≠ 0 := by
  constructor
  · intro h
    exact h.1.1.2.1.1.2.2
  · intro h
    exact ⟨negGlobalTree_defined t env ht h, negGlobalTree_eval t env h⟩

theorem swapped_global_neg (env : Env) (t : Tree) (ht : t.Defined env) (h : t.eval env ≠ 0) :
    swapDefined (mirror (negGlobalTree t)) env ∧
      swapEval (mirror (negGlobalTree t)) env = -t.eval env := by
  rw [mirror_defined, mirror_eval]
  exact ⟨negGlobalTree_defined t env ht h, negGlobalTree_eval t env h⟩

theorem swapped_sub (env : Env) (a b : Tree) (ha : a.Defined env) (hb : b.Defined env)
    (ha0 : a.eval env ≠ 0) (hlo : -Real.pi < (b.eval env).im) (hhi : (b.eval env).im ≤ Real.pi) :
    swapDefined (mirror (differenceTree a b)) env ∧
      swapEval (mirror (differenceTree a b)) env = a.eval env - b.eval env := by
  rw [mirror_defined, mirror_eval]
  exact ⟨differenceTree_defined a b env ha hb ha0, differenceTree_eval_strip a b env ha0 hlo hhi⟩

theorem swapped_add (env : Env) (a b : Tree) (ha : a.Defined env) (hb : b.Defined env)
    (hra : (a.eval env).im = 0) (hrb : (b.eval env).im = 0) (hbe : b.eval env ≠ Complex.exp 1) :
    swapDefined (mirror (addRealTree a b)) env ∧
      swapEval (mirror (addRealTree a b)) env = a.eval env + b.eval env := by
  rw [mirror_defined, mirror_eval]
  exact addRealTree_spec a b env ha hb hra hrb hbe

theorem swapped_mul (env : Env) (a b : Tree) (ha : a.Defined env) (hb : b.Defined env)
    (ha0 : a.eval env ≠ 0) (hb0 : b.eval env ≠ 0)
    (he : Complex.exp 1 - Complex.log (a.eval env) ≠ 0) :
    swapDefined (mirror (mulTree a b)) env ∧
      swapEval (mirror (mulTree a b)) env = a.eval env * b.eval env := by
  rw [mirror_defined, mirror_eval]
  exact ⟨mulTree_defined a b env ha hb ha0 hb0 he, mulTree_eval a b env ha0 hb0 he⟩

/-- A reciprocal in the logarithm selects the lower branch on the cut. -/
noncomputable def lower (x y : ℂ) : ℂ := Complex.exp x + Complex.log y⁻¹

open scoped ComplexConjugate

theorem lower_eml (x y : ℂ) :
    lower x y = conj (EML.eml (conj x) (conj y)) := by
  rw [lower, EML.eml, Complex.log_conj_eq_ite, Complex.log_inv_eq_ite, map_sub,
    ← Complex.exp_conj]
  split_ifs <;> simp [sub_eq_add_neg]

noncomputable def lowerEval : Tree → Env → ℂ
  | .one, _ => 1
  | .var i, env => env i
  | .eml a b, env => lower (lowerEval a env) (lowerEval b env)

def lowerDefined : Tree → Env → Prop
  | .one, _ => True
  | .var _, _ => True
  | .eml a b, env => lowerDefined a env ∧ lowerDefined b env ∧ lowerEval b env ≠ 0

theorem lower_eval (t : Tree) (env : Env) :
    lowerEval t env = conj (t.eval (fun i => conj (env i))) := by
  induction t with
  | one => simp [lowerEval, Tree.eval]
  | var => simp [lowerEval, Tree.eval]
  | eml a b ha hb => simp [lowerEval, Tree.eval, lower_eml, ha, hb]

theorem lower_defined (t : Tree) (env : Env) :
    lowerDefined t env ↔ t.Defined (fun i => conj (env i)) := by
  induction t with
  | one => rfl
  | var => rfl
  | eml a b ha hb =>
    simp [lowerDefined, Tree.Defined, ha, hb, lower_eval]

/-- A logarithm-first quotient can give compelling probe matches even for a
constant. A closed tree uses only the leaf `one`. -/
inductive ClosedQuotient where
  | one
  | op (a b : ClosedQuotient)

noncomputable def quotient (x y : ℂ) : ℂ := Complex.log y / Complex.exp x

noncomputable def ClosedQuotient.eval : ClosedQuotient → ℂ
  | .one => 1
  | .op a b => quotient a.eval b.eval

def ClosedQuotient.Defined : ClosedQuotient → Prop
  | .one => True
  | .op a b => a.Defined ∧ b.Defined ∧ b.eval ≠ 0

theorem quotient_closed_values (t : ClosedQuotient) (ht : t.Defined) :
    t.eval = 0 ∨ t.eval = 1 := by
  induction t with
  | one => exact Or.inr rfl
  | op a b _ ih =>
    obtain ⟨_, hb, hb0⟩ := ht
    have hb1 := (ih hb).resolve_left hb0
    exact Or.inl (by simp [ClosedQuotient.eval, quotient, hb1])

theorem quotient_no_closed_e (t : ClosedQuotient) (ht : t.Defined) :
    t.eval ≠ Complex.exp 1 := by
  rcases quotient_closed_values t ht with h | h
  · rw [h]; exact (Complex.exp_ne_zero _).symm
  · rw [h]; exact exp_one_ne_one.symm

/-- The four-node exponential seen in the quotient sweep needs a nonzero
input and a nonzero principal logarithm. The apparent constant uses the
same cancellation with a dummy variable in the right slot. -/
theorem quotient_exp (x u : ℂ) (hlog : Complex.log u ≠ 0) :
    quotient (quotient (quotient 1 1) (quotient x u)) u = Complex.exp x := by
  have h : quotient x u ≠ 0 := div_ne_zero hlog (Complex.exp_ne_zero _)
  have hcancel : Complex.exp (quotient (quotient 1 1) (quotient x u)) = quotient x u := by
    simpa [quotient] using (Complex.exp_log h)
  rw [quotient, hcancel, quotient, div_div_eq_mul_div]
  exact mul_div_cancel_left₀ _ hlog

/-- The interpolated candidate exposes exponential at right input zero and
negative logarithm at right input one. -/
noncomputable def interpolated (x y : ℂ) : ℂ :=
  Complex.exp x * (1 - y) - Complex.log (1 + (x - 1) * y)

def interpolatedDefined (x y : ℂ) : Prop := 1 + (x - 1) * y ≠ 0

noncomputable def interpolatedZero : ℂ := interpolated 1 1

theorem interpolated_zero :
    interpolatedDefined 1 1 ∧ interpolatedZero = 0 := by
  simp [interpolatedDefined, interpolatedZero, interpolated]

theorem interpolated_exp (x : ℂ) :
    interpolatedDefined x interpolatedZero ∧
      interpolated x interpolatedZero = Complex.exp x := by
  rw [interpolated_zero.2]
  simp [interpolatedDefined, interpolated]

theorem interpolated_neg_log (x : ℂ) (hx : x ≠ 0) :
    interpolatedDefined x 1 ∧ interpolated x 1 = -Complex.log x := by
  have h : (1 : ℂ) + (x - 1) * 1 = x := by ring
  simp [interpolatedDefined, interpolated, h, hx]

theorem interpolated_neg (x : ℂ) (hlo : -Real.pi < x.im) (hhi : x.im ≤ Real.pi) :
    interpolatedDefined (interpolated x interpolatedZero) 1 ∧
      interpolated (interpolated x interpolatedZero) 1 = -x := by
  rw [(interpolated_exp x).2]
  simpa only [Complex.log_exp hlo hhi] using
    interpolated_neg_log (Complex.exp x) (Complex.exp_ne_zero x)

theorem interpolated_inv (x : ℂ) (hx : x ≠ 0) :
    interpolatedDefined (interpolated x 1) interpolatedZero ∧
      interpolated (interpolated x 1) interpolatedZero = x⁻¹ := by
  refine ⟨(interpolated_exp _).1, ?_⟩
  rw [(interpolated_exp _).2, (interpolated_neg_log x hx).2, Complex.exp_neg,
    Complex.exp_log hx]

theorem interpolated_ln (x : ℂ) (hx : x ≠ 0) (hcut : (Complex.log x).im < Real.pi) :
    interpolatedDefined (interpolated (interpolated x 1) interpolatedZero) 1 ∧
      interpolated (interpolated (interpolated x 1) interpolatedZero) 1 = Complex.log x := by
  have hlo : -Real.pi < (-Complex.log x).im := by simp only [Complex.neg_im]; linarith
  have hhi : (-Complex.log x).im ≤ Real.pi := by
    have h := Complex.neg_pi_lt_log_im x
    simp only [Complex.neg_im]
    linarith
  rw [(interpolated_neg_log x hx).2]
  simpa only [neg_neg] using interpolated_neg (-Complex.log x) hlo hhi

#print axioms mirror_gates
#print axioms mirror_mirror
#print axioms neg_sixteen_domain
#print axioms neg_witness_sizes
#print axioms swapped_exp
#print axioms swapped_ln
#print axioms swapped_neg
#print axioms swapped_global_neg
#print axioms swapped_sub
#print axioms swapped_add
#print axioms swapped_mul
#print axioms lower_eval
#print axioms lower_defined
#print axioms quotient_no_closed_e
#print axioms quotient_exp
#print axioms interpolated_exp
#print axioms interpolated_neg
#print axioms interpolated_inv
#print axioms interpolated_ln

end EML.SingleOperatorUniversality
