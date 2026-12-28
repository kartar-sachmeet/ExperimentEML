import FlatCert

/-! # Native gate evaluation and packed comparison

`symOuts` interprets a netlist without forcing wire values. With free inputs it unfolds to one shared
term built from `Nat.land` and `Nat.xor`; `mk_dag` writes that term down and the kernel confirms the
two agree. Evaluating it costs the kernel two GMP calls per gate, since `whnf` caches shared subterms.

The packed comparison puts lane `x` in bits `64 x .. 64 x + 63` of one `Nat`. -/

namespace CertiFlat
open VerifiedMathHW

noncomputable section

/-! ### Netlist as a shared term -/

def runS (d ones : Nat) (as : List Gate) : Tr → Tr :=
  List.rec (fun t => t) (fun g _ ih t => F (Nat.div g.1 2) fun i =>
    TF (setR d t i (Nat.land (litR d ones t g.2.1) (litR d ones t g.2.2))) ih) as

theorem runS_eq (d ones as) : ∀ t, runS d ones as t = runR d ones as t := by
  induction as with
  | nil => intro t; rfl
  | cons g r ih =>
    intro t
    show F (Nat.div g.1 2) (fun i => TF (setR d t i (Nat.land (litR d ones t g.2.1) (litR d ones t g.2.2)))
      (runS d ones r)) = F (Nat.land (litR d ones t g.2.1) (litR d ones t g.2.2)) (fun v =>
      F (Nat.div g.1 2) fun i => TF (setR d t i v) (runR d ones r))
    simp only [F_eq, TF_eq, ih]

def initS (d : Nat) (I : Nat → Nat) (n : Nat) : Tr :=
  Nat.rec (setR d .e 0 0) (fun j ih => TF ih fun t => setR d t (Nat.succ j) (I j)) n

theorem initS_eq (d k ones hi n) : initS d (inp k ones hi) n = initR d k ones hi n := by
  induction n with
  | zero => rfl
  | succ n ih =>
    show TF (initS d (inp k ones hi) n) (fun t => setR d t (Nat.succ n) (inp k ones hi n)) =
      TF (initR d k ones hi n) (fun t => F (inp k ones hi n) fun v => setR d t (Nat.succ n) v)
    simp only [TF_eq, F_eq, ih]

def symOuts (n : Net) (I : Nat → Nat) (ones : Nat) : List Nat :=
  TF (runS n.d ones (unpack n.packed (2 * (n.ni + 1))) (initS n.d I n.ni)) fun t =>
    n.outs.map (litR n.d ones t)

abbrev Dag := (Nat → Nat) → Nat → List Nat

/-- Output truth tables for the inputs `hi * 2^k + lo`. -/
def dagTts (g : Dag) (k hi : Nat) : List Nat :=
  g (inp k (Nat.sub (Nat.pow 2 (Nat.pow 2 k)) 1) hi) (Nat.sub (Nat.pow 2 (Nat.pow 2 k)) 1)

theorem dagTts_eq {n : Net} {g : Dag} (h : ∀ I o, g I o = symOuts n I o) (k hi) :
    dagTts g k hi = tts n k hi := by
  simp only [dagTts, h, symOuts, tts, F_eq, TF_eq, runS_eq, initS_eq]

/-! ### 64-bit lanes -/

def dg (x N : Nat) : Nat := Nat.mod (Nat.shiftRight N (Nat.mul 64 x)) 18446744073709551616

theorem dg_def (x N) : dg x N = N / 2 ^ (64 * x) % 2 ^ 64 := by
  show (N >>> (64 * x)) % 18446744073709551616 = _
  rw [Nat.shiftRight_eq_div_pow, two64]

theorem dg_testBit (x N k) : (dg x N).testBit k = (decide (k < 64) && N.testBit (64 * x + k)) := by
  show ((N >>> (64 * x)) % 18446744073709551616).testBit k = _
  rw [two64, Nat.testBit_mod_two_pow, Nat.testBit_shiftRight]

theorem dg_succ (x N) : dg (x + 1) N = dg x (N / 2 ^ 64) := by
  rw [dg_def, dg_def, Nat.div_div_eq_div_mul, ← pow_add]; congr 3; ring

theorem dg_zero (N) : dg 0 N = N % 2 ^ 64 := by simp [dg_def]

theorem dg_add (x : Nat) : ∀ a b, (∀ i ≤ x, dg i a + dg i b < 2 ^ 64) → dg x (a + b) = dg x a + dg x b := by
  induction x with
  | zero => intro a b h; have := h 0 le_rfl; simp only [dg_zero] at *; omega
  | succ x ih =>
    intro a b h
    have h0 := h 0 (by omega)
    simp only [dg_zero] at h0
    have e : (a + b) / 2 ^ 64 = a / 2 ^ 64 + b / 2 ^ 64 := by omega
    rw [dg_succ, dg_succ, dg_succ, e]
    exact ih _ _ fun i hi => by have := h (i + 1) (by omega); rwa [dg_succ, dg_succ] at this

/-! ### Periodic patterns -/

/-- `2^c` copies of `P` at period `e`. -/
def rp (P e c : Nat) : Nat :=
  Nat.rec P (fun c z => Nat.lor z (Nat.shiftLeft z (Nat.mul e (Nat.pow 2 c)))) c

theorem rp_testBit (P e : Nat) (hP : P < 2 ^ e) (c : Nat) : ∀ p,
    (rp P e c).testBit p = (decide (p < e * 2 ^ c) && P.testBit (p % e)) := by
  induction c with
  | zero =>
    intro p
    show P.testBit p = _
    by_cases h : p < e
    · simp [h, Nat.mod_eq_of_lt h]
    · simp only [pow_zero, mul_one, h, decide_false, Bool.false_and]
      exact testBit_false_of_lt (hP.trans_le (Nat.pow_le_pow_right (by norm_num) (by omega)))
  | succ c ih =>
    intro p
    show ((rp P e c) ||| (rp P e c <<< (e * 2 ^ c))).testBit p = _
    rw [Nat.testBit_or, Nat.testBit_shiftLeft, ih, ih]
    have e2 : e * 2 ^ (c + 1) = e * 2 ^ c + e * 2 ^ c := by ring
    rw [e2]
    by_cases h : p < e * 2 ^ c
    · have h1 : ¬ (e * 2 ^ c ≤ p) := by omega
      have h2 : p < e * 2 ^ c + e * 2 ^ c := by omega
      simp [h, h1, h2]
    · have h1 : e * 2 ^ c ≤ p := by omega
      have h3 : (p - e * 2 ^ c) % e = p % e := by
        conv_rhs => rw [← Nat.sub_add_cancel h1, Nat.add_mul_mod_self_left]
      simp only [h, h1, h3, decide_false, Bool.false_and, Bool.false_or, decide_true, Bool.true_and]
      congr 1
      simp only [decide_eq_decide]; omega

theorem dg_rp (P c x : Nat) (hP : P < 2 ^ 64) (hx : x < 2 ^ c) : dg x (rp P 64 c) = P := by
  apply Nat.eq_of_testBit_eq
  intro k
  rw [dg_testBit, rp_testBit P 64 hP]
  by_cases hk : k < 64
  · have h1 : 64 * x + k < 64 * 2 ^ c := by omega
    have h2 : (64 * x + k) % 64 = k := by omega
    simp [hk, h1, h2]
  · simp only [hk, decide_false, Bool.false_and]
    exact (testBit_false_of_lt (hP.trans_le (Nat.pow_le_pow_right (by norm_num) (by omega)))).symm

/-! ### Packed comparison -/

def H (m : Nat) : Nat := rp 9223372036854775808 64 m

/-- Lane-wise `R ≤ S`: the difference and `R` leave the top bit of each lane clear, so no borrow or
carry crosses a lane boundary. -/
def leP (m R S : Nat) : Bool :=
  Nat.ble R S && (Nat.beq (Nat.land (Nat.sub S R) (H m)) 0 && Nat.beq (Nat.land R (H m)) 0)

theorem dg_lt_of_H (m N : Nat) (h : Nat.land N (H m) = 0) (x : Nat) (hx : x < 2 ^ m) :
    dg x N < 2 ^ 63 := by
  have h1 : (N &&& H m).testBit (64 * x + 63) = false := by
    show (Nat.land N (H m)).testBit _ = false
    rw [h]; simp
  have h2 : (H m).testBit (64 * x + 63) = true := by
    have := dg_testBit x (H m) 63
    rw [H, dg_rp _ m x (by norm_num) hx] at this
    have e : (9223372036854775808 : Nat).testBit 63 = true := by decide
    rw [e] at this
    simpa using this.symm
  rw [Nat.testBit_and, h2, Bool.and_true] at h1
  have h3 : (dg x N).testBit 63 = false := by rw [dg_testBit, h1, Bool.and_false]
  have h4 : dg x N < 2 ^ 64 := by rw [dg_def]; exact Nat.mod_lt _ (by positivity)
  by_contra hc
  have : (dg x N).testBit 63 = true := by
    rw [Nat.testBit_to_div_mod, decide_eq_true_eq]
    omega
  rw [h3] at this; exact absurd this (by simp)

theorem leP_sound {m R S : Nat} (h : leP m R S = true) (x : Nat) (hx : x < 2 ^ m) :
    dg x R ≤ dg x S ∧ dg x R < 2 ^ 63 := by
  simp only [leP, Bool.and_eq_true, Nat.ble_eq, Nat.beq_eq] at h
  obtain ⟨h1, h2, h3⟩ := h
  have e : S = Nat.sub S R + R := (Nat.sub_add_cancel h1).symm
  have hd := fun i (hi : i < 2 ^ m) => dg_lt_of_H m _ h2 i hi
  have hr := fun i (hi : i < 2 ^ m) => dg_lt_of_H m _ h3 i hi
  refine ⟨?_, hr x hx⟩
  rw [e, dg_add x _ _ fun i hi => by have := hd i (by omega); have := hr i (by omega); omega]
  omega

/-! ### Spreading a truth table to stride 64 -/

/-- Split every `2^(j+1)`-bit block in two, moving the upper half to its own slot. -/
def stp (M j z : Nat) : Nat :=
  Nat.lor (Nat.land z (rp (Nat.sub (Nat.pow 2 (Nat.pow 2 j)) 1) (Nat.mul 128 (Nat.pow 2 j)) (Nat.sub M (Nat.succ j))))
    (Nat.shiftLeft (Nat.xor z (Nat.land z
      (rp (Nat.sub (Nat.pow 2 (Nat.pow 2 j)) 1) (Nat.mul 128 (Nat.pow 2 j)) (Nat.sub M (Nat.succ j)))))
      (Nat.mul 63 (Nat.pow 2 j)))

def spr (M j : Nat) : Nat → Nat := Nat.rec (fun z => z) (fun j ih z => ih (stp M j z)) j

/-- Bit `r` of block `b` (of `K` bits) of `t` sits at `64 K b + r`. -/
def Blk (M K : Nat) (t z : Nat) : Prop := ∀ p, z.testBit p =
  (decide (p < 64 * 2 ^ M) && (decide (p % (64 * K) < K) && t.testBit (p / (64 * K) * K + p % (64 * K))))

theorem stp_blk (M j t z : Nat) (hj : j < M) (h : Blk M (2 * 2 ^ j) t z) : Blk M (2 ^ j) t (stp M j z) := by
  intro p
  have hK : 0 < 2 ^ j := by positivity
  have hone : 2 ^ 2 ^ j - 1 < 2 ^ (128 * 2 ^ j) := by
    have : 2 ^ 2 ^ j ≤ 2 ^ (128 * 2 ^ j) := Nat.pow_le_pow_right (by norm_num) (by omega)
    have : 0 < 2 ^ 2 ^ j := by positivity
    omega
  have hper : 128 * 2 ^ j * 2 ^ (M - (j + 1)) = 64 * 2 ^ M := by
    have : 2 ^ M = 2 ^ (j + 1) * 2 ^ (M - (j + 1)) := by rw [← pow_add]; congr 1; omega
    rw [this, pow_succ]; ring
  have mk : ∀ q, (rp (2 ^ 2 ^ j - 1) (128 * 2 ^ j) (M - (j + 1))).testBit q =
      (decide (q < 64 * 2 ^ M) && decide (q % (128 * 2 ^ j) < 2 ^ j)) := by
    intro q
    rw [rp_testBit _ _ hone, hper, Nat.testBit_two_pow_sub_one]
  show ((z &&& rp (2 ^ 2 ^ j - 1) (128 * 2 ^ j) (M - (j + 1))) |||
    ((z ^^^ (z &&& rp (2 ^ 2 ^ j - 1) (128 * 2 ^ j) (M - (j + 1)))) <<< (63 * 2 ^ j))).testBit p = _
  simp only [Nat.testBit_or, Nat.testBit_shiftLeft, Nat.testBit_xor, Nat.testBit_and, mk, h _]
  have hdvd : ∃ c, 64 * 2 ^ M = 128 * 2 ^ j * c := ⟨_, hper.symm⟩
  generalize 2 ^ j = K at *
  generalize 64 * 2 ^ M = N at *
  rw [show 64 * (2 * K) = 128 * K by ring]
  -- `p = 128 K b + o`
  obtain ⟨b, o, ho, rfl⟩ : ∃ b o, o < 128 * K ∧ p = 128 * K * b + o :=
    ⟨p / (128 * K), p % (128 * K), Nat.mod_lt _ (by omega), (Nat.div_add_mod _ _).symm⟩
  have dm : ∀ b o, o < 128 * K → (128 * K * b + o) % (128 * K) = o ∧ (128 * K * b + o) / (128 * K) = b := by
    intro b o ho
    exact ⟨by rw [Nat.mul_add_mod, Nat.mod_eq_of_lt ho],
      by rw [Nat.mul_add_div (by omega), Nat.div_eq_of_lt ho, Nat.add_zero]⟩
  have dm' : ∀ b o, o < 64 * K → (64 * K * b + o) % (64 * K) = o ∧ (64 * K * b + o) / (64 * K) = b := by
    intro b o ho
    exact ⟨by rw [Nat.mul_add_mod, Nat.mod_eq_of_lt ho],
      by rw [Nat.mul_add_div (by omega), Nat.div_eq_of_lt ho, Nat.add_zero]⟩
  rw [(dm b o ho).1, (dm b o ho).2]
  by_cases hlow : o < 64 * K
  · -- lower slot
    have e1 : 128 * K * b + o = 64 * K * (2 * b) + o := by ring
    have r1 : (128 * K * b + o) % (64 * K) = o := by rw [e1]; exact (dm' _ _ hlow).1
    have r2 : (128 * K * b + o) / (64 * K) = 2 * b := by rw [e1]; exact (dm' _ _ hlow).2
    rw [r1, r2]
    have second : (decide (128 * K * b + o ≥ 63 * K) &&
        ((decide (128 * K * b + o - 63 * K < N) && (decide ((128 * K * b + o - 63 * K) % (128 * K) < 2 * K) &&
          t.testBit ((128 * K * b + o - 63 * K) / (128 * K) * (2 * K) + (128 * K * b + o - 63 * K) % (128 * K)))) ^^
        ((decide (128 * K * b + o - 63 * K < N) && (decide ((128 * K * b + o - 63 * K) % (128 * K) < 2 * K) &&
          t.testBit ((128 * K * b + o - 63 * K) / (128 * K) * (2 * K) + (128 * K * b + o - 63 * K) % (128 * K)))) &&
          (decide (128 * K * b + o - 63 * K < N) && decide ((128 * K * b + o - 63 * K) % (128 * K) < K))))) = false := by
      by_cases hs : 128 * K * b + o ≥ 63 * K
      · by_cases ho2 : 63 * K ≤ o
        · have e2 : 128 * K * b + o - 63 * K = 128 * K * b + (o - 63 * K) := by omega
          have q := (dm b (o - 63 * K) (by omega)).1
          have hlt : o - 63 * K < K := by omega
          rw [e2, q]
          simp only [hlt, decide_true, Bool.and_true]
          cases (decide (128 * K * b + (o - 63 * K) < N)) <;> simp
        · obtain ⟨b', rfl⟩ : ∃ b', b = b' + 1 := by
            cases b with
            | zero => omega
            | succ b' => exact ⟨b', rfl⟩
          have e2 : 128 * K * (b' + 1) + o - 63 * K = 128 * K * b' + (65 * K + o) := by
            rw [Nat.mul_add]; omega
          have q := (dm b' (65 * K + o) (by omega)).1
          have hlt : ¬ (65 * K + o < 2 * K) := by omega
          rw [e2, q]
          simp [hlt]
      · simp [hs]
    rw [second, Bool.or_false]
    by_cases hoK : o < K
    · have h2 : o < 2 * K := by omega
      have e3 : b * (2 * K) + o = 2 * b * K + o := by ring
      simp only [hoK, h2, decide_true, Bool.true_and, Bool.and_true, e3]
      cases decide (128 * K * b + o < N) <;> simp
    · simp [hoK]
  · -- upper slot
    obtain ⟨r, hr, rfl⟩ : ∃ r, r < 64 * K ∧ o = 64 * K + r := ⟨o - 64 * K, by omega, by omega⟩
    have e1 : 128 * K * b + (64 * K + r) = 64 * K * (2 * b + 1) + r := by ring
    have r1 : (128 * K * b + (64 * K + r)) % (64 * K) = r := by rw [e1]; exact (dm' _ _ hr).1
    have r2 : (128 * K * b + (64 * K + r)) / (64 * K) = 2 * b + 1 := by rw [e1]; exact (dm' _ _ hr).2
    rw [r1, r2]
    have hs : 128 * K * b + (64 * K + r) ≥ 63 * K := by omega
    have e2 : 128 * K * b + (64 * K + r) - 63 * K = 128 * K * b + (K + r) := by omega
    have q := dm b (K + r) (by omega)
    have n1 : ¬ (64 * K + r < 2 * K) := by omega
    have n2 : ¬ (K + r < K) := by omega
    rw [e2, q.1, q.2]
    simp only [n1, n2, hs, decide_false, decide_true, Bool.false_and, Bool.and_false, Bool.false_or, Bool.true_and,
      Bool.bne_false]
    by_cases hrK : r < K
    · have h2 : K + r < 2 * K := by omega
      have e3 : b * (2 * K) + (K + r) = (2 * b + 1) * K + r := by ring
      have hNN : (128 * K * b + (K + r) < N) ↔ (128 * K * b + (64 * K + r) < N) := by
        obtain ⟨c, rfl⟩ := hdvd
        constructor
        · intro hh
          have : b < c := by
            by_contra hcb
            have := Nat.mul_le_mul_left (128 * K) (Nat.le_of_not_lt hcb)
            omega
          have := Nat.mul_le_mul_left (128 * K) (Nat.succ_le_of_lt this)
          rw [Nat.mul_succ] at this
          omega
        · intro hh; omega
      simp only [hrK, h2, decide_true, Bool.true_and, e3, hNN]
    · have h2 : ¬ (K + r < 2 * K) := by omega
      simp [hrK, h2]

theorem spr_blk (M t : Nat) : ∀ j z, j ≤ M → Blk M (2 ^ j) t z → Blk M 1 t (spr M j z) := by
  intro j
  induction j with
  | zero => intro z _ h; exact h
  | succ j ih =>
    intro z hj h
    exact ih _ (by omega) (stp_blk M j t z hj (by rwa [pow_succ, Nat.mul_comm] at h))

theorem spr_testBit (M t x k : Nat) (hx : x < 2 ^ M) (hk : k < 64) :
    (spr M M (Nat.mod t (Nat.pow 2 (Nat.pow 2 M)))).testBit (64 * x + k) = (decide (k = 0) && t.testBit x) := by
  have h0 : Blk M (2 ^ M) (t % 2 ^ 2 ^ M) (t % 2 ^ 2 ^ M) := by
    intro p
    have hM : 0 < 2 ^ M := by positivity
    by_cases hp : p < 2 ^ M
    · have a1 : p < 64 * 2 ^ M := by omega
      simp [a1, Nat.mod_eq_of_lt a1, Nat.div_eq_of_lt a1, hp]
    · have : (t % 2 ^ 2 ^ M).testBit p = false := by simp [Nat.testBit_mod_two_pow, hp]
      rw [this]
      by_cases a1 : p < 64 * 2 ^ M
      · simp [Nat.mod_eq_of_lt a1, hp]
      · simp [a1]
  have h := spr_blk M _ M _ le_rfl h0 (64 * x + k)
  show (spr M M (t % 2 ^ 2 ^ M)).testBit (64 * x + k) = _
  rw [h]
  have a1 : 64 * x + k < 64 * 2 ^ M := by omega
  have a2 : (64 * x + k) % 64 = k := by omega
  have a3 : (64 * x + k) / 64 = x := by omega
  simp only [mul_one, a1, a2, a3, decide_true, Bool.true_and]
  by_cases h0 : k = 0
  · subst h0; simp [Nat.testBit_mod_two_pow, hx]
  · have : ¬ k < 1 := by omega
    simp [h0, this]

/-! ### All output words at once -/

def planes (M : Nat) (ts : List Nat) : Nat :=
  List.rec 0 (fun t _ ih => Nat.lor (spr M M (Nat.mod t (Nat.pow 2 (Nat.pow 2 M)))) (Nat.shiftLeft ih 1)) ts

theorem planes_testBit (M : Nat) (ts : List Nat) : ts.length ≤ 64 → ∀ x < 2 ^ M, ∀ k < 64,
    (planes M ts).testBit (64 * x + k) = (ts.map (·.testBit x)).getD k false := by
  induction ts with
  | nil => intro _ x _ k _; simp [planes]
  | cons t ts ih =>
    intro hl x hx k hk
    simp only [List.length_cons] at hl
    show ((spr M M (Nat.mod t (Nat.pow 2 (Nat.pow 2 M)))) ||| ((planes M ts) <<< 1)).testBit _ = _
    rw [Nat.testBit_or, spr_testBit M t x k hx hk, Nat.testBit_shiftLeft]
    cases k with
    | zero =>
      have : (decide (64 * x + 0 ≥ 1) && (planes M ts).testBit (64 * x + 0 - 1)) = false := by
        cases x with
        | zero => simp
        | succ x =>
          have e : 64 * (x + 1) + 0 - 1 = 64 * x + 63 := by omega
          rw [e, ih (by omega) x (by omega) 63 (by omega)]
          have : (ts.map (·.testBit x)).getD 63 false = false := by
            simp only [List.getD]
            rw [List.getElem?_eq_none (by simp; omega)]; rfl
          rw [this, Bool.and_false]
      rw [this]; simp
    | succ k =>
      have e : 64 * x + (k + 1) - 1 = 64 * x + k := by omega
      have g : 64 * x + (k + 1) ≥ 1 := by omega
      rw [e, ih (by omega) x hx k (by omega)]
      simp [g]

/-- Lane `x` of `planes << T` is the output word times `2^T`. -/
theorem planes_dg (M T : Nat) (ts : List Nat) (hl : ts.length + T ≤ 64) (x : Nat) (hx : x < 2 ^ M) :
    dg x (Nat.shiftLeft (planes M ts) T) = wordAt ts x * 2 ^ T := by
  apply Nat.eq_of_testBit_eq
  intro j
  rw [dg_testBit, wordAt_eq_word, Nat.mul_comm (word _), Nat.testBit_two_pow_mul, word_testBit]
  show (decide (j < 64) && ((planes M ts) <<< T).testBit (64 * x + j)) = _
  rw [Nat.testBit_shiftLeft]
  have none : ∀ (y k : Nat), ts.length ≤ k → (ts.map (·.testBit y)).getD k false = false := by
    intro y k hk
    simp only [List.getD]
    rw [List.getElem?_eq_none (by simpa using hk)]; rfl
  by_cases hT : T ≤ j
  · by_cases hj : j < 64
    · have e : 64 * x + j - T = 64 * x + (j - T) := by omega
      have g : 64 * x + j ≥ T := by omega
      rw [e, planes_testBit M ts (by omega) x hx (j - T) (by omega)]
      simp [hj, g, hT]
    · rw [none x (j - T) (by omega)]; simp [hj]
  · have h2 : ¬ (T ≤ j) := hT
    simp only [h2, decide_false, Bool.false_and]
    by_cases hg : 64 * x + j ≥ T
    · obtain ⟨x', rfl⟩ : ∃ x', x = x' + 1 := by
        cases x with
        | zero => omega
        | succ x' => exact ⟨x', rfl⟩
      have e : 64 * (x' + 1) + j - T = 64 * x' + (64 + j - T) := by omega
      rw [e, planes_testBit M ts (by omega) x' (by omega) _ (by omega), none _ _ (by omega)]
      simp
    · simp [hg]

/-! ### Packed table products -/

open Finset in
def pk (s : Nat) (f : Nat → Nat) (n : Nat) : Nat := ∑ x ∈ range n, f x * 2 ^ (s * x)

theorem pk_succ' (f n) : pk 64 f (n + 1) = 2 ^ 64 * pk 64 (fun x => f (x + 1)) n + f 0 := by
  have h : ∀ x ∈ Finset.range n, f (x + 1) * 2 ^ (64 * (x + 1)) = 2 ^ 64 * (f (x + 1) * 2 ^ (64 * x)) := by
    intro x _
    rw [Nat.mul_add, pow_add, Nat.mul_one, Nat.mul_comm (2 ^ (64 * x)), Nat.mul_left_comm]
  unfold pk
  rw [Finset.sum_range_succ', Finset.sum_congr rfl h, ← Finset.mul_sum, Nat.mul_zero, pow_zero, Nat.mul_one]

theorem dg_pk (n : Nat) : ∀ f, (∀ x < n, f x < 2 ^ 64) → ∀ x < n, dg x (pk 64 f n) = f x := by
  induction n with
  | zero => intro _ _ x hx; omega
  | succ n ih =>
    intro f hf x hx
    have h0 := hf 0 (by omega)
    rw [pk_succ']
    cases x with
    | zero => rw [dg_zero, Nat.mul_add_mod, Nat.mod_eq_of_lt h0]
    | succ x =>
      rw [dg_succ, Nat.mul_add_div (by positivity), Nat.div_eq_of_lt h0, Nat.add_zero]
      exact ih _ (fun y hy => hf (y + 1) (by omega)) x (by omega)

theorem pk_dg (n : Nat) : ∀ N, N < 2 ^ (64 * n) → pk 64 (fun x => dg x N) n = N := by
  induction n with
  | zero => intro N h; simp at h; simp [pk, h]
  | succ n ih =>
    intro N h
    have h1 : N / 2 ^ 64 < 2 ^ (64 * n) := by
      rw [Nat.div_lt_iff_lt_mul (by positivity), ← pow_add]; exact h
    rw [pk_succ']
    simp only [dg_succ, dg_zero, ih _ h1]
    generalize 2 ^ 64 = W
    exact Nat.div_add_mod N W

theorem pk_mul (A B : Nat → Nat) (b : Nat) (hb : 0 < b) (a : Nat) :
    pk (64 * b) A a * pk 64 B b = pk 64 (fun x => A (x / b) * B (x % b)) (a * b) := by
  induction a with
  | zero => simp [pk]
  | succ a ih =>
    have e : pk (64 * b) A (a + 1) = pk (64 * b) A a + A a * 2 ^ (64 * b * a) := Finset.sum_range_succ _ _
    rw [e, Nat.add_mul, ih, show (a + 1) * b = a * b + b from Nat.succ_mul a b]
    show _ = ∑ x ∈ Finset.range (a * b + b), A (x / b) * B (x % b) * 2 ^ (64 * x)
    rw [Finset.sum_range_add]
    unfold pk
    rw [Finset.mul_sum]
    congr 1
    refine Finset.sum_congr rfl fun l hl => ?_
    have hl := Finset.mem_range.1 hl
    have e1 : (a * b + l) / b = a := by
      rw [Nat.mul_comm, Nat.mul_add_div hb, Nat.div_eq_of_lt hl, Nat.add_zero]
    have e2 : (a * b + l) % b = l := by rw [Nat.mul_comm, Nat.mul_add_mod, Nat.mod_eq_of_lt hl]
    rw [e1, e2, Nat.mul_add, pow_add, show 64 * (a * b) = 64 * b * a by ring]; ring

/-- `∑ j < n, dg (base + j) A * 2^(s j)`. -/
def hiPart (A s base n : Nat) : Nat :=
  Nat.rec 0 (fun j ih => Nat.add ih (Nat.shiftLeft (dg (Nat.add base j) A) (Nat.mul s j))) n

theorem hiPart_eq (A s base n) : hiPart A s base n = pk s (fun j => dg (base + j) A) n := by
  induction n with
  | zero => rfl
  | succ n ih =>
    rw [pk, Finset.sum_range_succ, ← pk, ← ih]
    show hiPart A s base n + (dg (base + n) A <<< (s * n)) = _
    rw [Nat.shiftLeft_eq]

/-! ### Two-table product check on one chunk
Chunk `hi` has `2^(a+l)` lanes. Lane `x` must satisfy
`|word x * 2^T - A[hi 2^a + x / 2^l] * B[x % 2^l]| ≤ E`. -/

def prodChunk (g : Dag) (no T E A B a l hi : Nat) : Bool :=
  Nat.beq (dagTts g (Nat.add a l) hi).length no &&
  (leP (Nat.add a l) (Nat.shiftLeft (planes (Nat.add a l) (dagTts g (Nat.add a l) hi)) T)
    (Nat.add (Nat.mul (hiPart A (Nat.mul 64 (Nat.pow 2 l)) (Nat.mul hi (Nat.pow 2 a)) (Nat.pow 2 a)) B) (rp E 64 (Nat.add a l))) &&
   leP (Nat.add a l) (Nat.mul (hiPart A (Nat.mul 64 (Nat.pow 2 l)) (Nat.mul hi (Nat.pow 2 a)) (Nat.pow 2 a)) B)
    (Nat.add (Nat.shiftLeft (planes (Nat.add a l) (dagTts g (Nat.add a l) hi)) T) (rp E 64 (Nat.add a l))))

theorem prodChunk_sound {n : Net} (hw : n.WF) {g : Dag} (hg : ∀ I o, g I o = symOuts n I o)
    {no T E A B a l hi : Nat} (hT : no + T ≤ 64) (hE : E < 2 ^ 62) (hB : B < 2 ^ (64 * 2 ^ l))
    (hAs : ∀ i < 2 ^ a, dg (hi * 2 ^ a + i) A ≤ 2 ^ 30) (hBs : ∀ i < 2 ^ l, dg i B ≤ 2 ^ 30)
    (h : prodChunk g no T E A B a l hi = true) (x : Nat) (hx : x < 2 ^ (a + l)) :
    n.aig.eval (hi * 2 ^ (a + l) + x) * 2 ^ T ≤ dg (hi * 2 ^ a + x / 2 ^ l) A * dg (x % 2 ^ l) B + E ∧
    dg (hi * 2 ^ a + x / 2 ^ l) A * dg (x % 2 ^ l) B ≤ n.aig.eval (hi * 2 ^ (a + l) + x) * 2 ^ T + E := by
  simp only [prodChunk, Bool.and_eq_true, Nat.beq_eq] at h
  obtain ⟨hlen, h1, h2⟩ := h
  have hadd : Nat.add a l = a + l := rfl
  rw [hadd] at hlen h1 h2
  have hl0 : 0 < 2 ^ l := by positivity
  have hy : ∀ x < 2 ^ (a + l), dg x (Nat.shiftLeft (planes (a + l) (dagTts g (a + l) hi)) T) =
      n.aig.eval (hi * 2 ^ (a + l) + x) * 2 ^ T := fun x hx => by
    rw [planes_dg _ _ _ (by omega) x hx, dagTts_eq hg, tts_sound n hw _ _ _ hx]
  have ediv : ∀ x < 2 ^ (a + l), x / 2 ^ l < 2 ^ a := fun x hx => by
    rw [Nat.div_lt_iff_lt_mul hl0, ← pow_add]; exact hx
  have hb : ∀ x < 2 ^ (a + l), dg (hi * 2 ^ a + x / 2 ^ l) A * dg (x % 2 ^ l) B ≤ 2 ^ 60 := fun x hx =>
    (Nat.mul_le_mul (hAs _ (ediv x hx)) (hBs _ (Nat.mod_lt _ hl0))).trans (by norm_num)
  have hq : ∀ x < 2 ^ (a + l),
      dg x (Nat.mul (hiPart A (Nat.mul 64 (Nat.pow 2 l)) (Nat.mul hi (Nat.pow 2 a)) (Nat.pow 2 a)) B) =
        dg (hi * 2 ^ a + x / 2 ^ l) A * dg (x % 2 ^ l) B := fun x hx => by
    show dg x (hiPart A (64 * 2 ^ l) (hi * 2 ^ a) (2 ^ a) * B) = _
    rw [hiPart_eq, ← pk_dg (2 ^ l) B hB, pk_mul _ _ _ hl0, pk_dg (2 ^ l) B hB, ← pow_add,
      dg_pk _ _ (fun y hy => by have := hb y hy; omega) x hx]
  have he : ∀ x < 2 ^ (a + l), dg x (rp E 64 (a + l)) = E := fun x hx => dg_rp E _ x (by omega) hx
  have r1 := fun i hi => (leP_sound h1 i hi).2
  have p1 := (leP_sound h1 x hx).1
  have p2 := (leP_sound h2 x hx).1
  change dg x _ ≤ dg x (Nat.mul _ _ + rp E 64 (a + l)) at p1
  change dg x _ ≤ dg x (Nat.shiftLeft _ _ + rp E 64 (a + l)) at p2
  rw [dg_add x _ _ (fun i hi => by rw [hq i (by omega), he i (by omega)]; have := hb i (by omega); omega),
    hq x hx, he x hx, hy x hx] at p1
  rw [dg_add x _ _ (fun i hi => by have := r1 i (by omega); change dg i (Nat.shiftLeft _ _) < _ at this; rw [he i (by omega)]; omega),
    hq x hx, he x hx, hy x hx] at p2
  exact ⟨p1, p2⟩

/-! ### Lane-by-lane check on the shared term, for specifications that are not table products -/

def laneChunk (g : Dag) (no j : Nat) (p1 p2 : Nat → Nat) (P : Nat → Nat → Nat → Nat → Bool) (hi : Nat) : Bool :=
  B (Nat.ble no 62) (forceL (dagTts g (Nat.add j 6) hi) fun ts => B (Nat.beq ts.length no)
    (F (mask no) fun M => descend (window M p1 p2 P) j ts hi) false) false

theorem laneChunk_sound {n : Net} (hw : n.WF) {g : Dag} (hg : ∀ I o, g I o = symOuts n I o)
    (no j : Nat) (p1 p2 P) (hi : Nat) (h : laneChunk g no j p1 p2 P hi = true) (lo : Nat) (hlo : lo < 2 ^ (j + 6)) :
    Holds p1 p2 P (hi * 2 ^ (j + 6) + lo) (n.aig.eval (hi * 2 ^ (j + 6) + lo)) := by
  simp only [laneChunk, B_eq, F_eq, forceL_eq, Bool.cond_false_right, Bool.and_eq_true, Nat.ble_eq, Nat.beq_eq] at h
  obtain ⟨h1, h2, h3⟩ := h
  have := descend_sound (Q := Holds p1 p2 P) _ no
    (fun ts w hl hb => window_sound ts (by omega) w (by rw [hl]; exact hb)) j _ hi h2 h3 lo hlo
  change Holds p1 p2 P _ (wordAt (dagTts g (j + 6) hi) lo) at this
  rwa [dagTts_eq hg, tts_sound n hw (j + 6) hi lo hlo] at this

end

/-! ### Generators (untrusted: the kernel re-checks everything they add) -/

open Lean Elab Command Meta

/-- `mk_dag dag net "FILE"`: define `dag` as the shared term of the netlist file and add
`dag_eq : ∀ I o, dag I o = symOuts net I o`, checked by kernel reduction. -/
elab "mk_dag " nm:ident net:ident file:str : command => do
  let ctx ← readThe Command.Context
  let dir := (System.FilePath.mk ctx.fileName).parent.getD "."
  let txt ← IO.FS.readFile (dir / file.getString)
  let lines := (txt.splitOn "\n").toArray
  let nums (s : String) : Array Nat := (s.splitOn " ").toArray.filterMap String.toNat?
  let hdr := nums (lines[0]!.drop 4)
  let (ni, no, na) := (hdr[1]!, hdr[3]!, hdr[4]!)
  let nat := mkConst ``Nat
  let mut w : Array Expr := #[mkRawNatLit 0]
  for j in [0:ni] do w := w.push (mkApp (.bvar 1) (mkRawNatLit j))
  let lit (w : Array Expr) (l : Nat) : Expr :=
    if l % 2 == 0 then w[l / 2]! else mkApp2 (mkConst ``Nat.xor) w[l / 2]! (.bvar 0)
  -- share negated literals as well
  let mut neg : Std.HashMap Nat Expr := {}
  for i in [0:na] do
    let g := nums lines[1 + ni + no + i]!
    let mut e : Array Expr := #[]
    for l in [g[1]!, g[2]!] do
      match neg[l]? with
      | some x => e := e.push x
      | none => let x := lit w l; neg := neg.insert l x; e := e.push x
    w := w.push (mkApp2 (mkConst ``Nat.land) e[0]! e[1]!)
  let mut body := mkApp (mkConst ``List.nil [0]) nat
  for i in (List.range no).reverse do
    let l := (nums lines[1 + ni + i]!)[0]!
    body := mkApp3 (mkConst ``List.cons [0]) nat ((neg[l]?).getD (lit w l)) body
  let fty := mkForall `j .default nat nat
  let ns ← getCurrNamespace
  let dn := ns ++ nm.getId
  liftCoreM <| addDecl <| .defnDecl {
    name := dn, levelParams := [], type := mkForall `I .default fty (mkForall `o .default nat (mkApp (mkConst ``List [0]) nat))
    value := mkLambda `I .default fty (mkLambda `o .default nat body), hints := .regular 1, safety := .safe }
  let lhs := mkApp2 (mkConst dn) (.bvar 1) (.bvar 0)
  let rhs := mkApp3 (mkConst ``symOuts) (mkConst (ns ++ net.getId)) (.bvar 1) (.bvar 0)
  let lty := mkApp (mkConst ``List [0]) nat
  liftCoreM <| addDecl <| .thmDecl {
    name := dn.appendAfter "_eq", levelParams := []
    type := mkForall `I .default fty (mkForall `o .default nat (mkApp3 (mkConst ``Eq [1]) lty lhs rhs))
    value := mkLambda `I .default fty (mkLambda `o .default nat (mkApp2 (mkConst ``Eq.refl [1]) lty lhs)) }

/-- Close `b = c` for closed Booleans by kernel evaluation, without asking the elaborator to evaluate. -/
elab "krfl" : tactic => Tactic.withMainContext do
  let g ← Tactic.getMainGoal
  let some (_, a, _) := (← instantiateMVars (← g.getType)).eq? | throwError "krfl: not an equality"
  g.assign (mkApp2 (mkConst ``Eq.refl [1]) (mkConst ``Bool) a)

end CertiFlat
