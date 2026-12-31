//! Track 1: Exhaustive 2nd-order Jet miner for exact 4D spacetime PDE solutions in pure EML trees.
//! Propagates exact 2D 2nd-order jets (v, vx, vy, vxx, vxy, vyy) across 4 independent spacetime
//! probe points for all EML trees up to size max_n on leaves {1, x, y}, testing 6 genuine 4D
//! spacetime field equations (pp-wave Einstein, null wave, 3+1D spherical wave, 4D Weyl vacuum,
//! 4D Euclidean Yang-Mills 't Hooft instanton, and 2D/4D nonlinear Liouville equation).

use std::collections::HashMap;
use std::env;
use std::fs::File;
use std::io::Write;
use std::time::Instant;

const NP: usize = 4;
// 4 independent positive spacetime points (x_k, y_k) = (t, r) or (u, v) or (x, y) or (r, z)
const PROBES: [(f64, f64); NP] = [
    (0.37, 0.61),
    (0.53, 0.29),
    (0.71, 0.43),
    (0.23, 0.79),
];
const MAX_EXP_ARG: f64 = 12.0;
const MAX_VAL: f64 = 1e5;
const TOL: f64 = 1e-9;

#[derive(Clone, Copy)]
struct Jet {
    v: f64,
    vx: f64,
    vy: f64,
    vxx: f64,
    vxy: f64,
    vyy: f64,
}

#[derive(Clone, Copy)]
struct Node {
    left: u32,
    right: u32,
    size: u8,
    has_x: bool,
    has_y: bool,
    jets: [Jet; NP],
}

#[inline(always)]
fn eval_jet(a: Jet, b: Jet) -> Option<Jet> {
    if !a.v.is_finite() || !b.v.is_finite() || b.v <= 1e-7 || a.v.abs() > MAX_EXP_ARG {
        return None;
    }
    let ea = a.v.exp();
    let invb = 1.0 / b.v;
    let invb2 = invb * invb;
    let v = ea - b.v.ln();
    let vx = ea * a.vx - b.vx * invb;
    let vy = ea * a.vy - b.vy * invb;
    let vxx = ea * (a.vxx + a.vx * a.vx) - (b.vxx * b.v - b.vx * b.vx) * invb2;
    let vxy = ea * (a.vxy + a.vx * a.vy) - (b.vxy * b.v - b.vx * b.vy) * invb2;
    let vyy = ea * (a.vyy + a.vy * a.vy) - (b.vyy * b.v - b.vy * b.vy) * invb2;
    if v.is_finite() && vx.is_finite() && vy.is_finite() && vxx.is_finite() && vxy.is_finite() && vyy.is_finite()
        && v.abs() <= MAX_VAL && vx.abs() <= MAX_VAL && vy.abs() <= MAX_VAL
        && vxx.abs() <= MAX_VAL && vxy.abs() <= MAX_VAL && vyy.abs() <= MAX_VAL
    {
        Some(Jet { v, vx, vy, vxx, vxy, vyy })
    } else {
        None
    }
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

fn is_nonconst_both(jets: &[Jet; NP]) -> bool {
    // Truly depends on BOTH x and y (not secretly 1D or constant!)
    let mut max_vx = 0.0f64;
    let mut max_vy = 0.0f64;
    for j in jets {
        max_vx = max_vx.max(j.vx.abs());
        max_vy = max_vy.max(j.vy.abs());
    }
    max_vx > 1e-5 && max_vy > 1e-5
}

fn is_nonconst_any(jets: &[Jet; NP]) -> bool {
    jets.iter().any(|j| j.vx.abs() > 1e-5 || j.vy.abs() > 1e-5)
}

fn check_pdes(jets: &[Jet; NP]) -> Vec<&'static str> {
    let mut hits = Vec::new();
    let both = is_nonconst_both(jets);
    let any = is_nonconst_any(jets);
    if !any {
        return hits;
    }

    // 1. 4D Brinkmann pp-wave Vacuum Einstein (R_uv = 0): H_xx + H_yy = 0 (requires non-trivial both vars & nonzero 2nd derivs!)
    if both {
        let mut scale = 0.0f64;
        let mut max_res = 0.0f64;
        for j in jets {
            scale = scale.max(j.vxx.abs()).max(j.vyy.abs());
            max_res = max_res.max((j.vxx + j.vyy).abs());
        }
        if scale > 1e-4 && max_res <= TOL * (1.0 + scale) {
            hits.push("pp_wave_einstein_harmonic");
        }
    }

    // 2. 4D Null Wave (Box_{1+1} phi = 4 phi_uv = 0, truly depends on BOTH u and v!)
    if both {
        let mut scale = 0.0f64;
        let mut max_res = 0.0f64;
        for j in jets {
            scale = scale.max(j.vx.abs()).max(j.vy.abs()).max(j.vxx.abs()).max(j.vyy.abs());
            max_res = max_res.max(j.vxy.abs());
        }
        if scale > 1e-4 && max_res <= TOL * (1.0 + scale) {
            hits.push("null_wave_1plus1");
        }
    }

    // 3. 4D Spherical Wave (Box_{3+1} phi = phi_tt - phi_rr - (2/r) phi_r = 0, with x=t, y=r)
    if both {
        let mut scale = 0.0f64;
        let mut max_res = 0.0f64;
        for (k, j) in jets.iter().enumerate() {
            let r = PROBES[k].1;
            let res = j.vxx - j.vyy - (2.0 / r) * j.vy;
            scale = scale.max(j.vxx.abs()).max(j.vyy.abs()).max((2.0 / r * j.vy).abs());
            max_res = max_res.max(res.abs());
        }
        if scale > 1e-4 && max_res <= TOL * (1.0 + scale) {
            hits.push("spherical_wave_3plus1");
        }
    }

    // 4. 4D Weyl Axisymmetric Vacuum Einstein (phi_rr + (1/r) phi_r + phi_zz = 0, x=r, y=z)
    if both {
        let mut scale = 0.0f64;
        let mut max_res = 0.0f64;
        for (k, j) in jets.iter().enumerate() {
            let r = PROBES[k].0;
            let res = j.vxx + (1.0 / r) * j.vx + j.vyy;
            scale = scale.max(j.vxx.abs()).max(j.vyy.abs()).max((j.vx / r).abs());
            max_res = max_res.max(res.abs());
        }
        if scale > 1e-4 && max_res <= TOL * (1.0 + scale) {
            hits.push("weyl_axisym_einstein");
        }
    }

    // 5. 4D Euclidean Self-Dual Yang-Mills 't Hooft Instanton (phi_tt + phi_rr + (2/r) phi_r = 0, x=t, y=r)
    if both {
        let mut scale = 0.0f64;
        let mut max_res = 0.0f64;
        for (k, j) in jets.iter().enumerate() {
            let r = PROBES[k].1;
            let res = j.vxx + j.vyy + (2.0 / r) * j.vy;
            scale = scale.max(j.vxx.abs()).max(j.vyy.abs()).max((2.0 / r * j.vy).abs());
            max_res = max_res.max(res.abs());
        }
        if scale > 1e-4 && max_res <= TOL * (1.0 + scale) {
            hits.push("yang_mills_thooft_4d");
        }
    }

    // 6. 2D/4D Nonlinear Liouville Equation: phi_uv = C * exp(alpha * phi) for nonzero constant C, alpha in {1, 2, -1, -2}
    if both {
        for &(alpha, label) in &[
            (1.0, "liouville_uv_a1"),
            (2.0, "liouville_uv_a2"),
            (-1.0, "liouville_uv_am1"),
            (-2.0, "liouville_uv_am2"),
        ] {
            let mut ratios = [0.0f64; NP];
            let mut ok = true;
            for (k, j) in jets.iter().enumerate() {
                if j.vxy.abs() < 1e-5 || (alpha * j.v).abs() > 20.0 {
                    ok = false;
                    break;
                }
                ratios[k] = j.vxy / (alpha * j.v).exp();
            }
            if ok {
                let r0 = ratios[0];
                if r0.abs() > 1e-5
                    && ratios.iter().all(|&r| (r - r0).abs() <= TOL * (1.0 + r0.abs()))
                {
                    hits.push(label);
                }
            }
        }
    }

    // 7. Elliptic Liouville / Constant-Curvature Horizon Metric: (phi_xx + phi_yy) = C * exp(alpha * phi)
    if both {
        for &(alpha, label) in &[
            (1.0, "liouville_elliptic_a1"),
            (2.0, "liouville_elliptic_a2"),
            (-1.0, "liouville_elliptic_am1"),
            (-2.0, "liouville_elliptic_am2"),
        ] {
            let mut ratios = [0.0f64; NP];
            let mut ok = true;
            for (k, j) in jets.iter().enumerate() {
                let lap = j.vxx + j.vyy;
                if lap.abs() < 1e-5 || (alpha * j.v).abs() > 20.0 {
                    ok = false;
                    break;
                }
                ratios[k] = lap / (alpha * j.v).exp();
            }
            if ok {
                let r0 = ratios[0];
                if r0.abs() > 1e-5
                    && ratios.iter().all(|&r| (r - r0).abs() <= TOL * (1.0 + r0.abs()))
                {
                    hits.push(label);
                }
            }
        }
    }

    // 8. 4D Radial Wave / Yang-Mills 1D check: phi_rr + (3/r) phi_r = 0 (4D radial harmonic 1/r^2!)
    //    and 3D radial harmonic phi_rr + (2/r) phi_r = 0 (Schwarzschild / Coulomb 1/r!)
    if !both && any {
        // Check pure-x (r = x) 3D and 4D radial harmonic
        let pure_x = jets.iter().all(|j| j.vy.abs() < 1e-12) && jets.iter().any(|j| j.vx.abs() > 1e-5);
        if pure_x {
            let mut s3 = 0.0f64;
            let mut r3 = 0.0f64;
            let mut s4 = 0.0f64;
            let mut r4 = 0.0f64;
            for (k, j) in jets.iter().enumerate() {
                let r = PROBES[k].0;
                s3 = s3.max(j.vxx.abs()).max((2.0 / r * j.vx).abs());
                r3 = r3.max((j.vxx + (2.0 / r) * j.vx).abs());
                s4 = s4.max(j.vxx.abs()).max((3.0 / r * j.vx).abs());
                r4 = r4.max((j.vxx + (3.0 / r) * j.vx).abs());
            }
            if s3 > 1e-4 && r3 <= TOL * (1.0 + s3) {
                hits.push("schwarzschild_coulomb_3d_radial");
            }
            if s4 > 1e-4 && r4 <= TOL * (1.0 + s4) {
                hits.push("yang_mills_4d_radial");
            }
        }
    }

    hits
}

fn main() {
    let args: Vec<String> = env::args().collect();
    let max_n: usize = args.get(1).and_then(|s| s.parse().ok()).unwrap_or(6);
    let out_path = args.get(2).cloned().unwrap_or_else(|| "../track1_pde_hits.tsv".to_string());
    let t0 = Instant::now();

    let mut nodes: Vec<Node> = Vec::with_capacity(300_000);
    let mut by_size: Vec<Vec<u32>> = vec![Vec::new(); max_n + 1];
    let mut seen: HashMap<(i64, i64, i64, i64), Vec<u32>> = HashMap::with_capacity(300_000);

    // Leaves: 1, x, y
    for leaf in 0u32..3 {
        let mut jets = [Jet { v: 0.0, vx: 0.0, vy: 0.0, vxx: 0.0, vxy: 0.0, vyy: 0.0 }; NP];
        for k in 0..NP {
            jets[k] = match leaf {
                0 => Jet { v: 1.0, vx: 0.0, vy: 0.0, vxx: 0.0, vxy: 0.0, vyy: 0.0 },
                1 => Jet { v: PROBES[k].0, vx: 1.0, vy: 0.0, vxx: 0.0, vxy: 0.0, vyy: 0.0 },
                2 => Jet { v: PROBES[k].1, vx: 0.0, vy: 1.0, vxx: 0.0, vxy: 0.0, vyy: 0.0 },
                _ => unreachable!(),
            };
        }
        let idx = nodes.len() as u32;
        nodes.push(Node { left: u32::MAX, right: leaf, size: 0, has_x: leaf == 1, has_y: leaf == 2, jets });
        by_size[0].push(idx);
        let key = (
            (jets[0].v * 1e6).round() as i64,
            (jets[1].v * 1e6).round() as i64,
            (jets[2].v * 1e6).round() as i64,
            (jets[3].v * 1e6).round() as i64,
        );
        seen.entry(key).or_default().push(idx);
    }

    let mut out = File::create(&out_path).expect("create output");
    let mut hit_counts: HashMap<&'static str, usize> = HashMap::new();

    for s in 1..=max_n {
        let ts = Instant::now();
        let mut valid = 0usize;
        let mut unique = 0usize;
        for ls in 0..s {
            let rs = s - 1 - ls;
            let l_list = by_size[ls].clone();
            let r_list = by_size[rs].clone();
            for &l in &l_list {
                let nl = nodes[l as usize];
                for &r in &r_list {
                    let nr = nodes[r as usize];
                    let mut jets = [Jet { v: 0.0, vx: 0.0, vy: 0.0, vxx: 0.0, vxy: 0.0, vyy: 0.0 }; NP];
                    let mut ok = true;
                    for k in 0..NP {
                        if let Some(j) = eval_jet(nl.jets[k], nr.jets[k]) {
                            jets[k] = j;
                        } else {
                            ok = false;
                            break;
                        }
                    }
                    if !ok {
                        continue;
                    }
                    valid += 1;
                    let key = (
                        (jets[0].v * 1e5).round() as i64,
                        (jets[1].v * 1e5).round() as i64,
                        (jets[2].v * 1e5).round() as i64,
                        (jets[3].v * 1e5).round() as i64,
                    );
                    let mut dup = false;
                    if let Some(bucket) = seen.get(&key) {
                        for &cand in bucket {
                            let cj = &nodes[cand as usize].jets;
                            if (0..NP).all(|k| (cj[k].v - jets[k].v).abs() <= 1e-9 * (1.0 + jets[k].v.abs())) {
                                dup = true;
                                break;
                            }
                        }
                    }
                    if dup {
                        continue;
                    }
                    let idx = nodes.len() as u32;
                    nodes.push(Node {
                        left: l,
                        right: r,
                        size: s as u8,
                        has_x: nl.has_x || nr.has_x,
                        has_y: nl.has_y || nr.has_y,
                        jets,
                    });
                    by_size[s].push(idx);
                    seen.entry(key).or_default().push(idx);
                    unique += 1;

                    let hits = check_pdes(&jets);
                    if !hits.is_empty() {
                        let mut expr = String::new();
                        fmt_tree(&nodes, idx, &mut expr);
                        for pde in hits {
                            let c = hit_counts.entry(pde).or_insert(0);
                            *c += 1;
                            if *c <= 40 {
                                writeln!(out, "{s}\t{pde}\t{expr}").unwrap();
                            }
                        }
                    }
                }
            }
        }
        eprintln!(
            "size {s}: valid={valid}, unique={unique}, total={} ({:.2}s)",
            nodes.len(),
            ts.elapsed().as_secs_f64()
        );
    }

    eprintln!("=== 4D Spacetime PDE Hit Summary (up to size {max_n}, {:.2}s) ===", t0.elapsed().as_secs_f64());
    let mut keys: Vec<_> = hit_counts.into_iter().collect();
    keys.sort_by_key(|kv| kv.0);
    for (k, v) in keys {
        eprintln!("  {k:34}: {v} unique canonical EML solutions");
    }
}
