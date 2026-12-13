//! Multi-output model comparison. Model bits correspond to zero-based model IDs.
//! Kernels rank by gates saved, motifs by pattern size times model support.
use crate::{
    dag::{DagArena, Node},
    godel::dag_godel_encode,
};
use std::{collections::HashMap, fmt::Write};

#[derive(Debug)]
pub struct SharedKernel {
    pub sub_dag_size: u32,
    pub tree_internals: u64,
    pub model_count: usize,
    pub models: Vec<u32>,
    pub dag_godel_hex: String,
    pub tree_hex: String,
}
#[derive(Debug)]
pub struct SharedMotif {
    pub pattern: String,
    pub pattern_internals: u32,
    pub hole_count: usize,
    pub model_count: usize,
    pub models: Vec<u32>,
}
#[derive(Debug)]
pub struct Report {
    pub model_dag_sizes: Vec<u32>,
    pub model_tree_internals: Vec<u64>,
    pub joint_dag_size: u32,
    pub pairwise_shared: Vec<u32>,
    pub kernels: Vec<SharedKernel>,
    pub motifs: Vec<SharedMotif>,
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
    fn visit(&mut self, a: &DagArena, id: u32, depth: u8) {
        match a.node(id) {
            Node::Leaf(0) => self.text.push('1'),
            Node::Leaf(k @ 4..=7) => write!(self.text, "@{k}").unwrap(),
            Node::Eml(l, r) if depth > 0 => {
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
pub fn mine(n: usize, trees: &[(usize, &[u8])], limit: usize) -> Result<Report, &'static str> {
    if n == 0 || n > trees.len() || n > u32::MAX as usize {
        return Err("expected at least one tree per model");
    }
    let cells = n.checked_mul(n).ok_or("matrix too large")?;
    let mut a = DagArena::new();
    let mut totals = vec![0u64; n];
    let mut roots = Vec::with_capacity(trees.len());
    let mut seen = vec![false; n];
    for &(m, bytes) in trees {
        if m >= n {
            return Err("invalid model ID");
        }
        let id = a.deserialize_tree(bytes)?;
        let id = a.expand_macros(id);
        totals[m] = totals[m]
            .checked_add(a.metadata(id).tree_internals)
            .ok_or("tree count overflow")?;
        seen[m] = true;
        roots.push((m, id as usize));
    }
    if seen.contains(&false) {
        return Err("missing model");
    }
    let words = n.div_ceil(64);
    let nodes = roots.iter().map(|(_, id)| id + 1).max().unwrap();
    let mut reach = vec![vec![0u64; words]; nodes];
    for (m, id) in roots {
        reach[id][m / 64] |= 1 << (m % 64);
    }
    // Children precede parents in the intern table.
    for i in (0..nodes).rev() {
        if let Node::Eml(l, r) = a.node(i as u32) {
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
        let Node::Eml(l, r) = a.node(i as u32) else {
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
            if depth as u32 >= a.metadata(i as u32).depth {
                break;
            }
        }
    }
    let mut candidates = Vec::new();
    if limit > 0 {
        for (i, bits) in reach.iter().enumerate() {
            let id = i as u32;
            let count: u32 = bits.iter().map(|w| w.count_ones()).sum();
            if count < 2 || dominated[i] || !matches!(a.node(id), Node::Eml(..)) {
                continue;
            }
            let size = a.dag_size(id);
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
        ranked.push((rank, dag_godel_encode(&mut a, id)?.to_hex(), id));
    }
    ranked.sort_unstable();
    let kernels = ranked
        .into_iter()
        .take(limit)
        .map(|(std::cmp::Reverse((_, count, size)), key, id)| {
            let bytes = a.serialize_tree(id);
            let mut hex = String::with_capacity(bytes.len() * 2);
            for b in bytes {
                write!(hex, "{b:02x}").unwrap();
            }
            SharedKernel {
                sub_dag_size: size,
                tree_internals: a.metadata(id).tree_internals,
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
impl Report {
    pub fn json(&self) -> String {
        let mut s = format!(
            r#"{{"model_dag_sizes":{:?},"model_tree_internals":{:?},"joint_dag_size":{},"pairwise_shared":{:?},"kernels":["#,
            self.model_dag_sizes,
            self.model_tree_internals,
            self.joint_dag_size,
            self.pairwise_shared
        );
        for (i, k) in self.kernels.iter().enumerate() {
            if i > 0 {
                s.push(',');
            }
            write!(s,r#"{{"sub_dag_size":{},"tree_internals":{},"model_count":{},"models":{:?},"dag_godel_hex":"{}","tree_hex":"{}"}}"#,k.sub_dag_size,k.tree_internals,k.model_count,k.models,k.dag_godel_hex,k.tree_hex).unwrap();
        }
        s.push_str(r#"],"motifs":["#);
        for (i, m) in self.motifs.iter().enumerate() {
            if i > 0 {
                s.push(',');
            }
            write!(s,r#"{{"pattern":"{}","pattern_internals":{},"hole_count":{},"model_count":{},"models":{:?}}}"#,m.pattern,m.pattern_internals,m.hole_count,m.model_count,m.models).unwrap();
        }
        s.push_str("]}");
        s
    }
}
unsafe fn report(
    blobs: *const u8,
    offsets: *const u32,
    ids: *const u32,
    count: usize,
    n: usize,
    limit: usize,
) -> Option<Report> {
    if n == 0
        || count < n
        || count >= isize::MAX as usize / 4
        || offsets.is_null()
        || ids.is_null()
        || blobs.is_null()
    {
        return None;
    }
    let offsets = std::slice::from_raw_parts(offsets, count + 1);
    if offsets[0] != 0 || offsets.windows(2).any(|v| v[0] >= v[1]) {
        return None;
    }
    let bytes = std::slice::from_raw_parts(blobs, *offsets.last()? as usize);
    let ids = std::slice::from_raw_parts(ids, count);
    let input: Vec<_> = ids
        .iter()
        .zip(offsets.windows(2))
        .map(|(&id, w)| (id as usize, &bytes[w[0] as usize..w[1] as usize]))
        .collect();
    mine(n, &input, limit).ok()
}
/// # Safety
/// Supply count+1 offsets, count IDs and readable bytes through the final
/// offset. Disjoint outputs must hold n, n, n*n, and one element respectively.
#[no_mangle]
pub unsafe extern "C" fn eml_commonalities_matrix(
    blobs: *const u8,
    offsets: *const u32,
    ids: *const u32,
    count: usize,
    n: usize,
    sizes: *mut u32,
    totals: *mut u64,
    matrix: *mut u32,
    joint: *mut u32,
) -> std::ffi::c_int {
    if sizes.is_null() || totals.is_null() || matrix.is_null() || joint.is_null() {
        return -1;
    }
    let Some(r) = report(blobs, offsets, ids, count, n, 0) else {
        return -1;
    };
    std::ptr::copy_nonoverlapping(r.model_dag_sizes.as_ptr(), sizes, n);
    std::ptr::copy_nonoverlapping(r.model_tree_internals.as_ptr(), totals, n);
    std::ptr::copy_nonoverlapping(r.pairwise_shared.as_ptr(), matrix, n * n);
    *joint = r.joint_dag_size;
    0
}
/// # Safety
/// Same input contract as the matrix function. Non-null out must be writable
/// for cap bytes. Null or undersized buffers are left untouched.
#[no_mangle]
pub unsafe extern "C" fn eml_commonalities_report_json(
    blobs: *const u8,
    offsets: *const u32,
    ids: *const u32,
    count: usize,
    n: usize,
    limit: usize,
    out: *mut u8,
    cap: usize,
) -> isize {
    let Some(r) = report(blobs, offsets, ids, count, n, limit) else {
        return -1;
    };
    let s = r.json();
    if !out.is_null() && cap >= s.len() {
        std::ptr::copy_nonoverlapping(s.as_ptr(), out, s.len());
    }
    s.len() as isize
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn maximal_kernels_across_word_boundary_and_outputs() {
        let parent = [255, 255, 255, 1, 0, 1, 2];
        let child = &parent[1..6];
        let mut trees: Vec<_> = (0..66)
            .map(|m| (m, if m == 65 { child } else { &parent }))
            .collect();
        trees.push((0, child));
        let r = mine(66, &trees, 16).unwrap();
        assert_eq!(r.joint_dag_size, 3);
        assert_eq!(r.model_tree_internals[0], 5);
        assert_eq!(r.pairwise_shared[64 * 66 + 65], 2);
        assert_eq!(r.kernels.len(), 2);
        assert_eq!(r.kernels[0].models, (0..65).collect::<Vec<_>>());
        assert_eq!(r.kernels[1].models, (0..66).collect::<Vec<_>>());
        assert_eq!(r.kernels[1].tree_hex, "ffff010001");
        let motif = r
            .motifs
            .iter()
            .find(|m| m.pattern == "E(E(#0,1),#0)")
            .unwrap();
        assert_eq!(motif.model_count, 66);
        assert_eq!(motif.hole_count, 1);
    }

    #[test]
    fn ffi_validates_offsets_and_sizes_without_partial_writes() {
        let blobs = [255, 1, 0, 255, 2, 0];
        let offsets = [0, 3, 6];
        let ids = [0, 1];
        let json = |offsets: &[u32], out: *mut u8, cap| unsafe {
            eml_commonalities_report_json(
                blobs.as_ptr(),
                offsets.as_ptr(),
                ids.as_ptr(),
                2,
                2,
                10,
                out,
                cap,
            )
        };
        let len = json(&offsets, std::ptr::null_mut(), 0) as usize;
        let mut buf = vec![42; len + 1];
        assert_eq!(json(&offsets, buf.as_mut_ptr(), len - 1), len as isize);
        assert!(buf.iter().all(|&v| v == 42));
        assert_eq!(json(&offsets, buf.as_mut_ptr(), len), len as isize);
        assert_eq!(buf[len], 42);
        for bad in [[1, 3, 6], [0, 4, 3], [0, 2, 6], [0, 3, 3]] {
            assert_eq!(json(&bad, std::ptr::null_mut(), 0), -1);
        }
        assert!(mine(2, &[(0, &[1]), (0, &[1])], 10).is_err());
    }
}
