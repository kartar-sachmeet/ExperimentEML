import Aig

/-! The same parser and evaluator written with raw recursors and `Nat.*` primitives, which the
kernel reduces much faster. Each is proved equal to the readable version in `Aig.lean`. -/

namespace ExpUnit

noncomputable section

def F {β : Type} (n : Nat) (f : Nat → β) : β := Nat.rec (f 0) (fun k _ => f (Nat.succ k)) n
theorem F_eq {β : Type} (n : Nat) (f : Nat → β) : F n f = f n := by cases n <;> rfl

/-- `if n = 0 then a else b`. -/
def Z {β : Type} (n : Nat) (a b : β) : β := Nat.rec a (fun _ _ => b) n
theorem Z_eq {β : Type} (n : Nat) (a b : β) : Z n a b = if n = 0 then a else b := by cases n <;> rfl

def TF {β : Type} (t : Tr) (f : Tr → β) : β := Tr.rec (f .e) (fun x => f (.v x)) (fun l r _ _ => f (.n l r)) t
theorem TF_eq {β : Type} (t : Tr) (f : Tr → β) : TF t f = f t := by cases t <;> rfl

def L' (t : Tr) : Tr := Tr.rec .e (fun _ => .e) (fun l _ _ _ => l) t
def R' (t : Tr) : Tr := Tr.rec .e (fun _ => .e) (fun _ r _ _ => r) t
theorem L'_eq (t) : L' t = t.left := by cases t <;> rfl
theorem R'_eq (t) : R' t = t.right := by cases t <;> rfl

def getR (d : Nat) : Tr → Nat → Nat :=
  Nat.rec (fun t _ => Tr.rec 0 (fun x => x) (fun _ _ _ _ => 0) t)
    (fun _ ih t i => F (Nat.div i 2) fun j => Z (Nat.mod i 2) (ih (L' t) j) (ih (R' t) j)) d

theorem getR_eq (d t i) : getR d t i = Tr.get d t i := by
  induction d generalizing t i with
  | zero => cases t <;> rfl
  | succ d ih =>
    show F (Nat.div i 2) (fun j => Z (Nat.mod i 2) (getR d (L' t) j) (getR d (R' t) j)) = _
    rw [F_eq, Z_eq, ih, ih, L'_eq, R'_eq]
    have e1 : Nat.div i 2 = i / 2 := rfl
    have e2 : Nat.mod i 2 = i % 2 := rfl
    simp only [Tr.get, ExpUnit.force_eq, e1, e2]
    rcases Nat.mod_two_eq_zero_or_one i with a | a <;> rw [a] <;> rfl

def setR (d : Nat) : Tr → Nat → Nat → Tr :=
  Nat.rec (fun _ _ x => .v x)
    (fun _ ih t i x => F (Nat.div i 2) fun j => Z (Nat.mod i 2)
      (TF (ih (L' t) j x) fun l => TF (R' t) fun r => .n l r)
      (TF (ih (R' t) j x) fun r => TF (L' t) fun l => .n l r)) d

theorem setR_eq (d t i x) : setR d t i x = Tr.set d t i x := by
  induction d generalizing t i with
  | zero => rfl
  | succ d ih =>
    show F (Nat.div i 2) (fun j => Z (Nat.mod i 2)
      (TF (setR d (L' t) j x) fun l => TF (R' t) fun r => Tr.n l r)
      (TF (setR d (R' t) j x) fun r => TF (L' t) fun l => Tr.n l r)) = _
    simp only [F_eq, Z_eq, TF_eq, ih, L'_eq, R'_eq]
    have e1 : Nat.div i 2 = i / 2 := rfl
    have e2 : Nat.mod i 2 = i % 2 := rfl
    simp only [Tr.set, ExpUnit.force_eq, Tr.force_eq, e1, e2]
    rcases Nat.mod_two_eq_zero_or_one i with a | a <;> rw [a] <;> rfl

def litR (d ones : Nat) (t : Tr) (l : Nat) : Nat :=
  F (Nat.div l 2) fun v => Z (Nat.mod l 2) (getR d t v) (Nat.xor (getR d t v) ones)

theorem litR_eq (d ones t l) : litR d ones t l = litT d ones t l := by
  simp only [litR, litT, F_eq, Z_eq, getR_eq]
  have e1 : Nat.div l 2 = l / 2 := rfl
  have e2 : Nat.mod l 2 = l % 2 := rfl
  rw [e1, e2]
  rcases Nat.mod_two_eq_zero_or_one l with a | a <;> rw [a] <;> rfl

def runR (d ones : Nat) (as : List (Nat × Nat × Nat)) : Tr → Tr :=
  List.rec (fun t => t) (fun g _ ih t => Prod.rec (fun a p => Prod.rec (fun b c =>
    F (Nat.land (litR d ones t b) (litR d ones t c)) fun v =>
    F (Nat.div a 2) fun i => TF (setR d t i v) ih) p) g) as

theorem runR_eq (d ones as t) : runR d ones as t = runT d ones as t := by
  induction as generalizing t with
  | nil => rfl
  | cons g r ih =>
    obtain ⟨a, b, c⟩ := g
    show F (Nat.land (litR d ones t b) (litR d ones t c)) (fun v =>
      F (Nat.div a 2) fun i => TF (setR d t i v) (runR d ones r)) = _
    simp only [F_eq, TF_eq, ih, setR_eq, litR_eq, runT, force_eq, Tr.force_eq]
    rfl

def Aig.ttsR (d : Nat) (c : Aig) : List Nat :=
  F (2 ^ 2 ^ c.ni - 1) fun ones => TF (runR d ones c.ands (initT d c.ni c.ni)) fun t =>
    c.outs.map (litR d ones t)

theorem Aig.ttsR_eq (d c) : Aig.ttsR d c = c.tts d := by
  simp only [Aig.ttsR, Aig.tts, F_eq, TF_eq, runR_eq]
  exact List.map_congr_left fun o _ => litR_eq _ _ _ _

/-! Parser -/

def B {β : Type} (b : Bool) (x y : β) : β := Bool.rec y x b
theorem B_eq {β : Type} (b : Bool) (x y : β) : B b x y = bif b then x else y := by cases b <;> rfl

def prunR (cs : List Char) :
    Nat → Bool → List Nat → Bool → List Nat → List (List Nat) → List (List Nat) → PState :=
  List.rec (fun a b d e f g h => ⟨a, b, d, e, f, g, h⟩)
    (fun c _ ih num inn toks oth raw rows syms => F c.toNat fun k =>
      B (Nat.beq k 10)
        (B oth (ih 0 false [] false [] rows (raw.reverse :: syms))
          (ih 0 false [] false [] ((B inn (num :: toks) toks).reverse :: rows) syms))
        (B (Nat.beq k 32) (ih 0 false (B inn (num :: toks) toks) oth (k :: raw) rows syms)
          (B (Nat.ble 48 k) (B (Nat.ble k 57)
              (F (Nat.add (Nat.mul num 10) (Nat.sub k 48)) fun m => ih m true toks oth (k :: raw) rows syms)
              (ih num inn toks true (k :: raw) rows syms))
            (ih num inn toks true (k :: raw) rows syms)))) cs

theorem prunR_eq (cs a b d e f g h) : prunR cs a b d e f g h = prun cs ⟨a, b, d, e, f, g, h⟩ := by
  induction cs generalizing a b d e f g h with
  | nil => rfl
  | cons c cs ih =>
    have step : ∀ s : PState, prun (c :: cs) s = prun cs (pstep s c.toNat) := fun _ => rfl
    rw [step]
    show F c.toNat (fun k =>
      B (Nat.beq k 10)
        (B e (prunR cs 0 false [] false [] g (f.reverse :: h))
          (prunR cs 0 false [] false [] ((B b (a :: d) d).reverse :: g) h))
        (B (Nat.beq k 32) (prunR cs 0 false (B b (a :: d) d) e (k :: f) g h)
          (B (Nat.ble 48 k) (B (Nat.ble k 57)
              (F (Nat.add (Nat.mul a 10) (Nat.sub k 48)) fun m => prunR cs m true d e (k :: f) g h)
              (prunR cs a b d true (k :: f) g h))
            (prunR cs a b d true (k :: f) g h)))) = _
    simp only [B_eq, F_eq]
    change (bif Nat.beq c.toNat 10 then
        (bif e then prunR cs 0 false [] false [] g (f.reverse :: h)
          else prunR cs 0 false [] false [] ((bif b then a :: d else d).reverse :: g) h)
      else bif Nat.beq c.toNat 32 then
        prunR cs 0 false (bif b then a :: d else d) e (c.toNat :: f) g h
      else bif Nat.ble 48 c.toNat then bif Nat.ble c.toNat 57 then
          prunR cs (a * 10 + (c.toNat - 48)) true d e (c.toNat :: f) g h
          else prunR cs a b d true (c.toNat :: f) g h
        else prunR cs a b d true (c.toNat :: f) g h) = _
    simp only [ih, pstep]
    cases Nat.beq c.toNat 10 <;> cases Nat.beq c.toNat 32 <;> cases Nat.ble 48 c.toNat <;>
      cases Nat.ble c.toNat 57 <;> cases e <;> rfl

def parseR (s : String) : Option (Aig × List (List Nat)) :=
  parseWith (fun cs => prunR cs 0 false [] false [] [] []) s

theorem parseR_eq (s) : parseR s = parseAag s := by
  unfold parseR parseAag; congr 1; funext cs; exact prunR_eq ..

/-! Comparison against a two-table product or a single table -/

/-- Little-endian word at position `x` of the truth tables. -/
def wordR (ts : List Nat) (x : Nat) : Nat :=
  List.rec 0 (fun t _ ih => Nat.add (Nat.land (Nat.shiftRight t x) 1) (Nat.mul 2 ih)) ts

theorem wordR_eq (ts x) : wordR ts x = wordAt ts x := by
  induction ts with
  | nil => rfl
  | cons t r ih =>
    show Nat.add (Nat.land (Nat.shiftRight t x) 1) (Nat.mul 2 (wordR r x)) = _
    rw [ih]
    show ((t >>> x) &&& 1) + 2 * wordAt r x = (bif t.testBit x then 1 else 0) + 2 * wordAt r x
    congr 1
    rw [Nat.and_one_is_mod, Nat.testBit_to_div_mod, Nat.shiftRight_eq_div_pow]
    rcases Nat.mod_two_eq_zero_or_one (t / 2 ^ x) with h | h <;> simp [h]

/-- `allB` with raw primitives. -/
def allR (p : Nat → Bool) (d : Nat) : Nat → Bool :=
  Nat.rec (fun b => p b) (fun k ih b => B (ih b) (F (Nat.add b (Nat.pow 2 k)) ih) false) d

theorem allR_eq (p d b) : allR p d b = allB p d b := by
  induction d generalizing b with
  | zero => rfl
  | succ d ih =>
    show B (allR p d b) (F (Nat.add b (Nat.pow 2 d)) (allR p d)) false = _
    rw [B_eq, F_eq, ih, ih]
    show _ = (allB p d b && allB p d (b + 2 ^ d))
    cases allB p d b <;> rfl

def sameR (ts : List Nat) (a b : Nat) (g : Nat → Nat → Nat) : Bool :=
  forceL ts fun ts => allR (fun hi => forceL (window ts b hi) fun w =>
    allR (fun lo => Nat.beq (wordR w lo) (g hi lo)) b 0) a 0

theorem sameR_eq (ts a b g) : sameR ts a b g = sameW ts a b g := by
  simp only [sameR, sameW, forceL_eq, allR_eq, wordR_eq]

end

end ExpUnit
