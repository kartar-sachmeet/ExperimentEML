import AigCore

/-! # Flat netlists, proved exhaustively in the kernel

A wire is one `Nat` holding `2^k` input lanes. For each value `hi` of the inputs above bit `k` the
kernel evaluates every AND gate once, then checks an integer predicate `P` on every lane. Nothing
is assumed about the netlist's internal structure. -/

namespace CertiFlat
open VerifiedMathHW

abbrev Gate := Nat × Nat × Nat

noncomputable section

/-! ### Packed gate list
Each `Nat` holds up to 64 gates, 32 bits per gate (two 16-bit fanin literals). -/

def unW (rest : Nat → List Gate) (m : Nat) : Nat → Nat → List Gate :=
  Nat.rec (fun _ a => rest a)
    (fun _ ih w a => F (Nat.mod w 65536) fun b => F (Nat.mod (Nat.div w 65536) 65536) fun c =>
      F (Nat.div w 4294967296) fun w' => F (Nat.add a 2) fun a' => (a, b, c) :: ih w' a') m

def unpack (l : List (Nat × Nat)) : Nat → List Gate :=
  List.rec (fun _ => []) (fun p _ ih a => unW ih p.1 p.2 a) l

/-- The netlist as data small enough to restate in every chunk theorem. -/
structure Net where
  d : Nat
  ni : Nat
  outs : List Nat
  packed : List (Nat × Nat)

def Net.aig (n : Net) : Aig := ⟨n.ni, n.outs, unpack n.packed (2 * (n.ni + 1))⟩

def eqL : List Nat → List Nat → Bool
  | [], [] => true
  | a :: l, b :: r => Nat.beq a b && eqL l r
  | _, _ => false

theorem eqL_sound : ∀ {l r}, eqL l r = true → l = r
  | [], [], _ => rfl
  | a :: l, b :: r, h => by
    simp only [eqL, Bool.and_eq_true, Nat.beq_eq] at h
    rw [h.1, eqL_sound h.2]
  | [], _ :: _, h => by simp [eqL] at h
  | _ :: _, [], h => by simp [eqL] at h

def eqG : List Gate → List Gate → Bool
  | [], [] => true
  | a :: l, b :: r => (Nat.beq a.1 b.1 && (Nat.beq a.2.1 b.2.1 && Nat.beq a.2.2 b.2.2)) && eqG l r
  | _, _ => false

theorem eqG_sound : ∀ {l r}, eqG l r = true → l = r
  | [], [], _ => rfl
  | (a, b, c) :: l, (a', b', c') :: r, h => by
    simp only [eqG, Bool.and_eq_true, Nat.beq_eq] at h
    obtain ⟨⟨h1, h2, h3⟩, h4⟩ := h
    rw [h1, h2, h3, eqG_sound h4]
  | [], _ :: _, h => by simp [eqG] at h
  | _ :: _, [], h => by simp [eqG] at h

/-- `text` is strict ASCII AIGER for `n`, with exactly the port symbols `want`. -/
def isNet (text : String) (n : Net) (want : List (List Nat)) : Bool :=
  match parseR text with
  | some (c, syms) =>
    Nat.beq c.ni n.ni && (eqL c.outs n.outs && (Nat.beq syms.length want.length &&
      (want.all (fun s => syms.any (eqL s)) &&
      (Nat.ble (n.ni + 1 + c.ands.length) (2 ^ n.d) && eqG c.ands (unpack n.packed (2 * (n.ni + 1)))))))
  | none => false

structure Net.WF (n : Net) : Prop where
  ord : ordered (n.ni + 1) n.aig.ands = true
  size : n.ni + 1 + n.aig.ands.length ≤ 2 ^ n.d
  outs : ∀ o ∈ n.outs, o / 2 < n.ni + 1 + n.aig.ands.length

theorem isNet_sound {text n want} (h : isNet text n want = true) :
    n.WF ∧ ∀ x, circuit text x = n.aig.eval x := by
  unfold isNet at h
  rw [parseR_eq] at h
  split at h
  · rename_i c syms hp
    simp only [Bool.and_eq_true, Nat.beq_eq, Nat.ble_eq] at h
    obtain ⟨h1, h2, _, _, h5, h6⟩ := h
    have e : c = n.aig := by
      cases c; simp only at h1 h2 h6
      rw [h1, eqL_sound h2, eqG_sound h6]; rfl
    subst e
    obtain ⟨f1, f2, _⟩ := parseAag_facts hp
    refine ⟨⟨f1, h5, fun o ho => ?_⟩, fun x => by simp [circuit, hp]⟩
    have := f2 o ho
    change o ≤ 2 * (n.ni + n.aig.ands.length) + 1 at this
    omega
  · simp at h

/-! ### Evaluation -/

def runR (d ones : Nat) (as : List Gate) : Tr → Tr :=
  List.rec (fun t => t) (fun g _ ih t =>
    F (Nat.land (litR d ones t g.2.1) (litR d ones t g.2.2)) fun v =>
    F (Nat.div g.1 2) fun i => TF (setR d t i v) ih) as

theorem litR_testBit (d w i : Nat) (hi : i < w) (t : Tr) (s : Nat → Bool) (l : Nat)
    (h : (Tr.get d t (l / 2)).testBit i = s (l / 2)) :
    (litR d (2 ^ w - 1) t l).testBit i = litB s l := by
  simp only [litR, F_eq, Z_eq, getR_eq]
  have e1 : Nat.div l 2 = l / 2 := rfl
  have e2 : Nat.mod l 2 = l % 2 := rfl
  rw [e1, e2]
  rcases Nat.mod_two_eq_zero_or_one l with hm | hm
  · simp [hm, litB, h]
  · have hx : (Nat.xor (Tr.get d t (l / 2)) (2 ^ w - 1)).testBit i =
        ((Tr.get d t (l / 2)).testBit i ^^ (2 ^ w - 1).testBit i) := Nat.testBit_xor _ _ _
    simp only [hm, Nat.one_ne_zero, ↓reduceIte, litB, hx, h, testBit_ones w i hi, decide_true]

theorem runR_sound (d w i : Nat) (hi : i < w) : ∀ (as : List Gate) (v0 : Nat) (t : Tr)
    (s : Nat → Bool), ordered v0 as = true → v0 + as.length ≤ 2 ^ d →
    (∀ v < v0, (Tr.get d t v).testBit i = s v) →
    ∀ v < v0 + as.length, (Tr.get d (runR d (2 ^ w - 1) as t) v).testBit i = runB as s v := by
  intro as
  induction as with
  | nil => intro v0 t s _ _ h v hv; exact h v (by simpa using hv)
  | cons g r ih =>
    obtain ⟨a, b, c⟩ := g
    intro v0 t s ho hl h v hv
    simp only [ordered, Bool.and_eq_true, Nat.beq_eq, Nat.blt_eq] at ho
    obtain ⟨⟨⟨ha, hb⟩, hc⟩, hr⟩ := ho
    simp only [List.length_cons] at hl hv
    show (Tr.get d (F (Nat.land (litR d (2 ^ w - 1) t b) (litR d (2 ^ w - 1) t c)) fun v =>
      F (Nat.div a 2) fun i => TF (setR d t i v) (runR d (2 ^ w - 1) r)) v).testBit i = _
    simp only [F_eq, TF_eq, setR_eq, runB]
    have ha2 : Nat.div a 2 = v0 := by show a / 2 = v0; omega
    have ha2' : a / 2 = v0 := ha2
    rw [ha2, ha2']
    refine ih (v0 + 1) _ _ hr (by omega) (fun u hu => ?_) v (by omega)
    rw [Tr.get_set d t v0 u _ (by omega) (by omega)]
    by_cases e : v0 = u
    · subst e
      have hand : ∀ x y : Nat, (Nat.land x y).testBit i = (x.testBit i && y.testBit i) :=
        fun x y => Nat.testBit_and _ _ _
      simp only [↓reduceIte, hand]
      rw [litR_testBit d w i hi t s b (h _ (by omega)), litR_testBit d w i hi t s c (h _ (by omega))]
    · rw [if_neg e, if_neg (Ne.symm e)]
      exact h u (by omega)

/-- Lanes of input `j`: the counting pattern below bit `k`, the constant bit of `hi` above. -/
def inp (k ones hi j : Nat) : Nat :=
  B (Nat.blt j k) (ttVar k j) (B (Nat.testBit hi (Nat.sub j k)) ones 0)

def initR (d k ones hi n : Nat) : Tr :=
  Nat.rec (setR d .e 0 0) (fun j ih => TF ih fun t => F (inp k ones hi j) fun v =>
    setR d t (Nat.succ j) v) n

theorem inp_testBit (k hi j lo : Nat) (h : lo < 2 ^ k) :
    (inp k (2 ^ 2 ^ k - 1) hi j).testBit lo = (hi * 2 ^ k + lo).testBit j := by
  rw [Nat.mul_comm hi, Nat.testBit_two_pow_mul_add hi h j]
  simp only [inp, B_eq]
  by_cases hj : j < k
  · have : Nat.blt j k = true := by simpa using hj
    simp [this, hj, ttVar_testBit k j lo h]
  · have : Nat.blt j k = false := by
      rw [← Bool.not_eq_true, Nat.blt_eq]; exact hj
    have e : Nat.sub j k = j - k := rfl
    simp only [this, cond_false, hj, ↓reduceIte, e]
    cases hi.testBit (j - k)
    · simp
    · simpa using testBit_ones (2 ^ k) lo h

theorem initR_sound (d k hi lo ni : Nat) (h : lo < 2 ^ k) (n : Nat) (hn : n ≤ ni) (hd : ni < 2 ^ d) :
    ∀ v < n + 1, (Tr.get d (initR d k (2 ^ 2 ^ k - 1) hi n) v).testBit lo =
      initB ni (hi * 2 ^ k + lo) v := by
  induction n with
  | zero =>
    intro v hv
    have : v = 0 := by omega
    subst this
    show (Tr.get d (setR d .e 0 0) 0).testBit lo = _
    rw [setR_eq, Tr.get_set _ _ _ _ _ (by omega) (by omega)]
    simp [initB]
  | succ n ih =>
    intro v hv
    show (Tr.get d (TF (initR d k (2 ^ 2 ^ k - 1) hi n) fun t => F (inp k (2 ^ 2 ^ k - 1) hi n) fun v =>
      setR d t (Nat.succ n) v) v).testBit lo = _
    rw [TF_eq, F_eq, setR_eq, Tr.get_set _ _ _ _ _ (by omega) (by omega)]
    by_cases e : Nat.succ n = v
    · subst e
      rw [if_pos rfl, inp_testBit k hi n lo h]
      have h1 : 1 ≤ n.succ ∧ n.succ ≤ ni := by omega
      simp [initB, h1]
    · rw [if_neg e]
      exact ih (by omega) v (by omega)

/-- Truth tables of all outputs over the `2^k` inputs `hi * 2^k + lo`. -/
def tts (n : Net) (k hi : Nat) : List Nat :=
  F (Nat.sub (Nat.pow 2 (Nat.pow 2 k)) 1) fun ones =>
    TF (runR n.d ones (unpack n.packed (2 * (n.ni + 1))) (initR n.d k ones hi n.ni)) fun t =>
      n.outs.map (litR n.d ones t)

theorem tts_sound (n : Net) (hw : n.WF) (k hi lo : Nat) (h : lo < 2 ^ k) :
    wordAt (tts n k hi) lo = n.aig.eval (hi * 2 ^ k + lo) := by
  rw [wordAt_eq_word, Aig.eval]
  simp only [tts, F_eq, TF_eq, List.map_map]
  congr 1
  apply List.map_congr_left
  intro o ho
  have ho' := hw.outs o ho
  have hs := hw.size
  exact litR_testBit n.d (2 ^ k) lo h _ (n.aig.wireVal (hi * 2 ^ k + lo)) o
    (runR_sound n.d (2 ^ k) lo h n.aig.ands (n.ni + 1) _ _ hw.ord hs
      (initR_sound n.d k hi lo n.ni h n.ni le_rfl (by omega)) (o / 2) ho')

/-! ### Lane extraction
`pack ts` concatenates 64-lane words at stride 64. `(pack ts >> i) &&& mask` keeps bit `i` of each
output at positions `0, 64, 128, ..`. As `2^64 ≡ 2 (mod 2^64 - 2)`, one `Nat.mod` turns that into the
output word. -/

def pack (ts : List Nat) : Nat :=
  List.rec 0 (fun t _ ih => Nat.add (Nat.mod t 18446744073709551616) (Nat.mul 18446744073709551616 ih)) ts

def mask (n : Nat) : Nat :=
  Nat.rec 0 (fun _ ih => Nat.add 1 (Nat.mul 18446744073709551616 ih)) n

def spread : List Bool → Nat
  | [] => 0
  | b :: r => (bif b then 1 else 0) + 2 ^ 64 * spread r

theorem two64 : (18446744073709551616 : Nat) = 2 ^ 64 := by norm_num

theorem pack_cons (t ts) : pack (t :: ts) = 2 ^ 64 * pack ts + t % 2 ^ 64 := by
  show t % 18446744073709551616 + 18446744073709551616 * pack ts = _
  rw [two64, Nat.add_comm]

theorem mask_succ (n) : mask (n + 1) = 2 ^ 64 * mask n + 1 := by
  show 1 + 18446744073709551616 * mask n = _
  rw [two64, Nat.add_comm]

theorem land_mask (ts : List Nat) (i : Nat) (hi : i < 64) :
    (pack ts >>> i) &&& mask ts.length = spread (ts.map (·.testBit i)) := by
  apply Nat.eq_of_testBit_eq
  induction ts with
  | nil => intro j; simp [pack, mask, spread]
  | cons t ts ih =>
    intro j
    rw [Nat.testBit_and, Nat.testBit_shiftRight, List.length_cons, mask_succ, pack_cons,
      Nat.testBit_two_pow_mul_add _ (Nat.mod_lt _ (by positivity)),
      Nat.testBit_two_pow_mul_add _ (by norm_num : 1 < 2 ^ 64)]
    simp only [List.map_cons, spread]
    have hb : (bif t.testBit i then 1 else 0 : Nat) < 2 ^ 64 := by cases t.testBit i <;> simp
    rw [Nat.add_comm (bif t.testBit i then 1 else 0 : Nat), Nat.testBit_two_pow_mul_add _ hb]
    by_cases hj : j < 64
    · simp only [hj, ↓reduceIte]
      cases j with
      | zero =>
        simp only [Nat.add_zero, hi, ↓reduceIte, Nat.testBit_mod_two_pow, decide_true, Bool.true_and]
        cases t.testBit i <;> simp
      | succ j =>
        have e1 : (1 : Nat).testBit (j + 1) = false := by
          rw [Nat.testBit_succ]; simp
        have e2 : ((bif t.testBit i then 1 else 0 : Nat)).testBit (j + 1) = false := by
          cases t.testBit i <;> simp [Nat.testBit_succ]
        rw [e1, e2, Bool.and_false]
    · have hij : ¬ (i + j < 64) := by omega
      have e : i + j - 64 = i + (j - 64) := by omega
      simp only [hj, hij, ↓reduceIte, e]
      have := ih (j - 64)
      rwa [Nat.testBit_and, Nat.testBit_shiftRight] at this

theorem spread_mod (bs : List Bool) : spread bs ≡ word bs [MOD 18446744073709551614] := by
  induction bs with
  | nil => rfl
  | cons b r ih =>
    simp only [spread, word]
    refine Nat.ModEq.add_left _ (Nat.ModEq.mul ?_ ih)
    decide

theorem lane (ts : List Nat) (hl : ts.length ≤ 62) (i : Nat) (hi : i < 64) :
    Nat.mod (Nat.land (Nat.shiftRight (pack ts) i) (mask ts.length)) 18446744073709551614 =
      wordAt ts i := by
  show ((pack ts >>> i) &&& mask ts.length) % 18446744073709551614 = _
  rw [land_mask ts i hi, wordAt_eq_word]
  have h := spread_mod (ts.map (·.testBit i))
  have hlt := word_lt (ts.map (·.testBit i))
  rw [List.length_map] at hlt
  have : (2 : Nat) ^ ts.length ≤ 2 ^ 62 := Nat.pow_le_pow_right (by norm_num) hl
  rw [h, Nat.mod_eq_of_lt (by omega)]

/-! ### Pointwise check
`p1 w`, `p2 w` are per-window values shared by the 64 lanes `x = 64 w + i`; the property established
is `Holds p1 p2 P x y`. -/

def Holds (p1 p2 : Nat → Nat) (P : Nat → Nat → Nat → Nat → Bool) (x y : Nat) : Prop :=
  P (p1 (x / 64)) (p2 (x / 64)) (x % 64) y = true

/-- Lanes `i, i+1, .., i+n-1`, with `W` already shifted right by `i`. -/
def lanes (M : Nat) (Q : Nat → Nat → Bool) (n : Nat) : Nat → Nat → Bool :=
  Nat.rec (fun _ _ => true) (fun _ ih W i =>
    B (F (Nat.mod (Nat.land W M) 18446744073709551614) fun y => Q i y)
      (F (Nat.shiftRight W 1) fun W' => F (Nat.succ i) fun i' => ih W' i') false) n

theorem lanes_sound (M : Nat) (Q : Nat → Nat → Bool) (n : Nat) : ∀ W i, lanes M Q n W i = true →
    ∀ j < n, Q (i + j) (Nat.mod (Nat.land (Nat.shiftRight W j) M) 18446744073709551614) = true := by
  induction n with
  | zero => intro _ _ _ j hj; omega
  | succ n ih =>
    intro W i h j hj
    change B (F (Nat.mod (Nat.land W M) 18446744073709551614) fun y => Q i y)
      (F (Nat.shiftRight W 1) fun W' => F (Nat.succ i) fun i' => lanes M Q n W' i') false = true at h
    simp only [B_eq, F_eq, Bool.cond_false_right, Bool.and_eq_true] at h
    cases j with
    | zero => exact h.1
    | succ j =>
      have := ih _ _ h.2 j (by omega)
      have e1 : Nat.succ i + j = i + (j + 1) := by omega
      have e2 : Nat.shiftRight (Nat.shiftRight W 1) j = Nat.shiftRight W (j + 1) := by
        show (W >>> 1) >>> j = W >>> (j + 1)
        rw [← Nat.shiftRight_add, Nat.add_comm]
      rwa [e1, e2] at this

def window (M : Nat) (p1 p2 : Nat → Nat) (P : Nat → Nat → Nat → Nat → Bool)
    (ts : List Nat) (w : Nat) : Bool :=
  F (pack ts) fun W => F (p1 w) fun a => F (p2 w) fun b => lanes M (P a b) 64 W 0

theorem window_sound {p1 p2 P} (ts : List Nat) (hl : ts.length ≤ 62) (w : Nat)
    (h : window (mask ts.length) p1 p2 P ts w = true) :
    ∀ i < 64, Holds p1 p2 P (w * 64 + i) (wordAt ts i) := by
  intro i hi
  simp only [window, F_eq] at h
  have := lanes_sound _ _ _ _ _ h i hi
  rw [lane ts hl i hi, Nat.zero_add] at this
  have e1 : (w * 64 + i) / 64 = w := by omega
  have e2 : (w * 64 + i) % 64 = i := by omega
  rwa [Holds, e1, e2]

/-- Halve the truth tables until each piece is one 64-lane window. -/
def descend (body : List Nat → Nat → Bool) (d : Nat) : List Nat → Nat → Bool :=
  Nat.rec (fun ts w => body ts w) (fun j ih ts w =>
    F (Nat.pow 2 (Nat.add j 6)) fun s => F (Nat.pow 2 s) fun m =>
      B (forceL (ts.map fun t => Nat.mod t m) fun l => F (Nat.mul 2 w) fun w' => ih l w')
        (forceL (ts.map fun t => Nat.shiftRight t s) fun r => F (Nat.add (Nat.mul 2 w) 1) fun w' => ih r w')
        false) d

theorem wordAt_congr {f : Nat → Nat} {i j : Nat} (ts : List Nat)
    (h : ∀ t, (f t).testBit i = t.testBit j) : wordAt (ts.map f) i = wordAt ts j := by
  rw [wordAt_eq_word, wordAt_eq_word, List.map_map]
  exact congrArg word (List.map_congr_left fun t _ => h t)

theorem descend_sound {Q : Nat → Nat → Prop} (body : List Nat → Nat → Bool) (len : Nat)
    (hb : ∀ ts w, ts.length = len → body ts w = true → ∀ i < 64, Q (w * 64 + i) (wordAt ts i)) (d : Nat) :
    ∀ ts w, ts.length = len → descend body d ts w = true →
      ∀ lo < 2 ^ (d + 6), Q (w * 2 ^ (d + 6) + lo) (wordAt ts lo) := by
  induction d with
  | zero => intro ts w hl h lo hlo; exact hb ts w hl h lo (by simpa using hlo)
  | succ d ih =>
    intro ts w hl h lo hlo
    change F (Nat.pow 2 (Nat.add d 6)) (fun s => F (Nat.pow 2 s) fun m =>
      B (forceL (ts.map fun t => Nat.mod t m) fun l => F (Nat.mul 2 w) fun w' => descend body d l w')
        (forceL (ts.map fun t => Nat.shiftRight t s) fun r =>
          F (Nat.add (Nat.mul 2 w) 1) fun w' => descend body d r w') false) = true at h
    simp only [B_eq, F_eq, forceL_eq, Bool.cond_false_right, Bool.and_eq_true] at h
    have hp : 2 ^ (d + 1 + 6) = 2 * 2 ^ (d + 6) := by rw [show d + 1 + 6 = (d + 6) + 1 by omega, pow_succ]; ring
    rw [hp] at hlo ⊢
    by_cases hlt : lo < 2 ^ (d + 6)
    · have := ih _ (2 * w) (by simpa using hl) h.1 lo hlt
      rw [wordAt_congr (f := fun t => Nat.mod t _) (j := lo) ts (fun t => by
        show (t % 2 ^ 2 ^ (d + 6)).testBit lo = _
        simp [Nat.testBit_mod_two_pow, hlt])] at this
      have e : 2 * w * 2 ^ (d + 6) + lo = w * (2 * 2 ^ (d + 6)) + lo := by ring
      rwa [e] at this
    · have := ih _ (2 * w + 1) (by simpa using hl) h.2 (lo - 2 ^ (d + 6)) (by omega)
      rw [wordAt_congr (f := fun t => Nat.shiftRight t _) (j := lo) ts (fun t => by
        show (t >>> 2 ^ (d + 6)).testBit (lo - 2 ^ (d + 6)) = _
        rw [Nat.testBit_shiftRight]; congr 1; omega)] at this
      have e : (2 * w + 1) * 2 ^ (d + 6) + (lo - 2 ^ (d + 6)) = w * (2 * 2 ^ (d + 6)) + lo := by
        have : (2 * w + 1) * 2 ^ (d + 6) = w * (2 * 2 ^ (d + 6)) + 2 ^ (d + 6) := by ring
        omega
      rwa [e] at this

/-- One chunk: all inputs `hi * 2^(j+6) + lo`. -/
def chunk (n : Net) (j : Nat) (p1 p2 : Nat → Nat) (P : Nat → Nat → Nat → Nat → Bool) (hi : Nat) : Bool :=
  B (Nat.ble n.outs.length 62)
    (F (mask n.outs.length) fun M => forceL (tts n (Nat.add j 6) hi) fun ts =>
      descend (window M p1 p2 P) j ts hi) false

theorem chunk_sound (n : Net) (hw : n.WF) (j : Nat) (p1 p2 P) (hi : Nat)
    (h : chunk n j p1 p2 P hi = true) (lo : Nat) (hlo : lo < 2 ^ (j + 6)) :
    Holds p1 p2 P (hi * 2 ^ (j + 6) + lo) (n.aig.eval (hi * 2 ^ (j + 6) + lo)) := by
  simp only [chunk, B_eq, F_eq, forceL_eq, Bool.cond_false_right, Bool.and_eq_true, Nat.ble_eq] at h
  have hlen : (tts n (j + 6) hi).length = n.outs.length := by simp [tts, F_eq, TF_eq]
  have := descend_sound (Q := Holds p1 p2 P) _ n.outs.length
    (fun ts w hl hb => window_sound ts (by omega) w (by rw [hl]; exact hb)) j _ hi hlen h.2 lo hlo
  rwa [tts_sound n hw (j + 6) hi lo hlo] at this

/-- All chunks together cover every input. -/
theorem flat_sound {text n want} (hn : isNet text n want = true) (j m : Nat) (p1 p2 P)
    (h : allB (chunk n j p1 p2 P) m 0 = true) (x : Nat) (hx : x < 2 ^ (m + (j + 6))) :
    Holds p1 p2 P x (circuit text x) := by
  obtain ⟨hw, he⟩ := isNet_sound hn
  have hp : 0 < 2 ^ (j + 6) := by positivity
  have h1 : x / 2 ^ (j + 6) < 2 ^ m := by
    rw [Nat.div_lt_iff_lt_mul hp, ← pow_add]; exact hx
  have h2 := allB_spec _ m 0 h _ h1
  rw [Nat.zero_mul, Nat.zero_add] at h2
  have := chunk_sound n hw j p1 p2 P _ h2 _ (Nat.mod_lt x hp)
  rwa [Nat.div_add_mod' x, ← he x] at this

theorem allB_join {f : Nat → Bool} {d x : Nat} (h1 : allB f d (2 * x) = true)
    (h2 : allB f d (2 * x + 1) = true) : allB f (d + 1) x = true := by
  simp [allB, h1, h2]

end

end CertiFlat
