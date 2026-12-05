//! Join two already-enumerated subtree frontiers at one EML root.
#[derive(Clone, Copy, Default, Debug, PartialEq, Eq, PartialOrd, Ord)]
#[repr(C)]
pub struct Key(pub u64, pub u64);
#[derive(Clone, Copy, Default)]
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
