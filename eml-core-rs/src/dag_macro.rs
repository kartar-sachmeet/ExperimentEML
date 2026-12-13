//! Multithreaded Rust kernels for DAG + Jumping-Compiler Macro tokens:
//!   1. `eml_dag_macro_subgoals_batch` (Track 2): parses partial DAG+macro trees, evaluates
//!      complete subtrees across `LET0/LET1/REF0/REF1` and macros (`M_EXP, M_LOG1, M_GADG,
//!      M_SUB, M_GADG_EML, E`), propagates exact bidirectional analytical subgoals with
//!      dead-branch pruning, computes 64-dim 4-space conjugate features, and builds the
//!      5-way `(T, T)` edge relation matrix.
//!   2. `eml_dag_law_parse_batch` (Track 1): parses partial DAG+macro laws and builds the
//!      6-way `(T, T)` relation matrix (including cross-side same-depth relation `5`).
//!   3. `eml_dag_law_probe_batch` (Track 1 collation): fast multithreaded probe screening
//!      of complete DAG+macro laws `(dom, ..., LHS = RHS)` over arbitrary complex probe banks.
//!
//! Zero external dependencies; matches `eml/dag_formula_hunter.py` and
//! `eml/dag_expansion_diffusion.py` bit-for-bit.

use crate::eml_enum::Complex;

// ---- Track 2 (TM) token IDs matching eml/dag_formula_hunter.py
const TM_E: i64 = 0;
const TM_M_EXP: i64 = 1;
const TM_M_LOG1: i64 = 2;
const TM_M_GADG: i64 = 3;
const TM_M_SUB: i64 = 4;
const TM_M_GADG_EML: i64 = 5;
const TM_LET0: i64 = 6;
const TM_LET1: i64 = 7;
const TM_ONE: i64 = 8;
const TM_X: i64 = 9;
const TM_Y: i64 = 10;
const TM_REF0: i64 = 11;
const TM_REF1: i64 = 12;
const TM_HOLE: i64 = 13;

// ---- Track 1 (DAG law) token IDs matching eml/dag_macros.py & eml/dag_expansion_diffusion.py
const DAG_EQ: i64 = 4;
const DAG_E: i64 = 5;
const DAG_M_EXP: i64 = 6;
const DAG_M_LOG1: i64 = 7;
const DAG_M_GADG: i64 = 8;
const DAG_M_SUB: i64 = 9;
const DAG_M_GADG_EML: i64 = 10;
const DAG_LET0: i64 = 11;
const DAG_LET1: i64 = 12;
const DAG_ONE: i64 = 13;
const DAG_X: i64 = 14;
const DAG_Y: i64 = 15;
const DAG_REF0: i64 = 16;
const DAG_REF1: i64 = 17;
const DAG_HOLE: i64 = 18;

const EXP_LO: f64 = -460.0;
const EXP_HI: f64 = 700.0;
const ZERO_TOL: f64 = 1e-12;
const MAX_ABS: f64 = 1e100;

#[inline]
fn tm_arity(tok: i64) -> usize {
    match tok {
        TM_M_EXP | TM_M_LOG1 => 1,
        TM_E | TM_M_GADG | TM_M_SUB | TM_LET0 | TM_LET1 => 2,
        TM_M_GADG_EML => 3,
        _ => 0,
    }
}

#[inline]
fn dag_arity(tok: i64) -> usize {
    match tok {
        DAG_M_EXP | DAG_M_LOG1 => 1,
        DAG_EQ | DAG_E | DAG_M_GADG | DAG_M_SUB | DAG_LET0 | DAG_LET1 => 2,
        DAG_M_GADG_EML => 3,
        _ => 0,
    }
}

#[inline]
fn c_abs(z: Complex) -> f64 {
    z.0.hypot(z.1)
}

#[inline]
fn c_finite(z: Complex) -> bool {
    z.0.is_finite() && z.1.is_finite()
}

#[inline]
fn c_exp(z: Complex) -> Option<Complex> {
    if !c_finite(z) || z.0 <= EXP_LO || z.0 >= EXP_HI {
        return None;
    }
    let e = z.0.exp();
    let (s, c) = z.1.sin_cos();
    let out = Complex(e * c, e * s);
    if c_finite(out) {
        Some(out)
    } else {
        None
    }
}

#[inline]
fn c_log(z: Complex) -> Option<Complex> {
    if !c_finite(z) {
        return None;
    }
    let r = c_abs(z);
    if !r.is_finite() || r < ZERO_TOL {
        return None;
    }
    let arg = if z.1 == 0.0 && z.0 < 0.0 {
        std::f64::consts::PI
    } else {
        z.1.atan2(z.0)
    };
    let out = Complex(r.ln(), arg);
    if c_finite(out) {
        Some(out)
    } else {
        None
    }
}

#[inline]
fn c_eml(a: Complex, b: Complex) -> Option<Complex> {
    let ea = c_exp(a)?;
    let lb = c_log(b)?;
    let out = Complex(ea.0 - lb.0, ea.1 - lb.1);
    if c_finite(out) && c_abs(out) <= MAX_ABS {
        Some(out)
    } else {
        None
    }
}

#[inline]
fn eml_vec8(a: &[Complex; 8], b: &[Complex; 8]) -> Option<[Complex; 8]> {
    let mut out = [Complex(0.0, 0.0); 8];
    for k in 0..8 {
        out[k] = c_eml(a[k], b[k])?;
    }
    Some(out)
}

#[inline]
fn safe_exp_vec8(z: &[Complex; 8]) -> Option<[Complex; 8]> {
    let mut out = [Complex(0.0, 0.0); 8];
    for k in 0..8 {
        if !c_finite(z[k]) || z[k].0.abs() > 80.0 {
            return None;
        }
        out[k] = c_exp(z[k])?;
    }
    Some(out)
}

#[inline]
fn safe_log_vec8(z: &[Complex; 8]) -> Option<[Complex; 8]> {
    let mut out = [Complex(0.0, 0.0); 8];
    for k in 0..8 {
        if !c_finite(z[k]) || c_abs(z[k]) < 1e-12 {
            return None;
        }
        out[k] = c_log(z[k])?;
    }
    Some(out)
}

#[inline]
fn probes_match_vec8(v1: &[Complex; 8], v2: &[Complex; 8], tol: f64) -> bool {
    for k in 0..8 {
        if !c_finite(v1[k]) || !c_finite(v2[k]) {
            return false;
        }
        let d = (v1[k].0 - v2[k].0).hypot(v1[k].1 - v2[k].1);
        let s = 1.0_f64.max(c_abs(v1[k]).max(c_abs(v2[k])));
        if d > tol * s {
            return false;
        }
    }
    true
}

/// Exact match to `eml.jumping_bridge.conjugate_space_features(val, abs_cap=1e6)` flattened to 64 floats.
#[inline]
fn write_conj_feat64(val: &[Complex; 8], dst: &mut [f32]) {
    const ABS_CAP: f64 = 1e6;
    for (k,&z) in val.iter().enumerate() {
        let az = c_abs(z);
        let ok_z = c_finite(z) && az < ABS_CAP;
        let (zr, zi) = if ok_z { (z.0, z.1) } else { (0.0, 0.0) };

        // Exponential space: exp(z)
        let (er, ei) = if ok_z && zr > -30.0 && zr < 20.0 {
            let e = zr.exp();
            let (s, c) = zi.sin_cos();
            let (r, im) = (e * c, e * s);
            if r.is_finite() && im.is_finite() && r.hypot(im) < ABS_CAP {
                (r, im)
            } else {
                (0.0, 0.0)
            }
        } else {
            (0.0, 0.0)
        };

        // Logarithmic space: Log(z)
        let (lr, li) = if ok_z && az > 1e-10 {
            let arg = if zi == 0.0 && zr < 0.0 {
                std::f64::consts::PI
            } else {
                zi.atan2(zr)
            };
            let r = az.ln();
            if r.is_finite() && arg.is_finite() && r.hypot(arg) < ABS_CAP {
                (r, arg)
            } else {
                (0.0, 0.0)
            }
        } else {
            (0.0, 0.0)
        };

        // Harmonic space: 1 / z
        let (hr, hi) = if ok_z && az > 1e-6 {
            let denom = zr * zr + zi * zi;
            let (r, im) = (zr / denom, -zi / denom);
            if r.is_finite() && im.is_finite() && r.hypot(im) < ABS_CAP {
                (r, im)
            } else {
                (0.0, 0.0)
            }
        } else {
            (0.0, 0.0)
        };

        let base = k * 8;
        let vals = [zr, zi, er, ei, lr, li, hr, hi];
        for j in 0..8 {
            let f = vals[j].asinh() as f32;
            dst[base + j] = if f.is_finite() { f } else { 0.0 };
        }
    }
}

#[allow(clippy::too_many_arguments)]
fn eval_tm_node(
    idx: usize,
    toks: &[i64],
    children: &[[usize; 3]],
    child_cnt: &[usize],
    ones: &[Complex; 8],
    px: &[Complex; 8],
    py: &[Complex; 8],
    env0: Option<[Complex; 8]>,
    env1: Option<[Complex; 8]>,
    eval_vals: &mut [Option<[Complex; 8]>],
    dead: &mut bool,
) -> Option<[Complex; 8]> {
    let tk = toks[idx];
    if tk == TM_HOLE {
        return None;
    }
    if tk == TM_ONE {
        eval_vals[idx] = Some(*ones);
        return Some(*ones);
    }
    if tk == TM_X {
        eval_vals[idx] = Some(*px);
        return Some(*px);
    }
    if tk == TM_Y {
        eval_vals[idx] = Some(*py);
        return Some(*py);
    }
    if tk == TM_REF0 {
        eval_vals[idx] = env0;
        return env0;
    }
    if tk == TM_REF1 {
        eval_vals[idx] = env1;
        return env1;
    }
    let ch = children[idx];
    if tk == TM_LET0 {
        let s0 = eval_tm_node(ch[0], toks, children, child_cnt, ones, px, py, env0, env1, eval_vals, dead);
        let sb = eval_tm_node(ch[1], toks, children, child_cnt, ones, px, py, s0, env1, eval_vals, dead);
        eval_vals[idx] = sb;
        return sb;
    }
    if tk == TM_LET1 {
        let s1 = eval_tm_node(ch[0], toks, children, child_cnt, ones, px, py, env0, env1, eval_vals, dead);
        let sb = eval_tm_node(ch[1], toks, children, child_cnt, ones, px, py, env0, s1, eval_vals, dead);
        eval_vals[idx] = sb;
        return sb;
    }

    let cc = child_cnt[idx];
    let mut cs: [Option<[Complex; 8]>; 3] = [None, None, None];
    for c_i in 0..cc {
        cs[c_i] = eval_tm_node(ch[c_i], toks, children, child_cnt, ones, px, py, env0, env1, eval_vals, dead);
    }
    for child in &cs[..cc] {
        child.as_ref()?;
    }

    let res = match tk {
        TM_E => eml_vec8(cs[0].as_ref()?, cs[1].as_ref()?),
        TM_M_EXP => eml_vec8(cs[0].as_ref()?, ones),
        TM_M_LOG1 => {
            let t1 = eml_vec8(ones, cs[0].as_ref()?)?;
            let t2 = eml_vec8(&t1, ones)?;
            eml_vec8(ones, &t2)
        }
        TM_M_GADG => {
            let c0 = cs[0].as_ref()?;
            let t1 = eml_vec8(c0, cs[1].as_ref()?)?;
            let t2 = eml_vec8(&t1, ones)?;
            eml_vec8(c0, &t2)
        }
        TM_M_SUB => {
            let t1 = eml_vec8(ones, cs[0].as_ref()?)?;
            let t2 = eml_vec8(&t1, ones)?;
            let t3 = eml_vec8(ones, &t2)?;
            eml_vec8(&t3, cs[1].as_ref()?)
        }
        TM_M_GADG_EML => {
            let c0 = cs[0].as_ref()?;
            let t1 = eml_vec8(c0, cs[1].as_ref()?)?;
            let t2 = eml_vec8(&t1, ones)?;
            let t3 = eml_vec8(c0, &t2)?;
            eml_vec8(&t3, cs[2].as_ref()?)
        }
        _ => None,
    };
    match res {
        Some(v) => {
            eval_vals[idx] = Some(v);
            Some(v)
        }
        None => {
            *dead = true;
            None
        }
    }
}

fn prop_tm_subgoals(
    idx: usize,
    toks: &[i64],
    children: &[[usize; 3]],
    eval_vals: &[Option<[Complex; 8]>],
    sub_vals: &mut [Option<[Complex; 8]>],
    sub_dir: &mut [i64],
    dead: &mut bool,
) {
    let g = match sub_vals[idx] {
        Some(v) => v,
        None => return,
    };
    if let Some(st) = eval_vals[idx] {
        let sd = sub_dir[idx];
        if (sd == 1 || sd == 2 || sd == 4)
            && !probes_match_vec8(&st, &g, 1e-4) {
                *dead = true;
            }
        return;
    }
    let tk = toks[idx];
    let ch = children[idx];
    match tk {
        TM_LET0 | TM_LET1 => {
            sub_vals[ch[1]] = Some(g);
            sub_dir[ch[1]] = 1;
            prop_tm_subgoals(ch[1], toks, children, eval_vals, sub_vals, sub_dir, dead);
        }
        TM_M_EXP => {
            if let Some(la) = safe_log_vec8(&g) {
                sub_vals[ch[0]] = Some(la);
                sub_dir[ch[0]] = 3;
                prop_tm_subgoals(ch[0], toks, children, eval_vals, sub_vals, sub_dir, dead);
            }
        }
        TM_M_LOG1 => {
            if let Some(eu) = safe_exp_vec8(&g) {
                sub_vals[ch[0]] = Some(eu);
                sub_dir[ch[0]] = 4;
                prop_tm_subgoals(ch[0], toks, children, eval_vals, sub_vals, sub_dir, dead);
            }
        }
        TM_M_GADG => {
            if let Some(eu) = safe_exp_vec8(&g) {
                sub_vals[ch[1]] = Some(eu);
                sub_dir[ch[1]] = 4;
                prop_tm_subgoals(ch[1], toks, children, eval_vals, sub_vals, sub_dir, dead);
            }
        }
        TM_M_SUB => {
            let su = eval_vals[ch[0]];
            let sv = eval_vals[ch[1]];
            if let (Some(u), None) = (su, sv) {
                let mut diff = [Complex(0.0, 0.0); 8];
                for k in 0..8 {
                    diff[k] = Complex(u[k].0 - g[k].0, u[k].1 - g[k].1);
                }
                if let Some(vv) = safe_exp_vec8(&diff) {
                    sub_vals[ch[1]] = Some(vv);
                    sub_dir[ch[1]] = 2;
                    prop_tm_subgoals(ch[1], toks, children, eval_vals, sub_vals, sub_dir, dead);
                }
            } else if let (None, Some(v)) = (su, sv) {
                if let Some(lv) = safe_log_vec8(&v) {
                    let mut sum = [Complex(0.0, 0.0); 8];
                    for k in 0..8 {
                        sum[k] = Complex(g[k].0 + lv[k].0, g[k].1 + lv[k].1);
                    }
                    sub_vals[ch[0]] = Some(sum);
                    sub_dir[ch[0]] = 2;
                    prop_tm_subgoals(ch[0], toks, children, eval_vals, sub_vals, sub_dir, dead);
                }
            }
        }
        TM_M_GADG_EML => {
            let su = eval_vals[ch[1]];
            let sv = eval_vals[ch[2]];
            if let (Some(u), None) = (su, sv) {
                let mut diff = [Complex(0.0, 0.0); 8];
                for k in 0..8 {
                    diff[k] = Complex(u[k].0 - g[k].0, u[k].1 - g[k].1);
                }
                if let Some(vv) = safe_exp_vec8(&diff) {
                    sub_vals[ch[2]] = Some(vv);
                    sub_dir[ch[2]] = 2;
                    prop_tm_subgoals(ch[2], toks, children, eval_vals, sub_vals, sub_dir, dead);
                }
            } else if let (None, Some(v)) = (su, sv) {
                if let Some(lv) = safe_log_vec8(&v) {
                    let mut sum = [Complex(0.0, 0.0); 8];
                    for k in 0..8 {
                        sum[k] = Complex(g[k].0 + lv[k].0, g[k].1 + lv[k].1);
                    }
                    sub_vals[ch[1]] = Some(sum);
                    sub_dir[ch[1]] = 2;
                    prop_tm_subgoals(ch[1], toks, children, eval_vals, sub_vals, sub_dir, dead);
                }
            }
        }
        TM_E => {
            let sa = eval_vals[ch[0]];
            let sb = eval_vals[ch[1]];
            if let (Some(a), None) = (sa, sb) {
                if let Some(ea) = safe_exp_vec8(&a) {
                    let mut diff = [Complex(0.0, 0.0); 8];
                    for k in 0..8 {
                        diff[k] = Complex(ea[k].0 - g[k].0, ea[k].1 - g[k].1);
                    }
                    if let Some(bv) = safe_exp_vec8(&diff) {
                        sub_vals[ch[1]] = Some(bv);
                        sub_dir[ch[1]] = 2;
                        prop_tm_subgoals(ch[1], toks, children, eval_vals, sub_vals, sub_dir, dead);
                    }
                }
            } else if let (None, Some(b)) = (sa, sb) {
                if let Some(lb) = safe_log_vec8(&b) {
                    let mut sum = [Complex(0.0, 0.0); 8];
                    for k in 0..8 {
                        sum[k] = Complex(g[k].0 + lb[k].0, g[k].1 + lb[k].1);
                    }
                    if let Some(av) = safe_log_vec8(&sum) {
                        sub_vals[ch[0]] = Some(av);
                        sub_dir[ch[0]] = 3;
                        prop_tm_subgoals(ch[0], toks, children, eval_vals, sub_vals, sub_dir, dead);
                    }
                }
            }
        }
        _ => {}
    }
}

#[allow(clippy::too_many_arguments)]
fn process_one_tm(
    toks: &[i64],
    len: usize,
    t_pad: usize,
    target_probes: &[Complex; 8],
    px: &[Complex; 8],
    py: &[Complex; 8],
    use_exec: bool,
    depth_out: &mut [i64],
    role_out: &mut [i64],
    scope_out: &mut [i64],
    path_out: &mut [i64],
    rel_out: &mut [i64],
    active_out: &mut [u8],
    sub_f_out: &mut [f32],
    sub_ok_out: &mut [u8],
    sub_dir_out: &mut [i64],
    eval_f_out: &mut [f32],
    eval_ok_out: &mut [u8],
) -> u8 {
    let n = len.min(t_pad);
    if n == 0 {
        return 1;
    }

    let mut parent = vec![-1_isize; n];
    let mut children = vec![[0_usize; 3]; n];
    let mut child_cnt = vec![0_usize; n];
    let mut stack: Vec<(isize, i64, i64, i64, i64)> = Vec::with_capacity(n + 4);
    stack.push((-1, 0, 0, 0, 1));

    for i in 0..n {
        let (p_idx, d, r_id, sc, pth) = match stack.pop() {
            Some(v) => v,
            None => return 1,
        };
        parent[i] = p_idx;
        if p_idx >= 0 {
            let pu = p_idx as usize;
            let cc = child_cnt[pu];
            if cc < 3 {
                children[pu][cc] = i;
                child_cnt[pu] = cc + 1;
            }
        }
        depth_out[i] = d.min(31);
        role_out[i] = r_id;
        scope_out[i] = sc & 3;
        path_out[i] = pth & 127;
        active_out[i] = 1;

        let tok = toks[i];
        if tok == TM_HOLE {
            continue;
        }
        let ar = tm_arity(tok);
        if tok == TM_LET0 {
            stack.push((i as isize, d + 1, 2, sc | 1, ((pth << 1) | 1) & 127));
            stack.push((i as isize, d + 1, 1, sc, (pth << 1) & 127));
        } else if tok == TM_LET1 {
            stack.push((i as isize, d + 1, 2, sc | 2, ((pth << 1) | 1) & 127));
            stack.push((i as isize, d + 1, 1, sc, (pth << 1) & 127));
        } else if ar == 1 {
            stack.push((i as isize, d + 1, 1, sc, (pth << 1) & 127));
        } else if ar == 2 {
            stack.push((i as isize, d + 1, 2, sc, ((pth << 1) | 1) & 127));
            stack.push((i as isize, d + 1, 1, sc, (pth << 1) & 127));
        } else if ar == 3 {
            stack.push((i as isize, d + 1, 3, sc, ((pth << 1) | 1) & 127));
            stack.push((i as isize, d + 1, 2, sc, ((pth << 1) | 1) & 127));
            stack.push((i as isize, d + 1, 1, sc, (pth << 1) & 127));
        }
    }

    // Build 5-way (T, T) relation matrix: 0=other, 1=self, 2=parent->child, 3=child->parent, 4=sibling
    for i in 0..n {
        rel_out[i * t_pad + i] = 1;
        let p = parent[i];
        if p >= 0 {
            let pu = p as usize;
            rel_out[pu * t_pad + i] = 2;
            rel_out[i * t_pad + pu] = 3;
            let cc = child_cnt[pu];
            for &sib in &children[pu][..cc] {
                if sib != i {
                    rel_out[sib * t_pad + i] = 4;
                    rel_out[i * t_pad + sib] = 4;
                }
            }
        }
    }

    if !use_exec {
        return 0;
    }

    let ones = [Complex(1.0, 0.0); 8];
    let mut eval_vals: Vec<Option<[Complex; 8]>> = vec![None; n];
    let mut dead = false;
    eval_tm_node(0, &toks[..n], &children, &child_cnt, &ones, px, py, None, None, &mut eval_vals, &mut dead);

    let mut sub_vals: Vec<Option<[Complex; 8]>> = vec![None; n];
    sub_vals[0] = Some(*target_probes);
    sub_dir_out[0] = 1;
    prop_tm_subgoals(0, &toks[..n], &children, &eval_vals, &mut sub_vals, &mut sub_dir_out[..n], &mut dead);

    for i in 0..n {
        if let Some(ev) = eval_vals[i] {
            write_conj_feat64(&ev, &mut eval_f_out[i * 64..(i + 1) * 64]);
            eval_ok_out[i] = 1;
        }
        if let Some(sv) = sub_vals[i] {
            write_conj_feat64(&sv, &mut sub_f_out[i * 64..(i + 1) * 64]);
            sub_ok_out[i] = 1;
        }
    }

    if dead { 1 } else { 0 }
}

/// Multithreaded Track 2 batch parser + bidirectional macro subgoal engine + collate.
///
/// # Safety
/// All caller-owned buffers must be contiguous, properly aligned, non-overlapping,
/// and have sizes matching `(B, T)`, `(B, T, T)`, `(B, T, 64)`, `(B, 8)`, and `(8,)`.
#[no_mangle]
pub unsafe extern "C" fn eml_dag_macro_subgoals_batch(
    toks: *const i64,
    lens: *const u32,
    b_size: usize,
    t_pad: usize,
    target_probes: *const Complex,
    probes_x: *const Complex,
    probes_y: *const Complex,
    use_exec: u8,
    use_y: u8,
    threads: usize,
    out_depth: *mut i64,
    out_role: *mut i64,
    out_scope: *mut i64,
    out_path: *mut i64,
    out_rel: *mut i64,
    out_active: *mut u8,
    out_sub_f: *mut f32,
    out_sub_ok: *mut u8,
    out_sub_dir: *mut i64,
    out_eval_f: *mut f32,
    out_eval_ok: *mut u8,
    out_dead: *mut u8,
) -> i32 {
    if b_size == 0 || t_pad == 0 || toks.is_null() || lens.is_null() || probes_x.is_null() || probes_y.is_null() {
        return -1;
    }
    let toks_s = std::slice::from_raw_parts(toks, b_size * t_pad);
    let lens_s = std::slice::from_raw_parts(lens, b_size);
    let px_slice = std::slice::from_raw_parts(probes_x, 8);
    let py_slice = std::slice::from_raw_parts(probes_y, 8);
    let mut px = [Complex(0.0, 0.0); 8];
    let mut py = [Complex(0.0, 0.0); 8];
    px.copy_from_slice(px_slice);
    if use_y != 0 {
        py.copy_from_slice(py_slice);
    }

    let tgt_s = if use_exec != 0 && !target_probes.is_null() {
        Some(std::slice::from_raw_parts(target_probes, b_size * 8))
    } else {
        None
    };

    let depth_s = std::slice::from_raw_parts_mut(out_depth, b_size * t_pad);
    let role_s = std::slice::from_raw_parts_mut(out_role, b_size * t_pad);
    let scope_s = std::slice::from_raw_parts_mut(out_scope, b_size * t_pad);
    let path_s = std::slice::from_raw_parts_mut(out_path, b_size * t_pad);
    let rel_s = std::slice::from_raw_parts_mut(out_rel, b_size * t_pad * t_pad);
    let active_s = std::slice::from_raw_parts_mut(out_active, b_size * t_pad);
    let sub_f_s = std::slice::from_raw_parts_mut(out_sub_f, b_size * t_pad * 64);
    let sub_ok_s = std::slice::from_raw_parts_mut(out_sub_ok, b_size * t_pad);
    let sub_dir_s = std::slice::from_raw_parts_mut(out_sub_dir, b_size * t_pad);
    let eval_f_s = std::slice::from_raw_parts_mut(out_eval_f, b_size * t_pad * 64);
    let eval_ok_s = std::slice::from_raw_parts_mut(out_eval_ok, b_size * t_pad);
    let dead_s = std::slice::from_raw_parts_mut(out_dead, b_size);

    // Zero all output buffers once
    depth_s.fill(0);
    role_s.fill(0);
    scope_s.fill(0);
    path_s.fill(0);
    rel_s.fill(0);
    active_s.fill(0);
    if use_exec != 0 {
        sub_f_s.fill(0.0);
        sub_ok_s.fill(0);
        sub_dir_s.fill(0);
        eval_f_s.fill(0.0);
        eval_ok_s.fill(0);
    }
    dead_s.fill(0);

    let n_workers = crate::workers(threads, b_size);
    let chunk = b_size.div_ceil(n_workers);
    let exec_flag = use_exec != 0 && tgt_s.is_some();

    std::thread::scope(|s| {
        let mut d_chunks = depth_s.chunks_mut(chunk * t_pad);
        let mut r_chunks = role_s.chunks_mut(chunk * t_pad);
        let mut sc_chunks = scope_s.chunks_mut(chunk * t_pad);
        let mut p_chunks = path_s.chunks_mut(chunk * t_pad);
        let mut rel_chunks = rel_s.chunks_mut(chunk * t_pad * t_pad);
        let mut act_chunks = active_s.chunks_mut(chunk * t_pad);
        let mut sf_chunks = sub_f_s.chunks_mut(chunk * t_pad * 64);
        let mut sok_chunks = sub_ok_s.chunks_mut(chunk * t_pad);
        let mut sdir_chunks = sub_dir_s.chunks_mut(chunk * t_pad);
        let mut ef_chunks = eval_f_s.chunks_mut(chunk * t_pad * 64);
        let mut eok_chunks = eval_ok_s.chunks_mut(chunk * t_pad);
        let mut dead_chunks = dead_s.chunks_mut(chunk);

        for w in 0..n_workers {
            let lo = w * chunk;
            if lo >= b_size {
                break;
            }
            let hi = (lo + chunk).min(b_size);
            let cnt = hi - lo;
            let dc = d_chunks.next().unwrap();
            let rc = r_chunks.next().unwrap();
            let scc = sc_chunks.next().unwrap();
            let pc = p_chunks.next().unwrap();
            let relc = rel_chunks.next().unwrap();
            let actc = act_chunks.next().unwrap();
            let sfc = sf_chunks.next().unwrap();
            let sokc = sok_chunks.next().unwrap();
            let sdirc = sdir_chunks.next().unwrap();
            let efc = ef_chunks.next().unwrap();
            let eokc = eok_chunks.next().unwrap();
            let deadc = dead_chunks.next().unwrap();

            s.spawn(move || {
                for (local_i, result) in deadc.iter_mut().take(cnt).enumerate() {
                    let bi = lo + local_i;
                    let mut tp = [Complex(0.0, 0.0); 8];
                    if let Some(ts) = tgt_s {
                        tp.copy_from_slice(&ts[bi * 8..(bi + 1) * 8]);
                    }
                    let t_lo = local_i * t_pad;
                    let t_hi = t_lo + t_pad;
                    let r_lo = local_i * t_pad * t_pad;
                    let r_hi = r_lo + t_pad * t_pad;
                    let f_lo = local_i * t_pad * 64;
                    let f_hi = f_lo + t_pad * 64;
                    *result = process_one_tm(
                        &toks_s[bi * t_pad..(bi + 1) * t_pad],
                        lens_s[bi] as usize,
                        t_pad,
                        &tp,
                        &px,
                        &py,
                        exec_flag,
                        &mut dc[t_lo..t_hi],
                        &mut rc[t_lo..t_hi],
                        &mut scc[t_lo..t_hi],
                        &mut pc[t_lo..t_hi],
                        &mut relc[r_lo..r_hi],
                        &mut actc[t_lo..t_hi],
                        &mut sfc[f_lo..f_hi],
                        &mut sokc[t_lo..t_hi],
                        &mut sdirc[t_lo..t_hi],
                        &mut efc[f_lo..f_hi],
                        &mut eokc[t_lo..t_hi],
                    );
                }
            });
        }
    });
    0
}

// ==============================================================================
// Track 1: Multithreaded Partial DAG Law Parser + 6-Way Relation Matrix Collate
// ==============================================================================

#[allow(clippy::too_many_arguments)]
fn process_one_dag_law(
    toks: &[i64],
    len: usize,
    t_pad: usize,
    depth_out: &mut [i64],
    role_out: &mut [i64],
    side_out: &mut [i64],
    scope_out: &mut [i64],
    path_out: &mut [i64],
    rel_out: &mut [i64],
    active_out: &mut [u8],
) {
    let n = len.min(t_pad);
    if n < 2 {
        return;
    }
    let mut parent = vec![-1_isize; n];
    let mut children = vec![[0_usize; 3]; n];
    let mut child_cnt = vec![0_usize; n];

    // Index 0: domain token
    depth_out[0] = 0;
    role_out[0] = 0;
    side_out[0] = 0;
    scope_out[0] = 0;
    path_out[0] = 1;
    active_out[0] = 1;

    // Stack: (parent, depth, role, side, scope, is_eq_slot, path)
    let mut stack: Vec<(isize, i64, i64, i64, i64, bool, i64)> = Vec::with_capacity(n + 4);
    stack.push((0, 1, 1, 0, 0, true, 1));

    for i in 1..n {
        let (p_idx, d, r_id, sd, sc, eq_flag, pth) = match stack.pop() {
            Some(v) => v,
            None => break,
        };
        parent[i] = p_idx;
        if p_idx >= 0 {
            let pu = p_idx as usize;
            let cc = child_cnt[pu];
            if cc < 3 {
                children[pu][cc] = i;
                child_cnt[pu] = cc + 1;
            }
        }
        depth_out[i] = d.min(31);
        role_out[i] = r_id;
        side_out[i] = sd;
        scope_out[i] = sc & 3;
        path_out[i] = pth & 127;
        active_out[i] = 1;

        let tok = toks[i];
        if tok == DAG_HOLE {
            continue;
        }
        if eq_flag {
            if tok == DAG_EQ {
                stack.push((i as isize, d + 1, 3, 2, sc, false, ((pth << 1) | 1) & 127));
                stack.push((i as isize, d + 1, 2, 1, sc, false, (pth << 1) & 127));
            } else if tok == DAG_LET0 {
                stack.push((i as isize, d + 1, 3, 0, sc | 1, true, ((pth << 1) | 1) & 127));
                stack.push((i as isize, d + 1, 2, 0, sc, false, (pth << 1) & 127));
            } else if tok == DAG_LET1 {
                stack.push((i as isize, d + 1, 3, 0, sc | 2, true, ((pth << 1) | 1) & 127));
                stack.push((i as isize, d + 1, 2, 0, sc, false, (pth << 1) & 127));
            }
            continue;
        }

        let ar = dag_arity(tok);
        if tok == DAG_LET0 {
            stack.push((i as isize, d + 1, 3, sd, sc | 1, false, ((pth << 1) | 1) & 127));
            stack.push((i as isize, d + 1, 2, sd, sc, false, (pth << 1) & 127));
        } else if tok == DAG_LET1 {
            stack.push((i as isize, d + 1, 3, sd, sc | 2, false, ((pth << 1) | 1) & 127));
            stack.push((i as isize, d + 1, 2, sd, sc, false, (pth << 1) & 127));
        } else if ar == 1 {
            stack.push((i as isize, d + 1, 2, sd, sc, false, (pth << 1) & 127));
        } else if ar == 2 {
            stack.push((i as isize, d + 1, 3, sd, sc, false, ((pth << 1) | 1) & 127));
            stack.push((i as isize, d + 1, 2, sd, sc, false, (pth << 1) & 127));
        } else if ar == 3 {
            stack.push((i as isize, d + 1, 4, sd, sc, false, ((pth << 1) | 1) & 127));
            stack.push((i as isize, d + 1, 3, sd, sc, false, ((pth << 1) | 1) & 127));
            stack.push((i as isize, d + 1, 2, sd, sc, false, (pth << 1) & 127));
        }
    }

    // Build 6-way relation matrix (0..5)
    for i in 0..n {
        rel_out[i * t_pad + i] = 1;
        let p = parent[i];
        if p >= 0 {
            let pu = p as usize;
            rel_out[pu * t_pad + i] = 2;
            rel_out[i * t_pad + pu] = 3;
            let cc = child_cnt[pu];
            for &sib in &children[pu][..cc] {
                if sib != i {
                    rel_out[sib * t_pad + i] = 4;
                    rel_out[i * t_pad + sib] = 4;
                }
            }
        }
    }
    // Cross-side same-depth relation = 5
    for i in 1..n {
        if side_out[i] == 1 {
            let di = depth_out[i];
            for j in 1..n {
                if side_out[j] == 2 && depth_out[j] == di && rel_out[i * t_pad + j] == 0 {
                    rel_out[i * t_pad + j] = 5;
                    rel_out[j * t_pad + i] = 5;
                }
            }
        }
    }
}

/// Multithreaded Track 1 partial DAG law parser & 6-way relation matrix collate.
///
/// # Safety
/// Caller owns contiguous, non-overlapping buffers sized `(B, T)` and `(B, T, T)`.
#[no_mangle]
pub unsafe extern "C" fn eml_dag_law_parse_batch(
    toks: *const i64,
    lens: *const u32,
    b_size: usize,
    t_pad: usize,
    threads: usize,
    out_depth: *mut i64,
    out_role: *mut i64,
    out_side: *mut i64,
    out_scope: *mut i64,
    out_path: *mut i64,
    out_rel: *mut i64,
    out_active: *mut u8,
) -> i32 {
    if b_size == 0 || t_pad == 0 || toks.is_null() || lens.is_null() {
        return -1;
    }
    let toks_s = std::slice::from_raw_parts(toks, b_size * t_pad);
    let lens_s = std::slice::from_raw_parts(lens, b_size);
    let depth_s = std::slice::from_raw_parts_mut(out_depth, b_size * t_pad);
    let role_s = std::slice::from_raw_parts_mut(out_role, b_size * t_pad);
    let side_s = std::slice::from_raw_parts_mut(out_side, b_size * t_pad);
    let scope_s = std::slice::from_raw_parts_mut(out_scope, b_size * t_pad);
    let path_s = std::slice::from_raw_parts_mut(out_path, b_size * t_pad);
    let rel_s = std::slice::from_raw_parts_mut(out_rel, b_size * t_pad * t_pad);
    let active_s = std::slice::from_raw_parts_mut(out_active, b_size * t_pad);

    depth_s.fill(0);
    role_s.fill(0);
    side_s.fill(0);
    scope_s.fill(0);
    path_s.fill(0);
    rel_s.fill(0);
    active_s.fill(0);

    let n_workers = crate::workers(threads, b_size);
    let chunk = b_size.div_ceil(n_workers);

    std::thread::scope(|s| {
        let mut d_chunks = depth_s.chunks_mut(chunk * t_pad);
        let mut r_chunks = role_s.chunks_mut(chunk * t_pad);
        let mut sd_chunks = side_s.chunks_mut(chunk * t_pad);
        let mut sc_chunks = scope_s.chunks_mut(chunk * t_pad);
        let mut p_chunks = path_s.chunks_mut(chunk * t_pad);
        let mut rel_chunks = rel_s.chunks_mut(chunk * t_pad * t_pad);
        let mut act_chunks = active_s.chunks_mut(chunk * t_pad);

        for w in 0..n_workers {
            let lo = w * chunk;
            if lo >= b_size {
                break;
            }
            let hi = (lo + chunk).min(b_size);
            let cnt = hi - lo;
            let dc = d_chunks.next().unwrap();
            let rc = r_chunks.next().unwrap();
            let sdc = sd_chunks.next().unwrap();
            let scc = sc_chunks.next().unwrap();
            let pc = p_chunks.next().unwrap();
            let relc = rel_chunks.next().unwrap();
            let actc = act_chunks.next().unwrap();

            s.spawn(move || {
                for local_i in 0..cnt {
                    let bi = lo + local_i;
                    let t_lo = local_i * t_pad;
                    let t_hi = t_lo + t_pad;
                    let r_lo = local_i * t_pad * t_pad;
                    let r_hi = r_lo + t_pad * t_pad;
                    process_one_dag_law(
                        &toks_s[bi * t_pad..(bi + 1) * t_pad],
                        lens_s[bi] as usize,
                        t_pad,
                        &mut dc[t_lo..t_hi],
                        &mut rc[t_lo..t_hi],
                        &mut sdc[t_lo..t_hi],
                        &mut scc[t_lo..t_hi],
                        &mut pc[t_lo..t_hi],
                        &mut relc[r_lo..r_hi],
                        &mut actc[t_lo..t_hi],
                    );
                }
            });
        }
    });
    0
}

// ==============================================================================
// Track 1 Collation: Fast Multithreaded DAG Law Probe Screener
// ==============================================================================

fn eval_dag_expr_scalar(
    toks: &[i64],
    pos: &mut usize,
    x: Complex,
    y: Complex,
    env0: Option<Complex>,
    env1: Option<Complex>,
) -> Option<Complex> {
    if *pos >= toks.len() {
        return None;
    }
    let tk = toks[*pos];
    *pos += 1;
    let one = Complex(1.0, 0.0);
    match tk {
        DAG_ONE => Some(one),
        DAG_X => Some(x),
        DAG_Y => Some(y),
        DAG_REF0 => env0,
        DAG_REF1 => env1,
        DAG_LET0 => {
            let v0 = eval_dag_expr_scalar(toks, pos, x, y, env0, env1)?;
            eval_dag_expr_scalar(toks, pos, x, y, Some(v0), env1)
        }
        DAG_LET1 => {
            let v1 = eval_dag_expr_scalar(toks, pos, x, y, env0, env1)?;
            eval_dag_expr_scalar(toks, pos, x, y, env0, Some(v1))
        }
        DAG_E => {
            let a = eval_dag_expr_scalar(toks, pos, x, y, env0, env1)?;
            let b = eval_dag_expr_scalar(toks, pos, x, y, env0, env1)?;
            c_eml(a, b)
        }
        DAG_M_EXP => {
            let a = eval_dag_expr_scalar(toks, pos, x, y, env0, env1)?;
            c_eml(a, one)
        }
        DAG_M_LOG1 => {
            let u = eval_dag_expr_scalar(toks, pos, x, y, env0, env1)?;
            let t1 = c_eml(one, u)?;
            let t2 = c_eml(t1, one)?;
            c_eml(one, t2)
        }
        DAG_M_GADG => {
            let c = eval_dag_expr_scalar(toks, pos, x, y, env0, env1)?;
            let u = eval_dag_expr_scalar(toks, pos, x, y, env0, env1)?;
            let t1 = c_eml(c, u)?;
            let t2 = c_eml(t1, one)?;
            c_eml(c, t2)
        }
        DAG_M_SUB => {
            let u = eval_dag_expr_scalar(toks, pos, x, y, env0, env1)?;
            let v = eval_dag_expr_scalar(toks, pos, x, y, env0, env1)?;
            let t1 = c_eml(one, u)?;
            let t2 = c_eml(t1, one)?;
            let t3 = c_eml(one, t2)?;
            c_eml(t3, v)
        }
        DAG_M_GADG_EML => {
            let c = eval_dag_expr_scalar(toks, pos, x, y, env0, env1)?;
            let u = eval_dag_expr_scalar(toks, pos, x, y, env0, env1)?;
            let v = eval_dag_expr_scalar(toks, pos, x, y, env0, env1)?;
            let t1 = c_eml(c, u)?;
            let t2 = c_eml(t1, one)?;
            let t3 = c_eml(c, t2)?;
            c_eml(t3, v)
        }
        _ => None,
    }
}

fn eval_dag_law_scalar(toks: &[i64], x: Complex, y: Complex) -> Option<(Complex, Complex)> {
    if toks.len() < 4 {
        return None;
    }
    let mut pos = 1usize; // skip domain token at index 0
    let mut env0: Option<Complex> = None;
    let mut env1: Option<Complex> = None;
    loop {
        if pos >= toks.len() {
            return None;
        }
        let tk = toks[pos];
        pos += 1;
        if tk == DAG_LET0 {
            env0 = Some(eval_dag_expr_scalar(toks, &mut pos, x, y, env0, env1)?);
        } else if tk == DAG_LET1 {
            env1 = Some(eval_dag_expr_scalar(toks, &mut pos, x, y, env0, env1)?);
        } else if tk == DAG_EQ {
            let lhs = eval_dag_expr_scalar(toks, &mut pos, x, y, env0, env1)?;
            let rhs = eval_dag_expr_scalar(toks, &mut pos, x, y, env0, env1)?;
            if pos != toks.len() {
                return None;
            }
            return Some((lhs, rhs));
        } else {
            return None;
        }
    }
}

/// Screen a batch of complete DAG+macro laws over `P` complex probe pairs `(px[k], py[k])`.
/// Writes status per law: `0 = insufficient valid probes / invalid syntax`, `1 = disproved`, `2 = probe-true`.
///
/// # Safety
/// Caller owns valid contiguous buffers sized `(B, T)`, `(B,)`, `(P,)`, `(P,)`, `(B,)`.
#[no_mangle]
pub unsafe extern "C" fn eml_dag_law_probe_batch(
    toks: *const i64,
    lens: *const u32,
    b_size: usize,
    t_pad: usize,
    probes_x: *const Complex,
    probes_y: *const Complex,
    n_probes: usize,
    min_valid: usize,
    tol: f64,
    threads: usize,
    out_status: *mut u8,
) -> i32 {
    if b_size == 0 || t_pad == 0 || n_probes == 0 || toks.is_null() || lens.is_null() || probes_x.is_null() || probes_y.is_null() || out_status.is_null() {
        return -1;
    }
    let toks_s = std::slice::from_raw_parts(toks, b_size * t_pad);
    let lens_s = std::slice::from_raw_parts(lens, b_size);
    let px = std::slice::from_raw_parts(probes_x, n_probes);
    let py = std::slice::from_raw_parts(probes_y, n_probes);
    let out = std::slice::from_raw_parts_mut(out_status, b_size);

    let n_workers = crate::workers(threads, b_size);
    let chunk = b_size.div_ceil(n_workers);
    std::thread::scope(|s| {
        let mut o_chunks = out.chunks_mut(chunk);
        for w in 0..n_workers {
            let lo = w * chunk;
            if lo >= b_size {
                break;
            }
            let hi = (lo + chunk).min(b_size);
            let cnt = hi - lo;
            let oc = o_chunks.next().unwrap();
            s.spawn(move || {
                for (local_i, result) in oc.iter_mut().take(cnt).enumerate() {
                    let bi = lo + local_i;
                    let n = (lens_s[bi] as usize).min(t_pad);
                    let row = &toks_s[bi * t_pad..bi * t_pad + n];
                    let mut valid = 0usize;
                    let mut bad = false;
                    for k in 0..n_probes {
                        if let Some((vl, vr)) = eval_dag_law_scalar(row, px[k], py[k]) {
                            valid += 1;
                            let diff = (vl.0 - vr.0).hypot(vl.1 - vr.1);
                            let sc = 1.0_f64.max(c_abs(vl).max(c_abs(vr)));
                            if diff > tol * sc {
                                bad = true;
                                break;
                            }
                        }
                    }
                    *result = if bad {
                        1
                    } else if valid >= min_valid {
                        2
                    } else {
                        0
                    };
                }
            });
        }
    });
    0
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn tm_subgoals_exact_and_pruning() {
        let px = [Complex(0.42, 0.53); 8];
        let py = [Complex(0.58, -0.41); 8];
        // M_SUB(x, y) = x - Log(y)
        let mut tgt = [Complex(0.0, 0.0); 8];
        for k in 0..8 {
            let ly = c_log(py[k]).unwrap();
            tgt[k] = Complex(px[k].0 - ly.0, px[k].1 - ly.1);
        }
        // Partial: M_SUB(x, HOLE) -> not dead, hole sub_dir = 2
        let toks = [TM_M_SUB, TM_X, TM_HOLE];
        let mut depth = [0; 3];
        let mut role = [0; 3];
        let mut scope = [0; 3];
        let mut path = [0; 3];
        let mut rel = [0; 9];
        let mut active = [0; 3];
        let mut sub_f = [0.0f32; 192];
        let mut sub_ok = [0; 3];
        let mut sub_dir = [0; 3];
        let mut eval_f = [0.0f32; 192];
        let mut eval_ok = [0; 3];
        let dead = process_one_tm(
            &toks, 3, 3, &tgt, &px, &py, true,
            &mut depth, &mut role, &mut scope, &mut path, &mut rel, &mut active,
            &mut sub_f, &mut sub_ok, &mut sub_dir, &mut eval_f, &mut eval_ok,
        );
        assert_eq!(dead, 0);
        assert_eq!(sub_ok[2], 1);
        assert_eq!(sub_dir[2], 2);

        // Wrong complete tree M_SUB(x, x) -> dead = 1
        let toks_bad = [TM_M_SUB, TM_X, TM_X];
        let dead2 = process_one_tm(
            &toks_bad, 3, 3, &tgt, &px, &py, true,
            &mut depth, &mut role, &mut scope, &mut path, &mut rel, &mut active,
            &mut sub_f, &mut sub_ok, &mut sub_dir, &mut eval_f, &mut eval_ok,
        );
        assert_eq!(dead2, 1);
    }

    #[test]
    fn dag_law_probe_true_identity() {
        // <global> = M_EXP(M_LOG1(x)) x  (exp(Log(x)) = x)
        let toks = [0, DAG_EQ, DAG_M_EXP, DAG_M_LOG1, DAG_X, DAG_X];
        let px = [Complex(0.7, 0.4), Complex(-0.5, 0.9)];
        let py = [Complex(0.3, -0.2), Complex(1.1, 0.2)];
        let mut st = [0u8; 1];
        let lens = [toks.len() as u32];
        let rc = unsafe {
            eml_dag_law_probe_batch(
                toks.as_ptr(), lens.as_ptr(), 1, toks.len(),
                px.as_ptr(), py.as_ptr(), 2, 2, 1e-7, 1, st.as_mut_ptr(),
            )
        };
        assert_eq!(rc, 0);
        assert_eq!(st[0], 2);
    }
}
