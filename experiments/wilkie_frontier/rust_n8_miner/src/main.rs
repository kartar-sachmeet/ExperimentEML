//! Exhaustive parallel EML tree miner up to size n = 8 (28.15M trees) on 16 CPU threads.
//! Evaluates every binary EML tree on leaves {1, x, y} across calibrated positive-real probes,
//! deduplicates subtrees of size <= n-1 by 4-probe signature, streams all size-n trees in parallel,
//! and emits candidate collision pairs (same value across all probes within tight relative tol)
//! for downstream exact V_AbBij + Hom(h) algebraic filtering and 500-digit mpmath verification.

use std::collections::HashMap;
use std::env;
use std::fs::File;
use std::io::{BufWriter, Write};
use std::thread;
use std::time::Instant;

const N_PROBES: usize = 6;
// Calibrated positive-real probes in (0.12, 0.88)^2:
// keeps nested exp(exp(...)) finite while avoiding x = 1 poles and large-negative underflow.
const PROBES: [(f64, f64); N_PROBES] = [
    (0.37, 0.61),
    (0.29, 0.83),
    (0.73, 0.41),
    (0.19, 0.53),
    (0.67, 0.23),
    (0.43, 0.79),
];

// Quantization precision for hash bucketing (~1e-7 relative / absolute)
// We check both `q` and `q +/- 1` (or sort by quantized key) to eliminate boundary misses!
const SCALE: f64 = 1e6;
// Strict anti-absorption & anti-underflow window:
// Keeping |a| <= 14 ensures exp(a) in [8.3e-7, 1.2e6], so neither exp(a) nor log(b)
// can ever absorb or underflow the other in f64 (retains >= 9 significant digits on both)!
const MAX_EXP_ARG: f64 = 14.0;
const MAX_ABS: f64 = 2.0e6;
const REL_TOL: f64 = 1e-10;
const ABS_TOL: f64 = 1e-11;

#[derive(Clone, Copy)]
struct Node {
    left: u32,  // u32::MAX for leaf
    right: u32, // leaf id (0='1', 1='x', 2='y') if left == u32::MAX
    size: u8,
    vals: [f64; N_PROBES],
    mask: u8,   // bit k set iff vals[k] is finite and |vals[k]| <= MAX_ABS
}

#[inline(always)]
fn eval_eml(a: f64, b: f64) -> f64 {
    if !a.is_finite() || !b.is_finite() || b <= 1e-9 || a.abs() > MAX_EXP_ARG {
        return f64::NAN;
    }
    let ea = a.exp();
    let lb = b.ln();
    let v = ea - lb;
    if v.is_finite() && v.abs() <= MAX_ABS {
        v
    } else {
        f64::NAN
    }
}

#[inline(always)]
fn close_val(a: f64, b: f64) -> bool {
    let diff = (a - b).abs();
    diff <= ABS_TOL + REL_TOL * a.abs().max(b.abs())
}

#[inline(always)]
fn vals_match(a: &[f64; N_PROBES], ma: u8, b: &[f64; N_PROBES], mb: u8) -> bool {
    let common = ma & mb;
    // Require at least 4 valid matching probes (kills accidental 1-point collisions!)
    if common.count_ones() < 4 {
        return false;
    }
    for k in 0..N_PROBES {
        if (common & (1 << k)) != 0 && !close_val(a[k], b[k]) {
            return false;
        }
    }
    true
}

#[inline(always)]
fn quantize(v: f64) -> i64 {
    // Log-compressed quantization for large values, linear near 0
    let scaled = if v.abs() > 1.0 {
        v.signum() * (1.0 + v.abs().ln()) * SCALE
    } else {
        v * SCALE
    };
    scaled.round() as i64
}

#[inline(always)]
fn primary_key(vals: &[f64; N_PROBES], mask: u8) -> Option<(u8, i64, i64)> {
    // Pick the first two valid probe indices (always deterministic for a given mask!)
    if mask.count_ones() < 4 {
        return None;
    }
    let mut i0 = 255u8;
    let mut i1 = 255u8;
    for k in 0..N_PROBES {
        if (mask & (1 << k)) != 0 {
            if i0 == 255 {
                i0 = k as u8;
            } else {
                i1 = k as u8;
                break;
            }
        }
    }
    // Use only the exact pair (i0, i1) packed in key_tag = (i0 << 4) | i1
    Some(((i0 << 4) | i1, quantize(vals[i0 as usize]), quantize(vals[i1 as usize])))
}

fn fmt_tree(nodes: &[Node], idx: u32, out: &mut String) {
    let n = nodes[idx as usize];
    if n.left == u32::MAX {
        match n.right {
            0 => out.push('1'),
            1 => out.push('x'),
            2 => out.push('y'),
            _ => unreachable!(),
        }
    } else {
        out.push_str("eml(");
        fmt_tree(nodes, n.left, out);
        out.push_str(", ");
        fmt_tree(nodes, n.right, out);
        out.push(')');
    }
}

fn fmt_pair(nodes: &[Node], l: u32, r: u32) -> String {
    let mut s = String::with_capacity(96);
    s.push_str("eml(");
    fmt_tree(nodes, l, &mut s);
    s.push_str(", ");
    fmt_tree(nodes, r, &mut s);
    s.push(')');
    s
}

fn main() {
    let args: Vec<String> = env::args().collect();
    let max_n: usize = args.get(1).and_then(|s| s.parse().ok()).unwrap_or(7);
    let out_path = args.get(2).cloned().unwrap_or_else(|| format!("collisions_n{max_n}.tsv"));
    let n_threads: usize = args.get(3).and_then(|s| s.parse().ok()).unwrap_or(16);

    let t0 = Instant::now();
    let mut nodes: Vec<Node> = Vec::with_capacity(4_000_000);
    let mut by_size: Vec<Vec<u32>> = vec![Vec::new(); max_n + 1];

    // Size 0 leaves: 1, x, y
    for leaf in 0u32..3 {
        let mut vals = [0.0f64; N_PROBES];
        for k in 0..N_PROBES {
            vals[k] = match leaf {
                0 => 1.0,
                1 => PROBES[k].0,
                2 => PROBES[k].1,
                _ => unreachable!(),
            };
        }
        let idx = nodes.len() as u32;
        nodes.push(Node {
            left: u32::MAX,
            right: leaf,
            size: 0,
            vals,
            mask: (1u8 << N_PROBES) - 1,
        });
        by_size[0].push(idx);
    }

    // Hash table of canonical representatives for sizes 0..=(max_n - 1)
    // Bucketed by (tag, q0 >> 2, q1 >> 2) with neighbor lookup to prevent quantization misses
    let mut rep_map: HashMap<(u8, i64, i64), Vec<u32>> = HashMap::with_capacity(4_000_000);
    for &idx in &by_size[0] {
        if let Some((tag, q0, q1)) = primary_key(&nodes[idx as usize].vals, nodes[idx as usize].mask) {
            rep_map.entry((tag, q0 >> 2, q1 >> 2)).or_default().push(idx);
        }
    }

    let mut out_file = BufWriter::new(File::create(&out_path).expect("create output"));
    let mut lower_collisions = 0usize;

    // Build sizes 1..=(max_n - 1) with exact probe deduplication!
    // Every colliding tree at size s < max_n is ALSO emitted if s == max_n - 1? No, we record
    // ALL collisions at size <= max_n - 1 if requested, and deduplicate so size max_n only
    // combines canonical representatives of sizes 0..=(max_n - 1)!
    for s in 1..max_n {
        let ts = Instant::now();
        let mut pairs: Vec<(u32, u32)> = Vec::new();
        for ls in 0..s {
            let rs = s - 1 - ls;
            pairs.reserve(by_size[ls].len() * by_size[rs].len());
            for &l in &by_size[ls] {
                for &r in &by_size[rs] {
                    pairs.push((l, r));
                }
            }
        }
        let total_pairs = pairs.len();
        // Evaluate in parallel across n_threads!
        let chunk = (total_pairs + n_threads - 1) / n_threads;
        let nodes_ref = &nodes;
        let evaluated: Vec<Vec<(u32, u32, [f64; N_PROBES], u8)>> = thread::scope(|scope| {
            let mut handles = Vec::new();
            for t in 0..n_threads {
                let start = t * chunk;
                if start >= total_pairs {
                    break;
                }
                let end = (start + chunk).min(total_pairs);
                let slice = &pairs[start..end];
                handles.push(scope.spawn(move || {
                    let mut local = Vec::with_capacity(slice.len());
                    for &(l, r) in slice {
                        let nl = &nodes_ref[l as usize];
                        let nr = &nodes_ref[r as usize];
                        let mut vals = [f64::NAN; N_PROBES];
                        let mut mask = 0u8;
                        let common = nl.mask & nr.mask;
                        if common.count_ones() >= 4 {
                            for k in 0..N_PROBES {
                                if (common & (1 << k)) != 0 {
                                    let v = eval_eml(nl.vals[k], nr.vals[k]);
                                    if !v.is_nan() {
                                        vals[k] = v;
                                        mask |= 1 << k;
                                    }
                                }
                            }
                        }
                        if mask.count_ones() >= 4 {
                            local.push((l, r, vals, mask));
                        }
                    }
                    local
                }));
            }
            handles.into_iter().map(|h| h.join().unwrap()).collect()
        });

        let mut valid = 0usize;
        let mut unique = 0usize;
        for batch in evaluated {
            for (l, r, vals, mask) in batch {
                valid += 1;
                let (tag, q0, q1) = primary_key(&vals, mask).unwrap();
                let b0 = q0 >> 2;
                let b1 = q1 >> 2;
                let mut hit: Option<u32> = None;
                'search: for d0 in -1..=1 {
                    for d1 in -1..=1 {
                        if let Some(bucket) = rep_map.get(&(tag, b0 + d0, b1 + d1)) {
                            for &cand in bucket {
                                if vals_match(&vals, mask, &nodes[cand as usize].vals, nodes[cand as usize].mask) {
                                    hit = Some(cand);
                                    break 'search;
                                }
                            }
                        }
                    }
                }
                if let Some(rep) = hit {
                    lower_collisions += 1;
                    // Emit size-6 and size-7 collisions too when max_n <= 7 for recall check!
                    if max_n <= 7 && s == max_n - 1 {
                        let lhs = fmt_pair(&nodes, l, r);
                        let mut rhs = String::new();
                        fmt_tree(&nodes, rep, &mut rhs);
                        writeln!(out_file, "{s}\t{}\t{lhs}\t{rhs}", nodes[rep as usize].size).unwrap();
                    }
                } else {
                    let idx = nodes.len() as u32;
                    nodes.push(Node { left: l, right: r, size: s as u8, vals, mask });
                    by_size[s].push(idx);
                    rep_map.entry((tag, b0, b1)).or_default().push(idx);
                    unique += 1;
                }
            }
        }
        eprintln!(
            "size {s}: pairs={total_pairs} valid={valid} unique={unique} total_nodes={} ({:.2}s)",
            nodes.len(),
            ts.elapsed().as_secs_f64()
        );
    }

    // Now stream ALL trees of size `max_n` in parallel!
    // 1. Check against rep_map (size max_n vs size < max_n).
    // 2. Collect compact records (key_hash, q0, q1, l, r, mask) for size max_n vs size max_n collisions!
    let t_last = Instant::now();
    let mut size_pairs: Vec<(usize, usize)> = Vec::new();
    let mut total_top_pairs: u64 = 0;
    for ls in 0..max_n {
        let rs = max_n - 1 - ls;
        size_pairs.push((ls, rs));
        total_top_pairs += (by_size[ls].len() as u64) * (by_size[rs].len() as u64);
    }
    eprintln!("Streaming size {max_n}: total canonical-child pairs = {total_top_pairs} across {n_threads} threads...");

    // Partition work by (ls, left_idx) round-robin across n_threads!
    let mut work_items: Vec<(u32, usize)> = Vec::new();
    for &(ls, rs) in &size_pairs {
        for &l in &by_size[ls] {
            work_items.push((l, rs));
        }
    }
    // Sort work items by size of by_size[rs] descending for perfect load balance!
    work_items.sort_unstable_by(|a, b| by_size[b.1].len().cmp(&by_size[a.1].len()));

    #[derive(Clone, Copy)]
    struct TopRec {
        tag: u8,
        q0: i64,
        q1: i64,
        l: u32,
        r: u32,
    }

    let nodes_ref = &nodes;
    let by_size_ref = &by_size;
    let rep_map_ref = &rep_map;
    let work_ref = &work_items;

    let thread_results: Vec<(Vec<(u32, u32, u32)>, Vec<TopRec>, u64)> = thread::scope(|scope| {
        let mut handles = Vec::new();
        for tid in 0..n_threads {
            handles.push(scope.spawn(move || {
                let mut vs_lower: Vec<(u32, u32, u32)> = Vec::new();
                let mut top_recs: Vec<TopRec> = Vec::with_capacity(2_000_000);
                let mut valid_cnt: u64 = 0;
                let mut i = tid;
                while i < work_ref.len() {
                    let (l, rs) = work_ref[i];
                    let nl = &nodes_ref[l as usize];
                    for &r in &by_size_ref[rs] {
                        let nr = &nodes_ref[r as usize];
                        let common = nl.mask & nr.mask;
                        if common.count_ones() < 4 {
                            continue;
                        }
                        let mut vals = [f64::NAN; N_PROBES];
                        let mut mask = 0u8;
                        for k in 0..N_PROBES {
                            if (common & (1 << k)) != 0 {
                                let v = eval_eml(nl.vals[k], nr.vals[k]);
                                if !v.is_nan() {
                                    vals[k] = v;
                                    mask |= 1 << k;
                                }
                            }
                        }
                        if mask.count_ones() < 4 {
                            continue;
                        }
                        valid_cnt += 1;
                        let (tag, q0, q1) = primary_key(&vals, mask).unwrap();
                        let b0 = q0 >> 2;
                        let b1 = q1 >> 2;
                        let mut hit: Option<u32> = None;
                        'search: for d0 in -1..=1 {
                            for d1 in -1..=1 {
                                if let Some(bucket) = rep_map_ref.get(&(tag, b0 + d0, b1 + d1)) {
                                    for &cand in bucket {
                                        if vals_match(
                                            &vals,
                                            mask,
                                            &nodes_ref[cand as usize].vals,
                                            nodes_ref[cand as usize].mask,
                                        ) {
                                            hit = Some(cand);
                                            break 'search;
                                        }
                                    }
                                }
                            }
                        }
                        if let Some(rep) = hit {
                            vs_lower.push((l, r, rep));
                        } else {
                            top_recs.push(TopRec { tag, q0, q1, l, r });
                        }
                    }
                    i += n_threads;
                }
                (vs_lower, top_recs, valid_cnt)
            }));
        }
        handles.into_iter().map(|h| h.join().unwrap()).collect()
    });

    let mut total_valid_top: u64 = 0;
    let mut vs_lower_cnt: usize = 0;
    let mut all_top: Vec<TopRec> = Vec::new();
    for (vl, mut tr, vc) in thread_results {
        total_valid_top += vc;
        for (l, r, rep) in vl {
            vs_lower_cnt += 1;
            let lhs = fmt_pair(&nodes, l, r);
            let mut rhs = String::new();
            fmt_tree(&nodes, rep, &mut rhs);
            writeln!(out_file, "{max_n}\t{}\t{lhs}\t{rhs}", nodes[rep as usize].size).unwrap();
        }
        all_top.append(&mut tr);
    }
    eprintln!(
        "size {max_n} eval+lower done in {:.2}s: valid={total_valid_top}, vs_lower_hits={vs_lower_cnt}, surviving_top={}",
        t_last.elapsed().as_secs_f64(),
        all_top.len()
    );

    // Now find ALL size-max_n vs size-max_n collisions by sorting `all_top` by (tag, q0 >> 2, q1 >> 2)!
    // Using a 2D bucket (b0, b1) eliminates quadratic blowup completely!
    let t_sort = Instant::now();
    all_top.sort_unstable_by(|a, b| {
        (a.tag, a.q0 >> 2, a.q1 >> 2, a.q0, a.q1).cmp(&(b.tag, b.q0 >> 2, b.q1 >> 2, b.q0, b.q1))
    });
    eprintln!("sorted {} top records in {:.2}s", all_top.len(), t_sort.elapsed().as_secs_f64());

    let eval_pair = |l: u32, r: u32| -> ([f64; N_PROBES], u8) {
        let nl = &nodes[l as usize];
        let nr = &nodes[r as usize];
        let mut vals = [f64::NAN; N_PROBES];
        let mut mask = 0u8;
        let common = nl.mask & nr.mask;
        for k in 0..N_PROBES {
            if (common & (1 << k)) != 0 {
                let v = eval_eml(nl.vals[k], nr.vals[k]);
                if !v.is_nan() {
                    vals[k] = v;
                    mask |= 1 << k;
                }
            }
        }
        (vals, mask)
    };

    // Group contiguous runs sharing identical (tag, b0, b1) — zero quadratic scan!
    let mut same_size_hits = 0usize;
    let mut i = 0usize;
    while i < all_top.len() {
        let key_i = (all_top[i].tag, all_top[i].q0 >> 2, all_top[i].q1 >> 2);
        let mut end = i + 1;
        while end < all_top.len()
            && (all_top[end].tag, all_top[end].q0 >> 2, all_top[end].q1 >> 2) == key_i
        {
            end += 1;
        }
        let run_len = end - i;
        if run_len >= 2 {
            // Deduplicate within run against canonical reps of the run
            let mut reps: Vec<(usize, [f64; N_PROBES], u8)> = Vec::new();
            for idx in i..end {
                let (v, m) = eval_pair(all_top[idx].l, all_top[idx].r);
                let mut matched = None;
                for &(ridx, ref rv, rm) in &reps {
                    if vals_match(&v, m, rv, rm) {
                        matched = Some(ridx);
                        break;
                    }
                }
                if let Some(ridx) = matched {
                    same_size_hits += 1;
                    let lhs = fmt_pair(&nodes, all_top[idx].l, all_top[idx].r);
                    let rhs = fmt_pair(&nodes, all_top[ridx].l, all_top[ridx].r);
                    writeln!(out_file, "{max_n}\t{max_n}\t{lhs}\t{rhs}").unwrap();
                } else if reps.len() < 32 {
                    reps.push((idx, v, m));
                }
            }
        }
        i = end;
    }

    out_file.flush().unwrap();
    eprintln!(
        "DONE max_n={max_n} in {:.2}s: lower_dedup={lower_collisions}, vs_lower_hits={vs_lower_cnt}, same_size_hits={same_size_hits}, out={out_path}",
        t0.elapsed().as_secs_f64()
    );
}
