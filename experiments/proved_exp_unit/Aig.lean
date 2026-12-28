import Mathlib.Tactic

/-! ASCII AIGER inside Lean: parser, reference semantics, and a kernel-friendly
truth-table evaluator proved equal to the reference semantics. -/

namespace ExpUnit

/-- Makes the kernel evaluate `n` to a literal before continuing. -/
def force {β : Type} (n : Nat) (f : Nat → β) : β :=
  match n with
  | 0 => f 0
  | k + 1 => f (k + 1)

@[simp] theorem force_eq {β : Type} (n : Nat) (f : Nat → β) : force n f = f n := by
  cases n <;> rfl

/-! ### Parser -/

/-- Parser state. A line of decimal numbers goes to `rows`; a line with any other character
(header, symbols, comments) goes to `syms` as raw character codes. -/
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

/-- AND gates must define consecutive variables and only read earlier ones. -/
def ordered : Nat → List (Nat × Nat × Nat) → Bool
  | _, [] => true
  | v, (a, b, c) :: r => Nat.beq a (2 * v) && Nat.blt b a && Nat.blt c a && ordered (v + 1) r

/-- `aag M I 0 O A` header, inputs must be literals 2,4,..,2I; no latches; ordered gates. -/
def parseWith (run : List Char → PState) (s : String) : Option (Aig × List (List Nat)) :=
  match run s.toList with
  | ⟨_, _, _, _, _, rows, syms⟩ =>
    match syms.reverse with
    | [] => none
    | hdr :: syms' =>
      match rows.reverse with
      | rows' =>
        -- the header line "aag M I L O A" contains letters, so it lands in `syms`
        match (run ((hdr.drop 4).map Char.ofNat ++ ['\n'])).rows with
        | [[m, i, l, o, a]] =>
          match (rows'.take i).mapM toOne, ((rows'.drop i).take o).mapM toOne,
                ((rows'.drop (i + o)).take a).mapM toTriple with
          | some is, some os, some as =>
            bif Nat.beq l 0 && Nat.beq m (i + a) && Nat.beq rows'.length (i + o + a)
              && decide (is = (List.range i).map (fun k => 2 * (k + 1)))
              && ordered (i + 1) as && os.all (fun x => Nat.ble x (2 * m + 1))
            then some (⟨i, os, as⟩, syms') else none
          | _, _, _ => none
        | _ => none

def parseAag (s : String) : Option (Aig × List (List Nat)) :=
  parseWith (fun cs => prun cs ⟨0, false, [], false, [], [], []⟩) s

/-! ### Reference semantics (this is what a reader has to agree with) -/

def litB (s : Nat → Bool) (l : Nat) : Bool := s (l / 2) ^^ decide (l % 2 = 1)

/-- Variable 0 is constant false, variables 1..I are inputs, then one variable per AND. -/
def runB : List (Nat × Nat × Nat) → (Nat → Bool) → (Nat → Bool)
  | [], s => s
  | (a, b, c) :: r, s =>
    runB r (fun v => if v = a / 2 then litB s b && litB s c else s v)

def initB (ni x : Nat) : Nat → Bool := fun v => decide (1 ≤ v ∧ v ≤ ni) && x.testBit (v - 1)

/-- Little-endian word from output bits. -/
def word : List Bool → Nat
  | [] => 0
  | b :: r => (bif b then 1 else 0) + 2 * word r

def Aig.eval (c : Aig) (x : Nat) : Nat :=
  let s := runB c.ands (initB c.ni x)
  word (c.outs.map (litB s))

/-! ### Truth-table evaluator: a wire is one `Nat` with a bit per input vector -/

inductive Tr
  | e
  | v (x : Nat)
  | n (l r : Tr)

def Tr.left : Tr → Tr | .n l _ => l | _ => .e
def Tr.right : Tr → Tr | .n _ r => r | _ => .e

def Tr.get : Nat → Tr → Nat → Nat
  | 0, .v x, _ => x
  | 0, _, _ => 0
  | d + 1, t, i => ExpUnit.force (i / 2) fun j =>
    bif Nat.beq (i % 2) 0 then Tr.get d t.left j else Tr.get d t.right j

/-- Makes the kernel evaluate the top of a tree before continuing. -/
def Tr.force {β : Type} (t : Tr) (f : Tr → β) : β :=
  match t with
  | .e => f .e
  | .v x => f (.v x)
  | .n l r => f (.n l r)

@[simp] theorem Tr.force_eq {β : Type} (t : Tr) (f : Tr → β) : t.force f = f t := by
  cases t <;> rfl

def Tr.set : Nat → Tr → Nat → Nat → Tr
  | 0, _, _, x => .v x
  | d + 1, t, i, x => ExpUnit.force (i / 2) fun j =>
    bif Nat.beq (i % 2) 0 then
      (Tr.set d t.left j x).force fun l => t.right.force fun r => .n l r
    else (Tr.set d t.right j x).force fun r => t.left.force fun l => .n l r

theorem Tr.get_e (d i) : Tr.get d .e i = 0 := by
  induction d generalizing i with
  | zero => rfl
  | succ d ih => simp [Tr.get, ExpUnit.force_eq, Tr.left, Tr.right, ih]

private theorem beq10 : Nat.beq 1 0 = false := rfl
private theorem beq00 : Nat.beq 0 0 = true := rfl

theorem Tr.get_set (d : Nat) (t : Tr) (i j x : Nat) (hi : i < 2 ^ d) (hj : j < 2 ^ d) :
    Tr.get d (Tr.set d t i x) j = if j = i then x else Tr.get d t j := by
  induction d generalizing t i j with
  | zero =>
    have : i = 0 := by simpa using hi
    have : j = 0 := by simpa using hj
    subst_vars; simp [Tr.set, Tr.get]
  | succ d ih =>
    have h1 : i / 2 < 2 ^ d := by rw [pow_succ] at hi; omega
    have h2 : j / 2 < 2 ^ d := by rw [pow_succ] at hj; omega
    rcases Nat.mod_two_eq_zero_or_one i with a | a <;>
      rcases Nat.mod_two_eq_zero_or_one j with b | b
    · simp only [Tr.set, Tr.get, ExpUnit.force_eq, Tr.force_eq, a, b, Tr.left, Tr.right, beq00, cond_true, ih _ _ _ h1 h2]
      congr 1; apply propext; omega
    · have : j ≠ i := by omega
      simp only [Tr.set, Tr.get, ExpUnit.force_eq, Tr.force_eq, a, b, Tr.left, Tr.right, this, beq10, beq00, cond_true, cond_false, if_false]
    · have : j ≠ i := by omega
      simp only [Tr.set, Tr.get, ExpUnit.force_eq, Tr.force_eq, a, b, Tr.left, Tr.right, this, beq10, beq00, cond_true, cond_false, if_false]
    · simp only [Tr.set, Tr.get, ExpUnit.force_eq, Tr.force_eq, a, b, Tr.left, Tr.right, beq10, cond_false, ih _ _ _ h1 h2]
      congr 1; apply propext; omega

def litT (d ones : Nat) (t : Tr) (l : Nat) : Nat :=
  bif Nat.beq (l % 2) 0 then Tr.get d t (l / 2) else Nat.xor (Tr.get d t (l / 2)) ones

def runT (d ones : Nat) : List (Nat × Nat × Nat) → Tr → Tr
  | [], t => t
  | (a, b, c) :: r, t =>
    force (Nat.land (litT d ones t b) (litT d ones t c)) fun v =>
      (Tr.set d t (a / 2) v).force fun u => runT d ones r u

/-- Truth table of input bit `j` over `2^n` vectors, for `j < n`. -/
def ttVar (j : Nat) : Nat → Nat
  | 0 => 0
  | n + 1 => if n = j then (2 ^ 2 ^ n - 1) <<< 2 ^ n else ttVar j n ||| (ttVar j n <<< 2 ^ n)

theorem ttVar_lt (j n : Nat) : ttVar j n < 2 ^ 2 ^ n := by
  induction n with
  | zero => simp [ttVar]
  | succ n ih =>
    have e : (2 : Nat) ^ 2 ^ (n + 1) = 2 ^ 2 ^ n * 2 ^ 2 ^ n := by rw [← pow_add]; congr 1; ring
    have p : 0 < (2 : Nat) ^ 2 ^ n := by positivity
    unfold ttVar
    split
    · rw [Nat.shiftLeft_eq, e]; exact Nat.mul_lt_mul_of_pos_right (by omega) p
    · apply Nat.or_lt_two_pow
      · rw [e]; nlinarith
      · rw [Nat.shiftLeft_eq, e]; exact Nat.mul_lt_mul_of_pos_right ih p

theorem ttVar_testBit (j n x : Nat) (hj : j < n) (hx : x < 2 ^ n) :
    (ttVar j n).testBit x = x.testBit j := by
  induction n generalizing x with
  | zero => omega
  | succ n ih =>
    rw [pow_succ] at hx
    unfold ttVar
    split
    · rename_i h; subst h
      rw [Nat.testBit_shiftLeft, Nat.testBit_two_pow_sub_one]
      by_cases h : 2 ^ n ≤ x
      · have h1 : x - 2 ^ n < 2 ^ n := by omega
        have : x.testBit n = true := by
          have q : x = 2 ^ n + (x - 2 ^ n) := by omega
          rw [q, Nat.testBit_two_pow_add_eq, Nat.testBit_lt_two_pow h1]; rfl
        simp [h, h1, this]
      · rw [Nat.testBit_lt_two_pow (by omega)]; simp [h]
    · rename_i h
      rw [Nat.testBit_or, Nat.testBit_shiftLeft]
      by_cases g : 2 ^ n ≤ x
      · have big : (ttVar j n).testBit x = false :=
          Nat.testBit_lt_two_pow (lt_of_lt_of_le (ttVar_lt j n) (Nat.pow_le_pow_right (by norm_num) g))
        have e : x = 2 ^ n + (x - 2 ^ n) := by omega
        rw [big, ih _ (by omega) (by omega)]
        have : x.testBit j = (x - 2 ^ n).testBit j := by
          conv_lhs => rw [e]
          rw [Nat.testBit_two_pow_add_gt (by omega)]
        simp [g, this]
      · simp [g, ih x (by omega) (by omega)]

def initT (d n : Nat) : Nat → Tr
  | 0 => .e
  | k + 1 => force (ttVar k n) fun v => (initT d n k).force fun t => Tr.set d t (k + 1) v

def Rel (d x : Nat) (s : Nat → Bool) (t : Tr) : Prop :=
  ∀ i < 2 ^ d, s i = (Tr.get d t i).testBit x

theorem rel_init (d n x : Nat) (hx : x < 2 ^ n) (hn : n < 2 ^ d) :
    ∀ k ≤ n, Rel d x (initB k x) (initT d n k) := by
  intro k
  induction k with
  | zero => intro _ i _; simp [initB, initT, Tr.get_e]; omega
  | succ k ih =>
    intro hk i hi
    simp only [initT, force_eq, Tr.force_eq]
    rw [Tr.get_set d _ _ _ _ (by omega) hi]
    split
    · rename_i h; subst h
      rw [ttVar_testBit k n x (by omega) hx]; simp [initB]
    · rename_i h
      rw [← ih (by omega) i hi]
      have : (1 ≤ i ∧ i ≤ k + 1) ↔ (1 ≤ i ∧ i ≤ k) := by omega
      simp [initB, this]

theorem rel_lit (d n x : Nat) (hx : x < 2 ^ n) (s t) (h : Rel d x s t) (l) (hl : l / 2 < 2 ^ d) :
    litB s l = (litT d (2 ^ 2 ^ n - 1) t l).testBit x := by
  unfold litB litT
  rw [h _ hl]
  rcases Nat.mod_two_eq_zero_or_one l with a | a
  · simp [a]
  · have : Nat.xor (Tr.get d t (l / 2)) (2 ^ 2 ^ n - 1)
        = (Tr.get d t (l / 2)) ^^^ (2 ^ 2 ^ n - 1) := rfl
    simp only [a, beq10, cond_false, this, Nat.testBit_xor, Nat.testBit_two_pow_sub_one, hx]

/-- Every literal fits in the store. -/
def fits (d : Nat) (c : Aig) : Bool :=
  Nat.blt c.ni (2 ^ d) && c.ands.all (fun (a, b, e) =>
    Nat.blt (a / 2) (2 ^ d) && Nat.blt (b / 2) (2 ^ d) && Nat.blt (e / 2) (2 ^ d))
    && c.outs.all (fun o => Nat.blt (o / 2) (2 ^ d))

theorem rel_run (d n x : Nat) (hx : x < 2 ^ n) (as : List (Nat × Nat × Nat)) :
    ∀ s t, (∀ g ∈ as, g.1 / 2 < 2 ^ d ∧ g.2.1 / 2 < 2 ^ d ∧ g.2.2 / 2 < 2 ^ d) →
      Rel d x s t → Rel d x (runB as s) (runT d (2 ^ 2 ^ n - 1) as t) := by
  induction as with
  | nil => intro s t _ h; exact h
  | cons g r ih =>
    obtain ⟨a, b, c⟩ := g
    intro s t hf h
    have h0 := hf (a, b, c) (by simp)
    have key : runT d (2 ^ 2 ^ n - 1) ((a, b, c) :: r) t = runT d (2 ^ 2 ^ n - 1) r
        (Tr.set d t (a / 2) (Nat.land (litT d (2 ^ 2 ^ n - 1) t b) (litT d (2 ^ 2 ^ n - 1) t c))) := by
      simp only [runT, force_eq, Tr.force_eq]
    rw [key]
    apply ih _ _ (fun g hg => hf g (by simp [hg]))
    intro i hi
    rw [Tr.get_set d _ _ _ _ h0.1 hi]
    by_cases e : i = a / 2
    · have : ∀ p q : Nat, (Nat.land p q).testBit x = (p.testBit x && q.testBit x) :=
        fun p q => Nat.testBit_and p q x
      simp only [e, if_true, this]
      rw [rel_lit d n x hx s t h b h0.2.1, rel_lit d n x hx s t h c h0.2.2]
    · simp only [e, if_false]; exact h i hi

/-- Truth tables of all outputs. -/
def Aig.tts (d : Nat) (c : Aig) : List Nat :=
  let ones := 2 ^ 2 ^ c.ni - 1
  let t := runT d ones c.ands (initT d c.ni c.ni)
  c.outs.map (litT d ones t)

def wordAt (ts : List Nat) (x : Nat) : Nat := word (ts.map (·.testBit x))

theorem Aig.eval_eq (d : Nat) (c : Aig) (hf : fits d c = true) (x : Nat) (hx : x < 2 ^ c.ni) :
    c.eval x = wordAt (c.tts d) x := by
  simp only [fits, Bool.and_eq_true, List.all_eq_true, Nat.blt_eq] at hf
  obtain ⟨⟨h1, h2⟩, h3⟩ := hf
  have hr := rel_run d c.ni x hx c.ands _ _ (fun g hg => by have := h2 g hg; tauto)
    (rel_init d c.ni x hx h1 c.ni le_rfl)
  simp only [Aig.eval, wordAt, Aig.tts, List.map_map]
  congr 1
  apply List.map_congr_left
  intro o ho
  exact rel_lit d c.ni x hx _ _ hr o (h3 o ho)

/-! ### Balanced bounded check, so the kernel recursion depth is `log` -/

def allB (p : Nat → Bool) : Nat → Nat → Bool
  | 0, b => p b
  | d + 1, b => allB p d b && allB p d (b + 2 ^ d)

theorem allB_spec (p d b) (h : allB p d b = true) : ∀ x, x < 2 ^ d → p (b + x) = true := by
  induction d generalizing b with
  | zero => intro x hx; have : x = 0 := by simpa using hx
            subst this; simpa [allB] using h
  | succ d ih =>
    intro x hx
    simp only [allB, Bool.and_eq_true] at h
    by_cases g : x < 2 ^ d
    · exact ih b h.1 x g
    · have := ih _ h.2 (x - 2 ^ d) (by rw [pow_succ] at hx; omega)
      rwa [show b + 2 ^ d + (x - 2 ^ d) = b + x by omega] at this

/-! ### Windowed comparison: cut the tables into `2^a` slices of `2^b` inputs -/

def forceL {β : Type} : List Nat → (List Nat → β) → β
  | [], f => f []
  | x :: r, f => force x fun y => forceL r fun q => f (y :: q)

@[simp] theorem forceL_eq {β : Type} (l : List Nat) (f : List Nat → β) : forceL l f = f l := by
  induction l generalizing f with
  | nil => rfl
  | cons x r ih => simp [forceL, ih]

def window (ts : List Nat) (b hi : Nat) : List Nat :=
  ts.map fun t => (t >>> (hi * 2 ^ b)) % 2 ^ 2 ^ b

theorem wordAt_window (ts : List Nat) (b hi lo : Nat) (h : lo < 2 ^ b) :
    wordAt (window ts b hi) lo = wordAt ts (hi * 2 ^ b + lo) := by
  simp only [wordAt, window, List.map_map]
  congr 1
  apply List.map_congr_left
  intro t _
  simp [Nat.testBit_mod_two_pow, Nat.testBit_shiftRight, h]

/-- `g hi lo` agrees with the truth tables everywhere. -/
def sameW (ts : List Nat) (a b : Nat) (g : Nat → Nat → Nat) : Bool :=
  forceL ts fun ts => allB (fun hi => forceL (window ts b hi) fun w =>
    allB (fun lo => Nat.beq (wordAt w lo) (g hi lo)) b 0) a 0

theorem sameW_sound (ts a b g) (h : sameW ts a b g = true) (x : Nat) (hx : x < 2 ^ (a + b)) :
    wordAt ts x = g (x / 2 ^ b) (x % 2 ^ b) := by
  simp only [sameW, forceL_eq] at h
  have p : 0 < 2 ^ b := by positivity
  have h1 := allB_spec _ _ _ h (x / 2 ^ b) (by rw [Nat.div_lt_iff_lt_mul p, ← pow_add]; exact hx)
  simp only [Nat.zero_add] at h1
  have h2 := allB_spec _ _ _ h1 (x % 2 ^ b) (Nat.mod_lt _ p)
  simp only [Nat.zero_add, Nat.beq_eq] at h2
  rw [wordAt_window _ _ _ _ (Nat.mod_lt _ p), Nat.div_add_mod'] at h2
  exact h2

end ExpUnit
