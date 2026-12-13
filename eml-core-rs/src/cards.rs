//! Probe equivalence classes and caller-owned C buffers.
use crate::{bigint::BigUint, dag::DagArena, exact_eval::*, godel::*};
use std::{collections::HashMap, ffi::c_int, hash::BuildHasherDefault};
pub struct GodelCard {
    pub canonical_node: u32,
    pub value_key: u64,
    pub dag_size: u32,
    pub tree_internals: u64,
    pub tree_nodes: u64,
    pub depth: u32,
    pub class_size: u64,
    pub cut_exact: bool,
    pub dag_bytes: Vec<u8>,
    pub canonical_tree_bytes: Vec<u8>,
    pub signature: Vec<Complex>,
    dag_id: Option<BigUint>,
    tree_id: Option<BigUint>,
}
impl GodelCard {
    pub fn dag_godel_id(&mut self, a: &mut DagArena) -> Result<&BigUint, &'static str> {
        if self.dag_id.is_none() {
            self.dag_id = Some(dag_godel_encode(a, self.canonical_node)?)
        }
        Ok(self.dag_id.as_ref().unwrap())
    }
    pub fn tree_godel_id(&mut self, a: &mut DagArena) -> Result<&BigUint, &'static str> {
        if self.tree_id.is_none() {
            self.tree_id = Some(tree_godel_encode(a, self.canonical_node)?)
        }
        Ok(self.tree_id.as_ref().unwrap())
    }
}
pub struct LawCandidate {
    pub lhs_node: u32,
    pub rhs_node: u32,
    pub value_key: u64,
}
#[derive(Clone, Copy, PartialEq, Eq)]
pub enum CanonicalMode {
    TreeCanonical,
    DagCanonical,
}
#[derive(Default)]
pub struct GodelCardDeck {
    pub arena: DagArena,
    pub cards: Vec<GodelCard>,
    pub laws: Vec<LawCandidate>,
    pub ambiguous: u64,
    pub bad: u64,
    pub candidates: u64,
}
type Payload = Vec<(i64, i64, i64)>;
type Buckets = HashMap<u64, Vec<(Payload, usize)>, BuildHasherDefault<IdentityHasher>>;
impl GodelCardDeck {
    #[allow(clippy::too_many_arguments)]
    pub fn build(
        leaves: &[u8],
        max_internals: usize,
        x: &[Complex],
        y: &[Complex],
        z: Option<&[Complex]>,
        bits: u32,
        tiny: f64,
        mode: CanonicalMode,
    ) -> Result<Self, &'static str> {
        if leaves.is_empty()
            || leaves.iter().any(|&k| k > 8)
            || x.is_empty()
            || y.len() != x.len()
            || z.is_some_and(|v| v.len() != x.len())
            || !tiny.is_finite()
            || tiny <= 0.
        {
            return Err("invalid mining inputs");
        }
        let mut deck = Self::default();
        let mut levels: Vec<Vec<u32>> = vec![];
        let mut buckets = Buckets::default();
        let mut rows: HashMap<u32, Vec<ExactVal>> = HashMap::new();
        for size in 0..=max_internals {
            let mut level = vec![];
            if size == 0 {
                for &k in leaves {
                    let id = deck.arena.leaf(k);
                    if !level.contains(&id) {
                        level.push(id)
                    }
                }
            } else {
                for i in 0..size {
                    for &l in &levels[i] {
                        for &r in &levels[size - 1 - i] {
                            level.push(deck.arena.eml(l, r))
                        }
                    }
                }
            }
            for &id in &level {
                let row = match deck.arena.node(id) {
                    crate::dag::Node::Leaf(_) => {
                        let pure = deck.arena.expand_macros(id);
                        eval_dag_exact(&deck.arena, pure, x, y, z)
                    }
                    crate::dag::Node::Eml(l, r) => rows[&l]
                        .iter()
                        .zip(&rows[&r])
                        .map(|(&a, &b)| eml_exact_step(a, b))
                        .collect(),
                };
                deck.candidates += 1;
                if row.iter().any(|v| v.bad) {
                    deck.bad += 1
                } else if row.iter().any(|v| v.amb) {
                    deck.ambiguous += 1
                } else {
                    let sig: Vec<_> = row.iter().map(|v| Complex(v.re, v.im)).collect();
                    let key = value_key(&sig, bits, tiny);
                    let payload = quantized_payload(&sig, bits, tiny);
                    let bucket = buckets.entry(key).or_default();
                    let pure = deck.arena.expand_macros(id);
                    let m = deck.arena.metadata(pure);
                    let d = deck.arena.dag_size(pure);
                    let bytes = deck.arena.serialize_tree(pure);
                    let mut count = 1;
                    let mut index = deck.cards.len();
                    let mut replace = true;
                    if let Some((_, i)) = bucket.iter().find(|(p, _)| *p == payload) {
                        index = *i;
                        let old = &mut deck.cards[index];
                        old.class_size += 1;
                        count = old.class_size;
                        let rank = |size| {
                            if mode == CanonicalMode::DagCanonical {
                                size
                            } else {
                                0
                            }
                        };
                        replace = (rank(d), m.tree_nodes, &bytes)
                            < (
                                rank(old.dag_size),
                                old.tree_nodes,
                                &old.canonical_tree_bytes,
                            );
                        let (lhs_node, rhs_node) = if replace {
                            (old.canonical_node, pure)
                        } else {
                            (pure, old.canonical_node)
                        };
                        if lhs_node != rhs_node {
                            deck.laws.push(LawCandidate {
                                lhs_node,
                                rhs_node,
                                value_key: key,
                            })
                        }
                    } else {
                        bucket.push((payload, index))
                    }
                    if replace {
                        let card = GodelCard {
                            canonical_node: pure,
                            value_key: key,
                            dag_size: d,
                            tree_internals: m.tree_internals,
                            tree_nodes: m.tree_nodes,
                            depth: m.depth,
                            class_size: count,
                            cut_exact: true,
                            dag_bytes: deck.arena.serialize_dag(pure),
                            canonical_tree_bytes: bytes,
                            signature: sig,
                            dag_id: None,
                            tree_id: None,
                        };
                        if index == deck.cards.len() {
                            deck.cards.push(card)
                        } else {
                            deck.cards[index] = card
                        }
                    }
                }
                if size < max_internals {
                    rows.insert(id, row);
                }
            }
            levels.push(level)
        }
        Ok(deck)
    }
}
unsafe fn input<'a, T>(p: *const T, n: usize) -> Result<&'a [T], &'static str> {
    if n == 0 {
        return Ok(&[]);
    }
    if p.is_null() || n > isize::MAX as usize / std::mem::size_of::<T>() {
        return Err("invalid input buffer");
    }
    Ok(std::slice::from_raw_parts(p, n))
}
unsafe fn output(data: &[u8], out: *mut u8, cap: usize) -> isize {
    if !out.is_null() && cap >= data.len() {
        std::ptr::copy_nonoverlapping(data.as_ptr(), out, data.len())
    }
    data.len() as isize
}
/// # Safety
/// Provide aligned, nonoverlapping buffers for the supplied dimensions.
#[no_mangle]
pub unsafe extern "C" fn eml_value_keys_batch(
    vals: *const Complex,
    n_rows: usize,
    n_probes: usize,
    bits: u32,
    tiny: f64,
    out_keys: *mut u64,
) -> c_int {
    let Some(len) = n_rows.checked_mul(n_probes) else {
        return -1;
    };
    let Ok(vals) = input(vals, len) else {
        return -1;
    };
    if out_keys.is_null() || n_probes == 0 {
        return -1;
    }
    for (i, row) in vals.chunks_exact(n_probes).enumerate() {
        *out_keys.add(i) = value_key(row, bits, tiny)
    }
    0
}
/// # Safety
/// Provide tree_len bytes and n_probes entries in each probe and output buffer. pz is optional.
#[no_mangle]
pub unsafe extern "C" fn eml_eval_tree_exact(
    tree_bytes: *const u8,
    tree_len: usize,
    px: *const Complex,
    py: *const Complex,
    pz: *const Complex,
    n_probes: usize,
    out_vals: *mut Complex,
    out_k: *mut i8,
    out_flags: *mut u8,
) -> c_int {
    if out_vals.is_null() || out_k.is_null() || out_flags.is_null() {
        return -1;
    }
    let mut a = DagArena::new();
    let (Ok(root), Ok(x), Ok(y)) = (
        input(tree_bytes, tree_len).and_then(|b| a.deserialize_tree(b)),
        input(px, n_probes),
        input(py, n_probes),
    ) else {
        return -1;
    };
    let root = a.expand_macros(root);
    for (i, v) in eval_dag_exact(&a, root, x, y, input(pz, n_probes).ok())
        .into_iter()
        .enumerate()
    {
        *out_vals.add(i) = Complex(v.re, v.im);
        *out_k.add(i) = v.k;
        *out_flags.add(i) = v.bad as u8 | ((v.amb as u8) << 1)
    }
    0
}
type Encoder = fn(&mut DagArena, u32) -> Result<BigUint, &'static str>;
unsafe fn encode(
    p: *const u8,
    n: usize,
    out: *mut u8,
    cap: usize,
    size: *mut u32,
    codec: Encoder,
) -> isize {
    let mut a = DagArena::new();
    let Ok(root) = input(p, n).and_then(|b| a.deserialize_tree(b)) else {
        return -1;
    };
    let root = a.expand_macros(root);
    if !size.is_null() {
        *size = a.dag_size(root)
    }
    match codec(&mut a, root) {
        Ok(v) => output(&v.to_le_bytes(), out, cap),
        Err(_) => -1,
    }
}
/// # Safety
/// Input spans n bytes. Output is null or spans cap writable bytes.
#[no_mangle]
pub unsafe extern "C" fn eml_tree_godel_encode_bytes(
    p: *const u8,
    n: usize,
    out: *mut u8,
    cap: usize,
) -> isize {
    encode(p, n, out, cap, std::ptr::null_mut(), tree_godel_encode)
}
/// # Safety
/// Input spans n bytes. Output spans cap bytes or is null. size is optional and writable.
#[no_mangle]
pub unsafe extern "C" fn eml_dag_godel_encode_bytes(
    p: *const u8,
    n: usize,
    out: *mut u8,
    cap: usize,
    size: *mut u32,
) -> isize {
    encode(p, n, out, cap, size, dag_godel_encode)
}
macro_rules! decoder {
    ($name:ident,$codec:ident) => {
        /// # Safety
        /// Input spans n bytes. Output is null or spans cap writable bytes.
        #[no_mangle]
        pub unsafe extern "C" fn $name(p: *const u8, n: usize, out: *mut u8, cap: usize) -> isize {
            let mut a = DagArena::new();
            let Ok(bytes) = input(p, n) else { return -1 };
            let Ok(root) = $codec(&mut a, &BigUint::from_le_bytes(bytes)) else {
                return -1;
            };
            let len = a.metadata(root).tree_nodes;
            if len > isize::MAX as u64 {
                return -1;
            }
            if out.is_null() || cap < len as usize {
                return len as isize;
            }
            output(&a.serialize_tree(root), out, cap)
        }
    };
}
decoder!(eml_tree_godel_decode_bytes, tree_godel_decode);
decoder!(eml_dag_godel_decode_bytes, dag_godel_decode);
/// # Safety
/// Optional column buffers hold max_cards entries, offsets holds max_cards+1,
/// and stats holds four u64s (candidates, bad, ambiguous, total blob bytes).
/// Returns total cards. Insufficient capacity leaves all card columns untouched.
#[no_mangle]
pub unsafe extern "C" fn eml_build_godel_cards(
    leaves: *const u8,
    n_leaves: usize,
    max_internals: usize,
    px: *const Complex,
    py: *const Complex,
    pz: *const Complex,
    n_probes: usize,
    bits: u32,
    tiny: f64,
    out_keys: *mut u64,
    out_dag_sizes: *mut u32,
    out_tree_internals: *mut u32,
    out_depths: *mut u32,
    out_class_sizes: *mut u64,
    out_tree_blobs: *mut u8,
    tree_blob_cap: usize,
    out_tree_offsets: *mut u32,
    max_cards: usize,
    out_stats: *mut u64,
) -> isize {
    let (Ok(l), Ok(x), Ok(y)) = (
        input(leaves, n_leaves),
        input(px, n_probes),
        input(py, n_probes),
    ) else {
        return -1;
    };
    let Ok(deck) = GodelCardDeck::build(
        l,
        max_internals,
        x,
        y,
        input(pz, n_probes).ok(),
        bits,
        tiny,
        CanonicalMode::DagCanonical,
    ) else {
        return -1;
    };
    let total = deck
        .cards
        .iter()
        .map(|c| c.canonical_tree_bytes.len())
        .sum::<usize>();
    if total > u32::MAX as usize {
        return -1;
    }
    if !out_stats.is_null() {
        std::ptr::copy_nonoverlapping(
            [deck.candidates, deck.bad, deck.ambiguous, total as u64].as_ptr(),
            out_stats,
            4,
        )
    }
    let count = deck.cards.len();
    if count > max_cards || (!out_tree_blobs.is_null() && total > tree_blob_cap) {
        return count as isize;
    }
    let mut offset = 0;
    for (i, c) in deck.cards.iter().enumerate() {
        macro_rules! put {
            ($p:expr,$v:expr) => {
                if !$p.is_null() {
                    *$p.add(i) = $v
                }
            };
        }
        put!(out_keys, c.value_key);
        put!(out_dag_sizes, c.dag_size);
        put!(out_depths, c.depth);
        put!(out_class_sizes, c.class_size);
        put!(out_tree_internals, c.tree_internals as u32);
        put!(out_tree_offsets, offset as u32);
        if !out_tree_blobs.is_null() {
            std::ptr::copy_nonoverlapping(
                c.canonical_tree_bytes.as_ptr(),
                out_tree_blobs.add(offset),
                c.canonical_tree_bytes.len(),
            )
        }
        offset += c.canonical_tree_bytes.len()
    }
    if !out_tree_offsets.is_null() {
        *out_tree_offsets.add(count) = offset as u32
    }
    count as isize
}
#[test]
fn mining_preserves_class_counts_and_laws() {
    let x = [Complex(1., 0.)];
    for mode in [CanonicalMode::DagCanonical, CanonicalMode::TreeCanonical] {
        let mut deck = GodelCardDeck::build(&[1, 0], 2, &x, &x, None, 36, 1e-10, mode).unwrap();
        assert_eq!(deck.candidates, 22);
        assert_eq!(
            deck.cards.iter().map(|c| c.class_size).sum::<u64>() + deck.bad + deck.ambiguous,
            22
        );
        let one = &mut deck.cards[0];
        assert_eq!(one.class_size, 2);
        assert_eq!(one.canonical_tree_bytes, [0]);
        assert!(one.tree_godel_id(&mut deck.arena).unwrap().is_zero());
        assert!(one.dag_godel_id(&mut deck.arena).unwrap().is_zero());
        assert!(!deck.laws.is_empty())
    }
}
