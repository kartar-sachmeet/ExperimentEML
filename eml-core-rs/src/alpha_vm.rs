//! Formula-major parallelism, eight independent bars per interpreter dispatch.
//! RPN operands 0..6, add/sub/mul/neg 7..10. Pad to 15 bytes with 255.
pub const WIDTH: usize = 15;
pub fn valid(code: &[u8]) -> bool {
    let mut levels = [0u8; WIDTH];
    let mut sp = 0;
    let mut ops = 0;
    let mut ended = false;
    for &token in code {
        if token == 255 {
            ended = true;
            continue;
        }
        if ended {
            return false;
        }
        match token {
            0..=6 => {
                levels[sp] = 0;
                sp += 1;
                continue;
            }
            7..=9 if sp >= 2 => {
                sp -= 1;
                levels[sp - 1] = 1 + levels[sp - 1].max(levels[sp]);
            }
            10 if sp >= 1 => levels[sp - 1] += 1,
            _ => return false,
        }
        ops += 1;
        if ops > 7 || levels[sp - 1] > 5 {
            return false;
        }
    }
    sp == 1
}
fn score(code: &[u8], x: &[f64], y: &[f64], cost: &[f64], exit_cost: f64) -> [f64; 2] {
    let n = y.len();
    let mut prev = 0.;
    let (mut pnl, mut pnl2, mut sx, mut sy, mut xx, mut yy, mut xy) = (0., 0., 0., 0., 0., 0., 0.);
    for t in (0..n).step_by(8) {
        let lanes = (n - t).min(8);
        let mut stack = [[0.; 8]; WIDTH];
        let mut sp = 0;
        for &token in code {
            match token {
                255 => break,
                0..=6 => {
                    let p = token as usize * n + t;
                    stack[sp][..lanes].copy_from_slice(&x[p..p + lanes]);
                    sp += 1;
                }
                10 => {
                    for v in &mut stack[sp - 1] {
                        *v = -*v;
                    }
                }
                _ => {
                    sp -= 1;
                    let rhs = stack[sp];
                    let lhs = &mut stack[sp - 1];
                    for i in 0..8 {
                        lhs[i] = match token {
                            7 => lhs[i] + rhs[i],
                            8 => lhs[i] - rhs[i],
                            _ => lhs[i] * rhs[i],
                        };
                    }
                }
            }
        }
        for i in 0..lanes {
            let pos = stack[0][i].clamp(-1., 1.);
            let ret = y[t + i];
            let mut net = pos * ret - (pos - prev).abs() * cost[t + i];
            if t + i + 1 == n {
                net -= pos.abs() * exit_cost;
            }
            prev = pos;
            pnl += net;
            pnl2 += net * net;
            sx += pos;
            sy += ret;
            xx += pos * pos;
            yy += ret * ret;
            xy += pos * ret;
        }
    }
    let n = n as f64;
    let var = (pnl2 - pnl * pnl / n) / (n - 1.);
    let denom = ((xx - sx * sx / n).max(0.) * (yy - sy * sy / n).max(0.)).sqrt();
    [
        if var > 0. { pnl / n / var.sqrt() } else { 0. },
        if denom > 0. {
            (xy - sx * sy / n) / denom
        } else {
            0.
        },
    ]
}
/// # Safety
/// codes has k*15 bytes, x has 7*n feature-major doubles, y and cost have n
/// doubles, and out has k two-double rows. y/cost are execution-aligned.
#[no_mangle]
pub unsafe extern "C" fn eml_eval_alpha_batch(
    codes: *const u8,
    k: usize,
    x: *const f64,
    y: *const f64,
    cost: *const f64,
    exit_cost: f64,
    n: usize,
    t: usize,
    out: *mut [f64; 2],
) -> i32 {
    if codes.is_null()
        || x.is_null()
        || y.is_null()
        || cost.is_null()
        || !(0.0..=1e12).contains(&exit_cost)
        || out.is_null()
        || k == 0
        || n < 2
        || k > isize::MAX as usize / 16
        || n > isize::MAX as usize / 56
    {
        return -1;
    }
    let codes = std::slice::from_raw_parts(codes, k * WIDTH);
    if !codes.as_chunks::<WIDTH>().0.iter().all(|code| valid(code)) {
        return -2;
    }
    let x = std::slice::from_raw_parts(x, n * 7);
    let y = std::slice::from_raw_parts(y, n);
    let cost = std::slice::from_raw_parts(cost, n);
    if !x.iter().all(|a| a.is_finite() && a.abs() <= 1e12)
        || !y.iter().all(|a| a.is_finite() && a.abs() <= 1e12)
        || !cost
            .iter()
            .all(|a| a.is_finite() && (0.0..=1e12).contains(a))
    {
        return -3;
    }
    let out = std::slice::from_raw_parts_mut(out, k);
    let chunk = k.div_ceil(crate::workers(t, k));
    std::thread::scope(|scope| {
        for (rows, formulas) in out.chunks_mut(chunk).zip(codes.chunks(chunk * WIDTH)) {
            scope.spawn(move || {
                for (row, formula) in rows.iter_mut().zip(formulas.as_chunks::<WIDTH>().0.iter()) {
                    *row = score(formula, x, y, cost, exit_cost);
                }
            });
        }
    });
    0
}
#[test]
fn validation_and_costs() {
    assert!(!valid(&[7]));
    assert!(!valid(&[0, 255, 10]));
    assert!(!valid(&[0, 10, 10, 10, 10, 10, 10]));
    let x = [1.; 21];
    let s = score(&[0], &x, &[1., 2., 3.], &[0.5; 3], 0.5);
    assert!((s[0] - (5. / 3.) / (13.0_f64 / 12.).sqrt()).abs() < 1e-12);
}
