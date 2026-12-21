-- Exact factorization, including empty fibers (requires a fallback output).
theorem factors {X L Y : Type} (T : X → L) (g : X → Y) (fallback : Y) :
    (∃ F : L → Y, ∀ x, F (T x) = g x) ↔
    (∀ x y, T x = T y → g x = g y) := by
  classical
  constructor
  · rintro ⟨F, h⟩ x y e
    rw [← h x, ← h y, e]
  · intro h
    refine ⟨fun l => if p : ∃ x, T x = l then g (Classical.choose p) else fallback, ?_⟩
    intro x
    have p : ∃ y, T y = T x := ⟨x, rfl⟩
    simp only [dif_pos p]
    exact h _ _ (Classical.choose_spec p)

theorem swapped : (∀ b : Bool, (!(!b)) = b) ∧
    ¬ ∃ F : Bool → Bool, ∀ b, F b = b ∧ F (!b) = b := by
  constructor
  · intro b; cases b <;> rfl
  · rintro ⟨F, h⟩
    have bad : false = true := (h false).1.symm.trans (h true).2
    contradiction

theorem decoder_obstruction {L Y : Type} (D : L → Y) (a b : L) (h : D a ≠ D b) :
    a ≠ b := fun e => h (congrArg D e)
