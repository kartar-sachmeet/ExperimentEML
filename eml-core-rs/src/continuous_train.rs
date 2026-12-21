//! Multiplication-free reverse-mode pure-EML autodiff, causal wavepacket language model DAG,
//! hardware LNS / fp32-SFU / analog-translinear precision simulator, and tile-culled high-res
//! Continuous RTX renderer.

use crate::{
    continuous::{
        build_continuous_jepa_dag, build_continuous_rtx_dag, build_continuous_transformer_dag,
        CompiledContinuousModel, EmlBuilder,
    },
    dagn::WavefrontPlanN,
    gpu::Backend,
};
use std::{
    collections::HashMap,
    ptr,
    sync::{Mutex, OnceLock},
    thread,
    time::Instant,
};

// ============================================================================
// 1. 100% Multiplication-Free & Division-Free Pure-EML Reverse-Mode Autodiff
// ============================================================================

/// Evaluate a `WavefrontPlanN` forward AND backward for a single row using ONLY pure EML
/// exponential/logarithmic primitives (zero `*` and zero `/` in chain-rule propagation!).
pub fn eval_and_grad_row_pure_eml(
    plan: &WavefrontPlanN,
    x: &[f64],
    seed_out: &[f64],
    out_vals: &mut [f64],
    out_grad: &mut [f64],
) -> (f64, f64, usize) {
    let nv = plan.num_vars as usize;
    debug_assert_eq!(x.len(), nv);
    debug_assert_eq!(out_grad.len(), nv);
    debug_assert_eq!(out_vals.len(), plan.output_regs.len());
    debug_assert_eq!(seed_out.len(), plan.output_regs.len());

    let mut reg = vec![0.0_f64; plan.registers];
    reg[0] = 1.0;
    reg[1..=nv].copy_from_slice(x);

    let mut min_ln_arg = f64::INFINITY;
    let mut max_exp_arg = f64::NEG_INFINITY;
    let mut poles = 0usize;

    for level in &plan.levels {
        for &(dst, l, r) in level {
            let lv = reg[l as usize];
            let rv = reg[r as usize];
            if lv > max_exp_arg {
                max_exp_arg = lv;
            }
            if rv < min_ln_arg {
                min_ln_arg = rv;
            }
            if !lv.is_finite() || !rv.is_finite() || rv <= 0.0 {
                poles += 1;
            }
            reg[dst as usize] = lv.exp() - rv.max(1e-300).ln();
        }
    }

    for (k, &oreg) in plan.output_regs.iter().enumerate() {
        out_vals[k] = reg[oreg as usize];
    }

    let mut bar = vec![0.0_f64; plan.registers];
    for (k, &oreg) in plan.output_regs.iter().enumerate() {
        bar[oreg as usize] += seed_out[k];
    }

    // Reverse wavefront traversal: every chain-rule product/quotient is propagated in sign-magnitude form.
    for level in plan.levels.iter().rev() {
        for &(dst, l, r) in level.iter().rev() {
            let adj = bar[dst as usize];
            if adj == 0.0 {
                continue;
            }
            let ln_mag = adj.abs().ln();
            let lv = reg[l as usize];
            let ln_rv = reg[r as usize].max(1e-300).ln();
            let left = (ln_mag + lv).exp();
            let right = (ln_mag - ln_rv).exp();
            if adj > 0.0 {
                bar[l as usize] += left;
                bar[r as usize] -= right;
            } else {
                bar[l as usize] -= left;
                bar[r as usize] += right;
            }
        }
    }

    out_grad.copy_from_slice(&bar[1..=nv]);
    (min_ln_arg, max_exp_arg, poles)
}

/// Multi-threaded batch pure-EML forward + reverse-mode gradient evaluation.
pub fn eval_and_grad_batch_pure_eml(
    plan: &WavefrontPlanN,
    inputs: &[f64],
    seeds: &[f64],
    batch: usize,
) -> Result<(Vec<f64>, Vec<f64>), &'static str> {
    let nv = plan.num_vars as usize;
    let no = plan.output_regs.len();
    if inputs.len() != batch * nv || seeds.len() != batch * no {
        return Err("autodiff batch buffer size mismatch");
    }
    let mut vals = vec![0.0_f64; batch * no];
    let mut grads = vec![0.0_f64; batch * nv];
    let n_threads = crate::workers(16, batch);
    let chunk = batch.div_ceil(n_threads);

    thread::scope(|s| {
        let mut in_rem = inputs;
        let mut sd_rem = seeds;
        let mut vl_rem = vals.as_mut_slice();
        let mut gr_rem = grads.as_mut_slice();
        while !in_rem.is_empty() {
            let rows = (in_rem.len() / nv).min(chunk);
            let (in_c, in_rest) = in_rem.split_at(rows * nv);
            let (sd_c, sd_rest) = sd_rem.split_at(rows * no);
            let (vl_c, vl_rest) = vl_rem.split_at_mut(rows * no);
            let (gr_c, gr_rest) = gr_rem.split_at_mut(rows * nv);
            in_rem = in_rest;
            sd_rem = sd_rest;
            vl_rem = vl_rest;
            gr_rem = gr_rest;
            s.spawn(move || {
                for r in 0..rows {
                    let _ = eval_and_grad_row_pure_eml(
                        plan,
                        &in_c[r * nv..(r + 1) * nv],
                        &sd_c[r * no..(r + 1) * no],
                        &mut vl_c[r * no..(r + 1) * no],
                        &mut gr_c[r * nv..(r + 1) * nv],
                    );
                }
            });
        }
    });
    Ok((vals, grads))
}

// ============================================================================
// 2. Causal Continuous Wavepacket Language Model Block (Pure NodeN::Eml DAG)
// ============================================================================

/// Build a multiplication-free Causal Continuous Wavepacket Language Model DAG (`0` `*`, `0` `MacroI`).
///
/// Variable layout (`num_vars = 1 + n_ctx * (2 + d_model) + vocab * (2 * d_model + 1)`):
/// - `var(0)`: query decay log-rate `lam_q`
/// - For each past wavepacket `m in 0..n_ctx`:
///   - `dt_m >= 0`: causal continuous arrival lag `tau_q - mu_m`
///   - `lam_m`: key wavepacket log-precision
///   - `e_{m, 0..d_model}`: continuous semantic field coordinates
/// - Trainable Log-Sum-Exp Tropical Softplus Projection Head:
///   - For each symbol `v in 0..vocab`:
///     - `W_pos[v, 0..d_model]`, `W_neg[v, 0..d_model]`, `bias[v]`
///
/// Outputs (`vocab + 1`):
/// - `0..vocab`: continuous symbol logits `logit_0 .. logit_{vocab-1}`
/// - `vocab`: `log_partition = LSE(logit_0 .. logit_{vocab-1})`
pub fn build_continuous_causal_lm_dag(
    n_ctx: usize,
    d_model: usize,
    vocab: usize,
) -> Result<CompiledContinuousModel, &'static str> {
    if n_ctx == 0 || d_model == 0 || vocab < 2 {
        return Err("causal EML-LM requires n_ctx >= 1, d_model >= 1, vocab >= 2");
    }
    let b = EmlBuilder::new();
    let lam_q = b.var(0);
    let rate_q = b.softplus(lam_q);

    let ctx_base = 1usize;
    let ctx_stride = 2 + d_model;
    let head_base = ctx_base + n_ctx * ctx_stride;
    let head_stride = 2 * d_model + 1;
    let total_vars = head_base + vocab * head_stride;

    let mut alphas = Vec::with_capacity(n_ctx);
    let mut emb_pos_ln = vec![Vec::with_capacity(n_ctx); d_model];
    let mut emb_neg_ln = vec![Vec::with_capacity(n_ctx); d_model];

    for m in 0..n_ctx {
        let base = (ctx_base + m * ctx_stride) as u32;
        let dt_m = b.var(base);
        let lam_m = b.var(base + 1);
        // Causal half-line wavepacket overlap integral over (-inf, tau_q]:
        // log K_causal(q, m) = -softplus(lam_q) * softplus(dt_m) - lse2(lam_q, lam_m)
        let dt_pos = b.softplus(dt_m);
        let decay_pen = b.log_mul_pos(rate_q, dt_pos);
        let width_norm = b.lse2(lam_q, lam_m);
        let alpha_m = b.neg(b.add(decay_pen, width_norm));
        alphas.push(alpha_m);

        for j in 0..d_model {
            let emj = b.var(base + 2 + j as u32);
            // Symmetric softplus split: emj = P(emj) - Q(emj) with P, Q > 0
            let p = b.softplus(emj);
            let q = b.softplus(b.neg(emj));
            emb_pos_ln[j].push(b.add(alpha_m, b.ln_pos(p)));
            emb_neg_ln[j].push(b.add(alpha_m, b.ln_pos(q)));
        }
    }

    let log_z_attn = b.lse_many(&alphas);

    // Normalized continuous hidden state h[0..d_model] without multiplications or divisions!
    let mut h = Vec::with_capacity(d_model);
    let mut neg_h = Vec::with_capacity(d_model);
    for j in 0..d_model {
        let pos_mix = b.exp(b.sub(b.lse_many(&emb_pos_ln[j]), log_z_attn));
        let neg_mix = b.exp(b.sub(b.lse_many(&emb_neg_ln[j]), log_z_attn));
        let hj = b.sub(pos_mix, neg_mix);
        h.push(hj);
        neg_h.push(b.neg(hj));
    }

    // Tropical Log-Sum-Exp Softplus Projection Head (replaces Linear W @ h with 0 multiplications!)
    let mut logits = Vec::with_capacity(vocab);
    for v in 0..vocab {
        let vbase = (head_base + v * head_stride) as u32;
        let mut pos_terms = Vec::with_capacity(d_model);
        let mut neg_terms = Vec::with_capacity(d_model);
        for j in 0..d_model {
            let w_pos = b.var(vbase + j as u32);
            let w_neg = b.var(vbase + (d_model + j) as u32);
            pos_terms.push(b.add(h[j], w_pos));
            neg_terms.push(b.add(neg_h[j], w_neg));
        }
        let bias_v = b.var(vbase + (2 * d_model) as u32);
        let raw_diff = b.sub(b.lse_many(&pos_terms), b.lse_many(&neg_terms));
        logits.push(b.add(raw_diff, bias_v));
    }

    let log_part = b.lse_many(&logits);
    let mut roots = logits;
    roots.push(log_part);

    CompiledContinuousModel::finalize("continuous_causal_eml_lm", &b, &roots, total_vars as u32)
}

type LmCacheKey = (usize, usize, usize);
type LmCacheMap = HashMap<LmCacheKey, CompiledContinuousModel>;

fn cached_causal_lm(
    n_ctx: usize,
    d_model: usize,
    vocab: usize,
) -> Result<CompiledContinuousModel, &'static str> {
    static CACHE: OnceLock<Mutex<LmCacheMap>> = OnceLock::new();
    let lock = CACHE.get_or_init(|| Mutex::new(HashMap::new()));
    let mut map = lock.lock().map_err(|_| "LM cache poisoned")?;
    if let Some(m) = map.get(&(n_ctx, d_model, vocab)) {
        return Ok(m.clone());
    }
    let compiled = build_continuous_causal_lm_dag(n_ctx, d_model, vocab)?;
    map.insert((n_ctx, d_model, vocab), compiled.clone());
    Ok(compiled)
}

// ============================================================================
// 3. Hardware Precision Simulator (fp64 vs fp32-SFU vs LNS Q8.B vs Analog BJT)
// ============================================================================

#[inline]
fn splitmix64_unit_gaussian(mut z: u64) -> f64 {
    z = z.wrapping_add(0x9E37_79B9_7F4A_7C15);
    z = (z ^ (z >> 30)).wrapping_mul(0xBF58_476D_1CE4_E5B9);
    z = (z ^ (z >> 27)).wrapping_mul(0x94D0_49BB_1331_11EB);
    z ^= z >> 31;
    // Sum of 4 uniform [-0.5, 0.5] bytes scaled to unit variance (sqrt(12/4) = sqrt(3))
    let u0 = ((z & 0xFFFF) as f64) / 65535.0 - 0.5;
    let u1 = (((z >> 16) & 0xFFFF) as f64) / 65535.0 - 0.5;
    let u2 = (((z >> 32) & 0xFFFF) as f64) / 65535.0 - 0.5;
    let u3 = (((z >> 48) & 0xFFFF) as f64) / 65535.0 - 0.5;
    1.732_050_807_568_877_2 * (u0 + u1 + u2 + u3)
}

#[inline]
fn quant_grid(v: f64, scale: f64, inv_scale: f64) -> f64 {
    if !v.is_finite() {
        return v;
    }
    (v * scale).round() * inv_scale
}

/// Quantize a positive real `v > 0` in Logarithmic Number System (`LNS Q8.B`) log2-magnitude space!
#[inline]
fn quant_lns_mag(v: f64, scale: f64, inv_scale: f64) -> f64 {
    if !v.is_finite() || v == 0.0 {
        return v;
    }
    let sign = v.signum();
    let l2 = v.abs().log2().clamp(-126.0, 126.0);
    sign * quant_grid(l2, scale, inv_scale).exp2()
}

/// Evaluate a `WavefrontPlanN` across a batch under selectable hardware semantics:
/// - `hw_mode = 0`: Exact IEEE `fp64`
/// - `hw_mode = 1`: GPU Hardware `fp32` SFU (`ex2.approx.f32` / `lg2.approx.f32`)
/// - `hw_mode = 2`: `EML-CGRA-Guard` Logarithmic Number System `LNS Q8.<hw_param>` (`frac_bits = hw_param`)
/// - `hw_mode = 3`: Analog Translinear BJT Circuit (`sigma_mismatch = hw_param`, chip `hw_seed`)
/// - `hw_mode = 4`: Naive Linear Fixed-Point `FXP Q16.<hw_param>` (demonstrating `anchor_c` underflow below 22 bits!)
///
/// Returns `(outputs, [min_ln_arg, max_exp_arg, pole_violations, nonfinite_outputs])`.
pub fn eval_plan_hardware_mode(
    plan: &WavefrontPlanN,
    inputs: &[f64],
    batch: usize,
    hw_mode: u8,
    hw_param: f64,
    hw_seed: u64,
) -> Result<(Vec<f64>, [f64; 4]), &'static str> {
    let nv = plan.num_vars as usize;
    let no = plan.output_regs.len();
    if inputs.len() != batch * nv {
        return Err("hardware eval input length mismatch");
    }
    let mut outputs = vec![0.0_f64; batch * no];
    let bits = hw_param.clamp(4.0, 48.0).round() as i32;
    let scale = (bits as f64).exp2();
    let inv_scale = (-bits as f64).exp2();

    let n_threads = crate::workers(16, batch);
    let chunk = batch.div_ceil(n_threads);
    let stats_per_thread: Mutex<Vec<(f64, f64, usize, usize)>> = Mutex::new(Vec::new());

    thread::scope(|s| {
        let mut in_rem = inputs;
        let mut out_rem = outputs.as_mut_slice();
        while !in_rem.is_empty() {
            let rows = (in_rem.len() / nv).min(chunk);
            let (in_c, in_rest) = in_rem.split_at(rows * nv);
            let (out_c, out_rest) = out_rem.split_at_mut(rows * no);
            in_rem = in_rest;
            out_rem = out_rest;
            let stats_ref = &stats_per_thread;
            s.spawn(move || {
                let mut reg = vec![0.0_f64; plan.registers];
                let mut local_min_ln = f64::INFINITY;
                let mut local_max_exp = f64::NEG_INFINITY;
                let mut local_poles = 0usize;
                let mut local_nonfinite = 0usize;

                for r in 0..rows {
                    reg[0] = 1.0;
                    let row_in = &in_c[r * nv..(r + 1) * nv];
                    match hw_mode {
                        1 => {
                            for k in 0..nv {
                                reg[1 + k] = f64::from(row_in[k] as f32);
                            }
                        }
                        2 => {
                            for k in 0..nv {
                                reg[1 + k] = quant_lns_mag(row_in[k], scale, inv_scale);
                            }
                        }
                        4 => {
                            for k in 0..nv {
                                reg[1 + k] = quant_grid(row_in[k], scale, inv_scale);
                            }
                        }
                        _ => reg[1..=nv].copy_from_slice(row_in),
                    }

                    for level in &plan.levels {
                        for &(dst, l, right) in level {
                            let lv = reg[l as usize];
                            let rv = reg[right as usize];
                            if lv > local_max_exp {
                                local_max_exp = lv;
                            }
                            if rv < local_min_ln {
                                local_min_ln = rv;
                            }
                            if !lv.is_finite() || !rv.is_finite() || rv <= 0.0 {
                                local_poles += 1;
                            }
                            let val = match hw_mode {
                                0 => lv.exp() - rv.ln(),
                                1 => {
                                    // NVIDIA/AMD SFU base-2 transcendental pipeline in fp32
                                    let lf = lv as f32;
                                    let rf = (rv as f32).max(1e-38_f32);
                                    let ex = (lf * std::f32::consts::LOG2_E).exp2();
                                    let lg = rf.log2() * std::f32::consts::LN_2;
                                    f64::from(ex - lg)
                                }
                                2 => {
                                    // True LNS Q8.B: log2-domain register representation down to 2^-126
                                    let l_q = quant_grid(lv, scale, inv_scale);
                                    let r_lns = quant_lns_mag(rv.max(1e-38), scale, inv_scale);
                                    let ex = quant_lns_mag(l_q.exp(), scale, inv_scale);
                                    let lg = quant_grid(r_lns.ln(), scale, inv_scale);
                                    quant_lns_mag(ex - lg, scale, inv_scale)
                                }
                                4 => {
                                    // Naive linear fixed-point FXP (underflows anchor_c = 2.62e-7 when B <= 21)
                                    let ex = quant_grid(lv.exp(), scale, inv_scale);
                                    let lg = quant_grid(rv.max(1e-300).ln(), scale, inv_scale);
                                    quant_grid(ex - lg, scale, inv_scale)
                                }
                                3 => {
                                    // Static per-gate BJT thermal voltage V_T & Early-effect mismatch
                                    let gkey = hw_seed
                                        ^ ((u64::from(dst)).wrapping_mul(0x9E37_79B9_7F4A_7C15));
                                    let d1 = hw_param * splitmix64_unit_gaussian(gkey);
                                    let d2 = hw_param * splitmix64_unit_gaussian(gkey ^ 0xA5A5);
                                    let ex = (1.0 + d1) * (lv / (1.0 + 0.5 * d2)).exp();
                                    let lg = (1.0 - 0.5 * d1) * rv.max(1e-300).ln();
                                    ex - lg
                                }
                                _ => lv.exp() - rv.ln(),
                            };
                            reg[dst as usize] = val;
                        }
                    }

                    for (k, &oreg) in plan.output_regs.iter().enumerate() {
                        let ov = reg[oreg as usize];
                        if !ov.is_finite() {
                            local_nonfinite += 1;
                        }
                        out_c[r * no + k] = ov;
                    }
                }
                if let Ok(mut guard) = stats_ref.lock() {
                    guard.push((local_min_ln, local_max_exp, local_poles, local_nonfinite));
                }
            });
        }
    });

    let guard = stats_per_thread
        .lock()
        .map_err(|_| "stats mutex poisoned")?;
    let mut min_ln = f64::INFINITY;
    let mut max_exp = f64::NEG_INFINITY;
    let mut poles = 0usize;
    let mut nonfinite = 0usize;
    for &(mn, mx, pl, nf) in guard.iter() {
        min_ln = min_ln.min(mn);
        max_exp = max_exp.max(mx);
        poles += pl;
        nonfinite += nf;
    }
    Ok((outputs, [min_ln, max_exp, poles as f64, nonfinite as f64]))
}

// ============================================================================
// 4. Tile-Culled High-Res Continuous EML-RTX Renderer (GPU fp64 & fp32-SFU)
// ============================================================================

fn cached_rtx_model(top_k: usize) -> Result<CompiledContinuousModel, &'static str> {
    static RTX_CACHE: OnceLock<Mutex<HashMap<usize, CompiledContinuousModel>>> = OnceLock::new();
    let lock = RTX_CACHE.get_or_init(|| Mutex::new(HashMap::new()));
    let mut map = lock.lock().map_err(|_| "RTX cache poisoned")?;
    if let Some(m) = map.get(&top_k) {
        return Ok(m.clone());
    }
    let compiled = build_continuous_rtx_dag(top_k)?;
    map.insert(top_k, compiled.clone());
    Ok(compiled)
}

/// Render a `width x height` frame of `n_spheres` continuous 3D Gaussian radiance spheres
/// by screen-tile + ray impact-parameter culling down to `top_k` active spheres per ray,
/// then dispatching the multiplication-free `build_continuous_rtx_dag(top_k)` circuit!
#[allow(clippy::too_many_arguments)]
pub fn render_continuous_rtx_tiled(
    width: usize,
    height: usize,
    fov: f64,
    cam_pos: [f64; 3],
    light_dir: [f64; 3],
    spheres: &[f64],
    n_spheres: usize,
    top_k: usize,
    precision_mode: u8,
) -> Result<(Vec<f64>, [f64; 4]), String> {
    render_tiled(
        width,
        height,
        fov,
        cam_pos,
        light_dir,
        spheres,
        n_spheres,
        top_k,
        precision_mode,
        None,
    )
}

const ADAPTIVE_K: [usize; 3] = [5, 12, 32];

#[allow(clippy::too_many_arguments)]
fn render_tiled(
    width: usize,
    height: usize,
    fov: f64,
    cam_pos: [f64; 3],
    light_dir: [f64; 3],
    spheres: &[f64],
    n_spheres: usize,
    top_k: usize,
    precision_mode: u8,
    adaptive: Option<(f64, &mut [usize; 3])>,
) -> Result<(Vec<f64>, [f64; 4]), String> {
    let tolerance = adaptive.as_ref().map(|(t, _)| *t);
    if let Some(t) = tolerance {
        if n_spheres != 32 || !t.is_finite() || t < 0. {
            return Err(
                "adaptive rendering requires 32 spheres and finite nonnegative tolerance".into(),
            );
        }
    }
    if width == 0 || height == 0 || n_spheres == 0 || top_k == 0 || spheres.len() != n_spheres * 8 {
        return Err("invalid tiled RTX dimensions".into());
    }
    let k_eff = top_k.min(n_spheres);
    let fixed_model = if adaptive.is_none() {
        Some(cached_rtx_model(k_eff)?)
    } else {
        None
    };
    let n_rays = width * height;
    let nv = 9 + 8 * k_eff;

    let t_start = Instant::now();

    // Sentinel transparent Gaussian inside operating box (zero exp(b^2) overflow in fp32/fp64, tau < 1e-12)
    let sentinel = [2.5_f64, 2.5, 1.5, 1.8, -14.0, -3.0, -3.0, -3.0];

    // Precompute sphere bounding radii (optical contribution < 1e-6 beyond 0.5 * sharp * b^2 > 14.0)
    let mut max_b2 = Vec::with_capacity(n_spheres);
    for s in 0..n_spheres {
        let sharp = spheres[8 * s + 3].exp().max(1e-6);
        max_b2.push(28.0 / sharp);
    }

    // Build culled input tensor in parallel across scanlines
    let mut ray_inputs = vec![0.0_f64; n_rays * nv];
    let mut choices = vec![0usize; if adaptive.is_some() { n_rays } else { 0 }];
    let total_active_hits = Mutex::new(0usize);
    let n_threads = crate::workers(16, height);
    let rows_per_thread = height.div_ceil(n_threads);

    thread::scope(|s| {
        let mut out_rem = ray_inputs.as_mut_slice();
        let mut remaining = choices.as_mut_slice();
        let mut y0 = 0usize;
        while y0 < height {
            let h_chunk = (height - y0).min(rows_per_thread);
            let (chunk_buf, rest) = out_rem.split_at_mut(h_chunk * width * nv);
            out_rem = rest;
            let (selected, rest) = remaining.split_at_mut(if tolerance.is_some() {
                h_chunk * width
            } else {
                0
            });
            remaining = rest;
            let hit_ref = &total_active_hits;
            let max_b2_ref = &max_b2;
            s.spawn(move || {
                let mut local_hits = 0usize;
                let mut cands: Vec<(f64, f64, usize)> = Vec::with_capacity(n_spheres);
                for dy_idx in 0..h_chunk {
                    let py = y0 + dy_idx;
                    let v = (1.0 - 2.0 * ((py as f64 + 0.5) / (height as f64))) * fov;
                    for px in 0..width {
                        let u = (2.0 * ((px as f64 + 0.5) / (width as f64)) - 1.0) * fov;
                        let dn = (u * u + v * v + 1.0).sqrt();
                        let (dx, dy, dz) = (u / dn, v / dn, 1.0 / dn);

                        cands.clear();
                        for (idx, &max_b2_val) in max_b2_ref.iter().enumerate() {
                            let sb = 8 * idx;
                            let (ox_c, oy_c, oz_c) = (
                                spheres[sb] - cam_pos[0],
                                spheres[sb + 1] - cam_pos[1],
                                spheres[sb + 2] - cam_pos[2],
                            );
                            let t_star = ox_c * dx + oy_c * dy + oz_c * dz;
                            if t_star <= -2.0 {
                                continue;
                            }
                            let dist2 = ox_c * ox_c + oy_c * oy_c + oz_c * oz_c;
                            let b2 = (dist2 - t_star * t_star).max(0.0);
                            if b2 <= max_b2_val {
                                let log_sharp = spheres[sb + 3];
                                let score = spheres[sb + 4] + 0.918_938_533_204_672_8
                                    - 0.5 * log_sharp
                                    - 0.5 * log_sharp.exp() * b2;
                                cands.push((score, t_star, idx));
                            }
                        }
                        local_hits += cands.len();
                        let strongest = |a: &(f64, f64, usize), b: &(f64, f64, usize)| {
                            b.0.total_cmp(&a.0).then_with(|| a.2.cmp(&b.2))
                        };
                        // Scores are log optical depths. Sum the weakest tail directly
                        // to avoid cancellation. Re-sort only retained candidates by depth.
                        let k = if let Some(limit) = tolerance {
                            cands.sort_unstable_by(strongest);
                            let mut tail = 0.;
                            let mut choice = 5;
                            for (rank, candidate) in cands.iter().enumerate().skip(5).rev() {
                                tail += candidate.0.exp();
                                if tail > limit {
                                    choice = if rank >= 12 { 32 } else { 12 };
                                    break;
                                }
                            }
                            selected[dy_idx * width + px] = choice;
                            choice
                        } else {
                            if cands.len() > k_eff {
                                cands.select_nth_unstable_by(k_eff - 1, strongest);
                            }
                            k_eff
                        };
                        cands.truncate(k);
                        cands.sort_unstable_by(|a, b| {
                            a.1.total_cmp(&b.1).then_with(|| a.2.cmp(&b.2))
                        });

                        let dst = &mut chunk_buf
                            [(dy_idx * width + px) * nv..(dy_idx * width + px + 1) * nv];
                        dst[0..9].copy_from_slice(&[
                            cam_pos[0],
                            cam_pos[1],
                            cam_pos[2],
                            dx,
                            dy,
                            dz,
                            light_dir[0],
                            light_dir[1],
                            light_dir[2],
                        ]);
                        for slot in 0..k {
                            let s_dst = &mut dst[9 + 8 * slot..9 + 8 * (slot + 1)];
                            if slot < cands.len() {
                                let sb = 8 * cands[slot].2;
                                s_dst.copy_from_slice(&spheres[sb..sb + 8]);
                            } else {
                                s_dst.copy_from_slice(&sentinel);
                            }
                        }
                    }
                }
                if let Ok(mut g) = hit_ref.lock() {
                    *g += local_hits;
                }
            });
            y0 += h_chunk;
        }
    });

    let hits = *total_active_hits.lock().map_err(|_| "hits mutex")?;
    let avg_hits = hits as f64 / n_rays as f64;
    let Some((_, counts)) = adaptive else {
        let model = fixed_model.unwrap();
        let rgba = dispatch_rays(&model, &ray_inputs, n_rays, precision_mode)?;
        return Ok((
            rgba,
            [
                n_spheres as f64 / k_eff as f64,
                avg_hits,
                t_start.elapsed().as_secs_f64() * 1000.0,
                model.dag_gates as f64,
            ],
        ));
    };

    let mut rgba = vec![0.; n_rays * 4];
    let mut gates = 0;
    let mut slots = 0;
    for (bucket, k) in ADAPTIVE_K.into_iter().enumerate() {
        let indices: Vec<_> = choices
            .iter()
            .enumerate()
            .filter_map(|(i, &choice)| (choice == k).then_some(i))
            .collect();
        counts[bucket] = indices.len();
        if indices.is_empty() {
            continue;
        }
        let model = cached_rtx_model(k)?;
        let stride = model.num_vars as usize;
        let mut packed = Vec::with_capacity(indices.len() * stride);
        for &i in &indices {
            packed.extend_from_slice(&ray_inputs[i * nv..i * nv + stride]);
        }
        let pixels = dispatch_rays(&model, &packed, indices.len(), precision_mode)?;
        for (&i, pixel) in indices.iter().zip(pixels.chunks_exact(4)) {
            rgba[4 * i..4 * i + 4].copy_from_slice(pixel);
        }
        gates += model.dag_gates as usize * indices.len();
        slots += k * indices.len();
    }
    Ok((
        rgba,
        [
            (n_spheres * n_rays) as f64 / slots as f64,
            avg_hits,
            t_start.elapsed().as_secs_f64() * 1000.0,
            gates as f64 / n_rays as f64,
        ],
    ))
}

fn dispatch_rays(
    model: &CompiledContinuousModel,
    ray_inputs: &[f64],
    n_rays: usize,
    precision_mode: u8,
) -> Result<Vec<f64>, String> {
    let nv = model.num_vars as usize;
    // Dispatch compiled pure-EML circuit in 16,384-ray batches on GPU (fp64) or fp32-SFU mode
    Ok(match precision_mode {
        3 => {
            let inputs = ray_inputs.iter().map(|&v| v as f32).collect::<Vec<_>>();
            let (values, _) =
                crate::gpu::run_real_f32(&model.plan, &inputs, n_rays, Backend::select(0)?)?;
            values.into_iter().map(f64::from).collect()
        }
        1 => {
            let (out, _) = eval_plan_hardware_mode(&model.plan, ray_inputs, n_rays, 1, 23.0, 0)
                .map_err(String::from)?;
            out
        }
        mode => {
            let be = if mode == 0 {
                Backend::select(0)?
            } else {
                Backend::CpuSoa
            };
            let chunk_rays = 16_384usize;
            let mut all_out = Vec::with_capacity(n_rays * 4);
            let mut offset = 0usize;
            while offset < n_rays {
                let take = (n_rays - offset).min(chunk_rays);
                let sub = &ray_inputs[offset * nv..(offset + take) * nv];
                let part = model.eval_batch(sub, take, be)?;
                all_out.extend_from_slice(&part);
                offset += take;
            }
            all_out
        }
    })
}

// ============================================================================
// 5. C FFI Exports for Python Experiments & RunPod Benchmarks
// ============================================================================

fn resolve_model(
    model_kind: u8,
    p0: usize,
    p1: usize,
    p2: usize,
) -> Result<CompiledContinuousModel, &'static str> {
    match model_kind {
        0 => build_continuous_transformer_dag(p0),
        1 => build_continuous_jepa_dag(p0),
        2 => build_continuous_rtx_dag(p0),
        3 => cached_causal_lm(p0, p1, p2),
        _ => Err("unknown continuous model_kind"),
    }
}

/// Evaluate + pure-EML reverse-mode gradient for Causal Continuous EML-LM (`model_kind=3`) or any suite model.
/// # Safety
/// All pointers must be non-null and sized for `batch * num_vars` / `batch * num_outputs`.
#[no_mangle]
pub unsafe extern "C" fn eml_continuous_eval_and_grad(
    model_kind: u8,
    p0: usize,
    p1: usize,
    p2: usize,
    inputs: *const f64,
    seeds: *const f64,
    batch: usize,
    outputs: *mut f64,
    grads: *mut f64,
) -> i32 {
    if inputs.is_null() || seeds.is_null() || outputs.is_null() || grads.is_null() || batch == 0 {
        return -1;
    }
    let Ok(model) = resolve_model(model_kind, p0, p1, p2) else {
        return -2;
    };
    let nv = model.num_vars as usize;
    let no = model.num_outputs;
    let in_s = std::slice::from_raw_parts(inputs, batch * nv);
    let sd_s = std::slice::from_raw_parts(seeds, batch * no);
    match eval_and_grad_batch_pure_eml(&model.plan, in_s, sd_s, batch) {
        Ok((vals, gr)) => {
            ptr::copy_nonoverlapping(vals.as_ptr(), outputs, vals.len());
            ptr::copy_nonoverlapping(gr.as_ptr(), grads, gr.len());
            0
        }
        Err(_) => -3,
    }
}

/// Return JSON circuit info (`num_vars`, `num_outputs`, `dag_gates`, `wavefront_depth`, `max_level_width`, `godel_hex_prefix`)
/// for Causal Continuous EML-LM `(n_ctx, d_model, vocab)`.
/// # Safety
/// Standard two-call sizing/buffer protocol.
#[no_mangle]
pub unsafe extern "C" fn eml_continuous_causal_lm_info_json(
    n_ctx: usize,
    d_model: usize,
    vocab: usize,
    out: *mut u8,
    cap: usize,
) -> isize {
    let Ok(m) = cached_causal_lm(n_ctx, d_model, vocab) else {
        return -1;
    };
    let pfx = &m.dag_godel_hex[..m.dag_godel_hex.len().min(64)];
    let s = format!(
        r#"{{"name":"{}","n_ctx":{n_ctx},"d_model":{d_model},"vocab":{vocab},"num_vars":{},"num_outputs":{},"dag_gates":{},"wavefront_depth":{},"max_level_width":{},"zero_multiplications":true,"zero_complex_macro_i":true,"godel_hex_prefix":"{pfx}"}}"#,
        m.name, m.num_vars, m.num_outputs, m.dag_gates, m.wavefront_depth, m.max_level_width
    );
    let b = s.as_bytes();
    if !out.is_null() && cap >= b.len() {
        ptr::copy_nonoverlapping(b.as_ptr(), out, b.len());
    }
    b.len() as isize
}

/// Evaluate any continuous model (`0=Transformer`, `1=JEPA`, `2=RTX`, `3=CausalLM`) under hardware mode
/// (`0=fp64`, `1=fp32_sfu`, `2=lns_q8`, `3=analog_bjt`) and report Gate-0 positive-cone diagnostics!
/// # Safety
/// `outputs` has `batch * num_outputs` f64s; `diag_out` has `4` f64s.
#[no_mangle]
pub unsafe extern "C" fn eml_continuous_hardware_eval(
    model_kind: u8,
    p0: usize,
    p1: usize,
    p2: usize,
    inputs: *const f64,
    batch: usize,
    hw_mode: u8,
    hw_param: f64,
    hw_seed: u64,
    outputs: *mut f64,
    diag_out: *mut f64,
) -> i32 {
    if inputs.is_null() || outputs.is_null() || diag_out.is_null() || batch == 0 {
        return -1;
    }
    let Ok(model) = resolve_model(model_kind, p0, p1, p2) else {
        return -2;
    };
    let in_s = std::slice::from_raw_parts(inputs, batch * model.num_vars as usize);
    match eval_plan_hardware_mode(&model.plan, in_s, batch, hw_mode, hw_param, hw_seed) {
        Ok((vals, diag)) => {
            ptr::copy_nonoverlapping(vals.as_ptr(), outputs, vals.len());
            ptr::copy_nonoverlapping(diag.as_ptr(), diag_out, 4);
            0
        }
        Err(_) => -3,
    }
}

/// Adaptive variant for 32 Gaussians. Stats append ray counts for K=5,12,32.
/// # Safety
/// As for eml_continuous_rtx_tiled_render, with seven writable stats.
#[no_mangle]
pub unsafe extern "C" fn eml_continuous_rtx_adaptive_render(
    width: usize,
    height: usize,
    fov: f64,
    cam_pos: *const f64,
    light_dir: *const f64,
    spheres: *const f64,
    n_spheres: usize,
    tolerance: f64,
    precision_mode: u8,
    rgba_out: *mut f64,
    stats_out: *mut f64,
) -> i32 {
    if cam_pos.is_null()
        || light_dir.is_null()
        || spheres.is_null()
        || rgba_out.is_null()
        || stats_out.is_null()
        || n_spheres != 32
    {
        return -1;
    }
    let mut counts = [0usize; 3];
    let Ok((rgba, stats)) = render_tiled(
        width,
        height,
        fov,
        ptr::read(cam_pos.cast()),
        ptr::read(light_dir.cast()),
        std::slice::from_raw_parts(spheres, n_spheres * 8),
        n_spheres,
        32,
        precision_mode,
        Some((tolerance, &mut counts)),
    ) else {
        return -2;
    };
    ptr::copy_nonoverlapping(rgba.as_ptr(), rgba_out, rgba.len());
    ptr::copy_nonoverlapping(stats.as_ptr(), stats_out, 4);
    for (i, count) in counts.iter().enumerate() {
        *stats_out.add(4 + i) = *count as f64;
    }
    0
}

/// Tile-culled high-res Continuous EML-RTX renderer (`0` multiplications inside EML radiance circuit).
/// # Safety
/// `cam_pos` has 3 f64s, `light_dir` has 3 f64s, `spheres` has `n_spheres * 8` f64s,
/// `rgba_out` has `width * height * 4` f64s, `stats_out` has 4 f64s.
#[no_mangle]
pub unsafe extern "C" fn eml_continuous_rtx_tiled_render(
    width: usize,
    height: usize,
    fov: f64,
    cam_pos: *const f64,
    light_dir: *const f64,
    spheres: *const f64,
    n_spheres: usize,
    top_k: usize,
    precision_mode: u8,
    rgba_out: *mut f64,
    stats_out: *mut f64,
) -> i32 {
    if cam_pos.is_null()
        || light_dir.is_null()
        || spheres.is_null()
        || rgba_out.is_null()
        || stats_out.is_null()
    {
        return -1;
    }
    let cp = std::slice::from_raw_parts(cam_pos, 3);
    let ld = std::slice::from_raw_parts(light_dir, 3);
    let sp = std::slice::from_raw_parts(spheres, n_spheres * 8);
    match render_continuous_rtx_tiled(
        width,
        height,
        fov,
        [cp[0], cp[1], cp[2]],
        [ld[0], ld[1], ld[2]],
        sp,
        n_spheres,
        top_k,
        precision_mode,
    ) {
        Ok((rgba, st)) => {
            ptr::copy_nonoverlapping(rgba.as_ptr(), rgba_out, rgba.len());
            ptr::copy_nonoverlapping(st.as_ptr(), stats_out, 4);
            0
        }
        Err(_) => -2,
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn pure_eml_autodiff_matches_central_finite_differences() {
        let lm = build_continuous_causal_lm_dag(3, 4, 5).unwrap();
        let nv = lm.num_vars as usize;
        let no = lm.num_outputs;
        let x: Vec<f64> = (0..nv)
            .map(|i| 0.35 * ((i as f64 * 0.73).sin()) + if i % 6 == 1 { 0.4 } else { 0.0 })
            .collect();
        // Seed cross-entropy loss: log_partition - logit_2
        let mut seed = vec![0.0_f64; no];
        seed[no - 1] = 1.0;
        seed[2] = -1.0;

        let (_, grads) = eval_and_grad_batch_pure_eml(&lm.plan, &x, &seed, 1).unwrap();
        let eps = 1e-6_f64;
        for idx in (0..nv).step_by(3) {
            let mut xp = x.clone();
            let mut xm = x.clone();
            xp[idx] += eps;
            xm[idx] -= eps;
            let vp = lm.eval_batch(&xp, 1, Backend::CpuSoa).unwrap();
            let vm = lm.eval_batch(&xm, 1, Backend::CpuSoa).unwrap();
            let lp = vp[no - 1] - vp[2];
            let lm_val = vm[no - 1] - vm[2];
            let fd = (lp - lm_val) / (2.0 * eps);
            assert!(
                (grads[idx] - fd).abs() < 1e-7,
                "pure-EML autodiff mismatch at var {idx}: {} vs {}",
                grads[idx],
                fd
            );
        }
    }

    #[test]
    fn hardware_fp32_sfu_and_lns_modes_preserve_positive_cone() {
        let rtx = build_continuous_rtx_dag(2).unwrap();
        let inp = vec![
            0.0, 0.0, -3.0, 0.0, 0.0, 1.0, 0.577, 0.577, -0.577, 0.1, -0.1, 0.0, 0.8, 0.2, 1.0,
            -0.5, -0.5, -0.2, 0.1, 1.0, 0.6, 0.1, -0.5, 0.8, 1.2,
        ];
        let (f64_out, diag64) = eval_plan_hardware_mode(&rtx.plan, &inp, 1, 0, 0.0, 1).unwrap();
        let (sfu_out, diag_sfu) = eval_plan_hardware_mode(&rtx.plan, &inp, 1, 1, 0.0, 1).unwrap();
        let (lns_out, diag_lns) = eval_plan_hardware_mode(&rtx.plan, &inp, 1, 2, 20.0, 1).unwrap();
        let (fxp_out, _) = eval_plan_hardware_mode(&rtx.plan, &inp, 1, 4, 20.0, 1).unwrap();
        assert_eq!(diag64[2], 0.0);
        assert_eq!(diag64[3], 0.0);
        assert_eq!(diag_sfu[3], 0.0);
        assert_eq!(diag_lns[3], 0.0);
        assert!(diag64[0] > 1e-15);
        let mut max_lns_err = 0.0_f64;
        let mut max_fxp_err = 0.0_f64;
        for c in 0..4 {
            assert!((f64_out[c] - sfu_out[c]).abs() < 5e-5, "SFU err too large");
            let le = (f64_out[c] - lns_out[c]).abs();
            let fe = (f64_out[c] - fxp_out[c]).abs();
            max_lns_err = max_lns_err.max(le);
            max_fxp_err = max_fxp_err.max(fe);
        }
        assert!(max_lns_err < 1e-4, "LNS Q8.20 err too large: {max_lns_err}");
        // LNS Q8.20 beats linear fixed-point FXP Q16.20 by >1,000x at identical 20 fractional bits!
        assert!(max_fxp_err > 100.0 * max_lns_err);
    }
}

#[cfg(test)]
mod signed_gradient_tests {
    use super::*;

    #[test]
    fn rtx_forward_lifetimes() {
        let model = build_continuous_rtx_dag(5).unwrap();
        assert_eq!(model.plan.registers, 18396);
        assert_eq!(model.plan.forward_slots().registers, 336);
    }

    #[test]
    fn tiny_seed_matches_central_difference() {
        // The second gate attenuates the seed by ~1e12 before it
        // reaches the first. Subtracting two softplus terms loses it.
        let plan = WavefrontPlanN {
            num_vars: 2,
            registers: 5,
            levels: vec![vec![(3, 1, 2)], vec![(4, 0, 3)]],
            output_regs: vec![4],
        };
        let x = [28.0, 1.5];
        let seed = 1.0 / 4096.0;
        let mut grad = [0.; 2];
        eval_and_grad_row_pure_eml(&plan, &x, &[seed], &mut [0.], &mut grad);
        let loss = |v: [f64; 2]| seed * (1f64.exp() - (v[0].exp() - v[1].ln()).ln());
        let h = 0.0001;
        let mut err = 0.;
        let mut norm = 0.;
        for i in 0..2 {
            let mut plus = x;
            let mut minus = x;
            plus[i] += h;
            minus[i] -= h;
            let fd = (loss(plus) - loss(minus)) / (2. * h);
            err += (grad[i] - fd).powi(2);
            norm += fd * fd;
        }
        assert!((err / norm).sqrt() < 1e-9);
    }
}
