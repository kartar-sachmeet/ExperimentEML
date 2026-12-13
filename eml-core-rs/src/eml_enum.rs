//! Join two already-enumerated subtree frontiers at one EML root.
#[derive(Clone, Copy, Default, Debug, PartialEq, Eq, PartialOrd, Ord)]
#[repr(C)]
pub struct Key(pub u64, pub u64);
#[derive(Clone, Copy, Default, Debug, PartialEq)]
#[repr(C)]
pub struct Complex(pub f64, pub f64);
const INVALID: Key = Key(u64::MAX, u64::MAX);
fn key(x: f64) -> u64 {
    if x == 0.0 {
        0
    } else {
        x.to_bits() & !0xffff
    }
}
pub fn join(left: &[Complex], right: &[Complex], out: &mut [Key], threads: usize) -> usize {
    join_mode(left, right, out, threads, false)
}
fn join_mode(
    left: &[Complex],
    right: &[Complex],
    out: &mut [Key],
    threads: usize,
    raw: bool,
) -> usize {
    let logs: Vec<_> = right
        .iter()
        .map(|&Complex(x, y)| {
            // Canonical principal argument on the negative real axis.
            Complex(
                x.hypot(y).ln(),
                if y == 0. && x < 0. {
                    std::f64::consts::PI
                } else {
                    y.atan2(x)
                },
            )
        })
        .collect();
    let n = right.len();
    let rows = left.len().div_ceil(crate::workers(threads, left.len()));
    std::thread::scope(|scope| {
        for (inputs, chunk) in left.chunks(rows).zip(out.chunks_mut(rows * n)) {
            let logs = &logs;
            scope.spawn(move || {
                for (&Complex(x, y), row) in inputs.iter().zip(chunk.chunks_mut(n)) {
                    let (s, c) = y.sin_cos();
                    let e = x.exp();
                    for (slot, &Complex(a, b)) in row.iter_mut().zip(logs) {
                        let (re, im) = (e * c - a, e * s - b);
                        *slot = if re.is_finite() && im.is_finite() {
                            if raw {
                                Key(re.to_bits(), im.to_bits())
                            } else {
                                Key(key(re), key(im))
                            }
                        } else {
                            INVALID
                        };
                    }
                }
            });
        }
    });
    if raw {
        return out.len();
    }
    out.sort_unstable();
    let mut count = 0;
    for i in 0..out.len() {
        if out[i] != INVALID && (count == 0 || out[i] != out[count - 1]) {
            out[count] = out[i];
            count += 1;
        }
    }
    count
}
/// # Safety
/// Supply arrays of m and n complex values and room for m*n keys.
#[no_mangle]
pub unsafe extern "C" fn eml_join(
    a: *const Complex,
    m: usize,
    b: *const Complex,
    n: usize,
    out: *mut Key,
    t: usize,
    raw: u8,
) -> isize {
    if a.is_null()
        || b.is_null()
        || out.is_null()
        || m == 0
        || n == 0
        || m.checked_mul(n)
            .is_none_or(|v| v > isize::MAX as usize / 16)
    {
        return -1;
    }
    join_mode(
        std::slice::from_raw_parts(a, m),
        std::slice::from_raw_parts(b, n),
        std::slice::from_raw_parts_mut(out, m * n),
        t,
        raw != 0,
    ) as isize
}

const EXP_LO: f64 = -460.0;
const EXP_HI: f64 = 700.0;
const ZERO_TOL: f64 = 1e-10;
const MAX_ABS: f64 = 1e10;

/// Multi-probe frontier join with parent pointers `(left_idx, right_idx)` and
/// 64-bit quantized signature hashing across all `p` probes (e.g. `p = 8` for `WIDE_PROBES`).
///
/// Supports both full frontier joins (`max_out >= m * n`) and capped/beam-pruned
/// frontier collection (`max_out < m * n`) for sizes 10, 11, 12+.
#[allow(clippy::too_many_arguments)]
pub fn join_multi_probe(
    a: &[Complex],
    m: usize,
    b: &[Complex],
    n: usize,
    p: usize,
    base_a: u32,
    base_b: u32,
    max_out: usize,
    out_vals: &mut [Complex],
    out_left: &mut [u32],
    out_right: &mut [u32],
    out_hash: &mut [u64],
    threads: usize,
    dedup: bool,
) -> usize {
    if m == 0 || n == 0 || p == 0 || max_out == 0 {
        return 0;
    }

    // Precompute exp(a) and validity mask per left row
    let mut exp_a = vec![Complex(0.0, 0.0); m * p];
    let mut ok_a = vec![false; m];
    for i in 0..m {
        let mut good = true;
        for k in 0..p {
            let Complex(re, im) = a[i * p + k];
            if !re.is_finite() || !im.is_finite() || re <= EXP_LO || re >= EXP_HI {
                good = false;
                break;
            }
            let (s, c) = im.sin_cos();
            let e = re.exp();
            let er = e * c;
            let ei = e * s;
            if !er.is_finite() || !ei.is_finite() {
                good = false;
                break;
            }
            exp_a[i * p + k] = Complex(er, ei);
        }
        ok_a[i] = good;
    }

    // Precompute principal Log(b) and validity mask per right row
    let mut log_b = vec![Complex(0.0, 0.0); n * p];
    let mut ok_b = vec![false; n];
    for j in 0..n {
        let mut good = true;
        for k in 0..p {
            let Complex(re, im) = b[j * p + k];
            if !re.is_finite() || !im.is_finite() {
                good = false;
                break;
            }
            let r = re.hypot(im);
            if !r.is_finite() || r < ZERO_TOL {
                good = false;
                break;
            }
            let arg = if im == 0.0 && re < 0.0 {
                std::f64::consts::PI
            } else {
                im.atan2(re)
            };
            log_b[j * p + k] = Complex(r.ln(), arg);
        }
        ok_b[j] = good;
    }

    let valid_b: Vec<usize> = (0..n).filter(|&j| ok_b[j]).collect();
    if valid_b.is_empty() {
        return 0;
    }

    let n_workers = crate::workers(threads, m);
    let chunk_rows = m.div_ceil(n_workers);
    let per_worker_cap = max_out;

    struct ChunkRes {
        vals: Vec<Complex>,
        left: Vec<u32>,
        right: Vec<u32>,
        hashes: Vec<u64>,
    }

    let chunks: Vec<ChunkRes> = std::thread::scope(|scope| {
        let mut handles = Vec::with_capacity(n_workers);
        for w in 0..n_workers {
            let i_lo = w * chunk_rows;
            let i_hi = ((w + 1) * chunk_rows).min(m);
            if i_lo >= i_hi {
                continue;
            }
            let exp_a = &exp_a;
            let ok_a = &ok_a;
            let log_b = &log_b;
            let valid_b = &valid_b;
            handles.push(scope.spawn(move || {
                let mut local_seen = std::collections::HashSet::<
                    u64,
                    std::hash::BuildHasherDefault<crate::exact_eval::IdentityHasher>,
                >::default();
                let mut vals = Vec::new();
                let mut left = Vec::new();
                let mut right = Vec::new();
                let mut hashes = Vec::new();
                let mut row_buf = vec![Complex(0.0, 0.0); p];

                'outer: for i in i_lo..i_hi {
                    if !ok_a[i] {
                        continue;
                    }
                    let a_row = &exp_a[i * p..(i + 1) * p];
                    for &j in valid_b {
                        let b_row = &log_b[j * p..(j + 1) * p];
                        let mut good = true;
                        for k in 0..p {
                            let re = a_row[k].0 - b_row[k].0;
                            let im = a_row[k].1 - b_row[k].1;
                            if !re.is_finite() || !im.is_finite() || re.hypot(im) > MAX_ABS {
                                good = false;
                                break;
                            }
                            row_buf[k] = Complex(re, im);
                        }
                        if !good {
                            continue;
                        }
                        let Some(li) = u32::try_from(i).ok().and_then(|v| base_a.checked_add(v))
                        else {
                            continue;
                        };
                        let Some(ri) = u32::try_from(j).ok().and_then(|v| base_b.checked_add(v))
                        else {
                            continue;
                        };
                        let h = crate::exact_eval::value_key(&row_buf, 36, 1e-10);
                        if dedup && !local_seen.insert(h) {
                            continue;
                        }
                        vals.extend_from_slice(&row_buf);
                        left.push(li);
                        right.push(ri);
                        hashes.push(h);
                        if hashes.len() >= per_worker_cap {
                            break 'outer;
                        }
                    }
                }
                ChunkRes {
                    vals,
                    left,
                    right,
                    hashes,
                }
            }));
        }
        handles.into_iter().map(|h| h.join().unwrap()).collect()
    });

    // Deterministic global merge across worker chunks
    let mut global_seen = std::collections::HashSet::<
        u64,
        std::hash::BuildHasherDefault<crate::exact_eval::IdentityHasher>,
    >::default();
    let mut count = 0usize;
    for ch in chunks {
        for idx in 0..ch.hashes.len() {
            if count >= max_out {
                return count;
            }
            let h = ch.hashes[idx];
            if dedup && !global_seen.insert(h) {
                continue;
            }
            let dst = count * p;
            let src = idx * p;
            out_vals[dst..dst + p].copy_from_slice(&ch.vals[src..src + p]);
            out_left[count] = ch.left[idx];
            out_right[count] = ch.right[idx];
            out_hash[count] = h;
            count += 1;
        }
    }
    count
}

/// # Safety
/// Caller owns valid non-overlapping buffers:
/// `a` has `m * p` Complex, `b` has `n * p` Complex, `out_vals` has `max_out * p` Complex,
/// `out_left`, `out_right`, `out_hash` each have `max_out` elements.
#[no_mangle]
pub unsafe extern "C" fn eml_join_multi_probe(
    a: *const Complex,
    m: usize,
    b: *const Complex,
    n: usize,
    p: usize,
    base_a: u32,
    base_b: u32,
    max_out: usize,
    out_vals: *mut Complex,
    out_left: *mut u32,
    out_right: *mut u32,
    out_hash: *mut u64,
    threads: usize,
    dedup: u8,
) -> isize {
    if a.is_null()
        || b.is_null()
        || out_vals.is_null()
        || out_left.is_null()
        || out_right.is_null()
        || out_hash.is_null()
        || m == 0
        || n == 0
        || p == 0
        || max_out == 0
    {
        return -1;
    }
    if m.checked_mul(p).is_none() || n.checked_mul(p).is_none() || max_out.checked_mul(p).is_none()
    {
        return -1;
    }
    join_multi_probe(
        std::slice::from_raw_parts(a, m * p),
        m,
        std::slice::from_raw_parts(b, n * p),
        n,
        p,
        base_a,
        base_b,
        max_out,
        std::slice::from_raw_parts_mut(out_vals, max_out * p),
        std::slice::from_raw_parts_mut(out_left, max_out),
        std::slice::from_raw_parts_mut(out_right, max_out),
        std::slice::from_raw_parts_mut(out_hash, max_out),
        threads,
        dedup != 0,
    ) as isize
}
#[test]
fn branch_and_pole() {
    let mut out = [INVALID; 3];
    assert_eq!(
        join(
            &[Complex(0., 0.)],
            &[Complex(-1., -0.), Complex(0., 0.), Complex(-1., 0.)],
            &mut out,
            2
        ),
        1
    );
    assert_eq!(out[0], Key(key(1.), key(-std::f64::consts::PI)));
}
#[test]
fn deterministic_signed_join() {
    fn run(t: usize, dedup: bool) -> (Vec<Complex>, Vec<u32>, Vec<u32>, Vec<u64>) {
        let a = [Complex(0., 0.); 8];
        let b = [Complex(1., 0.), Complex(2f64.exp(), 0.), Complex(3., 0.)];
        let mut v = vec![Complex::default(); 5];
        let mut l = vec![0; 5];
        let mut r = l.clone();
        let mut h = vec![0; 5];
        let n = join_multi_probe(
            &a, 8, &b, 3, 1, 0, 0, 5, &mut v, &mut l, &mut r, &mut h, t, dedup,
        );
        v.truncate(n);
        l.truncate(n);
        r.truncate(n);
        h.truncate(n);
        assert_eq!((v[0].0, v[1].0), (1., -1.));
        (v, l, r, h)
    }
    for d in [true, false] {
        assert_eq!(run(1, d), run(4, d))
    }
}
