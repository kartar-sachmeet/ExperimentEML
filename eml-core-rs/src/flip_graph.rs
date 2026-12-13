//! Integer rank-one tensor flips. Each walk keeps a verifiable best witness.
pub type Term = [[i8; 9]; 3];
pub type Scheme = [Term; 27];
fn input(i: usize, j: usize, symmetric: bool) -> usize {
    if symmetric {
        [[0, 1, 2], [1, 3, 4], [2, 4, 5]][i][j]
    } else {
        3 * i + j
    }
}
pub fn initial(sym: bool) -> Scheme {
    let mut s = [[[0; 9]; 3]; 27];
    for i in 0..3 {
        for j in 0..3 {
            for k in 0..3 {
                let term = &mut s[9 * i + 3 * j + k];
                term[0][input(i, k, sym)] = 1;
                term[1][input(k, j, sym)] = 1;
                term[2][3 * i + j] = 1;
            }
        }
    }
    s
}
fn additions(s: &[Term]) -> usize {
    let nz = s
        .iter()
        .flat_map(|t| t.iter())
        .flatten()
        .filter(|&&x| x != 0)
        .count();
    nz - 2 * s.len() - 9
}
fn rand(seed: &mut u64) -> usize {
    *seed ^= *seed << 13;
    *seed ^= *seed >> 7;
    *seed ^= *seed << 17;
    *seed as usize
}
fn walk(sym: bool, steps: usize, mut seed: u64) -> (usize, usize, usize, Scheme) {
    let mut s = initial(sym);
    let mut rank = 27;
    let mut best = (rank, additions(&s), 0, s);
    for _ in 0..steps {
        let i = rand(&mut seed) % rank;
        let j = rand(&mut seed) % rank;
        let a = rand(&mut seed) % 3;
        if i == j || s[i][a] != s[j][a] {
            continue;
        }
        let b = (a + 1) % 3;
        let c = (a + 2) % 3;
        // u*v*w + u*x*y = u*(v+x)*w + u*x*(y-w).
        let mut left = s[i];
        let mut right = s[j];
        let sign = if rand(&mut seed).is_multiple_of(2) { 1 } else { -1 };
        for k in 0..9 {
            left[b][k] += sign * right[b][k];
            right[c][k] -= sign * left[c][k];
        }
        if left[b].iter().chain(&right[c]).any(|v| v.abs() > 4) {
            continue;
        }
        s[i] = left;
        s[j] = right;
        if left[b] == [0; 9] && right[c] == [0; 9] {
            rank -= 1;
            s[i.max(j)] = s[rank];
            rank -= 1;
            s[i.min(j)] = s[rank];
        } else if left[b] == [0; 9] {
            rank -= 1;
            s[i] = s[rank];
        } else if right[c] == [0; 9] {
            rank -= 1;
            s[j] = s[rank];
        }
        best.2 += 1;
        let add = additions(&s[..rank]);
        if (rank, add) < (best.0, best.1) {
            best.0 = rank;
            best.1 = add;
            best.3 = s;
        }
        // Restart from incumbent to limit coefficient growth.
        if rand(&mut seed).is_multiple_of(32) {
            s = best.3;
            rank = best.0;
        }
    }
    best
}
pub fn search(sym: bool, steps: usize, t: usize) -> (usize, usize, usize, Scheme) {
    let n = crate::workers(t, steps);
    std::thread::scope(|scope| {
        let jobs: Vec<_> = (0..n)
            .map(|i| {
                scope.spawn(move || {
                    walk(
                        sym,
                        steps / n + usize::from(i < steps % n),
                        123456789 * (i as u64 + 1),
                    )
                })
            })
            .collect();
        let mut best = (27, 18, 0, initial(sym));
        for job in jobs {
            let (r, a, m, s) = job.join().unwrap();
            best.2 += m;
            if (r, a) < (best.0, best.1) {
                best.0 = r;
                best.1 = a;
                best.3 = s;
            }
        }
        best
    })
}
/// # Safety
/// stats has three size_t entries and out has 729 signed bytes.
#[no_mangle]
pub unsafe extern "C" fn eml_flip(
    sym: u8,
    steps: usize,
    t: usize,
    stats: *mut usize,
    out: *mut Scheme,
) -> i32 {
    if sym > 1 || stats.is_null() || out.is_null() {
        return -1;
    }
    let (r, a, m, s) = search(sym != 0, steps, t);
    std::ptr::copy_nonoverlapping([r, a, m].as_ptr(), stats, 3);
    out.write(s);
    0
}
#[test]
fn exact_witness() {
    for sym in [true, false] {
        let (r, a, accepted, s) = search(sym, 10000, 2);
        assert!(accepted > 0);
        assert_eq!(a, additions(&s[..r]));
        for i in 0..9 {
            for j in 0..9 {
                for k in 0..9 {
                    let entry = |ts: &[Term]| {
                        ts.iter()
                            .map(|p| p[0][i] as i32 * p[1][j] as i32 * p[2][k] as i32)
                            .sum::<i32>()
                    };
                    assert_eq!(entry(&initial(sym)), entry(&s[..r]));
                }
            }
        }
    }
}
