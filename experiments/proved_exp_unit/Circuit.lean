import Fast

/-! A circuit given as AIGER text, and the bridge from a kernel check to `∀ x`. -/

namespace ExpUnit

def codesOf (s : String) : List Nat := s.toList.map Char.toNat

/-- AIGER symbol lines saying input `k` is `x[k]` and output `k` is `y[k]`. -/
def wantSyms (ni no : Nat) : List (List Nat) :=
  (List.range ni).map (fun k => codesOf s!"i{k} x[{k}]") ++
  (List.range no).map (fun k => codesOf s!"o{k} y[{k}]")

/-- The number the circuit in `text` puts on `y` when `x` is on its input (0 if unparsable). -/
def circuit (text : String) (x : Nat) : Nat :=
  match parseAag text with
  | some (c, _) => c.eval x
  | none => 0

/-- Store depth: enough for 2^13 variables. -/
def dep : Nat := 13

/-- Parses, has the stated ports in the stated bit order, and equals `g` on all `2^(a+b)`
inputs, where `g` gets the high `a` bits and the low `b` bits separately. -/
noncomputable def agrees (text : String) (a b no : Nat) (g : Nat → Nat → Nat) : Bool :=
  match parseR text with
  | some (c, syms) =>
    Nat.beq c.ni (a + b) && Nat.beq c.outs.length no
      && (wantSyms (a + b) no).all (fun s => syms.contains s)
      && fits dep c && sameR (c.ttsR dep) a b g
  | none => false

theorem agrees_sound (text : String) (a b no : Nat) (g : Nat → Nat → Nat)
    (h : agrees text a b no g = true) :
    ∀ x < 2 ^ (a + b), circuit text x = g (x / 2 ^ b) (x % 2 ^ b) := by
  intro x hx
  unfold agrees at h
  rw [parseR_eq] at h
  unfold circuit
  split at h
  · rename_i c syms e
    simp only [Bool.and_eq_true, Nat.beq_eq, sameR_eq, Aig.ttsR_eq] at h
    obtain ⟨⟨⟨⟨h1, _⟩, _⟩, h4⟩, h5⟩ := h
    show c.eval x = _
    rw [Aig.eval_eq dep c h4 x (by rw [h1]; exact hx)]
    exact sameW_sound _ _ _ _ h5 x hx
  · simp at h

/-- A table as a tree, for lookups in 8 steps instead of up to 256. -/
def sameTab (l : List Nat) (t : Tr) : Bool := allB (fun i => Nat.beq (Tr.get 8 t i) (l.getD i 0)) 8 0

theorem sameTab_sound (l t) (h : sameTab l t = true) (i : Nat) (hi : i < 2 ^ 8) :
    Tr.get 8 t i = l.getD i 0 := by
  have := allB_spec _ _ _ h i hi
  simpa using this

end ExpUnit
