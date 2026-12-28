"""Paired Scope-Inversion & Forced Key-Collision Dataset + Exact Dictionary Oracle + Bonus A_5 Dataset.

Design invariants (verified in tests/test_memory_vs_gru_killtest.py):
  - Atomic discrete token alphabet with ZERO oracle semantics leaked to learned models:
      * ACCEPT(k, v):  0 .. 2*K - 1             (id = 2*k + v)
      * IGNORE(k, v):  2*K .. 4*K - 1           (id = 2*K + 2*k + v)
      * NEUTRAL(m):    4*K .. 4*K + N_NEUT - 1  (N_NEUT = 4)
      * QUERY(k):      4*K + N_NEUT .. 5*K + N_NEUT - 1
  - Facts always live in positions 0..30 (first 31 positions, so T_train=32 places QUERY at 31).
  - For T_eval in {256, 512}, positions 31..T-2 contain neutral filler + IGNORE distractors,
    and QUERY(k_q) sits at T-1.
  - Strict train/eval holdout of event-order patterns (zero overlap between train & eval order patterns).
  - Strict balance of queried key k_q, winning value (0 vs 1, representing 3 vs 8), and
    whether the last mention of k_q in the ENTIRE sequence is accepted vs ignored.
  - Every evaluation (and training) item is generated in value-swapped pairs (x_a, x_b)
    with IDENTICAL keys, positions, scopes (ACCEPT/IGNORE), neutral tokens, and query,
    and ALL values flipped v -> 1 - v. Evaluation requires BOTH swap partners correct for joint_exact!
"""
from __future__ import annotations

import itertools
from dataclasses import dataclass
from typing import Literal

import numpy as np
import torch

N_NEUTRAL = 4
FACT_WINDOW = 31  # positions 0..30 hold facts; position 31 is QUERY when T=32


@dataclass(frozen=True)
class RegimeSpec:
    name: str
    k_active: int
    n_heads: int
    d_head: int
    d_emb: int = 64

    @property
    def vocab_size(self) -> int:
        return 5 * self.k_active + N_NEUTRAL

    @property
    def state_scalars(self) -> int:
        return self.n_heads * self.d_head * self.d_head

    @property
    def state_bytes_bf16(self) -> int:
        return 2 * self.state_scalars


REGIME_K2 = RegimeSpec(name="K2_orthogonal_4x16", k_active=2, n_heads=4, d_head=16, d_emb=64)
REGIME_K12 = RegimeSpec(name="K12_collision_2x8", k_active=12, n_heads=2, d_head=8, d_emb=64)
REGIMES = [REGIME_K2, REGIME_K12]


# ---------------------------------------------------------------------------
# Token encoding / decoding helpers
# ---------------------------------------------------------------------------
def tok_accept(k: int, v: int, k_active: int) -> int:
    return 2 * k + v


def tok_ignore(k: int, v: int, k_active: int) -> int:
    return 2 * k_active + 2 * k + v


def tok_neutral(m: int, k_active: int) -> int:
    return 4 * k_active + m


def tok_query(k: int, k_active: int) -> int:
    return 4 * k_active + N_NEUTRAL + k


def flip_token_values(seq: np.ndarray, k_active: int) -> np.ndarray:
    """Flip value bit v -> 1 - v for all ACCEPT and IGNORE tokens; keep NEUTRAL and QUERY intact."""
    out = seq.copy()
    mask = out < (4 * k_active)
    out[mask] = out[mask] ^ 1
    return out


def oracle_predict_sequence(seq: np.ndarray, k_active: int) -> int:
    """Exact Dictionary Oracle (labeled ceiling only; never exposed to learned arms)."""
    store: dict[int, int] = {}
    q_offset = 4 * k_active + N_NEUTRAL
    for tok in seq[:-1]:
        t = int(tok)
        if t < 2 * k_active:
            k = t // 2
            v = t % 2
            store[k] = v
        # IGNORE (2K..4K-1) and NEUTRAL (4K..4K+N_NEUT-1) are exact no-ops
    q_tok = int(seq[-1])
    k_q = q_tok - q_offset
    if k_q not in store:
        raise ValueError(f"Queried key {k_q} never received an ACCEPT token")
    return store[k_q]


def oracle_predict_batch(x: torch.Tensor, k_active: int) -> torch.Tensor:
    arr = x.detach().cpu().numpy()
    preds = [oracle_predict_sequence(arr[i], k_active) for i in range(arr.shape[0])]
    return torch.tensor(preds, dtype=torch.long)


# ---------------------------------------------------------------------------
# Disjoint train / eval order patterns
# ---------------------------------------------------------------------------
# For K=2: C(6, 3) = 20 binary interleaving masks of 3 events for k_q ('1') and 3 for k_other ('0').
# Hold out 6 of the 20 interleavings strictly for eval; 14 strictly for train.
_K2_ALL_INTERLEAVINGS: list[tuple[int, ...]] = [
    tuple(1 if idx in comb else 0 for idx in range(6))
    for comb in itertools.combinations(range(6), 3)
]
_K2_EVAL_INDICES = {2, 5, 8, 11, 14, 17}
K2_TRAIN_INTERLEAVINGS = [m for i, m in enumerate(_K2_ALL_INTERLEAVINGS) if i not in _K2_EVAL_INDICES]
K2_EVAL_INTERLEAVINGS = [m for i, m in enumerate(_K2_ALL_INTERLEAVINGS) if i in _K2_EVAL_INDICES]


def extract_k2_interleaving_pattern(seq: np.ndarray, k_active: int = 2) -> tuple[int, ...]:
    """Return the binary interleaving mask (1 for k_q, 0 for k_other) of the 6 core fact events in 0..30."""
    q_offset = 4 * k_active + N_NEUTRAL
    k_q = int(seq[-1]) - q_offset
    mask: list[int] = []
    for tok in seq[:FACT_WINDOW]:
        t = int(tok)
        if t < 2 * k_active:
            k = t // 2
            mask.append(1 if k == k_q else 0)
        elif t < 4 * k_active:
            k = (t - 2 * k_active) // 2
            mask.append(1 if k == k_q else 0)
    return tuple(mask)


def _k12_rank_signature(seq: np.ndarray, k_active: int = 12) -> tuple[int, int, int]:
    """Return the exact indices among fact tokens in 0..30 where k_q's 3 events occur."""
    q_offset = 4 * k_active + N_NEUTRAL
    k_q = int(seq[-1]) - q_offset
    fact_idx = 0
    q_ranks: list[int] = []
    for tok in seq[:FACT_WINDOW]:
        t = int(tok)
        if t < 4 * k_active:
            k = (t // 2) if t < 2 * k_active else ((t - 2 * k_active) // 2)
            if k == k_q:
                q_ranks.append(fact_idx)
            fact_idx += 1
    assert len(q_ranks) == 3, f"Expected 3 core events for k_q in K=12, got {len(q_ranks)}"
    return (q_ranks[0], q_ranks[1], q_ranks[2])


def k12_pattern_bucket(ranks: tuple[int, int, int]) -> int:
    """Deterministic partition of K=12 3-event rank signatures into 5 buckets (0..3 train, 4 eval)."""
    r1, r2, r3 = ranks
    return (r1 + 3 * r2 + 7 * r3) % 5


# Precompute valid K=12 3-event rank triples (among 22 fact slots) per (split, last_mention_accepted)
def _build_k12_rank_pools() -> dict[tuple[str, bool], list[tuple[int, int, int]]]:
    pools: dict[tuple[str, bool], list[tuple[int, int, int]]] = {
        ("train", True): [],
        ("train", False): [],
        ("eval", True): [],
        ("eval", False): [],
    }
    n_facts = 22
    for r0, r1, r2 in itertools.combinations(range(n_facts), 3):
        b = k12_pattern_bucket((r0, r1, r2))
        split = "eval" if b == 4 else "train"
        # Same triple (r0 < r1 < r2) can serve both last_mention_accepted=True and False
        # (for True: IGNORE is at r0 or r1, ACCEPT2 is at r2; for False: ACCEPT1=r0, ACCEPT2=r1, IGNORE=r2)
        pools[(split, True)].append((r0, r1, r2))
        pools[(split, False)].append((r0, r1, r2))
    return pools


K12_RANK_POOLS = _build_k12_rank_pools()


# ---------------------------------------------------------------------------
# Paired sequence generator (balanced, leak-free, held-out order patterns)
# ---------------------------------------------------------------------------
def _generate_one_base_sequence(
    k_active: int,
    seq_len: int,
    split: Literal["train", "eval"],
    k_q: int,
    win_val: int,
    last_mention_accepted: bool,
    rng: np.random.Generator,
    tail_ignore_prob: float = 0.25,
) -> np.ndarray:
    """Build one sequence of length seq_len; its swap partner is flip_token_values(seq, k_active)."""
    assert seq_len >= FACT_WINDOW + 1, f"seq_len={seq_len} must be >= {FACT_WINDOW + 1}"
    seq = np.empty(seq_len, dtype=np.int64)
    # Default fill 0..FACT_WINDOW-1 with random NEUTRAL tokens
    neut_ids = 4 * k_active + rng.integers(0, N_NEUTRAL, size=FACT_WINDOW, dtype=np.int64)
    seq[:FACT_WINDOW] = neut_ids

    v_new = win_val
    v_old = 1 - win_val

    # Core 3 events for k_q (two accepts to test replacement + one adversarial ignore of v_old)
    if last_mention_accepted:
        if rng.random() < 0.5:
            q_events = [
                tok_accept(k_q, v_old, k_active),
                tok_ignore(k_q, v_old, k_active),
                tok_accept(k_q, v_new, k_active),
            ]
        else:
            q_events = [
                tok_ignore(k_q, v_old, k_active),
                tok_accept(k_q, v_old, k_active),
                tok_accept(k_q, v_new, k_active),
            ]
    else:
        q_events = [
            tok_accept(k_q, v_old, k_active),
            tok_accept(k_q, v_new, k_active),
            tok_ignore(k_q, v_old, k_active),
        ]

    if k_active == 2:
        k_o = 1 - k_q
        u_new = int(rng.integers(0, 2))
        u_old = 1 - u_new
        o_mode = int(rng.integers(0, 3))
        if o_mode == 0:
            o_events = [
                tok_accept(k_o, u_old, k_active),
                tok_accept(k_o, u_new, k_active),
                tok_ignore(k_o, u_old, k_active),
            ]
        elif o_mode == 1:
            o_events = [
                tok_accept(k_o, u_old, k_active),
                tok_ignore(k_o, u_old, k_active),
                tok_accept(k_o, u_new, k_active),
            ]
        else:
            o_events = [
                tok_ignore(k_o, u_old, k_active),
                tok_accept(k_o, u_old, k_active),
                tok_accept(k_o, u_new, k_active),
            ]

        interleavings = K2_TRAIN_INTERLEAVINGS if split == "train" else K2_EVAL_INTERLEAVINGS
        mask = interleavings[int(rng.integers(0, len(interleavings)))]
        qi, oi = 0, 0
        fact_tokens: list[int] = []
        for bit in mask:
            if bit == 1:
                fact_tokens.append(q_events[qi])
                qi += 1
            else:
                fact_tokens.append(o_events[oi])
                oi += 1
        positions = np.sort(rng.choice(FACT_WINDOW, size=6, replace=False))
        for pos, tok in zip(positions, fact_tokens):
            seq[int(pos)] = tok

    else:
        # K_active = 12 (forced key collision): 22 fact tokens in 0..30:
        #   - 3 events for k_q (2 accepts + 1 ignore) at held-out rank triple (r0, r1, r2)
        #   - 11 other keys each get 1 ACCEPT (so all 12 keys are active!)
        #   - 4 other keys get a 2nd replacement ACCEPT
        #   - 4 other keys get an IGNORE distractor
        pool = K12_RANK_POOLS[(split, last_mention_accepted)]
        r0, r1, r2 = pool[int(rng.integers(0, len(pool)))]
        other_keys = [k for k in range(k_active) if k != k_q]
        other_events: list[int] = []
        for ko in other_keys:
            other_events.append(tok_accept(ko, int(rng.integers(0, 2)), k_active))
        extra_acc_keys = rng.choice(other_keys, size=4, replace=False)
        for ko in extra_acc_keys:
            other_events.append(tok_accept(int(ko), int(rng.integers(0, 2)), k_active))
        extra_ign_keys = rng.choice(other_keys, size=4, replace=False)
        for ko in extra_ign_keys:
            other_events.append(tok_ignore(int(ko), int(rng.integers(0, 2)), k_active))
        rng.shuffle(other_events)

        fact_tokens = []
        q_pos_map = {r0: q_events[0], r1: q_events[1], r2: q_events[2]}
        oi = 0
        for idx in range(22):
            if idx in q_pos_map:
                fact_tokens.append(q_pos_map[idx])
            else:
                fact_tokens.append(other_events[oi])
                oi += 1
        positions = np.sort(rng.choice(FACT_WINDOW, size=22, replace=False))
        for pos, tok in zip(positions, fact_tokens):
            seq[int(pos)] = tok

    # Long distractor/filler tail in positions FACT_WINDOW .. seq_len - 2 (when seq_len > 32)
    tail_len = seq_len - 1 - FACT_WINDOW
    if tail_len > 0:
        tail = 4 * k_active + rng.integers(0, N_NEUTRAL, size=tail_len, dtype=np.int64)
        # Inject IGNORE distractors at rate tail_ignore_prob while strictly preserving
        # last_mention_accepted across the ENTIRE sequence 0..seq_len-1:
        #   - If last_mention_accepted is False: IGNORE distractors may hit ANY key (incl. k_q)
        #   - If last_mention_accepted is True: IGNORE distractors hit only non-queried keys
        # Note: values are flipped identically in swap partner, so ZERO target-value leak!
        ign_mask = rng.random(size=tail_len) < tail_ignore_prob
        n_ign = int(ign_mask.sum())
        if n_ign > 0:
            if last_mention_accepted:
                elig_keys = [k for k in range(k_active) if k != k_q]
            else:
                elig_keys = list(range(k_active))
            chosen_k = rng.choice(elig_keys, size=n_ign, replace=True)
            chosen_v = rng.integers(0, 2, size=n_ign, dtype=np.int64)
            tail[ign_mask] = 2 * k_active + 2 * chosen_k + chosen_v
        seq[FACT_WINDOW : seq_len - 1] = tail

    # Final query token at position seq_len - 1
    seq[seq_len - 1] = tok_query(k_q, k_active)
    return seq


def sample_paired_dataset(
    regime: RegimeSpec,
    n_pairs: int,
    seq_len: int,
    split: Literal["train", "eval"],
    rng: np.random.Generator,
    tail_ignore_prob: float = 0.25,
) -> tuple[torch.Tensor, torch.Tensor, dict[str, np.ndarray]]:
    """Generate n_pairs fresh value-swapped pairs -> tensors x: [2*n_pairs, T], y: [2*n_pairs].

    Pair i sits at indices (2*i, 2*i + 1).
    Strictly balances:
      - queried key k_q across 0..K-1,
      - winning value (0 vs 1) on base partner (and guaranteed opposite on swap partner -> exact 50/50),
      - last_mention_accepted (exact 50/50 across pairs).
    """
    k_active = regime.k_active
    # Build exact balanced stratification over (k_q, last_mention_accepted, base_win_val)
    combos = [
        (k, lma, wv)
        for k in range(k_active)
        for lma in (False, True)
        for wv in (0, 1)
    ]
    n_combos = len(combos)
    strata = [combos[i % n_combos] for i in range(n_pairs)]
    order = rng.permutation(n_pairs)

    xs = np.empty((2 * n_pairs, seq_len), dtype=np.int64)
    ys = np.empty(2 * n_pairs, dtype=np.int64)
    meta_k = np.empty(2 * n_pairs, dtype=np.int64)
    meta_lma = np.empty(2 * n_pairs, dtype=np.bool_)

    for pair_idx, s_idx in enumerate(order):
        k_q, lma, wv = strata[int(s_idx)]
        base_seq = _generate_one_base_sequence(
            k_active=k_active,
            seq_len=seq_len,
            split=split,
            k_q=k_q,
            win_val=wv,
            last_mention_accepted=lma,
            rng=rng,
            tail_ignore_prob=tail_ignore_prob,
        )
        swap_seq = flip_token_values(base_seq, k_active)
        i0 = 2 * pair_idx
        i1 = i0 + 1
        xs[i0] = base_seq
        xs[i1] = swap_seq
        ys[i0] = wv
        ys[i1] = 1 - wv
        meta_k[i0] = k_q
        meta_k[i1] = k_q
        meta_lma[i0] = lma
        meta_lma[i1] = lma

    return (
        torch.from_numpy(xs),
        torch.from_numpy(ys),
        {"k_q": meta_k, "last_mention_accepted": meta_lma},
    )


def sample_train_batch(
    regime: RegimeSpec,
    batch_size: int,
    seq_len: int,
    rng: np.random.Generator,
) -> tuple[torch.Tensor, torch.Tensor]:
    """Sample a paired training batch of size batch_size (must be even)."""
    assert batch_size % 2 == 0
    x, y, _ = sample_paired_dataset(
        regime=regime,
        n_pairs=batch_size // 2,
        seq_len=seq_len,
        split="train",
        rng=rng,
    )
    return x, y


# ---------------------------------------------------------------------------
# Bonus Geometry Diagnostic: Non-Abelian A_5 (60 states) + Optional Reset Token
# ---------------------------------------------------------------------------
def _build_a5_table() -> tuple[list[tuple[int, ...]], np.ndarray]:
    """Generate the 60 even permutations of A_5 and transition table for generators + RESET.

    Tokens:
      0: a = (0 1 2)       -> (1, 2, 0, 3, 4)  (order 3)
      1: b = (0 1 2 3 4)   -> (1, 2, 3, 4, 0)  (order 5; rank(I - P_b) = 4!)
      2: RESET             -> resets state to identity e = (0, 1, 2, 3, 4)
    """
    identity = (0, 1, 2, 3, 4)
    gen_a = (1, 2, 0, 3, 4)
    gen_b = (1, 2, 3, 4, 0)

    def compose(g: tuple[int, ...], p: tuple[int, ...]) -> tuple[int, ...]:
        return tuple(g[x] for x in p)

    elems = [identity]
    seen = {identity}
    queue = [identity]
    while queue:
        cur = queue.pop(0)
        for g in (gen_a, gen_b):
            nxt = compose(g, cur)
            if nxt not in seen:
                seen.add(nxt)
                elems.append(nxt)
                queue.append(nxt)
    assert len(elems) == 60, f"Expected 60 elements in A_5, got {len(elems)}"
    idx_map = {p: i for i, p in enumerate(elems)}

    trans = np.zeros((3, 60), dtype=np.int64)
    for p_idx, p in enumerate(elems):
        trans[0, p_idx] = idx_map[compose(gen_a, p)]
        trans[1, p_idx] = idx_map[compose(gen_b, p)]
        trans[2, p_idx] = 0  # RESET -> identity
    return elems, trans


A5_ELEMS, A5_TRANS = _build_a5_table()


def sample_a5_batch(
    batch_size: int,
    seq_len: int,
    rng: np.random.Generator,
    p_reset: float = 0.05,
) -> tuple[torch.Tensor, torch.Tensor]:
    """Generate A_5 composition sequences with generators {a (3-cycle), b (5-cycle)} + RESET.

    Returns (x, y) both of shape [B, T], where y[:, t] in 0..59 is the exact A_5 state after step t.
    """
    u = rng.random(size=(batch_size, seq_len))
    x = np.where(u < p_reset, 2, np.where(u < p_reset + 0.5 * (1.0 - p_reset), 0, 1)).astype(np.int64)
    y = np.empty((batch_size, seq_len), dtype=np.int64)
    state = np.zeros(batch_size, dtype=np.int64)
    for t in range(seq_len):
        state = A5_TRANS[x[:, t], state]
        y[:, t] = state
    return torch.from_numpy(x), torch.from_numpy(y)
