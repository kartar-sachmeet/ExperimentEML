import Mathlib.Tactic

/-! # Compositional Flat-AIGER Verification Kernel (`AigCore.lean`), KT-2 hardened copy

Differs from `experiments/verified_math_hw/lean/AigCore.lean` only in section 2 (parser): a parse is
accepted only if re-rendering the result reproduces the file byte for byte (`parseAag_canonical`).

Self-contained ASCII AIGER parser, 20-line reference semantics (`litB`, `runB`, `initB`, `word`,
`Aig.eval`), and a **cone-cut compositional netlist verifier** (`checkCone` / `cone_sound`)
that proves functional equivalence of arbitrarily wide technology-mapped circuits (`2^24`,
`2^38`, `2^128` input spaces) directly on a single flat AIGER netlist using ONLY Lean's
3 standard axioms (`[propext, Classical.choice, Quot.sound]` — NO `native_decide`, NO
`ofReduceBool`, NO synthesis trusted).

Builds on the AIGER reference semantics and kernel-fast `Tr`/recursor pattern from
`experiments/proved_exp_unit/{Aig,Fast}.lean`.
-/

namespace VerifiedMathHW

/-! ### 1. Binary tree wire store (`Tr`) & raw-recursor fast operations -/

def force {β : Type} (n : Nat) (f : Nat → β) : β :=
  match n with
  | 0 => f 0
  | k + 1 => f (k + 1)

@[simp] theorem force_eq {β : Type} (n : Nat) (f : Nat → β) : force n f = f n := by
  cases n <;> rfl

inductive Tr
  | e
  | v (x : Nat)
  | n (l r : Tr)

def Tr.left : Tr → Tr | .n l _ => l | _ => .e
def Tr.right : Tr → Tr | .n _ r => r | _ => .e

def Tr.get : Nat → Tr → Nat → Nat
  | 0, .v x, _ => x
  | 0, _, _ => 0
  | d + 1, t, i => force (i / 2) fun j =>
      if i % 2 = 0 then Tr.get d t.left j else Tr.get d t.right j

def Tr.force {β : Type} (t : Tr) (f : Tr → β) : β :=
  match t with
  | .e => f .e
  | .v x => f (.v x)
  | .n l r => f (.n l r)

@[simp] theorem Tr.force_eq {β : Type} (t : Tr) (f : Tr → β) : Tr.force t f = f t := by
  cases t <;> rfl

def Tr.set : Nat → Tr → Nat → Nat → Tr
  | 0, _, _, x => .v x
  | d + 1, t, i, x => VerifiedMathHW.force (i / 2) fun j =>
      if i % 2 = 0 then Tr.force (Tr.set d t.left j x) fun l => Tr.force t.right fun r => .n l r
      else Tr.force (Tr.set d t.right j x) fun r => Tr.force t.left fun l => .n l r

theorem Tr.get_e (d i : Nat) : Tr.get d .e i = 0 := by
  induction d generalizing i with
  | zero => rfl
  | succ d ih => simp [Tr.get, Tr.left, Tr.right, ih]

theorem Tr.get_set (d : Nat) (t : Tr) (i j x : Nat) (hi : i < 2 ^ d) (hj : j < 2 ^ d) :
    Tr.get d (Tr.set d t i x) j = if i = j then x else Tr.get d t j := by
  induction d generalizing t i j with
  | zero =>
    have hi0 : i = 0 := by omega
    have hj0 : j = 0 := by omega
    subst hi0; subst hj0; simp [Tr.set, Tr.get]
  | succ d ih =>
    have hi' : i / 2 < 2 ^ d := by omega
    have hj' : j / 2 < 2 ^ d := by omega
    simp only [Tr.set, Tr.get, VerifiedMathHW.force_eq, Tr.force_eq]
    by_cases h1 : i % 2 = 0 <;> by_cases h2 : j % 2 = 0
    · simp only [h1, h2, ↓reduceIte]
      have hsub := ih t.left (i / 2) (j / 2) hi' hj'
      have heq : (i / 2 = j / 2) ↔ (i = j) := by omega
      simpa [Tr.left, heq] using hsub
    · have hne : i ≠ j := by omega
      simp [h1, h2, hne, Tr.right]
    · have hne : i ≠ j := by omega
      simp [h1, h2, hne, Tr.left]
    · simp only [h1, h2, ↓reduceIte]
      have hsub := ih t.right (i / 2) (j / 2) hi' hj'
      have heq : (i / 2 = j / 2) ↔ (i = j) := by omega
      simpa [Tr.right, heq] using hsub

noncomputable section FastOps

def F {β : Type} (n : Nat) (f : Nat → β) : β := Nat.rec (f 0) (fun k _ => f (Nat.succ k)) n
theorem F_eq {β : Type} (n : Nat) (f : Nat → β) : F n f = f n := by cases n <;> rfl

def Z {β : Type} (n : Nat) (a b : β) : β := Nat.rec a (fun _ _ => b) n
theorem Z_eq {β : Type} (n : Nat) (a b : β) : Z n a b = if n = 0 then a else b := by cases n <;> rfl

def B {β : Type} (b : Bool) (x y : β) : β := Bool.rec y x b
theorem B_eq {β : Type} (b : Bool) (x y : β) : B b x y = bif b then x else y := by cases b <;> rfl

def TF {β : Type} (t : Tr) (f : Tr → β) : β :=
  Tr.rec (f .e) (fun x => f (.v x)) (fun l r _ _ => f (.n l r)) t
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
    simp only [Tr.get, VerifiedMathHW.force_eq, e1, e2]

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
    simp only [Tr.set, VerifiedMathHW.force_eq, Tr.force_eq, e1, e2]

def litR (d ones : Nat) (t : Tr) (l : Nat) : Nat :=
  F (Nat.div l 2) fun v => Z (Nat.mod l 2) (getR d t v) (Nat.xor (getR d t v) ones)

def forceL {β : Type} : List Nat → (List Nat → β) → β
  | [], f => f []
  | a :: r, f => F a fun a => forceL r fun r => f (a :: r)

theorem forceL_eq {β : Type} (l : List Nat) (f : List Nat → β) : forceL l f = f l := by
  induction l generalizing f with
  | nil => rfl
  | cons a r ih => simp only [forceL, F_eq, ih]

def wordR (ts : List Nat) (x : Nat) : Nat :=
  List.rec 0 (fun t _ ih => Nat.add (Nat.land (Nat.shiftRight t x) 1) (Nat.mul 2 ih)) ts

def allR (p : Nat → Bool) (d : Nat) : Nat → Bool :=
  Nat.rec (fun b => p b) (fun _ ih b => B (F (Nat.mul 2 b) ih) (F (Nat.add (Nat.mul 2 b) 1) ih) false) d

end FastOps

/-! ### 2. ASCII AIGER Parser & 20-Line Reference Semantics -/

structure PState where
  num : Nat
  inNum : Bool
  toks : List Nat
  other : Bool
  raw : List Nat
  rows : List (List Nat)
  syms : List (List Nat)

def pstep (s : PState) (c : Nat) : PState :=
  match s with
  | ⟨num, inNum, toks, other, raw, rows, syms⟩ =>
    bif Nat.beq c 10 then
      bif other then ⟨0, false, [], false, [], rows, raw.reverse :: syms⟩
      else ⟨0, false, [], false, [],
        (bif inNum then num :: toks else toks).reverse :: rows, syms⟩
    else bif Nat.beq c 32 then
      ⟨0, false, bif inNum then num :: toks else toks, other, c :: raw, rows, syms⟩
    else bif Nat.ble 48 c && Nat.ble c 57 then
      ⟨num * 10 + (c - 48), true, toks, other, c :: raw, rows, syms⟩
    else ⟨num, inNum, toks, true, c :: raw, rows, syms⟩

def prun : List Char → PState → PState
  | [], s => s
  | c :: cs, s => prun cs (pstep s c.toNat)

structure Aig where
  ni : Nat
  outs : List Nat
  ands : List (Nat × Nat × Nat)
deriving DecidableEq, Repr

def toTriple : List Nat → Option (Nat × Nat × Nat)
  | [a, b, c] => some (a, b, c)
  | _ => none

def toOne : List Nat → Option Nat
  | [a] => some a
  | _ => none

def ordered : Nat → List (Nat × Nat × Nat) → Bool
  | _, [] => true
  | v, (a, b, c) :: r => Nat.beq a (2 * v) && Nat.blt b a && Nat.blt c a && ordered (v + 1) r

/-! #### Canonical-form check
The tokenizer above is lenient. Strictness comes from re-rendering the parsed netlist and comparing
it with the file, character by character. That fixes the magic word, spacing, digits, line order and
line count at once. What follows the symbols must be end of file or a line consisting of `c`. -/

/-- Decimal digits of `n` as character codes (`fuel` bounds the digit count). -/
def decGo : Nat → Nat → List Nat → List Nat
  | 0, _, acc => acc
  | f + 1, n, acc => force n fun n =>
      bif Nat.blt n 10 then (48 + n) :: acc else decGo f (n / 10) ((48 + n % 10) :: acc)

def dec (n : Nat) : List Nat := decGo 20 n []

/-- Lines of the canonical ASCII AIGER file, without the trailing newlines. -/
def render (c : Aig) (syms : List (List Nat)) : List (List Nat) :=
  ([97, 97, 103, 32] ++ dec (c.ni + c.ands.length) ++ 32 :: dec c.ni ++ [32, 48, 32]
      ++ dec c.outs.length ++ 32 :: dec c.ands.length)
    :: ((List.range c.ni).map (fun k => dec (2 * (k + 1))) ++ (c.outs.map dec ++
        (c.ands.map (fun g => dec g.1 ++ 32 :: dec g.2.1 ++ 32 :: dec g.2.2) ++ syms)))

/-- Consume `line` then a newline from the front of `cs`. -/
def eat : List Nat → List Char → (List Char → Bool) → Bool
  | [], cs, k => match cs with
    | [] => false
    | c :: cs => bif Nat.beq c.toNat 10 then k cs else false
  | a :: l, cs, k => match cs with
    | [] => false
    | c :: cs => bif Nat.beq a c.toNat then eat l cs k else false

def eatAll : List (List Nat) → List Char → (List Char → Bool) → Bool
  | [], cs, k => k cs
  | l :: ls, cs, k => eat l cs fun cs => eatAll ls cs k

/-- End of file, or the comment section marker line `c`. -/
def atEnd : List Char → Bool
  | [] => true
  | c :: cs => match cs with
    | [] => false
    | d :: _ => Nat.beq c.toNat 99 && Nat.beq d.toNat 10

/-- `l` is `p` followed by at least one more character. -/
def hasPrefix : List Nat → List Nat → Bool
  | [], l => !l.isEmpty
  | _ :: _, [] => false
  | a :: p, b :: l => Nat.beq a b && hasPrefix p l

/-- Exactly one symbol line for each input and each output, in any order, and no other symbols. -/
def symsOK (ni no : Nat) (syms : List (List Nat)) : Bool :=
  Nat.beq syms.length (ni + no) &&
  ((List.range ni).all (fun k => syms.any (hasPrefix (105 :: dec k ++ [32]))) &&
   (List.range no).all (fun k => syms.any (hasPrefix (111 :: dec k ++ [32]))))

def canonical (cs : List Char) (c : Aig) (syms : List (List Nat)) : Bool :=
  symsOK c.ni c.outs.length syms && eatAll (render c syms) cs atEnd

def parseWith (run : List Char → PState) (s : String) : Option (Aig × List (List Nat)) :=
  match run s.toList with
  | ⟨_, _, _, _, _, rows, syms⟩ =>
    match syms.reverse with
    | [] => none
    | hdr :: syms' =>
      match rows.reverse with
      | rows' =>
        match (run ((hdr.drop 4).map Char.ofNat ++ ['\n'])).rows with
        | [[m, i, l, o, a]] =>
          match (rows'.take i).mapM toOne, ((rows'.drop i).take o).mapM toOne,
                ((rows'.drop (i + o)).take a).mapM toTriple with
          | some _, some os, some as =>
            bif Nat.beq l 0 && ordered (i + 1) as && os.all (fun x => Nat.ble x (2 * m + 1))
              && Nat.beq m (i + as.length) && canonical s.toList ⟨i, os, as⟩ (syms'.take (i + o))
            then some (⟨i, os, as⟩, syms'.take (i + o)) else none
          | _, _, _ => none
        | _ => none

def parseAag (s : String) : Option (Aig × List (List Nat)) :=
  parseWith (fun cs => prun cs ⟨0, false, [], false, [], [], []⟩) s

noncomputable def prunR (cs : List Char) :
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
    simp only [F_eq, B_eq, ih, pstep]
    cases Nat.beq c.toNat 10 <;> simp only [cond_true, cond_false]
    · cases Nat.beq c.toNat 32 <;> simp only [cond_true, cond_false]
      · cases Nat.ble 48 c.toNat <;> simp only [Bool.false_and, Bool.true_and, cond_true, cond_false]
        cases Nat.ble c.toNat 57 <;> simp only [cond_true, cond_false]
        rfl
    · cases e <;> rfl

noncomputable def parseR (s : String) : Option (Aig × List (List Nat)) :=
  parseWith (fun cs => prunR cs 0 false [] false [] [] []) s

theorem parseR_eq (s : String) : parseR s = parseAag s := by
  simp only [parseR, parseAag, parseWith, prunR_eq]

/-- Reference AIGER semantics (the entire 20-line trusted circuit specification). -/
def litB (s : Nat → Bool) (l : Nat) : Bool := s (l / 2) ^^ decide (l % 2 = 1)

def runB : List (Nat × Nat × Nat) → (Nat → Bool) → (Nat → Bool)
  | [], s => s
  | (a, b, c) :: r, s =>
    runB r (fun v => if v = a / 2 then litB s b && litB s c else s v)

def initB (ni x : Nat) : Nat → Bool := fun v => decide (1 ≤ v ∧ v ≤ ni) && x.testBit (v - 1)

def word : List Bool → Nat
  | [] => 0
  | b :: r => (bif b then 1 else 0) + 2 * word r

def Aig.wireVal (c : Aig) (x : Nat) : Nat → Bool :=
  runB c.ands (initB c.ni x)

def Aig.eval (c : Aig) (x : Nat) : Nat :=
  word (c.outs.map (litB (c.wireVal x)))

def circuit (text : String) (x : Nat) : Nat :=
  match parseAag text with
  | some (c, _) => c.eval x
  | none => 0

/-! ### 3. Core Flat-AIGER Gate Invariants -/

theorem runB_irrel (v0 : Nat) (as : List (Nat × Nat × Nat)) (s : Nat → Bool)
    (ho : ordered v0 as = true) (v : Nat) (hv : v < v0) :
    runB as s v = s v := by
  induction as generalizing v0 s with
  | nil => rfl
  | cons g r ih =>
    obtain ⟨a, b, c⟩ := g
    simp only [ordered, Bool.and_eq_true, Nat.beq_eq, Nat.blt_eq] at ho
    obtain ⟨⟨⟨ha, _⟩, _⟩, hr⟩ := ho
    simp only [runB]
    rw [ih (v0 + 1) _ hr (by omega)]
    have hne : v ≠ a / 2 := by omega
    simp [hne]

theorem litB_congr {s1 s2 : Nat → Bool} {l : Nat} (h : s1 (l / 2) = s2 (l / 2)) :
    litB s1 l = litB s2 l := by
  simp [litB, h]

theorem runB_gate_eq (v0 : Nat) (as : List (Nat × Nat × Nat)) (s : Nat → Bool)
    (ho : ordered v0 as = true) (a b c : Nat) (hmem : (a, b, c) ∈ as) :
    runB as s (a / 2) = (litB (runB as s) b && litB (runB as s) c) := by
  induction as generalizing v0 s with
  | nil => simp at hmem
  | cons g r ih =>
    obtain ⟨a0, b0, c0⟩ := g
    simp only [ordered, Bool.and_eq_true, Nat.beq_eq, Nat.blt_eq] at ho
    obtain ⟨⟨⟨ha0, hb0⟩, hc0⟩, hr⟩ := ho
    simp only [List.mem_cons, Prod.mk.injEq] at hmem
    rcases hmem with ⟨rfl, rfl, rfl⟩ | htail
    · simp only [runB]
      have ha_div : a / 2 = v0 := by omega
      have hb_lt : b / 2 < v0 := by omega
      have hc_lt : c / 2 < v0 := by omega
      set s' := fun v => if v = a / 2 then litB s b && litB s c else s v
      have h1 : runB r s' (a / 2) = s' (a / 2) := runB_irrel (v0 + 1) r s' hr (a / 2) (by omega)
      have h2 : runB r s' (b / 2) = s' (b / 2) := runB_irrel (v0 + 1) r s' hr (b / 2) (by omega)
      have h3 : runB r s' (c / 2) = s' (c / 2) := runB_irrel (v0 + 1) r s' hr (c / 2) (by omega)
      have hs'a : s' (a / 2) = (litB s b && litB s c) := by simp [s']
      have hs'b : s' (b / 2) = s (b / 2) := by
        have hne : b / 2 ≠ a / 2 := by omega
        simp [s', hne]
      have hs'c : s' (c / 2) = s (c / 2) := by
        have hne : c / 2 ≠ a / 2 := by omega
        simp [s', hne]
      rw [h1, hs'a, litB_congr (h2.trans hs'b), litB_congr (h3.trans hs'c)]
    · exact ih (v0 + 1) _ hr htail

theorem parseAag_facts {s : String} {c : Aig} {syms : List (List Nat)}
    (hp : parseAag s = some (c, syms)) :
    ordered (c.ni + 1) c.ands = true ∧
    (∀ o ∈ c.outs, o ≤ 2 * (c.ni + c.ands.length) + 1) ∧
    canonical s.toList c syms = true := by
  unfold parseAag parseWith at hp
  split at hp
  split at hp
  · simp at hp
  · dsimp only at hp
    split at hp
    · split at hp
      · cases hcond : (_ && _ && _ && _ && _)
        · rw [hcond] at hp; simp at hp
        · rw [hcond] at hp
          simp only [cond_true, Option.some.injEq, Prod.mk.injEq] at hp
          rcases hp with ⟨rfl, rfl⟩
          simp only [Bool.and_eq_true, Nat.beq_eq, List.all_eq_true, Nat.ble_eq] at hcond
          obtain ⟨⟨⟨⟨_, h1⟩, h2⟩, h3⟩, h4⟩ := hcond
          exact ⟨h1, fun o ho => by have := h2 o ho; rw [h3] at this; exact this, h4⟩
      · simp at hp
    · simp at hp

theorem parseAag_ordered {s : String} {c : Aig} {syms : List (List Nat)}
    (hp : parseAag s = some (c, syms)) : ordered (c.ni + 1) c.ands = true :=
  (parseAag_facts hp).1

theorem eat_sound (l : List Nat) (k : List Char → Bool) : ∀ cs, eat l cs k = true →
    ∃ r, cs.map Char.toNat = l ++ 10 :: r.map Char.toNat ∧ k r = true := by
  induction l with
  | nil =>
    intro cs h
    cases cs with
    | nil => simp [eat] at h
    | cons c cs =>
      simp only [eat, Bool.cond_false_right, Bool.and_eq_true, Nat.beq_eq] at h
      exact ⟨cs, by simp [h.1], h.2⟩
  | cons a l ih =>
    intro cs h
    cases cs with
    | nil => simp [eat] at h
    | cons c cs =>
      simp only [eat, Bool.cond_false_right, Bool.and_eq_true, Nat.beq_eq] at h
      obtain ⟨r, h1, h2⟩ := ih cs h.2
      exact ⟨r, by simp [h.1, h1], h2⟩

theorem eatAll_sound (k : List Char → Bool) (ls : List (List Nat)) : ∀ cs, eatAll ls cs k = true →
    ∃ r, cs.map Char.toNat = ls.flatMap (· ++ [10]) ++ r.map Char.toNat ∧ k r = true := by
  induction ls with
  | nil => intro cs h; exact ⟨cs, by simp, h⟩
  | cons l ls ih =>
    intro cs h
    obtain ⟨r, h1, h2⟩ := eat_sound l _ cs h
    obtain ⟨r', h3, h4⟩ := ih r h2
    exact ⟨r', by simp [h1, h3], h4⟩

/-- **Strictness.** An accepted file is exactly the canonical rendering of the netlist it parses to,
followed by nothing or by a comment section starting with the line `c`. -/
theorem parseAag_canonical {s : String} {c : Aig} {syms : List (List Nat)}
    (hp : parseAag s = some (c, syms)) :
    symsOK c.ni c.outs.length syms = true ∧
    ∃ tail : List Char, s.toList.map Char.toNat =
        (render c syms).flatMap (· ++ [10]) ++ tail.map Char.toNat ∧
      (tail = [] ∨ ∃ r, tail.map Char.toNat = 99 :: 10 :: r) := by
  have h := (parseAag_facts hp).2.2
  simp only [canonical, Bool.and_eq_true] at h
  obtain ⟨r, h1, h2⟩ := eatAll_sound _ _ _ h.2
  refine ⟨h.1, r, h1, ?_⟩
  cases r with
  | nil => exact .inl rfl
  | cons c cs =>
    cases cs with
    | nil => simp [atEnd] at h2
    | cons d ds =>
      simp only [atEnd, Bool.and_eq_true, Nat.beq_eq] at h2
      exact .inr ⟨ds.map Char.toNat, by simp [h2.1, h2.2]⟩

theorem wireVal_zero (c : Aig) (ho : ordered (c.ni + 1) c.ands = true) (x : Nat) :
    c.wireVal x 0 = false := by
  rw [Aig.wireVal, runB_irrel (c.ni + 1) c.ands _ ho 0 (by omega)]
  simp [initB]

theorem wireVal_input (c : Aig) (ho : ordered (c.ni + 1) c.ands = true) (x v : Nat)
    (hv1 : 1 ≤ v) (hv2 : v ≤ c.ni) :
    c.wireVal x v = x.testBit (v - 1) := by
  rw [Aig.wireVal, runB_irrel (c.ni + 1) c.ands _ ho v (by omega)]
  simp [initB, hv1, hv2]

theorem wireVal_gate (c : Aig) (ho : ordered (c.ni + 1) c.ands = true) (x a b d : Nat)
    (hmem : (a, b, d) ∈ c.ands) :
    c.wireVal x (a / 2) = (litB (c.wireVal x) b && litB (c.wireVal x) d) :=
  runB_gate_eq (c.ni + 1) c.ands (initB c.ni x) ho a b d hmem

/-! ### 4. Fast `O(k)` Truth-Table Generators, `word`, and `allB` -/

/-- `O(k)` bit-doubling generator for input variable `j` over `k` bits (reduces in `k` steps!). -/
def ttVar : Nat → Nat → Nat
  | 0, _ => 0
  | k + 1, j =>
    let half := 2 ^ k
    if j < k then
      let t := ttVar k j
      t ||| (t <<< half)
    else if j = k then
      (2 ^ half - 1) <<< half
    else 0

theorem ttVar_lt (k j : Nat) : ttVar k j < 2 ^ (2 ^ k) := by
  induction k with
  | zero => simp [ttVar]
  | succ k ih =>
    simp only [ttVar]
    have hpow : 2 ^ (2 ^ (k + 1)) = 2 ^ (2 ^ k) * 2 ^ (2 ^ k) := by
      rw [Nat.pow_succ, Nat.mul_two, Nat.pow_add]
    split_ifs with h1 h2
    · apply Nat.or_lt_two_pow
      · exact lt_of_lt_of_le ih (Nat.pow_le_pow_right (by omega) (Nat.pow_le_pow_right (by omega) (by omega)))
      · rw [Nat.shiftLeft_eq, hpow]
        exact Nat.mul_lt_mul_of_pos_right ih (by positivity)
    · rw [Nat.shiftLeft_eq, hpow]
      have hpos : 0 < 2 ^ (2 ^ k) := by positivity
      exact Nat.mul_lt_mul_of_pos_right (by omega) hpos
    · positivity

theorem testBit_ones (n i : Nat) (hi : i < n) : (2 ^ n - 1).testBit i = true := by
  rw [Nat.testBit_two_pow_sub_one]
  exact decide_eq_true hi

theorem testBit_false_of_lt {x j : Nat} (h : x < 2 ^ j) : x.testBit j = false := by
  rw [Nat.testBit, Nat.shiftRight_eq_div_pow, Nat.div_eq_of_lt h]; rfl

theorem ttVar_testBit (k j i : Nat) (hi : i < 2 ^ k) :
    (ttVar k j).testBit i = i.testBit j := by
  induction k generalizing i with
  | zero =>
    have hi0 : i = 0 := by omega
    subst hi0; simp [ttVar]
  | succ k ih =>
    simp only [ttVar]
    have hpow : 2 ^ (k + 1) = 2 ^ k + 2 ^ k := by rw [Nat.pow_succ, Nat.mul_two]
    split_ifs with h1 h2
    · rw [Nat.testBit_or, Nat.testBit_shiftLeft]
      by_cases hlo : i < 2 ^ k
      · have hge : ¬ (2 ^ k ≤ i) := by omega
        simp only [hge, decide_false, Bool.false_and, Bool.or_false]
        exact ih i hlo
      · have hge : 2 ^ k ≤ i := by omega
        have hsub : i - 2 ^ k < 2 ^ k := by omega
        have hzero : (ttVar k j).testBit i = false :=
          testBit_false_of_lt (lt_of_lt_of_le (ttVar_lt k j) (Nat.pow_le_pow_right (by omega) hge))
        simp only [hzero, Bool.false_or, decide_eq_true hge, Bool.true_and]
        rw [ih (i - 2 ^ k) hsub]
        have hi_eq : i = (i - 2 ^ k) + 2 ^ k := by omega
        have hbit : ((i - 2 ^ k) + 2 ^ k).testBit j = (i - 2 ^ k).testBit j := by
          have hd : 2 ^ k = 2 ^ j * 2 ^ (k - j) := by rw [← Nat.pow_add]; congr 1; omega
          have hev : 2 ∣ 2 ^ (k - j) := by
            obtain ⟨m, hm⟩ : ∃ m, k - j = m + 1 := ⟨k - j - 1, by omega⟩
            rw [hm, Nat.pow_succ]; exact dvd_mul_left 2 _
          simp only [Nat.testBit, Nat.shiftRight_eq_div_pow]
          rw [hd, Nat.add_mul_div_left _ _ (by positivity)]
          obtain ⟨q, hq⟩ := hev
          rw [hq]
          have hmod2 : ((i - 2 ^ k) / 2 ^ j + 2 * q) % 2 = ((i - 2 ^ k) / 2 ^ j) % 2 := by omega
          simp [Nat.and_one_is_mod, hmod2]
        rw [← hi_eq] at hbit
        exact hbit.symm
    · subst h2
      rw [Nat.testBit_shiftLeft]
      by_cases hlo : i < 2 ^ j
      · have hge : ¬ (2 ^ j ≤ i) := by omega
        simp only [hge, decide_false, Bool.false_and]
        exact (testBit_false_of_lt hlo).symm
      · have hge : 2 ^ j ≤ i := by omega
        have hsub : i - 2 ^ j < 2 ^ j := by omega
        simp only [decide_eq_true hge, Bool.true_and, testBit_ones (2 ^ j) (i - 2 ^ j) hsub]
        have hdiv : i / 2 ^ j = 1 := by
          have : i < 2 * 2 ^ j := by omega
          exact Nat.div_eq_of_lt_le (by omega) (by omega)
        simp [Nat.testBit, Nat.shiftRight_eq_div_pow, hdiv]
    · have hj_gt : k + 1 ≤ j := by omega
      have hi_lt : i < 2 ^ j := lt_of_lt_of_le hi (Nat.pow_le_pow_right (by omega) hj_gt)
      simp [testBit_false_of_lt hi_lt]

theorem word_lt (bs : List Bool) : word bs < 2 ^ bs.length := by
  induction bs with
  | nil => simp [word]
  | cons b r ih =>
    simp only [word, List.length_cons, Nat.pow_succ]
    cases b <;> simp <;> omega

theorem word_testBit (bs : List Bool) (j : Nat) :
    (word bs).testBit j = bs.getD j false := by
  induction bs generalizing j with
  | nil => simp [word, List.getD]
  | cons b r ih =>
    cases j with
    | zero =>
      simp only [word, List.getD, List.getElem?_cons_zero, Option.getD_some]
      cases b <;> simp [Nat.testBit_zero]
    | succ j =>
      simp only [word, List.getD, List.getElem?_cons_succ]
      have hdiv : ((bif b then 1 else 0) + 2 * word r) / 2 = word r := by
        cases b <;> dsimp <;> omega
      rw [Nat.testBit_succ, hdiv]
      exact ih j

theorem word_append (a b : List Bool) :
    word (a ++ b) = word a + 2 ^ a.length * word b := by
  induction a with
  | nil => simp [word]
  | cons x xs ih =>
    simp only [List.cons_append, word, ih, List.length_cons, Nat.pow_succ]
    ring

theorem word_eq_of_testBit (w x : Nat) (bs : List Bool)
    (hlen : bs.length = w) (hx : x < 2 ^ w)
    (hbits : ∀ j < w, bs.getD j false = x.testBit j) :
    word bs = x := by
  apply Nat.eq_of_testBit_eq
  intro j
  rw [word_testBit]
  by_cases hj : j < w
  · exact hbits j hj
  · have hnone : bs[j]? = none := List.getElem?_eq_none (by omega)
    have hx0 : x.testBit j = false :=
      testBit_false_of_lt (lt_of_lt_of_le hx (Nat.pow_le_pow_right (by omega) (by omega)))
    simp [List.getD, hnone, hx0]

/-- Extract an unsigned `w`-bit slice starting at primary input `off` (0-indexed) directly as `(x / 2^off) % 2^w`. -/
def inputLits (off w : Nat) : List Nat :=
  (List.range w).map (fun j => 2 * (off + 1 + j))

theorem word_inputLits (c : Aig) (ho : ordered (c.ni + 1) c.ands = true)
    (off w x : Nat) (hbound : off + w ≤ c.ni) :
    word ((inputLits off w).map (litB (c.wireVal x))) = (x / 2 ^ off) % 2 ^ w := by
  apply word_eq_of_testBit w ((x / 2 ^ off) % 2 ^ w) _
  · simp [inputLits]
  · exact Nat.mod_lt _ (by positivity)
  · intro j hj
    have hget : ((inputLits off w).map (litB (c.wireVal x))).getD j false =
        litB (c.wireVal x) (2 * (off + 1 + j)) := by
      simp [inputLits, List.getD, hj]
    rw [hget, litB]
    have hmul : 2 * (off + 1 + j) / 2 = off + 1 + j := by omega
    have hmod : 2 * (off + 1 + j) % 2 = 0 := by omega
    rw [hmul, hmod, wireVal_input c ho x (off + 1 + j) (by omega) (by omega)]
    simp only [decide_false, Bool.bne_false, Nat.testBit_mod_two_pow, hj, decide_true, Bool.true_and]
    have hsub : off + 1 + j - 1 = off + j := by omega
    rw [hsub]
    simp [Nat.testBit, Nat.shiftRight_eq_div_pow, Nat.div_div_eq_div_mul, ← Nat.pow_add]

def wordAt : List Nat → Nat → Nat
  | [], _ => 0
  | w :: r, i => (bif w.testBit i then 1 else 0) + 2 * wordAt r i

theorem wordAt_eq_word (ws : List Nat) (i : Nat) :
    wordAt ws i = word (ws.map (fun w => w.testBit i)) := by
  induction ws with
  | nil => rfl
  | cons w r ih => simp [wordAt, word, ih]

def allB (f : Nat → Bool) : Nat → Nat → Bool
  | 0, x => f x
  | k + 1, x => allB f k (2 * x) && allB f k (2 * x + 1)

theorem allB_spec (f : Nat → Bool) (k : Nat) :
    ∀ x, allB f k x = true → ∀ y < 2 ^ k, f (x * 2 ^ k + y) = true := by
  induction k with
  | zero =>
    intro x h y hy
    have hy0 : y = 0 := by omega
    subst hy0; simpa using h
  | succ k ih =>
    intro x h y hy
    simp only [allB, Bool.and_eq_true] at h
    by_cases hlo : y < 2 ^ k
    · have := ih (2 * x) h.1 y hlo
      have heq : 2 * x * 2 ^ k + y = x * 2 ^ (k + 1) + y := by rw [Nat.pow_succ]; ring
      rwa [heq] at this
    · have hhi : y - 2 ^ k < 2 ^ k := by rw [Nat.pow_succ] at hy; omega
      have := ih (2 * x + 1) h.2 (y - 2 ^ k) hhi
      have heq : (2 * x + 1) * 2 ^ k + (y - 2 ^ k) = x * 2 ^ (k + 1) + y := by
        have h1 : (2 * x + 1) * 2 ^ k = x * 2 ^ (k + 1) + 2 ^ k := by rw [Nat.pow_succ]; ring
        omega
      rwa [heq] at this

theorem allR_eq (p : Nat → Bool) (d b : Nat) :
    allR p d b = allB p d b := by
  induction d generalizing b with
  | zero => rfl
  | succ d ih =>
    show B (F (Nat.mul 2 b) (allR p d)) (F (Nat.add (Nat.mul 2 b) 1) (allR p d)) false = _
    rw [B_eq, F_eq, F_eq, ih, ih]
    have e1 : Nat.mul 2 b = 2 * b := rfl
    have e2 : Nat.add (2 * b) 1 = 2 * b + 1 := rfl
    rw [e1, e2]
    show (bif allB p d (2 * b) then allB p d (2 * b + 1) else false) = (allB p d (2 * b) && allB p d (2 * b + 1))
    cases allB p d (2 * b) <;> rfl

theorem wordR_eq (ts : List Nat) (x : Nat) :
    wordR ts x = wordAt ts x := by
  induction ts with
  | nil => rfl
  | cons t r ih =>
    show Nat.add (Nat.land (Nat.shiftRight t x) 1) (Nat.mul 2 (wordR r x)) = _
    rw [ih]
    show ((t >>> x) &&& 1) + 2 * wordAt r x = (bif t.testBit x then 1 else 0) + 2 * wordAt r x
    congr 1
    rw [Nat.and_one_is_mod, Nat.testBit_to_div_mod, Nat.shiftRight_eq_div_pow]
    rcases Nat.mod_two_eq_zero_or_one (t / 2 ^ x) with h | h <;> simp [h]

/-! ### 5. Gate Lookup Table (`gateTablesR`) & Compositional Cone Verifier (`checkCone` / `cone_sound`) -/

/-- Default store depth `dep = 15` (supports up to `32,768` AIGER variables per flat netlist). -/
def dep : Nat := 15

noncomputable def gateTablesGo (d : Nat) : List (Nat × Nat × Nat) → Tr → Tr → Tr × Tr
  | [], tb, tc => (tb, tc)
  | (a, b, c) :: r, tb, tc =>
    F (Nat.div a 2) fun v =>
      TF (setR d tb v b) fun tb' =>
        TF (setR d tc v c) fun tc' =>
          gateTablesGo d r tb' tc'

noncomputable def gateTables (d : Nat) (as : List (Nat × Nat × Nat)) : Tr × Tr :=
  gateTablesGo d as .e .e

theorem gateTablesGo_sound (d : Nat) (as : List (Nat × Nat × Nat)) :
    ∀ v0 tb tc, ordered v0 as = true → v0 + as.length ≤ 2 ^ d →
    ∀ v, v0 ≤ v → v < v0 + as.length →
      (2 * v, Tr.get d (gateTablesGo d as tb tc).1 v, Tr.get d (gateTablesGo d as tb tc).2 v) ∈ as := by
  induction as with
  | nil => intro v0 _ _ _ _ v hv1 hv2; simp at hv2; omega
  | cons g r ih =>
    obtain ⟨a, b, c⟩ := g
    intro v0 tb tc ho hlen v hv1 hv2
    simp only [ordered, Bool.and_eq_true, Nat.beq_eq, Nat.blt_eq] at ho
    obtain ⟨⟨⟨ha, _⟩, _⟩, hr⟩ := ho
    simp only [gateTablesGo, F_eq, TF_eq, setR_eq]
    have ha_div : Nat.div a 2 = v0 := by show a / 2 = v0; omega
    rw [ha_div]
    by_cases hveq : v = v0
    · subst hveq
      -- Later gates only write indices ≥ v0 + 1, so `v0` is preserved!
      have hpres : ∀ l u t1 t2, ordered u l = true → u + l.length ≤ 2 ^ d →
          v < u → Tr.get d (gateTablesGo d l t1 t2).1 v = Tr.get d t1 v ∧
                  Tr.get d (gateTablesGo d l t1 t2).2 v = Tr.get d t2 v := by
        intro l
        induction l with
        | nil => intro _ _ _ _ _ _; exact ⟨rfl, rfl⟩
        | cons g' r' ihr' =>
          obtain ⟨a', b', c'⟩ := g'
          intro u t1 t2 ho' hl' hvu
          simp only [ordered, Bool.and_eq_true, Nat.beq_eq, Nat.blt_eq] at ho'
          obtain ⟨⟨⟨ha', _⟩, _⟩, hr'⟩ := ho'
          simp only [gateTablesGo, F_eq, TF_eq, setR_eq]
          have ha'_div : Nat.div a' 2 = u := by show a' / 2 = u; omega
          rw [ha'_div]
          have hp := ihr' (u + 1) (Tr.set d t1 u b') (Tr.set d t2 u c') hr' (by simp at hl'; omega) (by omega)
          have hne : u ≠ v := by omega
          rw [hp.1, hp.2, Tr.get_set d t1 u v b' (by simp at hl'; omega) (by omega),
              Tr.get_set d t2 u v c' (by simp at hl'; omega) (by omega)]
          simp [hne]
      have hp := hpres r (v + 1) (Tr.set d tb v b) (Tr.set d tc v c) hr (by simp at hlen; omega) (by omega)
      rw [hp.1, hp.2, Tr.get_set d tb v v b (by simp at hlen; omega) (by simp at hlen; omega),
          Tr.get_set d tc v v c (by simp at hlen; omega) (by simp at hlen; omega)]
      simp [ha]
    · have hmem := ih (v0 + 1) (Tr.set d tb v0 b) (Tr.set d tc v0 c) hr (by simp at hlen; omega) v (by omega) (by simp at hv2; omega)
      exact List.mem_cons_of_mem _ hmem

/-- Predicate that truth-table store `tt` agrees with wire assignment `s` at input vector `inp`
    on every variable marked defined (`Tr.get d defT w = 1`). -/
def ConeInv (d : Nat) (s : Nat → Bool) (inp : Nat) (tt defT : Tr) : Prop :=
  ∀ w < 2 ^ d, Tr.get d defT w = 1 → (Tr.get d tt w).testBit inp = s w

theorem litR_testBit_of_ConeInv (d k : Nat) (s : Nat → Bool) (inp : Nat) (tt defT : Tr)
    (hinp : inp < 2 ^ k) (hinv : ConeInv d s inp tt defT)
    (l : Nat) (hl : l / 2 < 2 ^ d) (hdef : Tr.get d defT (l / 2) = 1) :
    (litR d (2 ^ 2 ^ k - 1) tt l).testBit inp = litB s l := by
  simp only [litR, F_eq, Z_eq, getR_eq]
  have e1 : Nat.div l 2 = l / 2 := rfl
  have e2 : Nat.mod l 2 = l % 2 := rfl
  rw [e1, e2]
  have hw := hinv (l / 2) hl hdef
  rcases Nat.mod_two_eq_zero_or_one l with hm | hm
  · simp [hm, litB, hw]
  · simp only [hm, Nat.one_ne_zero, ↓reduceIte, litB, decide_true, Bool.bne_true]
    have hxor : (Nat.xor (Tr.get d tt (l / 2)) (2 ^ 2 ^ k - 1)).testBit inp =
        ((Tr.get d tt (l / 2)).testBit inp ^^ (2 ^ 2 ^ k - 1).testBit inp) := Nat.testBit_xor _ _ _
    rw [hxor, hw, testBit_ones (2 ^ k) inp hinp]
    simp

noncomputable def initConeGo (d k ones : Nat) : Nat → List Nat → Tr → Tr → Option (Tr × Tr)
  | _, [], tt, defT => some (tt, defT)
  | j, l :: ls, tt, defT =>
    F (Nat.div l 2) fun v =>
      if Nat.blt 0 v && Nat.blt v (2 ^ d) && Nat.beq (getR d defT v) 0 then
        F (Z (Nat.mod l 2) (ttVar k j) (Nat.xor (ttVar k j) ones)) fun tv =>
          TF (setR d tt v tv) fun tt' =>
            TF (setR d defT v 1) fun defT' =>
              initConeGo d k ones (j + 1) ls tt' defT'
      else none

theorem initConeGo_sound (d k : Nat) (s : Nat → Bool) (inp : Nat) (hinp : inp < 2 ^ k) :
    ∀ j ls tt defT tt' defT',
      ConeInv d s inp tt defT →
      (∀ t < ls.length, inp.testBit (j + t) = litB s (ls.getD t 0)) →
      initConeGo d k (2 ^ 2 ^ k - 1) j ls tt defT = some (tt', defT') →
      ConeInv d s inp tt' defT' := by
  intro j ls
  induction ls generalizing j with
  | nil =>
    intro tt defT tt' defT' hinv _ h
    simp only [initConeGo, Option.some.injEq, Prod.mk.injEq] at h
    rcases h with ⟨rfl, rfl⟩; exact hinv
  | cons l ls ih =>
    intro tt defT tt' defT' hinv hbits h
    simp only [initConeGo, F_eq, Z_eq, TF_eq, getR_eq, setR_eq] at h
    split at h
    · rename_i hcond
      simp only [Bool.and_eq_true, Nat.blt_eq, Nat.beq_eq] at hcond
      obtain ⟨⟨hv0, hvd⟩, hvundef⟩ := hcond
      change initConeGo d k (2 ^ 2 ^ k - 1) (j + 1) ls
          (Tr.set d tt (l / 2) (if l % 2 = 0 then ttVar k j else Nat.xor (ttVar k j) (2 ^ 2 ^ k - 1)))
          (Tr.set d defT (l / 2) 1) = some (tt', defT') at h
      change 0 < l / 2 at hv0
      change l / 2 < 2 ^ d at hvd
      change Tr.get d defT (l / 2) = 0 at hvundef
      have hinv1 : ConeInv d s inp
          (Tr.set d tt (l / 2) (if l % 2 = 0 then ttVar k j else Nat.xor (ttVar k j) (2 ^ 2 ^ k - 1)))
          (Tr.set d defT (l / 2) 1) := by
        intro w hw hdefw
        rw [Tr.get_set d defT (l / 2) w 1 hvd hw] at hdefw
        rw [Tr.get_set d tt (l / 2) w _ hvd hw]
        by_cases heq : l / 2 = w
        · subst heq
          simp only [↓reduceIte]
          have hb0 := hbits 0 (by simp)
          simp only [Nat.add_zero, List.getD, List.getElem?_cons_zero, Option.getD_some, litB] at hb0
          rcases Nat.mod_two_eq_zero_or_one l with hm | hm
          · simp only [hm, ↓reduceIte, ttVar_testBit k j inp hinp]
            simpa [hm] using hb0
          · simp only [hm, Nat.one_ne_zero, ↓reduceIte]
            have hxor : (Nat.xor (ttVar k j) (2 ^ 2 ^ k - 1)).testBit inp =
                ((ttVar k j).testBit inp ^^ (2 ^ 2 ^ k - 1).testBit inp) := Nat.testBit_xor _ _ _
            rw [hxor, ttVar_testBit k j inp hinp, testBit_ones (2 ^ k) inp hinp]
            simp only [hm, decide_true, Bool.bne_true] at hb0
            rw [hb0]; cases s (l / 2) <;> rfl
        · simp only [heq, ↓reduceIte] at hdefw ⊢
          exact hinv w hw hdefw
      have hbits1 : ∀ t < ls.length, inp.testBit (j + 1 + t) = litB s (ls.getD t 0) := by
        intro t ht
        have := hbits (t + 1) (by simp; omega)
        have heq : j + (t + 1) = j + 1 + t := by omega
        rw [heq] at this
        simpa [List.getD] using this
      exact ih (j + 1) _ _ tt' defT' hinv1 hbits1 h
    · simp at h

noncomputable def stepConeGo (d ones ni nAnds : Nat) (trB trC : Tr) :
    List Nat → Tr → Tr → Option (Tr × Tr)
  | [], tt, defT => some (tt, defT)
  | v :: vs, tt, defT =>
    if Nat.blt ni v && Nat.ble v (ni + nAnds) && Nat.blt v (2 ^ d) && Nat.beq (getR d defT v) 0 then
      F (getR d trB v) fun b =>
      F (getR d trC v) fun c =>
        if Nat.blt (Nat.div b 2) (2 ^ d) && Nat.blt (Nat.div c 2) (2 ^ d) &&
           Nat.beq (getR d defT (Nat.div b 2)) 1 && Nat.beq (getR d defT (Nat.div c 2)) 1 then
          F (Nat.land (litR d ones tt b) (litR d ones tt c)) fun val =>
            TF (setR d tt v val) fun tt' =>
              TF (setR d defT v 1) fun defT' =>
                stepConeGo d ones ni nAnds trB trC vs tt' defT'
        else none
    else none

theorem stepConeGo_sound (d k : Nat) (c : Aig) (ho : ordered (c.ni + 1) c.ands = true)
    (hsize : c.ni + 1 + c.ands.length ≤ 2 ^ d) (x inp : Nat) (hinp : inp < 2 ^ k)
    (trB trC : Tr) (htab : (trB, trC) = gateTables d c.ands) :
    ∀ vs tt defT tt' defT',
      ConeInv d (c.wireVal x) inp tt defT →
      stepConeGo d (2 ^ 2 ^ k - 1) c.ni c.ands.length trB trC vs tt defT = some (tt', defT') →
      ConeInv d (c.wireVal x) inp tt' defT' := by
  intro vs
  induction vs with
  | nil =>
    intro tt defT tt' defT' hinv h
    simp only [stepConeGo, Option.some.injEq, Prod.mk.injEq] at h
    rcases h with ⟨rfl, rfl⟩; exact hinv
  | cons v vs ih =>
    intro tt defT tt' defT' hinv h
    simp only [stepConeGo, F_eq, TF_eq, getR_eq, setR_eq] at h
    split at h
    · rename_i hc1
      split at h
      · rename_i hc2
        simp only [Bool.and_eq_true, Nat.blt_eq, Nat.ble_eq, Nat.beq_eq] at hc1 hc2
        obtain ⟨⟨⟨hvlo, hvhi⟩, hvd⟩, _⟩ := hc1
        obtain ⟨⟨⟨hbd, hcd⟩, hbdef⟩, hcdef⟩ := hc2
        have hmem : (2 * v, Tr.get d trB v, Tr.get d trC v) ∈ c.ands := by
          have hg := gateTablesGo_sound d c.ands (c.ni + 1) .e .e ho hsize v (by omega) (by omega)
          have h1 : (gateTablesGo d c.ands .e .e).1 = trB := by
            have := congrArg Prod.fst htab; exact this.symm
          have h2 : (gateTablesGo d c.ands .e .e).2 = trC := by
            have := congrArg Prod.snd htab; exact this.symm
          rwa [h1, h2] at hg
        have hgate := wireVal_gate c ho x (2 * v) (Tr.get d trB v) (Tr.get d trC v) hmem
        have h2v : 2 * v / 2 = v := by omega
        rw [h2v] at hgate
        have hb_eq := litR_testBit_of_ConeInv d k (c.wireVal x) inp tt defT hinp hinv
            (Tr.get d trB v) hbd hbdef
        have hc_eq := litR_testBit_of_ConeInv d k (c.wireVal x) inp tt defT hinp hinv
            (Tr.get d trC v) hcd hcdef
        have hinv1 : ConeInv d (c.wireVal x) inp
            (Tr.set d tt v (Nat.land (litR d (2 ^ 2 ^ k - 1) tt (Tr.get d trB v))
                                     (litR d (2 ^ 2 ^ k - 1) tt (Tr.get d trC v))))
            (Tr.set d defT v 1) := by
          intro w hw hdefw
          rw [Tr.get_set d defT v w 1 hvd hw] at hdefw
          rw [Tr.get_set d tt v w _ hvd hw]
          by_cases heq : v = w
          · subst heq
            simp only [↓reduceIte]
            have hand : (Nat.land (litR d (2 ^ 2 ^ k - 1) tt (Tr.get d trB v))
                                  (litR d (2 ^ 2 ^ k - 1) tt (Tr.get d trC v))).testBit inp =
                ((litR d (2 ^ 2 ^ k - 1) tt (Tr.get d trB v)).testBit inp &&
                 (litR d (2 ^ 2 ^ k - 1) tt (Tr.get d trC v)).testBit inp) := Nat.testBit_and _ _ _
            rw [hand, hb_eq, hc_eq, ← hgate]
          · simp only [heq, ↓reduceIte] at hdefw ⊢
            exact hinv w hw hdefw
        exact ih _ _ tt' defT' hinv1 h
      · simp at h
    · simp at h

/-- Check one sub-cone of a flat AIGER netlist against `spec : Nat → Nat` over all `2^k` cone inputs.
    All intermediates are forced strictly (`F` / `TF` / `forceL`) and evaluated with raw recursors
    (`wordR`, `allR`) so Lean's call-by-name kernel never duplicates work. -/
noncomputable def checkCone (d : Nat) (c : Aig) (trB trC : Tr)
    (inLits outLits gateVars : List Nat) (spec : Nat → Nat) : Bool :=
  F inLits.length fun k =>
  F (Nat.sub (Nat.pow 2 (Nat.pow 2 k)) 1) fun ones =>
  TF (setR d .e 0 0) fun tt0 =>
  TF (setR d .e 0 1) fun def0 =>
  match initConeGo d k ones 0 inLits tt0 def0 with
  | none => false
  | some (tt1, def1) =>
    TF tt1 fun tt1 => TF def1 fun def1 =>
    match stepConeGo d ones c.ni c.ands.length trB trC gateVars tt1 def1 with
    | none => false
    | some (tt2, def2) =>
      TF tt2 fun tt2 => TF def2 fun def2 =>
      B (outLits.all (fun o => Nat.blt (Nat.div o 2) (2 ^ d) && Nat.beq (getR d def2 (Nat.div o 2)) 1))
        (forceL (outLits.map (litR d ones tt2)) fun outTTs =>
          allR (fun inp => Nat.beq (wordR outTTs inp) (spec inp)) k 0)
        false

/-- **Main Structural Compositional Theorem (`cone_sound`):**
    If `checkCone` returns `true` (checked by `by decide +kernel`), then for EVERY primary input
    `x : Nat` (regardless of whether `c.ni` is 16, 24, 38, or 1000!), the cone outputs equal
    `spec` applied to the cone inputs inside the actual flat technology-mapped netlist! -/
theorem cone_sound (d : Nat) (c : Aig) (ho : ordered (c.ni + 1) c.ands = true)
    (hsize : c.ni + 1 + c.ands.length ≤ 2 ^ d)
    (trB trC : Tr) (htab : (trB, trC) = gateTables d c.ands)
    (inLits outLits gateVars : List Nat) (spec : Nat → Nat)
    (hchk : checkCone d c trB trC inLits outLits gateVars spec = true) :
    ∀ x : Nat,
      word (outLits.map (litB (c.wireVal x))) = spec (word (inLits.map (litB (c.wireVal x)))) := by
  intro x
  set k := inLits.length
  set inp := word (inLits.map (litB (c.wireVal x)))
  have hinp : inp < 2 ^ k := by
    have := word_lt (inLits.map (litB (c.wireVal x)))
    simpa [k] using this
  unfold checkCone at hchk
  simp only [F_eq, TF_eq] at hchk
  have hones : Nat.sub (Nat.pow 2 (Nat.pow 2 k)) 1 = 2 ^ 2 ^ k - 1 := rfl
  rw [hones] at hchk
  split at hchk
  · simp at hchk
  · rename_i tt1 def1 hinit
    split at hchk
    · simp at hchk
    · rename_i tt2 def2 hstep
      simp only [TF_eq, B_eq, forceL_eq] at hchk
      have hchk' : (outLits.all (fun o => Nat.blt (Nat.div o 2) (2 ^ d) && Nat.beq (getR d def2 (Nat.div o 2)) 1) &&
          allR (fun inp => Nat.beq (wordR (outLits.map (litR d (2 ^ 2 ^ k - 1) tt2)) inp) (spec inp)) k 0) = true := by
        cases hb : outLits.all (fun o => Nat.blt (Nat.div o 2) (2 ^ d) && Nat.beq (getR d def2 (Nat.div o 2)) 1)
        · simp [hb] at hchk
        · simp only [hb, cond_true] at hchk
          simpa [k] using hchk
      rw [allR_eq] at hchk'
      simp only [Bool.and_eq_true, List.all_eq_true, Nat.blt_eq, Nat.beq_eq, getR_eq] at hchk'
      obtain ⟨houtdef, hall⟩ := hchk'
      have h0d : 0 < 2 ^ d := by positivity
      have hinv0 : ConeInv d (c.wireVal x) inp (setR d .e 0 0) (setR d .e 0 1) := by
        intro w hw hdefw
        rw [setR_eq, Tr.get_set d .e 0 w 1 h0d hw] at hdefw
        rw [setR_eq, Tr.get_set d .e 0 w 0 h0d hw]
        by_cases hw0 : 0 = w
        · subst hw0
          simp [wireVal_zero c ho x]
        · simp [hw0, Tr.get_e] at hdefw
      have hbits : ∀ t < inLits.length, inp.testBit (0 + t) = litB (c.wireVal x) (inLits.getD t 0) := by
        intro t ht
        simp only [Nat.zero_add, inp, word_testBit, List.getD, List.getElem?_map]
        cases hget : inLits[t]? with
        | none =>
          have := List.getElem?_eq_none_iff.mp hget
          omega
        | some l => simp
      have hinv1 := initConeGo_sound d k (c.wireVal x) inp hinp 0 inLits _ _ tt1 def1 hinv0 hbits hinit
      have hinv2 := stepConeGo_sound d k c ho hsize x inp hinp trB trC htab gateVars tt1 def1 tt2 def2 hinv1 hstep
      have hspec_inp := allB_spec _ k 0 hall inp hinp
      simp only [Nat.zero_mul, Nat.zero_add, Nat.beq_eq, wordR_eq] at hspec_inp
      rw [wordAt_eq_word, List.map_map] at hspec_inp
      have hmap : outLits.map ((fun w => w.testBit inp) ∘ litR d (2 ^ 2 ^ k - 1) tt2) =
                  outLits.map (litB (c.wireVal x)) := by
        apply List.map_congr_left
        intro o ho_mem
        have ⟨hod, hodef⟩ := houtdef o ho_mem
        exact litR_testBit_of_ConeInv d k (c.wireVal x) inp tt2 def2 hinp hinv2 o hod hodef
      rwa [hmap] at hspec_inp

/-! ### 6. Top-Level Netlist Header & Port-Order Checker -/

def codesOf (s : String) : List Nat := s.toList.map Char.toNat

def portSyms (prefix_ : String) (dir : String) (off w : Nat) : List (List Nat) :=
  (List.range w).map (fun k => codesOf s!"{dir}{off + k} {prefix_}[{k}]")

noncomputable def checkHeader (d : Nat) (text : String) (ni no : Nat)
    (wantSyms : List (List Nat)) (wantOuts : List Nat) : Bool :=
  match parseR text with
  | some (c, syms) =>
    Nat.beq c.ni ni && Nat.beq c.outs.length no &&
    Nat.ble (c.ni + 1 + c.ands.length) (2 ^ d) &&
    wantSyms.all (fun s => syms.contains s) &&
    decide (c.outs = wantOuts)
  | none => false

/-- Check an entire list of cones on a parsed flat AIGER text in ONE kernel reduction! -/
noncomputable def checkCircuitCones (d : Nat) (text : String) (ni no : Nat)
    (wantSyms : List (List Nat)) (wantOuts : List Nat)
    (cones : List (List Nat × List Nat × List Nat × (Nat → Nat))) : Bool :=
  match parseR text with
  | some (c, syms) =>
    B (Nat.beq c.ni ni && Nat.beq c.outs.length no &&
       Nat.ble (c.ni + 1 + c.ands.length) (2 ^ d) &&
       wantSyms.all (fun s => syms.contains s) &&
       decide (c.outs = wantOuts))
      (match gateTables d c.ands with
       | (trB, trC) =>
         TF trB fun trB => TF trC fun trC =>
           cones.all (fun (inL, outL, gvs, spec) => checkCone d c trB trC inL outL gvs spec))
      false
  | none => false

theorem checkCircuitCones_sound (d : Nat) (text : String) (ni no : Nat)
    (wantSyms : List (List Nat)) (wantOuts : List Nat)
    (cones : List (List Nat × List Nat × List Nat × (Nat → Nat)))
    (h : checkCircuitCones d text ni no wantSyms wantOuts cones = true) :
    ∃ c : Aig,
      ordered (c.ni + 1) c.ands = true ∧
      c.ni = ni ∧
      c.outs = wantOuts ∧
      (∀ x, circuit text x = word (wantOuts.map (litB (c.wireVal x)))) ∧
      (∀ inL outL gvs spec, (inL, outL, gvs, spec) ∈ cones →
        ∀ x, word (outL.map (litB (c.wireVal x))) = spec (word (inL.map (litB (c.wireVal x))))) := by
  unfold checkCircuitCones at h
  rw [parseR_eq] at h
  split at h
  · rename_i c syms hp
    simp only [B_eq] at h
    cases hgt : gateTables d c.ands with
    | mk trB trC =>
      rw [hgt] at h
      simp only [TF_eq, Bool.cond_false_right, Bool.and_eq_true, Nat.beq_eq, Nat.ble_eq,
        decide_eq_true_eq, List.all_eq_true] at h
      obtain ⟨⟨⟨⟨⟨hni, _⟩, hsize⟩, _⟩, houts⟩, hcones⟩ := h
      have ho := parseAag_ordered hp
      refine ⟨c, ho, hni, houts, ?_, ?_⟩
      · intro x
        simp [circuit, hp, Aig.eval, houts]
      · intro inL outL gvs spec hmem x
        exact cone_sound d c ho hsize trB trC hgt.symm
          inL outL gvs spec (hcones (inL, outL, gvs, spec) hmem) x
  · simp at h

end VerifiedMathHW
