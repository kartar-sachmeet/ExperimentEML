//! Arbitrary-index EML trees and canonical ordered, multi-root DAGs.
use crate::{
    bigint::BigUint,
    commonalities::{Report, SharedKernel, SharedMotif},
    dag::DagArena,
};
use std::{
    collections::{HashMap, HashSet},
    fmt::Write,
};

type Res<T> = Result<T, &'static str>;
#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash)]
pub enum NodeN {
    One,
    MacroI,
    Var(u32),
    Eml(u32, u32),
}
#[derive(Default)]
pub struct DagArenaN {
    nodes: Vec<NodeN>,
    index: HashMap<NodeN, u32>,
    expanded: HashMap<u32, u32>,
    compact_i: Option<u32>,
}
fn put(mut n: u64, out: &mut Vec<u8>) {
    while n >= 128 {
        out.push(n as u8 | 128);
        n >>= 7;
    }
    out.push(n as u8);
}
fn get(data: &mut &[u8]) -> Res<u64> {
    let mut n = 0;
    for shift in (0..64).step_by(7) {
        let (&b, rest) = data.split_first().ok_or("truncated ULEB128")?;
        *data = rest;
        if shift == 63 && b > 1 {
            return Err("ULEB128 overflow");
        }
        n |= u64::from(b & 127) << shift;
        if b < 128 {
            return Ok(n);
        }
    }
    Err("ULEB128 overflow")
}
impl DagArenaN {
    pub fn new() -> Self {
        Self::default()
    }
    pub fn node(&self, id: u32) -> NodeN {
        self.nodes[id as usize]
    }
    pub fn intern(&mut self, node: NodeN) -> u32 {
        *self.index.entry(node).or_insert_with(|| {
            let id = self.nodes.len().try_into().expect("arena exhausted");
            self.nodes.push(node);
            id
        })
    }
    pub fn deserialize_tree_n(&mut self, mut wire: &[u8]) -> Res<u32> {
        let mut left = Vec::new();
        loop {
            let (&tag, rest) = wire.split_first().ok_or("incomplete prefix tree")?;
            wire = rest;
            let node = match tag {
                0 => NodeN::One,
                1..=3 => NodeN::Var(u32::from(tag) - 1),
                8 => NodeN::MacroI,
                254 => NodeN::Var(
                    get(&mut wire)?
                        .try_into()
                        .map_err(|_| "variable exceeds u32")?,
                ),
                255 => {
                    left.push(None);
                    continue;
                }
                _ => return Err("invalid tree token"),
            };
            let mut id = self.intern(node);
            loop {
                match left.last_mut() {
                    Some(slot @ None) => {
                        *slot = Some(id);
                        break;
                    }
                    Some(Some(l)) => {
                        id = self.intern(NodeN::Eml(*l, id));
                        left.pop();
                    }
                    None => {
                        return if wire.is_empty() {
                            Ok(id)
                        } else {
                            Err("trailing prefix bytes")
                        }
                    }
                }
            }
        }
    }
    pub fn serialize_tree_n(&self, id: u32) -> Vec<u8> {
        let mut out = vec![];
        let mut todo = vec![id];
        while let Some(id) = todo.pop() {
            match self.node(id) {
                NodeN::One => out.push(0),
                NodeN::MacroI => out.push(8),
                NodeN::Var(i) if i < 3 => out.push(i as u8 + 1),
                NodeN::Var(i) => {
                    out.push(254);
                    put(i.into(), &mut out);
                }
                NodeN::Eml(l, r) => {
                    out.push(255);
                    todo.extend([r, l]);
                }
            }
        }
        out
    }
    pub(crate) fn postorder(&self, roots: &[u32]) -> Vec<u32> {
        let mut seen = HashSet::new();
        let mut stack: Vec<_> = roots.iter().rev().map(|&id| (id, false)).collect();
        let mut order = vec![];
        while let Some((id, done)) = stack.pop() {
            if done {
                order.push(id)
            } else if seen.insert(id) {
                stack.push((id, true));
                if let NodeN::Eml(l, r) = self.node(id) {
                    stack.extend([(r, false), (l, false)]);
                }
            }
        }
        order
    }
    pub fn expand_macros(&mut self, id: u32) -> u32 {
        if let Some(&v) = self.expanded.get(&id) {
            return v;
        }
        for n in self.postorder(&[id]) {
            if self.expanded.contains_key(&n) {
                continue;
            }
            let v = match self.node(n) {
                NodeN::MacroI => {
                    if let Some(i) = self.compact_i {
                        i
                    } else {
                        let mut legacy = DagArena::new();
                        let i = legacy.i_compact_tree();
                        let v = self.deserialize_tree_n(&legacy.serialize_tree(i)).unwrap();
                        self.compact_i = Some(v);
                        v
                    }
                }
                NodeN::Eml(l, r) => self.intern(NodeN::Eml(self.expanded[&l], self.expanded[&r])),
                _ => n,
            };
            self.expanded.insert(n, v);
        }
        self.expanded[&id]
    }
    pub fn dag_size_multi(&mut self, roots: &[u32]) -> u32 {
        let expanded: Vec<_> = roots.iter().map(|&r| self.expand_macros(r)).collect();
        self.postorder(&expanded)
            .iter()
            .filter(|&&id| matches!(self.node(id), NodeN::Eml(..)))
            .count() as u32
    }
}
struct Canonical {
    arity: u64,
    steps: Vec<(u64, u64)>,
    outputs: Vec<u64>,
}
impl Canonical {
    fn build(a: &mut DagArenaN, roots: &[u32], arity: Option<u64>) -> Res<Self> {
        if roots.is_empty() {
            return Err("empty output list");
        }
        let roots: Vec<_> = roots.iter().map(|&r| a.expand_macros(r)).collect();
        let order = a.postorder(&roots);
        let required = order
            .iter()
            .filter_map(|&id| {
                if let NodeN::Var(v) = a.node(id) {
                    Some(u64::from(v) + 1)
                } else {
                    None
                }
            })
            .max()
            .unwrap_or(0);
        let n = arity.unwrap_or(required);
        if n < required || n > 1u64 << 32 {
            return Err("variable outside declared arity");
        }
        let mut regs = HashMap::new();
        let mut steps = vec![];
        for id in order {
            let reg = match a.node(id) {
                NodeN::One => 0,
                NodeN::Var(i) => u64::from(i) + 1,
                NodeN::Eml(l, r) => {
                    steps.push((regs[&l], regs[&r]));
                    n + steps.len() as u64
                }
                NodeN::MacroI => unreachable!(),
            };
            regs.insert(id, reg);
        }
        Ok(Self {
            arity: n,
            steps,
            outputs: roots.iter().map(|id| regs[id]).collect(),
        })
    }
    fn number(&self) -> BigUint {
        let mut bytes = vec![];
        put(self.arity, &mut bytes);
        put(self.steps.len() as u64, &mut bytes);
        for &(l, r) in &self.steps {
            put(l, &mut bytes);
            put(r, &mut bytes);
        }
        for &r in &self.outputs {
            put(r, &mut bytes);
        }
        bytes.push(1);
        BigUint::from_le_bytes(&bytes)
    }
}
pub fn dagn_godel_encode(a: &mut DagArenaN, roots: &[u32], num_vars: Option<u64>) -> Res<BigUint> {
    Ok(Canonical::build(a, roots, num_vars)?.number())
}
pub fn dagn_godel_decode(a: &mut DagArenaN, code: &BigUint) -> Res<(u64, Vec<u32>)> {
    let data = code.to_le_bytes();
    let mut wire = data.strip_suffix(&[1]).ok_or("invalid DAG sentinel")?;
    let n = get(&mut wire)?;
    if n > 1u64 << 32 {
        return Err("invalid arity");
    }
    let gates = get(&mut wire)?;
    if gates > wire.len() as u64 / 2 {
        return Err("truncated DAG");
    }
    let mut nodes = vec![];
    let lookup = |a: &mut DagArenaN, v: u64, nodes: &[u32]| -> Res<u32> {
        if v == 0 {
            Ok(a.intern(NodeN::One))
        } else if v <= n {
            Ok(a.intern(NodeN::Var((v - 1) as u32)))
        } else {
            nodes
                .get(usize::try_from(v - n - 1).map_err(|_| "invalid register")?)
                .copied()
                .ok_or("forward or invalid register")
        }
    };
    for _ in 0..gates {
        let l = lookup(a, get(&mut wire)?, &nodes)?;
        let r = lookup(a, get(&mut wire)?, &nodes)?;
        nodes.push(a.intern(NodeN::Eml(l, r)));
    }
    let mut roots = vec![];
    while !wire.is_empty() {
        roots.push(lookup(a, get(&mut wire)?, &nodes)?);
    }
    if dagn_godel_encode(a, &roots, Some(n))? != *code {
        return Err("noncanonical DAG");
    }
    Ok((n, roots))
}
#[derive(Debug, Clone)]
pub struct WavefrontPlanN {
    pub num_vars: u32,
    pub levels: Vec<Vec<(u32, u32, u32)>>,
    pub output_regs: Vec<u32>,
    pub registers: usize,
}
impl WavefrontPlanN {
    /// Color closed lifetimes for a single forward evaluation. A wave's
    /// operands remain live until every destination has been assigned.
    pub fn forward_slots(&self) -> Self {
        let inputs = self.num_vars as usize + 1;
        let mut last = vec![0; self.registers];
        for (wave, level) in self.levels.iter().enumerate() {
            for &(dst, l, r) in level {
                for reg in [dst, l, r] {
                    last[reg as usize] = wave + 1;
                }
            }
        }
        for &root in &self.output_regs {
            last[root as usize] = self.levels.len() + 1;
        }
        let mut retire = vec![Vec::new(); self.levels.len() + 2];
        for (reg, wave) in last.into_iter().enumerate() {
            retire[wave].push(reg);
        }
        let mut slots = vec![0; self.registers];
        for (i, slot) in slots[..inputs].iter_mut().enumerate() {
            *slot = i as u32;
        }
        let mut registers = inputs;
        let mut free = Vec::new();
        let mut levels = Vec::new();
        for (wave, level) in self.levels.iter().enumerate() {
            free.extend(retire[wave].iter().map(|&reg| slots[reg]));
            let mut ops = Vec::with_capacity(level.len());
            for &(dst, l, r) in level {
                let slot = free.pop().unwrap_or_else(|| {
                    registers += 1;
                    (registers - 1) as u32
                });
                slots[dst as usize] = slot;
                ops.push((slot, slots[l as usize], slots[r as usize]));
            }
            levels.push(ops);
        }
        Self {
            num_vars: self.num_vars,
            registers,
            levels,
            output_regs: self
                .output_regs
                .iter()
                .map(|&r| slots[r as usize])
                .collect(),
        }
    }

    pub fn from_arena(a: &mut DagArenaN, roots: &[u32], num_vars: u32) -> Res<Self> {
        let c = Canonical::build(a, roots, Some(num_vars.into()))?;
        let base = num_vars as usize + 1;
        let registers = base + c.steps.len();
        if registers > u32::MAX as usize {
            return Err("register overflow");
        }
        let mut depths = vec![];
        let mut levels: Vec<Vec<_>> = vec![];
        for (i, (l, r)) in c.steps.into_iter().enumerate() {
            let depth = |r: u64| {
                if (r as usize) < base {
                    0
                } else {
                    depths[r as usize - base]
                }
            };
            let d = 1 + depth(l).max(depth(r));
            depths.push(d);
            levels.resize_with(d.max(levels.len()), Vec::new);
            levels[d - 1].push(((base + i) as u32, l as u32, r as u32));
        }
        Ok(Self {
            num_vars,
            levels,
            registers,
            output_regs: c.outputs.into_iter().map(|v| v as u32).collect(),
        })
    }
    pub fn new(trees: &[&[u8]], num_vars: u32) -> Res<Self> {
        let mut a = DagArenaN::new();
        let roots = trees
            .iter()
            .map(|b| a.deserialize_tree_n(b))
            .collect::<Res<Vec<_>>>()?;
        Self::from_arena(&mut a, &roots, num_vars)
    }
}
fn members(bits: &[u64]) -> impl Iterator<Item = usize> + '_ {
    bits.iter().enumerate().flat_map(|(i, &word)| {
        let mut mask = word;
        std::iter::from_fn(move || {
            if mask == 0 {
                return None;
            }
            let bit = mask.trailing_zeros();
            mask &= mask - 1;
            Some(64 * i + bit as usize)
        })
    })
}
fn merge(dst: &mut [u64], src: &[u64]) {
    for (a, b) in dst.iter_mut().zip(src) {
        *a |= b;
    }
}
#[derive(Default)]
struct Pattern {
    text: String,
    holes: Vec<u32>,
    size: u32,
}
impl Pattern {
    fn visit(&mut self, a: &DagArenaN, id: u32, depth: u8) {
        match a.node(id) {
            NodeN::One => self.text.push('1'),
            NodeN::Eml(l, r) if depth > 0 => {
                self.size += 1;
                self.text.push_str("E(");
                self.visit(a, l, depth - 1);
                self.text.push(',');
                self.visit(a, r, depth - 1);
                self.text.push(')');
            }
            _ => {
                let index = self.holes.iter().position(|&v| v == id).unwrap_or_else(|| {
                    self.holes.push(id);
                    self.holes.len() - 1
                });
                write!(self.text, "#{index}").unwrap();
            }
        }
    }
}
pub fn analyze_commonalities_n(
    n: usize,
    trees: &[(usize, &[u8])],
    limit: usize,
) -> Result<Report, &'static str> {
    if n == 0 || n > trees.len() || n > u32::MAX as usize {
        return Err("expected at least one tree per model");
    }
    let cells = n.checked_mul(n).ok_or("matrix too large")?;
    let mut a = DagArenaN::new();
    let mut totals = vec![0u64; n];
    let mut roots = Vec::with_capacity(trees.len());
    let mut seen = vec![false; n];
    for &(m, bytes) in trees {
        if m >= n {
            return Err("invalid model ID");
        }
        let id = a.deserialize_tree_n(bytes)?;
        let id = a.expand_macros(id);
        seen[m] = true;
        roots.push((m, id as usize));
    }
    if seen.contains(&false) {
        return Err("missing model");
    }
    let mut internals: Vec<u64> = Vec::with_capacity(a.nodes.len());
    for &node in &a.nodes {
        let size = if let NodeN::Eml(l, r) = node {
            internals[l as usize]
                .checked_add(internals[r as usize])
                .and_then(|v| v.checked_add(1))
                .ok_or("tree size overflow")?
        } else {
            0
        };
        internals.push(size);
    }
    for &(m, id) in &roots {
        totals[m] = totals[m]
            .checked_add(internals[id])
            .ok_or("tree count overflow")?;
    }
    let words = n.div_ceil(64);
    let nodes = roots.iter().map(|(_, id)| id + 1).max().unwrap();
    let mut reach = vec![vec![0u64; words]; nodes];
    for (m, id) in roots {
        reach[id][m / 64] |= 1 << (m % 64);
    }
    // Children precede parents in the intern table.
    for i in (0..nodes).rev() {
        if let NodeN::Eml(l, r) = a.node(i as u32) {
            let (children, parent) = reach.split_at_mut(i);
            for child in [l, r] {
                merge(&mut children[child as usize], &parent[0]);
            }
        }
    }
    let mut joint = 0;
    let mut matrix = vec![0; cells];
    let mut dominated = vec![false; nodes];
    let mut patterns = HashMap::new();
    for (i, bits) in reach.iter().enumerate() {
        let NodeN::Eml(l, r) = a.node(i as u32) else {
            continue;
        };
        if bits.iter().all(|&v| v == 0) {
            continue;
        }
        joint += 1;
        for m in members(bits) {
            for j in members(bits) {
                matrix[m * n + j] += 1;
            }
        }
        if limit == 0 {
            continue;
        }
        for child in [l, r] {
            dominated[child as usize] |= reach[child as usize] == *bits;
        }
        for depth in 2..=4 {
            let mut p = Pattern::default();
            p.visit(&a, i as u32, depth);
            if p.size >= 2 && !p.holes.is_empty() {
                let entry = patterns
                    .entry(p.text)
                    .or_insert_with(|| (p.size, p.holes.len(), vec![0; words]));
                merge(&mut entry.2, bits);
            }
        }
    }
    let mut candidates = Vec::new();
    if limit > 0 {
        for (i, bits) in reach.iter().enumerate() {
            let id = i as u32;
            let count: u32 = bits.iter().map(|w| w.count_ones()).sum();
            if count < 2 || dominated[i] || !matches!(a.node(id), NodeN::Eml(..)) {
                continue;
            }
            let size = a.dag_size_multi(&[id]);
            if size >= 2 {
                candidates.push((
                    std::cmp::Reverse((u64::from(size) * u64::from(count - 1), count, size)),
                    id,
                ));
            }
        }
    }
    // DAG Gödel ID is independent of the order of input trees.
    let mut ranked = Vec::new();
    for (rank, id) in candidates {
        ranked.push((rank, dagn_godel_encode(&mut a, &[id], None)?.to_hex(), id));
    }
    ranked.sort_unstable();
    let kernels = ranked
        .into_iter()
        .take(limit)
        .map(|(std::cmp::Reverse((_, count, size)), key, id)| {
            let bytes = a.serialize_tree_n(id);
            let mut hex = String::with_capacity(bytes.len() * 2);
            for b in bytes {
                write!(hex, "{b:02x}").unwrap();
            }
            SharedKernel {
                sub_dag_size: size,
                tree_internals: internals[id as usize],
                model_count: count as usize,
                models: members(&reach[id as usize]).map(|v| v as u32).collect(),
                dag_godel_hex: key,
                tree_hex: hex,
            }
        })
        .collect();
    let mut motifs: Vec<_> = patterns
        .into_iter()
        .filter_map(|(pattern, (size, holes, bits))| {
            let models: Vec<_> = members(&bits).map(|v| v as u32).collect();
            (models.len() >= 2).then_some(SharedMotif {
                pattern,
                pattern_internals: size,
                hole_count: holes,
                model_count: models.len(),
                models,
            })
        })
        .collect();
    let score = |m: &SharedMotif| {
        (
            m.model_count as u64 * u64::from(m.pattern_internals),
            m.model_count,
            m.pattern_internals,
        )
    };
    motifs.sort_unstable_by(|a, b| {
        score(b)
            .cmp(&score(a))
            .then_with(|| a.pattern.cmp(&b.pattern))
    });
    motifs.truncate(limit);
    Ok(Report {
        model_dag_sizes: (0..n).map(|m| matrix[m * n + m]).collect(),
        model_tree_internals: totals,
        joint_dag_size: joint,
        pairwise_shared: matrix,
        kernels,
        motifs,
    })
}

pub(crate) unsafe fn forest<'a>(
    blobs: *const u8,
    offsets: *const u32,
    m: usize,
) -> Res<Vec<&'a [u8]>> {
    if blobs.is_null() || offsets.is_null() || m == 0 || m >= isize::MAX as usize / 4 {
        return Err("invalid tree buffers");
    }
    let off = std::slice::from_raw_parts(offsets, m + 1);
    if off[0] != 0 || off.windows(2).any(|v| v[0] >= v[1]) {
        return Err("invalid offsets");
    }
    let data = std::slice::from_raw_parts(blobs, off[m] as usize);
    Ok(off
        .windows(2)
        .map(|p| &data[p[0] as usize..p[1] as usize])
        .collect())
}
unsafe fn sized(bytes: &[u8], out: *mut u8, cap: usize) -> isize {
    if !out.is_null() && cap >= bytes.len() {
        std::ptr::copy_nonoverlapping(bytes.as_ptr(), out, bytes.len());
    }
    bytes.len() as isize
}
/// # Safety
/// Provide m+1 offsets into blobs. A non-null output holds cap bytes.
#[no_mangle]
pub unsafe extern "C" fn eml_dagn_encode(
    blobs: *const u8,
    off: *const u32,
    m: usize,
    arity: u64,
    out: *mut u8,
    cap: usize,
) -> isize {
    let encode = || {
        let mut a = DagArenaN::new();
        let roots = forest(blobs, off, m)?
            .into_iter()
            .map(|t| a.deserialize_tree_n(t))
            .collect::<Res<Vec<_>>>()?;
        dagn_godel_encode(&mut a, &roots, (arity != u64::MAX).then_some(arity))
    };
    encode().map_or(-1, |v| sized(&v.to_le_bytes(), out, cap))
}
/// # Safety
/// data points to n little-endian bytes. Validate and rebuild the canonical DAG.
#[no_mangle]
pub unsafe extern "C" fn eml_dagn_decode(data: *const u8, n: usize) -> i32 {
    if data.is_null() || n == 0 || n > isize::MAX as usize {
        return -1;
    }
    let code = BigUint::from_le_bytes(std::slice::from_raw_parts(data, n));
    dagn_godel_decode(&mut DagArenaN::new(), &code).map_or(-1, |_| 0)
}
/// # Safety
/// Provide m+1 offsets, m IDs and a non-null destination of cap bytes or null.
#[no_mangle]
pub unsafe extern "C" fn eml_commonalities_n(
    blobs: *const u8,
    off: *const u32,
    ids: *const u32,
    m: usize,
    n: usize,
    k: usize,
    out: *mut u8,
    cap: usize,
) -> isize {
    if ids.is_null() {
        return -1;
    }
    let Ok(trees) = forest(blobs, off, m) else {
        return -1;
    };
    let entries: Vec<_> = std::slice::from_raw_parts(ids, m)
        .iter()
        .zip(trees)
        .map(|(&i, t)| (i as usize, t))
        .collect();
    analyze_commonalities_n(n, &entries, k).map_or(-1, |v| sized(v.json().as_bytes(), out, cap))
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn sparse_variables_shared_roots_and_macro() {
        let mut a = DagArenaN::new();
        let i = a.intern(NodeN::MacroI);
        assert_eq!(a.dag_size_multi(&[i, i]), 24);
        let v = a.intern(NodeN::Var(u32::MAX));
        let t = a.intern(NodeN::Eml(i, v));
        let code = dagn_godel_encode(&mut a, &[t, v, t], None).unwrap();
        let (arity, roots) = dagn_godel_decode(&mut a, &code).unwrap();
        assert_eq!(arity, 1u64 << 32);
        assert_eq!(roots, vec![a.expand_macros(t), v, a.expand_macros(t)]);
        assert!(code.bit_len() < 5000);
    }
    #[test]
    fn noncanonical_or_invalid_registers_rejected() {
        for bytes in [
            &[0, 1, 0, 1, 1, 1][..],
            &[0, 1, 0, 0, 0, 1],
            &[0, 0, 1],
            &[0, 0, 2, 1],
            &[128, 0, 0, 0, 1],
        ] {
            assert!(
                dagn_godel_decode(&mut DagArenaN::new(), &BigUint::from_le_bytes(bytes)).is_err()
            );
        }
    }
}
