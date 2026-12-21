import Mathlib.Algebra.Group.Defs

-- Exact zero observations in a translated additive group.
theorem residualSeparation {A : Type} [AddGroup A] (x y : A) :
    (∀ c : A, x + c = 0 ↔ y + c = 0) ↔ x = y := by
  constructor
  · intro h
    have hy := (h (-x)).mp (add_neg_cancel x)
    calc
      x = 0 + x := (zero_add x).symm
      _ = y + -x + x := by rw [hy]
      _ = y := by rw [add_assoc, neg_add_cancel, add_zero]
  · intro h
    rw [h]
    exact fun _ => Iff.rfl

-- No arbitrary compression can merge a pair if it supports these probes.
theorem injectiveSummary {A B : Type} [AddGroup A] (encode : A → B)
    (probe : B → A → Prop) (spec : ∀ x c, probe (encode x) c ↔ x + c = 0)
    {x y : A} (h : encode x = encode y) : x = y := by
  apply (residualSeparation x y).mp
  intro c
  rw [← spec, ← spec, h]
