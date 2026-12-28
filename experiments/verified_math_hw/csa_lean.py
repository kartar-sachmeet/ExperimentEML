"""Lean 4.19.0 cone-spec and algebraic-proof emitters for `csa_arith.py` primitives,
matching `AigCore.lean` (`VerifiedMathHW`, `s : Nat → Bool`, `hs0 : s 0 = false`).

Generates O(N) zero-dsimp, `clear * -`-scoped Lean 4.19.0 proofs for:
  - 3-bit CSA Wallace trees (`csa_w`, `ha_w`, `csa_invbc_w`, `csa_invb_w`, `xor2_1`, `xor3_1`)
  - O(log W) Carry-Select + Group-Prefix Lookahead adders (`addw_cin0/1`, `addw_cout0/1`,
    `addw_dual`, `cla2/3/4_grp`, `selw`, `add1_c_nc`)
  - O(log W) Structural barrel shifter stages (`selw`)

Every emitted proof uses ONLY Lean's 3 standard axioms `[propext, Classical.choice, Quot.sound]`.
"""
from __future__ import annotations

from typing import Any


def lit_list_lean(lits: list[int]) -> str:
    return "[" + ", ".join(str(x) for x in lits) + "]"


def syms_to_lean_ascii(syms: list[str]) -> str:
    rows = [f"  [{', '.join(str(ord(ch)) for ch in s)}]" for s in syms]
    return "[\n" + ",\n".join(rows) + "\n]"


def emit_csa_spec_defs() -> list[str]:
    """Emit zero-bitwise, kernel-fast CSA/HA spec definitions (placed BEFORE cone defs)."""
    return [
        "def haSpec1 (a b : Nat) : Nat := (a + b) % 2 + 2 * ((a + b) / 2)",
        "def haSpec2 (a b : Nat) : Nat :=",
        "  let t0 := a % 2 + b % 2; let t1 := (a / 2) % 2 + (b / 2) % 2",
        "  (t0 % 2 + 2 * (t1 % 2)) + 4 * (t0 / 2 + 2 * (t1 / 2))",
        "def haSpec3 (a b : Nat) : Nat :=",
        "  let t0 := a % 2 + b % 2; let t1 := (a / 2) % 2 + (b / 2) % 2; let t2 := (a / 4) % 2 + (b / 4) % 2",
        "  (t0 % 2 + 2 * (t1 % 2) + 4 * (t2 % 2)) + 8 * (t0 / 2 + 2 * (t1 / 2) + 4 * (t2 / 2))",
        "def csaSpec1 (a b c : Nat) : Nat := (a + b + c) % 2 + 2 * ((a + b + c) / 2)",
        "def csaSpec2 (a b c : Nat) : Nat :=",
        "  let t0 := a % 2 + b % 2 + c % 2; let t1 := (a / 2) % 2 + (b / 2) % 2 + (c / 2) % 2",
        "  (t0 % 2 + 2 * (t1 % 2)) + 4 * (t0 / 2 + 2 * (t1 / 2))",
        "def csaSpec3 (a b c : Nat) : Nat :=",
        "  let t0 := a % 2 + b % 2 + c % 2; let t1 := (a / 2) % 2 + (b / 2) % 2 + (c / 2) % 2; let t2 := (a / 4) % 2 + (b / 4) % 2 + (c / 4) % 2",
        "  (t0 % 2 + 2 * (t1 % 2) + 4 * (t2 % 2)) + 8 * (t0 / 2 + 2 * (t1 / 2) + 4 * (t2 / 2))",
        "",
    ]


def emit_csa_lean_helpers() -> list[str]:
    """Emit small reusable Lean 4 lemmas matching `AigCore.lean` (`s : Nat → Bool`)."""
    return [
        "set_option linter.unusedVariables false",
        "private lemma word_lit_const0 (s : Nat → Bool) (hs0 : s 0 = false) : litB s 0 = false := by simp [litB, hs0]",
        "private lemma word_lit_const1 (s : Nat → Bool) (hs0 : s 0 = false) : litB s 1 = true := by simp [litB, hs0]",
        "private lemma word_singleton (b : Bool) : word [b] = bif b then 1 else 0 := by simp [word]",
        "private lemma bit_le_one (b : Bool) : (bif b then 1 else 0) ≤ 1 := by cases b <;> decide",
        "private lemma word_bit_div_mod (w : List Bool) (j : Nat) :",
        "    (word w / 2 ^ j) % 2 = (bif w.getD j false then 1 else 0) := by",
        "  have htb := word_testBit w j",
        "  rw [Nat.testBit_to_div_mod] at htb",
        "  rcases Nat.mod_two_eq_zero_or_one (word w / 2 ^ j) with h | h <;> rw [h] at htb ⊢",
        "  · have hf : w.getD j false = false := by simpa using htb.symm",
        "    rw [hf]; rfl",
        "  · have ht : w.getD j false = true := by simpa using htb.symm",
        "    rw [ht]; rfl",
        "private lemma word_map_append (s : Nat → Bool) (l1 l2 : List Nat) :",
        "    word ((l1 ++ l2).map (litB s)) = word (l1.map (litB s)) + 2 ^ l1.length * word (l2.map (litB s)) := by",
        "  rw [List.map_append, word_append, List.length_map]",
        "private lemma word_map_lt (s : Nat → Bool) (l : List Nat) :",
        "    word (l.map (litB s)) < 2 ^ l.length := by",
        "  rw [← List.length_map (litB s)]; exact word_lt _",
        "private lemma word_cons_zero (s : Nat → Bool) (hs0 : s 0 = false) (l : List Nat) :",
        "    word ((0 :: l).map (litB s)) = 2 * word (l.map (litB s)) := by",
        "  simp only [List.map_cons, word, word_lit_const0 s hs0, cond_false, Nat.zero_add]",
        "private lemma word_cons_one (s : Nat → Bool) (hs0 : s 0 = false) (l : List Nat) :",
        "    word ((1 :: l).map (litB s)) = 1 + 2 * word (l.map (litB s)) := by",
        "  simp only [List.map_cons, word, word_lit_const1 s hs0, cond_true]",
        "private lemma word_append_zeros (s : Nat → Bool) (hs0 : s 0 = false) (l zs : List Nat)",
        "    (hz : zs.all (· == 0) = true) :",
        "    word ((l ++ zs).map (litB s)) = word (l.map (litB s)) := by",
        "  rw [word_map_append]",
        "  have hzero : word (zs.map (litB s)) = 0 := by",
        "    induction zs with",
        "    | nil => rfl",
        "    | cons x xs ih =>",
        "      simp only [List.all_cons, Bool.and_eq_true, beq_iff_eq] at hz",
        "      rcases hz with ⟨rfl, hxs⟩",
        "      simp only [List.map_cons, word, word_lit_const0 s hs0, cond_false, ih hxs]",
        "  rw [hzero, Nat.mul_zero, Nat.add_zero]",
        "private lemma word_append_bit (s : Nat → Bool) (l : List Nat) (b : Nat) :",
        "    word ((l ++ [b]).map (litB s)) = word (l.map (litB s)) + 2 ^ l.length * (bif litB s b then 1 else 0) := by",
        "  rw [word_map_append]; simp only [List.map_singleton, word_singleton]",
        "private lemma dual_out_split (s : Nat → Bool) (s0 s1 : List Nat) (c0 c1 : Nat) :",
        "    word (((s0 ++ [c0]) ++ (s1 ++ [c1])).map (litB s)) =",
        "      (word (s0.map (litB s)) + 2 ^ s0.length * (bif litB s c0 then 1 else 0)) +",
        "      2 ^ (s0.length + 1) * (word (s1.map (litB s)) + 2 ^ s1.length * (bif litB s c1 then 1 else 0)) := by",
        "  rw [word_map_append, word_map_append, word_map_append]",
        "  simp only [List.length_append, List.length_singleton, List.map_singleton, word_singleton]",
        "private lemma mod_add_mul_of_lt {a b k : Nat} (ha : a < k) : (a + k * b) % k = a := by",
        "  rw [Nat.add_mul_mod_self_left, Nat.mod_eq_of_lt ha]",
        "private lemma div_add_mul_of_lt {a b k : Nat} (ha : a < k) : (a + k * b) / k = b := by",
        "  rw [Nat.add_mul_div_left _ _ (by omega : 0 < k), Nat.div_eq_of_lt ha, Nat.zero_add]",
        "private lemma unpack_pair {s c a b k : Nat} (hs : s < k) (ha : a < k) (h : s + k * c = a + k * b) : s = a ∧ c = b := by",
        "  have hm : (s + k * c) % k = (a + k * b) % k := congrArg (· % k) h",
        "  have hd : (s + k * c) / k = (a + k * b) / k := congrArg (· / k) h",
        "  rw [mod_add_mul_of_lt hs, mod_add_mul_of_lt ha] at hm",
        "  rw [div_add_mul_of_lt hs, div_add_mul_of_lt ha] at hd",
        "  exact ⟨hm, hd⟩",
        "private lemma dual_unpack {S0 C0 S1 C1 A B M : Nat}",
        "    (hS0 : S0 < M) (hC0 : C0 ≤ 1) (hA : A < M) (hB : B < M)",
        "    (heq : (S0 + M * C0) + (2 * M) * (S1 + M * C1) = (A + B) + (2 * M) * (A + B + 1)) :",
        "    (S0 + M * C0 = A + B) ∧ (S1 + M * C1 = A + B + 1) := by",
        "  have h1 : S0 + M * C0 < 2 * M := by rcases (by omega : C0 = 0 ∨ C0 = 1) with rfl | rfl <;> omega",
        "  exact unpack_pair h1 (by omega) heq",
        "private lemma dual_cout_unpack {C0 C1 A B M : Nat}",
        "    (hC0 : C0 ≤ 1) (hA : A < M) (hB : B < M) (hM : 0 < M)",
        "    (heq : C0 + 2 * (C1 + 2 * 0) = (A + B) / M + 2 * ((A + B + 1) / M)) :",
        "    C0 = (A + B) / M ∧ C1 = (A + B + 1) / M := by",
        "  have h0 : C0 < 2 := by omega",
        "  have h1 : (A + B) / M < 2 := by rw [Nat.div_lt_iff_lt_mul hM]; omega",
        "  simp only [Nat.mul_zero, Nat.add_zero] at heq",
        "  exact unpack_pair h0 h1 heq",
        "private lemma haSpec1_val : ∀ a < 2, ∀ b < 2, haSpec1 a b % 2 + 2 * (haSpec1 a b / 2) = a + b := by decide",
        "private lemma haSpec2_val : ∀ a < 4, ∀ b < 4, haSpec2 a b % 4 + 2 * (haSpec2 a b / 4) = a + b := by decide",
        "private lemma haSpec3_val : ∀ a < 8, ∀ b < 8, haSpec3 a b % 8 + 2 * (haSpec3 a b / 8) = a + b := by decide",
        "private lemma csaSpec1_val : ∀ a < 2, ∀ b < 2, ∀ d < 2, csaSpec1 a b d % 2 + 2 * (csaSpec1 a b d / 2) = a + b + d := by decide",
        "private lemma csaSpec2_val : ∀ a < 4, ∀ b < 4, ∀ d < 4, csaSpec2 a b d % 4 + 2 * (csaSpec2 a b d / 4) = a + b + d := by decide",
        "private lemma csaSpec3_val : ∀ a < 8, ∀ b < 8, ∀ d < 8, csaSpec3 a b d % 8 + 2 * (csaSpec3 a b d / 8) = a + b + d := by decide",
        "private lemma haSpec1_unpack {s c a b : Nat} (hs : s < 2) (ha : a < 2) (hb : b < 2) (h : s + 2 * c = haSpec1 a b) : s + 2 * c = a + b := by have := haSpec1_val a ha b hb; omega",
        "private lemma haSpec2_unpack {s c a b : Nat} (hs : s < 4) (ha : a < 4) (hb : b < 4) (h : s + 4 * c = haSpec2 a b) : s + 2 * c = a + b := by have := haSpec2_val a ha b hb; omega",
        "private lemma haSpec3_unpack {s c a b : Nat} (hs : s < 8) (ha : a < 8) (hb : b < 8) (h : s + 8 * c = haSpec3 a b) : s + 2 * c = a + b := by have := haSpec3_val a ha b hb; omega",
        "private lemma csaSpec1_unpack {s c a b d : Nat} (hs : s < 2) (ha : a < 2) (hb : b < 2) (hd : d < 2) (h : s + 2 * c = csaSpec1 a b d) : s + 2 * c = a + b + d := by have := csaSpec1_val a ha b hb d hd; omega",
        "private lemma csaSpec2_unpack {s c a b d : Nat} (hs : s < 4) (ha : a < 4) (hb : b < 4) (hd : d < 4) (h : s + 4 * c = csaSpec2 a b d) : s + 2 * c = a + b + d := by have := csaSpec2_val a ha b hb d hd; omega",
        "private lemma csaSpec3_unpack {s c a b d : Nat} (hs : s < 8) (ha : a < 8) (hb : b < 8) (hd : d < 8) (h : s + 8 * c = csaSpec3 a b d) : s + 2 * c = a + b + d := by have := csaSpec3_val a ha b hb d hd; omega",
        "private lemma csaSpec1_invbc_unpack {s c a b d : Nat} (hs : s < 2) (ha : a < 2) (hb : b < 2) (hd : d < 2) (h : s + 2 * c = csaSpec1 a (1 - b) (1 - d)) : s + 2 * c + b + d = a + 2 := by have := csaSpec1_val a ha (1 - b) (by omega) (1 - d) (by omega); omega",
        "private lemma csaSpec2_invbc_unpack {s c a b d : Nat} (hs : s < 4) (ha : a < 4) (hb : b < 4) (hd : d < 4) (h : s + 4 * c = csaSpec2 a (3 - b) (3 - d)) : s + 2 * c + b + d = a + 6 := by have := csaSpec2_val a ha (3 - b) (by omega) (3 - d) (by omega); omega",
        "private lemma csaSpec3_invbc_unpack {s c a b d : Nat} (hs : s < 8) (ha : a < 8) (hb : b < 8) (hd : d < 8) (h : s + 8 * c = csaSpec3 a (7 - b) (7 - d)) : s + 2 * c + b + d = a + 14 := by have := csaSpec3_val a ha (7 - b) (by omega) (7 - d) (by omega); omega",
        "private lemma peel_cone {s : Nat → Bool} {inL outL gvs : List Nat} {spec : Nat → Nat}",
        "    {l : List (List Nat × List Nat × List Nat × (Nat → Nat))}",
        "    (h : ∀ a b g sp, (a, b, g, sp) ∈ (inL, outL, gvs, spec) :: l → word (b.map (litB s)) = sp (word (a.map (litB s)))) :",
        "    (word (outL.map (litB s)) = spec (word (inL.map (litB s)))) ∧",
        "    (∀ a b g sp, (a, b, g, sp) ∈ l → word (b.map (litB s)) = sp (word (a.map (litB s)))) :=",
        "  ⟨h inL outL gvs spec (List.Mem.head l), fun a b g sp hm => h a b g sp (List.Mem.tail _ hm)⟩",
        "",
        "private lemma bit_xor_mod2 (a b : Nat) : (a ^^^ b) % 2 = (a % 2) ^^^ (b % 2) := by",
        "  have := Nat.testBit_xor a b 0; simp only [Nat.testBit_zero] at this",
        "  rcases Nat.mod_two_eq_zero_or_one a with ha | ha <;> rcases Nat.mod_two_eq_zero_or_one b with hb | hb <;> rcases Nat.mod_two_eq_zero_or_one (a ^^^ b) with hc | hc <;> simp_all",
        "private lemma bit_and_mod2 (a b : Nat) : (a &&& b) % 2 = (a % 2) &&& (b % 2) := by",
        "  have := Nat.testBit_and a b 0; simp only [Nat.testBit_zero] at this",
        "  rcases Nat.mod_two_eq_zero_or_one a with ha | ha <;> rcases Nat.mod_two_eq_zero_or_one b with hb | hb <;> rcases Nat.mod_two_eq_zero_or_one (a &&& b) with hc | hc <;> simp_all",
        "private lemma bit_or_mod2 (a b : Nat) : (a ||| b) % 2 = (a % 2) ||| (b % 2) := by",
        "  have := Nat.testBit_or a b 0; simp only [Nat.testBit_zero] at this",
        "  rcases Nat.mod_two_eq_zero_or_one a with ha | ha <;> rcases Nat.mod_two_eq_zero_or_one b with hb | hb <;> rcases Nat.mod_two_eq_zero_or_one (a ||| b) with hc | hc <;> simp_all",
        "private lemma bit_xor_div2 (a b : Nat) : (a ^^^ b) / 2 = (a / 2) ^^^ (b / 2) := by",
        "  apply Nat.eq_of_testBit_eq; intro i; simp [Nat.testBit_div_two, Nat.testBit_xor]",
        "private lemma bit_and_div2 (a b : Nat) : (a &&& b) / 2 = (a / 2) &&& (b / 2) := by",
        "  apply Nat.eq_of_testBit_eq; intro i; simp [Nat.testBit_div_two, Nat.testBit_and]",
        "private lemma bit_or_div2 (a b : Nat) : (a ||| b) / 2 = (a / 2) ||| (b / 2) := by",
        "  apply Nat.eq_of_testBit_eq; intro i; simp [Nat.testBit_div_two, Nat.testBit_or]",
        "private lemma ha_arith_1 : ∀ a < 2, ∀ b < 2, (a ^^^ b) + 2 * (a &&& b) = a + b := by decide",
        "private lemma csa_arith_1 : ∀ a < 2, ∀ b < 2, ∀ c < 2, (a ^^^ b ^^^ c) + 2 * ((a &&& b) ||| (a &&& c) ||| (b &&& c)) = a + b + c := by decide",
        "private lemma ha_arith_gen : ∀ n a b, a < 2 ^ n → b < 2 ^ n → (a ^^^ b) + 2 * (a &&& b) = a + b",
        "  | 0, a, b, ha, hb => by",
        "    have ha0 : a = 0 := by omega",
        "    have hb0 : b = 0 := by omega",
        "    subst ha0; subst hb0; rfl",
        "  | n + 1, a, b, ha, hb => by",
        "    have ih := ha_arith_gen n (a / 2) (b / 2) (by rw [Nat.pow_succ] at ha; omega) (by rw [Nat.pow_succ] at hb; omega)",
        "    have hx := Nat.div_add_mod (a ^^^ b) 2; rw [bit_xor_div2, bit_xor_mod2] at hx",
        "    have hn := Nat.div_add_mod (a &&& b) 2; rw [bit_and_div2, bit_and_mod2] at hn",
        "    have h0 := ha_arith_1 (a % 2) (Nat.mod_lt _ (by decide)) (b % 2) (Nat.mod_lt _ (by decide))",
        "    omega",
        "private lemma csa_arith_gen : ∀ n a b c, a < 2 ^ n → b < 2 ^ n → c < 2 ^ n →",
        "    (a ^^^ b ^^^ c) + 2 * ((a &&& b) ||| (a &&& c) ||| (b &&& c)) = a + b + c",
        "  | 0, a, b, c, ha, hb, hc => by",
        "    have ha0 : a = 0 := by omega",
        "    have hb0 : b = 0 := by omega",
        "    have hc0 : c = 0 := by omega",
        "    subst ha0; subst hb0; subst hc0; rfl",
        "  | n + 1, a, b, c, ha, hb, hc => by",
        "    have ih := csa_arith_gen n (a / 2) (b / 2) (c / 2) (by rw [Nat.pow_succ] at ha; omega) (by rw [Nat.pow_succ] at hb; omega) (by rw [Nat.pow_succ] at hc; omega)",
        "    have hx := Nat.div_add_mod (a ^^^ b ^^^ c) 2; simp only [bit_xor_div2, bit_xor_mod2] at hx",
        "    have hn := Nat.div_add_mod ((a &&& b) ||| (a &&& c) ||| (b &&& c)) 2; simp only [bit_and_div2, bit_and_mod2, bit_or_div2, bit_or_mod2] at hn",
        "    have h0 := csa_arith_1 (a % 2) (Nat.mod_lt _ (by decide)) (b % 2) (Nat.mod_lt _ (by decide)) (c % 2) (Nat.mod_lt _ (by decide))",
        "    omega",
        "private lemma ha_arith_2 : ∀ a < 4, ∀ b < 4, (a ^^^ b) + 2 * (a &&& b) = a + b := fun a ha b hb => ha_arith_gen 2 a b ha hb",
        "private lemma ha_arith_3 : ∀ a < 8, ∀ b < 8, (a ^^^ b) + 2 * (a &&& b) = a + b := fun a ha b hb => ha_arith_gen 3 a b ha hb",
        "private lemma ha_xor_lt_1 : ∀ a < 2, ∀ b < 2, (a ^^^ b) < 2 := fun a ha b hb => Nat.xor_lt_two_pow (n := 1) ha hb",
        "private lemma ha_xor_lt_2 : ∀ a < 4, ∀ b < 4, (a ^^^ b) < 4 := fun a ha b hb => Nat.xor_lt_two_pow (n := 2) ha hb",
        "private lemma ha_xor_lt_3 : ∀ a < 8, ∀ b < 8, (a ^^^ b) < 8 := fun a ha b hb => Nat.xor_lt_two_pow (n := 3) ha hb",
        "private lemma csa_arith_2 : ∀ a < 4, ∀ b < 4, ∀ c < 4, (a ^^^ b ^^^ c) + 2 * ((a &&& b) ||| (a &&& c) ||| (b &&& c)) = a + b + c := fun a ha b hb c hc => csa_arith_gen 2 a b c ha hb hc",
        "private lemma csa_arith_3 : ∀ a < 8, ∀ b < 8, ∀ c < 8, (a ^^^ b ^^^ c) + 2 * ((a &&& b) ||| (a &&& c) ||| (b &&& c)) = a + b + c := fun a ha b hb c hc => csa_arith_gen 3 a b c ha hb hc",
        "private lemma csa_xor_lt_1 : ∀ a < 2, ∀ b < 2, ∀ c < 2, (a ^^^ b ^^^ c) < 2 := fun a ha b hb c hc => Nat.xor_lt_two_pow (n := 1) (Nat.xor_lt_two_pow (n := 1) ha hb) hc",
        "private lemma csa_xor_lt_2 : ∀ a < 4, ∀ b < 4, ∀ c < 4, (a ^^^ b ^^^ c) < 4 := fun a ha b hb c hc => Nat.xor_lt_two_pow (n := 2) (Nat.xor_lt_two_pow (n := 2) ha hb) hc",
        "private lemma csa_xor_lt_3 : ∀ a < 8, ∀ b < 8, ∀ c < 8, (a ^^^ b ^^^ c) < 8 := fun a ha b hb c hc => Nat.xor_lt_two_pow (n := 3) (Nat.xor_lt_two_pow (n := 3) ha hb) hc",
        "private lemma ite_bit_le_one {c a b : Nat} (ha : a ≤ 1) (hb : b ≤ 1) : (if c = 0 then a else b) ≤ 1 := by by_cases h : c = 0 <;> simp [h, ha, hb]",
        "private lemma bits2_eq {x0 x1 y0 y1 : Nat} (hx0 : x0 ≤ 1) (hx1 : x1 ≤ 1) (hy0 : y0 ≤ 1) (hy1 : y1 ≤ 1)",
        "    (h : x0 + 2 * (x1 + 2 * 0) = y0 + 2 * y1) : x0 = y0 ∧ x1 = y1 := by omega",
        "private lemma bits3_eq {x0 x1 x2 y0 y1 y2 : Nat} (hx0 : x0 ≤ 1) (hx1 : x1 ≤ 1) (hx2 : x2 ≤ 1)",
        "    (hy0 : y0 ≤ 1) (hy1 : y1 ≤ 1) (hy2 : y2 ≤ 1)",
        "    (h : x0 + 2 * (x1 + 2 * (x2 + 2 * 0)) = y0 + 2 * y1 + 4 * y2) : x0 = y0 ∧ x1 = y1 ∧ x2 = y2 := by omega",
        "private lemma bits4_eq {x0 x1 x2 x3 y0 y1 y2 y3 : Nat} (hx0 : x0 ≤ 1) (hx1 : x1 ≤ 1) (hx2 : x2 ≤ 1) (hx3 : x3 ≤ 1)",
        "    (hy0 : y0 ≤ 1) (hy1 : y1 ≤ 1) (hy2 : y2 ≤ 1) (hy3 : y3 ≤ 1)",
        "    (h : x0 + 2 * (x1 + 2 * (x2 + 2 * (x3 + 2 * 0))) = y0 + 2 * y1 + 4 * y2 + 8 * y3) : x0 = y0 ∧ x1 = y1 ∧ x2 = y2 ∧ x3 = y3 := by omega",
        "",
        "private lemma csa_no_overflow {S C_lo c_top T W : Nat}",
        "    (hsum : S + 2 * (C_lo + 2 ^ (W - 1) * c_top) = T)",
        "    (hlt : T < 2 ^ W) (hW : 1 ≤ W) :",
        "    S + 2 * C_lo = T := by",
        "  have hpow : 2 * 2 ^ (W - 1) = 2 ^ W := by",
        "    cases W with",
        "    | zero => omega",
        "    | succ k => simp [Nat.pow_succ, Nat.mul_comm]",
        "  have h0 : c_top = 0 := by",
        "    by_contra hne",
        "    have hge : 1 ≤ c_top := Nat.pos_of_ne_zero hne",
        "    have : 2 ^ W ≤ 2 * (C_lo + 2 ^ (W - 1) * c_top) := by",
        "      calc 2 ^ W = 2 * 2 ^ (W - 1) := hpow.symm",
        "        _ ≤ 2 * (2 ^ (W - 1) * c_top) := Nat.mul_le_mul_left 2 (Nat.le_mul_of_pos_right _ hge)",
        "        _ ≤ 2 * (C_lo + 2 ^ (W - 1) * c_top) := by omega",
        "    omega",
        "  subst h0; omega",
        "",
        "private lemma invbc_mod_sub {S C_lo c_top A B C W : Nat}",
        "    (hsum : S + 2 * (C_lo + 2 ^ (W - 1) * c_top) + B + C = A + 2 * (2 ^ W - 1))",
        "    (hW : 1 ≤ W) (hA : A < 2 ^ W) (hB : B < 2 ^ W) (hC : C < 2 ^ W)",
        "    (hle : B + C ≤ A) (hct : c_top ≤ 1) :",
        "    (S + (1 + 2 * C_lo) + 1) % 2 ^ W = A - B - C := by",
        "  have hpow : 2 * 2 ^ (W - 1) = 2 ^ W := by",
        "    cases W with",
        "    | zero => omega",
        "    | succ k => simp [Nat.pow_succ, Nat.mul_comm]",
        "  have h1le : 1 ≤ 2 ^ W := Nat.one_le_two_pow",
        "  have heq : S + (1 + 2 * C_lo) + 1 + 2 ^ W * c_top = 2 * 2 ^ W + (A - B - C) := by",
        "    have : 2 * (C_lo + 2 ^ (W - 1) * c_top) = 2 * C_lo + 2 ^ W * c_top := by",
        "      rw [Nat.mul_add, ← Nat.mul_assoc, hpow]",
        "    omega",
        "  have hrem : A - B - C < 2 ^ W := by omega",
        "  have hq : S + (1 + 2 * C_lo) + 1 = 2 ^ W * (2 - c_top) + (A - B - C) := by",
        "    rcases (by omega : c_top = 0 ∨ c_top = 1) with rfl | rfl <;> simp at heq ⊢ <;> omega",
        "  rw [hq, Nat.mul_add_mod, Nat.mod_eq_of_lt hrem]",
        "",
        "private lemma dual_sel_step {a b s0 c0 s1 c1 bc s bc_next M : Nat}",
        "    (h0 : s0 + M * c0 = a + b)",
        "    (h1 : s1 + M * c1 = a + b + 1)",
        "    (hs : s = if bc = 0 then s0 else s1)",
        "    (hc : bc_next = if bc = 0 then c0 else c1)",
        "    (hbc : bc ≤ 1) :",
        "    s + M * bc_next = a + b + bc := by",
        "  by_cases h : bc = 0",
        "  · simp only [h, ↓reduceIte] at hs hc; subst hs; subst hc; omega",
        "  · have hbc1 : bc = 1 := by omega",
        "    simp only [h, ↓reduceIte] at hs hc; subst hs; subst hc; omega",
        "",
        "private lemma mod_sub_div_pow {sum A B cin rem topc W D : Nat}",
        "    (hsum : rem + 2 ^ D * sum + 2 ^ W * topc = A + B + cin)",
        "    (hrem : rem < 2 ^ D) (hW : D ≤ W) (hsum_lt : sum < 2 ^ (W - D)) :",
        "    sum = ((A + B + cin) % 2 ^ W) / 2 ^ D := by",
        "  have hpow : 2 ^ D * 2 ^ (W - D) = 2 ^ W := by rw [← Nat.pow_add, Nat.add_sub_of_le hW]",
        "  have hpos : 0 < 2 ^ D := Nat.two_pow_pos D",
        "  have hlt : rem + 2 ^ D * sum < 2 ^ W := by",
        "    have h1 : 2 ^ D * (sum + 1) ≤ 2 ^ D * 2 ^ (W - D) := Nat.mul_le_mul_left _ (by omega)",
        "    rw [Nat.mul_add, Nat.mul_one, hpow] at h1; omega",
        "  have hmod : (A + B + cin) % 2 ^ W = rem + 2 ^ D * sum := by",
        "    rw [← hsum, Nat.add_mul_mod_self_left, Nat.mod_eq_of_lt hlt]",
        "  rw [hmod, Nat.add_mul_div_left _ _ hpos, Nat.div_eq_of_lt hrem, Nat.zero_add]",
        "",
        "private lemma mod_sub_div16 {sum A B cin rem topc W : Nat}",
        "    (hsum : rem + 16 * sum + 2 ^ W * topc = A + B + cin)",
        "    (hrem : rem < 16) (hW : 4 ≤ W) (hsum_lt : sum < 2 ^ (W - 4)) :",
        "    sum = ((A + B + cin) % 2 ^ W) / 16 := mod_sub_div_pow (D := 4) hsum hrem hW hsum_lt",
        "",
        "private lemma mod_eq_sum_of_carry {sum A B cin topc W : Nat}",
        "    (hsum : sum + 2 ^ W * topc = A + B + cin) (hlt : sum < 2 ^ W) :",
        "    sum = (A + B + cin) % 2 ^ W := by",
        "  rw [← hsum, Nat.add_mul_mod_self_left, Nat.mod_eq_of_lt hlt]",
        "",
        "private lemma litB_odd_eq (s : Nat → Bool) (v : Nat) :",
        "    (bif litB s (2 * v + 1) then 1 else 0) = 1 - (bif litB s (2 * v) then 1 else 0) := by",
        "  have h0 : litB s (2 * v) = s v := by simp [litB]",
        "  have h1 : litB s (2 * v + 1) = !(s v) := by simp [litB, Nat.mul_add_div]",
        "  rw [h0, h1]; cases s v <;> decide",
        "private lemma list_all_getD {P : Nat → Bool} : ∀ (l : List Nat), l.all P = true → ∀ s, s < l.length → P (l.getD s 0) = true",
        "  | [], _, _, hs => by simp at hs",
        "  | _ :: _, h, 0, _ => by simp only [List.all_cons, Bool.and_eq_true] at h; exact h.1",
        "  | _ :: xs, h, s + 1, hs => by",
        "    simp only [List.all_cons, Bool.and_eq_true] at h",
        "    exact list_all_getD xs h.2 s (by simp at hs; omega)",
        "",
    ]


def net_lits_pad(ext: Any, name: str, width: int, fill_lit: int = 0) -> list[int]:
    """Return `ext.net_lits(name)` padded on the MSB side to `width` bits with `fill_lit` (0 or 1)."""
    lits = list(ext.net_lits(name))
    assert len(lits) <= width, f"Net {name} has {len(lits)} bits > expected width {width}"
    if len(lits) < width:
        lits.extend([fill_lit] * (width - len(lits)))
    return lits


def emit_generic_cone_in_map(lits: list[int], var_to_pos: dict[int, int], in_lits_unique: list[int]) -> list[tuple]:
    omap = []
    for lit in lits:
        if lit in (0, 1):
            omap.append(("const", lit))
        else:
            v = lit // 2
            if v not in var_to_pos:
                var_to_pos[v] = len(in_lits_unique)
                in_lits_unique.append(2 * v)
            omap.append(("var", var_to_pos[v], lit & 1))
    return omap


def eval_omap_py(omap: list[tuple], inp: int) -> int:
    val = 0
    for bi, entry in enumerate(omap):
        if entry[0] == "const":
            bit = entry[1]
        else:
            _, pos, pol = entry
            bit = ((inp >> pos) & 1) ^ pol
        val |= bit << bi
    return val


def omap_to_lean(omap: list[tuple], v_name: str = "v") -> str:
    terms = []
    for bi, entry in enumerate(omap):
        if entry[0] == "const":
            if entry[1] == 1:
                terms.append(str(1 << bi))
        else:
            _, pos, pol = entry
            bit_e = f"(({v_name} / {1<<pos}) % 2)" if pol == 0 else f"(1 - ({v_name} / {1<<pos}) % 2)"
            terms.append(bit_e if bi == 0 else f"({1<<bi} * {bit_e})")
    return " + ".join(terms) if terms else "0"


def emit_word_from_omap_lean(
    name: str,
    lits: list[int],
    omap: list[tuple],
    in_lits_unique: list[int],
    s_var: str = "s",
    v_alias: str | None = None,
) -> list[str]:
    """Emit a fast Lean proof that `word (lits.map (litB s)) = <omap evaluated at word (in_lits_unique.map (litB s))>`!

    Uses `set w_in` inside the proof block so the 6-9 element literal list is elaborated ONLY ONCE
    (instead of 10-36 times), cutting typeclass inference & typechecking by ~5x!
    """
    in_list_s = lit_list_lean(in_lits_unique)
    v_expr = v_alias if v_alias is not None else f"word ({in_list_s}.map (litB {s_var}))"
    target = omap_to_lean(omap, v_expr)
    lines = [
        f"  have {name} : word ({lit_list_lean(lits)}.map (litB {s_var})) = {target} := by",
    ]
    if not lits:
        lines.append("    rfl")
        return lines
    lines.append("    clear * - hs0")
    hb_hyps: list[str] = []
    hp_hyps: list[str] = ["word_lit_const0 s hs0", "word_lit_const1 s hs0"]
    has_vars = any(entry[0] != "const" for entry in omap)
    if not has_vars:
        lines.append("    simp [word, litB, hs0]")
        return lines
    lines.append(f"    let wl := {in_list_s}.map (litB {s_var})")
    lines.append(f"    change word ({lit_list_lean(lits)}.map (litB {s_var})) = {omap_to_lean(omap, 'word wl')}")
    for bi, (lit, entry) in enumerate(zip(lits, omap)):
        if entry[0] == "const":
            continue
        _, pos, pol = entry
        v = lit // 2
        lines.append(
            f"    have hb{bi} : (word wl / {1<<pos}) % 2 = (bif litB {s_var} {2*v} then 1 else 0) := word_bit_div_mod wl {pos}"
        )
        hb_hyps.append(f"hb{bi}")
        if pol == 1:
            lines.append(
                f"    have hp{bi} : (bif litB {s_var} {lit} then 1 else 0) = 1 - (bif litB {s_var} {2*v} then 1 else 0) := litB_odd_eq {s_var} {v}"
            )
            hp_hyps.append(f"hp{bi}")
    if hb_hyps:
        lines.append(f"    simp only [{', '.join(hb_hyps)}]")
    lines.append(f"    simp only [List.map_cons, List.map_nil, word, cond_false, cond_true, {', '.join(hp_hyps)}]")
    lines.append("    try omega")
    return lines


def register_csa_step_cones(
    ext: Any,
    add_cone_fn: Any,
    step_meta: dict[str, Any],
) -> None:
    """Extract and Python-verify all cones for one `emit_csa_step` call."""
    w = step_meta["width"]
    a_lits = net_lits_pad(ext, step_meta["a"], w)
    b_lits = net_lits_pad(ext, step_meta["b"], w)
    c_lits = net_lits_pad(ext, step_meta["c"], w)
    inv_bc = step_meta["inv_bc"]
    inv_b = step_meta["inv_b"]

    for sl in step_meta["slices"]:
        kind = sl["kind"]
        off, sw = sl["off"], sl["sw"]
        if kind in ("zero", "pass1", "invbc_const_all1"):
            continue
        sp = sl["name"]
        s_lits = ext.net_lits(f"{sp}_s")
        co_lits = ext.net_lits(f"{sp}_c")
        out_lits = s_lits + co_lits

        if kind == "ha":
            l0, l1 = sl["which"]
            wmap = {"a": a_lits, "b": b_lits, "c": c_lits}
            v2p: dict[int, int] = {}
            in_u: list[int] = []
            omap0 = emit_generic_cone_in_map(wmap[l0][off : off + sw], v2p, in_u)
            omap1 = emit_generic_cone_in_map(wmap[l1][off : off + sw], v2p, in_u)
            sl["in_lits"] = in_u
            sl["out_lits"] = out_lits
            sl["operand_maps"] = {l0: omap0, l1: omap1}
            sl["cone_idx"] = add_cone_fn(
                f"ha_{sp}", in_u, out_lits,
                lambda inp, o0=omap0, o1=omap1, sw=sw: (eval_omap_py(o0, inp) ^ eval_omap_py(o1, inp)) | ((eval_omap_py(o0, inp) & eval_omap_py(o1, inp)) << sw),
                f"(fun v => haSpec{sw} ({omap_to_lean(omap0)}) ({omap_to_lean(omap1)}))",
            )
        elif kind in ("csa", "csa_invbc", "csa_invb"):
            a_act = sl.get("a_act", True)
            b_act = sl.get("b_act", True)
            c_act = sl.get("c_act", True)
            raw_inputs = []
            if a_act:
                raw_inputs.append(("a", a_lits[off : off + sw]))
            if b_act:
                raw_inputs.append(("b", b_lits[off : off + sw]))
            if c_act:
                raw_inputs.append(("c", c_lits[off : off + sw]))
            in_lits_unique: list[int] = []
            var_to_pos: dict[int, int] = {}
            operand_maps: dict[str, list[tuple]] = {}
            for oname, olits in raw_inputs:
                operand_maps[oname] = emit_generic_cone_in_map(olits, var_to_pos, in_lits_unique)

            mask = (1 << sw) - 1
            def spec_py(inp: int, omaps=operand_maps, mask=mask, sw=sw, inv_b=inv_b, inv_bc=inv_bc) -> int:
                av = eval_omap_py(omaps["a"], inp) if "a" in omaps else 0
                bv = eval_omap_py(omaps["b"], inp) if "b" in omaps else 0
                cv = eval_omap_py(omaps["c"], inp) if "c" in omaps else 0
                if inv_b or inv_bc:
                    bv ^= mask
                if inv_bc:
                    cv ^= mask
                sv = av ^ bv ^ cv
                cov = (av & bv) | (av & cv) | (bv & cv)
                return sv | (cov << sw)

            ae_l = omap_to_lean(operand_maps["a"]) if "a" in operand_maps else "0"
            b_raw = omap_to_lean(operand_maps["b"]) if "b" in operand_maps else "0"
            c_raw = omap_to_lean(operand_maps["c"]) if "c" in operand_maps else "0"
            be_l = f"({mask} - ({b_raw}))" if (inv_b or inv_bc) else b_raw
            ce_l = f"({mask} - ({c_raw}))" if inv_bc else c_raw
            lean_spec = f"(fun v => csaSpec{sw} ({ae_l}) ({be_l}) ({ce_l}))"
            sl["in_lits"] = in_lits_unique
            sl["out_lits"] = out_lits
            sl["operand_maps"] = operand_maps
            sl["cone_idx"] = add_cone_fn(f"{kind}_{sp}", in_lits_unique, out_lits, spec_py, lean_spec)

    # MSB sum-only cone (`xor2` / `xor3`)
    msb = step_meta["msb"]
    mkind = msb["kind"]
    moff = msb["off"]
    if mkind in ("xor2", "xor3"):
        msp = msb["name"]
        out_l = ext.net_lits(f"{msp}_s")
        v2p2: dict[int, int] = {}
        in_u2: list[int] = []
        omaps2: dict[str, list[tuple]] = {}
        wmap = {"a": [a_lits[moff]], "b": [b_lits[moff]], "c": [c_lits[moff]]}
        which = msb["which"] if mkind == "xor2" else ("a", "b", "c")
        for lbl in which:
            omaps2[lbl] = emit_generic_cone_in_map(wmap[lbl], v2p2, in_u2)

        def mspec_py(inp: int, omaps=omaps2, which=which) -> int:
            v = 0
            for lbl in which:
                v ^= eval_omap_py(omaps[lbl], inp)
            return v & 1

        terms = [f"({omap_to_lean(omaps2[lbl])})" for lbl in which]
        lean_s = f"(fun v => ({' + '.join(terms)}) % 2)"
        msb["in_lits"] = in_u2
        msb["out_lits"] = out_l
        msb["operand_maps"] = omaps2
        msb["cone_idx"] = add_cone_fn(f"{mkind}_{msp}", in_u2, out_l, mspec_py, lean_s)
