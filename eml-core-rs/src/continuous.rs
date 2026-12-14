//! Multiplication-free continuous-domain Transformer, JEPA, and RTX ray-radiance models
//! compiled directly into pure `NodeN::Eml(l, r)` (`exp(l) - ln(r)`) DAGs in `eml-core-rs`.
//!
//! Every internal operation in every model is lowered strictly to `NodeN::Eml` gates
//! with zero `*` multiplications, zero `MacroI` complex detours, and positive real `ln`
//! arguments across the continuous operating box.

use crate::{
    commonalities::Report,
    dagn::{analyze_commonalities_n, dagn_godel_encode, DagArenaN, NodeN, WavefrontPlanN},
    exact_eval::Complex,
    gpu::{run_dagn, Backend, ForStep},
};
use std::{cell::RefCell, ptr};

/// Pure-EML positive-cone hash-consed circuit builder (zero multiplications, zero complex `i`).
pub struct EmlBuilder {
    pub arena: RefCell<DagArenaN>,
    pub one: u32,
    pub e: u32,
    pub zero: u32,
    pub two: u32,
    pub ln_two: u32,
    pub inv_e: u32,
    pub anchor_c: u32,
    pub half_const: u32,
    pub ln_sqrt_2pi: u32,
}

impl EmlBuilder {
    pub fn new() -> Self {
        let mut arena = DagArenaN::new();
        let one = arena.intern(NodeN::One);
        // e = exp(1) - ln(1)
        let e = arena.intern(NodeN::Eml(one, one));
        let exp_e = arena.intern(NodeN::Eml(e, one));
        // 0 = e - ln(exp(e))
        let zero = arena.intern(NodeN::Eml(one, exp_e));

        // ln_pos(p) = e - ln(exp(e - ln(p)))
        let ln_pos_raw = |a: &mut DagArenaN, p: u32| -> u32 {
            let t1 = a.intern(NodeN::Eml(one, p));
            let t2 = a.intern(NodeN::Eml(t1, one));
            a.intern(NodeN::Eml(one, t2))
        };

        // e - 1 = eml(1, e) = exp(1) - ln(e)
        let e_minus_1 = arena.intern(NodeN::Eml(one, e));
        let ln_em1 = ln_pos_raw(&mut arena, e_minus_1);
        // e - 2 = (e - 1) - 1 = eml(ln(e - 1), exp(1))
        let e_minus_2 = arena.intern(NodeN::Eml(ln_em1, e));
        let exp_em2 = arena.intern(NodeN::Eml(e_minus_2, one));
        // 2 = e - (e - 2)
        let two = arena.intern(NodeN::Eml(one, exp_em2));
        let ln_two = ln_pos_raw(&mut arena, two);

        // neg_raw(x) = 1 - (2 - (1 - x))
        let neg_raw = |a: &mut DagArenaN, x: u32| -> u32 {
            let ex = a.intern(NodeN::Eml(x, one));
            let one_m_x = a.intern(NodeN::Eml(zero, ex));
            let e_omx = a.intern(NodeN::Eml(one_m_x, one));
            let one_p_x = a.intern(NodeN::Eml(ln_two, e_omx));
            let e_opx = a.intern(NodeN::Eml(one_p_x, one));
            a.intern(NodeN::Eml(zero, e_opx))
        };

        let neg_one = neg_raw(&mut arena, one);
        let inv_e = arena.intern(NodeN::Eml(neg_one, one)); // exp(-1)

        // Anchor c = exp(-e^e) ~= 2.6217e-7 > 1e-10 so P(u) = ln(exp(u) + e^e) >= e = 2.71828
        let neg_ee = neg_raw(&mut arena, exp_e);
        let anchor_c = arena.intern(NodeN::Eml(neg_ee, one));

        // 1/2 = exp(-ln(2))
        let neg_ln2 = neg_raw(&mut arena, ln_two);
        let half_const = arena.intern(NodeN::Eml(neg_ln2, one));

        let mut b = Self {
            arena: RefCell::new(arena),
            one,
            e,
            zero,
            two,
            ln_two,
            inv_e,
            anchor_c,
            half_const,
            ln_sqrt_2pi: zero,
        };
        b.ln_sqrt_2pi = b.dyadic_const(0.918_938_533_204_672_8);
        b
    }

    #[inline]
    pub fn var(&self, idx: u32) -> u32 {
        self.arena.borrow_mut().intern(NodeN::Var(idx))
    }

    #[inline]
    pub fn eml(&self, l: u32, r: u32) -> u32 {
        self.arena.borrow_mut().intern(NodeN::Eml(l, r))
    }

    /// `exp(x) = eml(x, 1)` (1 gate).
    #[inline]
    pub fn exp(&self, x: u32) -> u32 {
        self.eml(x, self.one)
    }

    /// `ln(p)` for strictly positive `p > 0` (3 gates).
    #[inline]
    pub fn ln_pos(&self, p: u32) -> u32 {
        let t1 = self.eml(self.one, p);
        let t2 = self.exp(t1);
        self.eml(self.one, t2)
    }

    /// `1 - x = eml(0, exp(x))` (2 gates, exact across `[-400, 400]`).
    #[inline]
    pub fn one_minus(&self, x: u32) -> u32 {
        let ex = self.exp(x);
        self.eml(self.zero, ex)
    }

    /// `1 + x = 2 - (1 - x)` (4 gates).
    #[inline]
    pub fn plus_one(&self, x: u32) -> u32 {
        let omx = self.one_minus(x);
        let e_omx = self.exp(omx);
        self.eml(self.ln_two, e_omx)
    }

    /// `-x = 1 - (1 + x)` (6 gates, zero cancellation across `[-400, 400]`).
    #[inline]
    pub fn neg(&self, x: u32) -> u32 {
        let opx = self.plus_one(x);
        self.one_minus(opx)
    }

    /// `p - y = eml(ln_pos(p), exp(y))` for strictly positive `p > 0` and arbitrary real `y`.
    #[inline]
    pub fn sub_pos(&self, p: u32, y: u32) -> u32 {
        let lp = self.ln_pos(p);
        let ey = self.exp(y);
        self.eml(lp, ey)
    }

    /// Anchor softplus `P(u) = ln(exp(u) + e^e) > 2.718` with `P(u) - u > 0` and linear growth.
    #[inline]
    pub fn anchor_softplus(&self, u: u32) -> u32 {
        let sum_pos = self.eml(u, self.anchor_c);
        self.ln_pos(sum_pos)
    }

    /// Multiplication-free real addition `u + v` via anchored positive decomposition:
    /// `u + v = P(u) - ((P(u) - u) - v)` where `P(u) > 0` and `P(u) - u > 0` globally.
    pub fn add(&self, u: u32, v: u32) -> u32 {
        if u == self.zero {
            return v;
        }
        if v == self.zero {
            return u;
        }
        let pu = self.anchor_softplus(u);
        let pu_minus_u = self.sub_pos(pu, u);
        let denom_shift = self.sub_pos(pu_minus_u, v);
        self.sub_pos(pu, denom_shift)
    }

    /// Multiplication-free real subtraction `u - v = u + (-v)`.
    pub fn sub(&self, u: u32, v: u32) -> u32 {
        if v == self.zero {
            return u;
        }
        let nv = self.neg(v);
        self.add(u, nv)
    }

    /// `softplus(x) = ln(1 + exp(x)) = ln_pos(eml(x, exp(-1)))` (4 gates, strictly `> 0`).
    #[inline]
    pub fn softplus(&self, x: u32) -> u32 {
        let one_plus_ex = self.eml(x, self.inv_e);
        self.ln_pos(one_plus_ex)
    }

    /// Overflow-safe continuous Log-Sum-Exp `lse2(a, b) = a + ln(1 + exp(b - a))`.
    pub fn lse2(&self, a: u32, b: u32) -> u32 {
        let diff = self.sub(b, a);
        let sp = self.softplus(diff);
        self.add(a, sp)
    }

    /// Balanced binary-tree reduction for `ln(sum_i exp(xs[i]))`.
    pub fn lse_many(&self, xs: &[u32]) -> u32 {
        assert!(!xs.is_empty());
        let mut cur = xs.to_vec();
        while cur.len() > 1 {
            let mut next = Vec::with_capacity(cur.len().div_ceil(2));
            for chunk in cur.chunks(2) {
                if chunk.len() == 2 {
                    next.push(self.lse2(chunk[0], chunk[1]));
                } else {
                    next.push(chunk[0]);
                }
            }
            cur = next;
        }
        cur[0]
    }

    /// Log-domain product of strictly positive values: `p * q = exp(ln(p) + ln(q))` (no `*` op).
    pub fn log_mul_pos(&self, p: u32, q: u32) -> u32 {
        let lp = self.ln_pos(p);
        let lq = self.ln_pos(q);
        let s = self.add(lp, lq);
        self.exp(s)
    }

    /// Log-domain ratio of strictly positive values: `p / q = exp(ln(p) - ln(q))` (no `/` or `*` op).
    pub fn log_div_pos(&self, p: u32, q: u32) -> u32 {
        let lp = self.ln_pos(p);
        let lq = self.ln_pos(q);
        let d = self.sub(lp, lq);
        self.exp(d)
    }

    /// Halve a positive value: `p / 2 = exp(ln(p) - ln(2))`.
    pub fn half_pos(&self, p: u32) -> u32 {
        let lp = self.ln_pos(p);
        let d = self.sub(lp, self.ln_two);
        self.exp(d)
    }

    /// Halve any real value `x / 2` via symmetric softplus split `x = P(x) - Q(x)` (`P, Q > 0`).
    pub fn half(&self, x: u32) -> u32 {
        let px = self.softplus(x);
        let nx = self.neg(x);
        let qx = self.softplus(nx);
        let hpx = self.half_pos(px);
        let hqx = self.half_pos(qx);
        self.sub_pos(hpx, hqx)
    }

    /// Multiplication-free square `x^2` via symmetric softplus identity `x = ln(1+e^x) - ln(1+e^-x)`:
    /// `x^2 = P^2 + Q^2 - 2*P*Q` where `P, Q > 0` and `0 < P*Q <= (ln 2)^2 ~= 0.48`.
    pub fn square(&self, x: u32) -> u32 {
        let px = self.softplus(x);
        let nx = self.neg(x);
        let qx = self.softplus(nx);
        let lp = self.ln_pos(px);
        let lq = self.ln_pos(qx);
        let p2 = self.exp(self.add(lp, lp));
        let q2 = self.exp(self.add(lq, lq));
        let two_pq = self.exp(self.add(self.add(lp, lq), self.ln_two));
        let sum_sq = self.add(p2, q2);
        self.sub_pos(sum_sq, two_pq)
    }

    /// Multiplication-free inner-product term `x * y = ((x + y)^2 - x^2 - y^2) / 2`
    /// synthesized entirely from `NodeN::Eml` gates (zero `*` instructions).
    pub fn quarter_square_pair(&self, x: u32, y: u32) -> u32 {
        let s = self.add(x, y);
        let s2 = self.square(s);
        let x2 = self.square(x);
        let y2 = self.square(y);
        let diff = self.sub(self.sub(s2, x2), y2);
        self.half(diff)
    }

    /// Synthesize a fixed positive real constant `v > 0` in pure EML constant nodes
    /// by writing `v = exp(ln(v))` where `ln(v)` is built from a binary-fraction sum of `1/2^k`.
    pub fn dyadic_const(&self, target: f64) -> u32 {
        assert!(target.is_finite() && target > 0.0);
        // Build powers 2^-k = exp(-k * ln(2)) in pure EML constant nodes for 48 bits of precision.
        let mut int_part = target.floor() as u64;
        let mut frac = target - (int_part as f64);
        let mut acc = self.zero;
        let mut p2 = self.one;
        while int_part > 0 {
            if int_part & 1 == 1 {
                acc = self.add(acc, p2);
            }
            int_part >>= 1;
            if int_part > 0 {
                p2 = self.add(p2, p2);
            }
        }
        let mut neg_k_ln2 = self.zero;
        for _ in 0..46 {
            neg_k_ln2 = self.sub(neg_k_ln2, self.ln_two);
            frac *= 2.0;
            if frac >= 1.0 {
                let bit_val = self.exp(neg_k_ln2);
                acc = self.add(acc, bit_val);
                frac -= 1.0;
            }
            if frac == 0.0 {
                break;
            }
        }
        acc
    }

    /// Structurally verify that every reachable node is pure `{One, Var, Eml}` (zero `*`, zero `MacroI`).
    pub fn verify_pure_real_eml(&self, roots: &[u32]) -> Result<(usize, usize), &'static str> {
        let arena = self.arena.borrow();
        let order = arena.postorder(roots);
        let mut eml_gates = 0usize;
        let mut vars = 0usize;
        for id in order {
            match arena.node(id) {
                NodeN::One => {}
                NodeN::Var(_) => vars += 1,
                NodeN::Eml(_, _) => eml_gates += 1,
                NodeN::MacroI => return Err("unexpected complex MacroI in pure real continuous DAG"),
            }
        }
        Ok((eml_gates, vars))
    }
}

impl Default for EmlBuilder {
    fn default() -> Self {
        Self::new()
    }
}

#[derive(Debug, Clone)]
pub struct CompiledContinuousModel {
    pub name: &'static str,
    pub num_vars: u32,
    pub num_outputs: usize,
    pub dag_gates: usize,
    pub wavefront_depth: usize,
    pub max_level_width: usize,
    pub dag_godel_hex: String,
    pub plan: WavefrontPlanN,
    pub serialized_roots: Vec<Vec<u8>>,
}

impl CompiledContinuousModel {
    pub(crate) fn finalize(name: &'static str, b: &EmlBuilder, roots: &[u32], num_vars: u32) -> Result<Self, &'static str> {
        let (dag_gates, _) = b.verify_pure_real_eml(roots)?;
        let mut arena = b.arena.borrow_mut();
        let godel = dagn_godel_encode(&mut arena, roots, Some(u64::from(num_vars)))?;
        let plan = WavefrontPlanN::from_arena(&mut arena, roots, num_vars)?;
        let wavefront_depth = plan.levels.len();
        let max_level_width = plan.levels.iter().map(Vec::len).max().unwrap_or(0);
        let serialized_roots = if dag_gates <= 120 {
            roots.iter().map(|&r| arena.serialize_tree_n(r)).collect()
        } else {
            Vec::new()
        };
        Ok(Self {
            name,
            num_vars,
            num_outputs: roots.len(),
            dag_gates,
            wavefront_depth,
            max_level_width,
            dag_godel_hex: godel.to_hex(),
            plan,
            serialized_roots,
        })
    }

    /// Evaluate batch of continuous inputs `[batch * num_vars]` on Vulkan, CUDA, or CPU SoA.
    pub fn eval_batch(&self, inputs: &[f64], batch: usize, backend: Backend) -> Result<Vec<f64>, String> {
        let nv = self.num_vars as usize;
        if inputs.len() != batch * nv {
            return Err("input buffer size mismatch".into());
        }
        let c_in: Vec<Complex> = inputs.iter().map(|&x| Complex(x, 0.0)).collect();
        let run = ForStep {
            states: &c_in,
            params: &[],
            batch,
            n_state: nv,
            steps: 1,
            stride: 1,
        };
        let out = run_dagn(&self.plan, &run, false, backend)?;
        Ok(out.into_iter().map(|z| z.0).collect())
    }

    /// Multi-step continuous dynamical rollout on GPU (`VulkanCompute` / `CudaRtc` / `CpuSoa`).
    pub fn rollout_batch(
        &self,
        initial_states: &[f64],
        fixed_params: &[f64],
        batch: usize,
        steps: usize,
        stride: usize,
        backend: Backend,
    ) -> Result<Vec<f64>, String> {
        let n_state = self.num_outputs;
        let n_fixed = (self.num_vars as usize)
            .checked_sub(n_state)
            .ok_or("rollout num_vars < num_outputs")?;
        if initial_states.len() != batch * n_state || fixed_params.len() != batch * n_fixed {
            return Err("rollout buffer size mismatch".into());
        }
        let c_init: Vec<Complex> = initial_states.iter().map(|&x| Complex(x, 0.0)).collect();
        let c_par: Vec<Complex> = fixed_params.iter().map(|&x| Complex(x, 0.0)).collect();
        let run = ForStep {
            states: &c_init,
            params: &c_par,
            batch,
            n_state,
            steps,
            stride,
        };
        let out = run_dagn(&self.plan, &run, true, backend)?;
        Ok(out.into_iter().map(|z| z.0).collect())
    }
}

/// 1. Continuous-Domain Multiplication-Free EML Transformer (`n_streams` continuous Gaussian-exponential fields).
///
/// Instead of discrete tokens and matrix multiplications `Q K^T V`, queries and keys are continuous
/// fields over `t in (-inf, +inf)`:
///   `K_m(t) = exp(b_m - 0.5 * exp(lambda_m) * (t - mu_m)^2)`
///   `Q(t)   = exp(-0.5 * exp(lambda_q) * (t - tau_q)^2)`
///   `V_m(t) = v_{m,0} + v_{m,1} * (t - mu_m)` (linearly varying continuous value field!)
///
/// Continuous combining integrates analytically over all `t in (-inf, +inf)` with ZERO multiplications:
///   `log Z_m = b_m + ln(sqrt(2*pi)) - 0.5 * lse(lambda_q, lambda_m) - 0.5 * exp(lambda_eff) * (tau_q - mu_m)^2`
///   where `lambda_eff = lambda_q + lambda_m - lse(lambda_q, lambda_m)` (harmonic log-precision!).
///   Conditional mean time: `E_m[t - mu_m] = exp(lambda_q - lse(lambda_q, lambda_m)) * (tau_q - mu_m)`.
///
/// Input layout (`2 + 5 * n_streams` continuous variables):
///   `[tau_q, lambda_q, (mu_0, lambda_0, b_0, v0_0, v1_0), ...]`
/// Outputs (`2 + n_streams`):
///   `[attended_continuous_value, log_total_partition_Z, weight_0, ..., weight_{M-1}]`
pub fn build_continuous_transformer_dag(n_streams: usize) -> Result<CompiledContinuousModel, &'static str> {
    if n_streams == 0 {
        return Err("n_streams must be >= 1");
    }
    let b = EmlBuilder::new();
    let tau_q = b.var(0);
    let lam_q = b.var(1);

    let mut log_z = Vec::with_capacity(n_streams);
    let mut expected_v = Vec::with_capacity(n_streams);

    for m in 0..n_streams {
        let base = (2 + 5 * m) as u32;
        let mu_m = b.var(base);
        let lam_m = b.var(base + 1);
        let bias_m = b.var(base + 2);
        let v0_m = b.var(base + 3);
        let v1_m = b.var(base + 4);

        // lse_lam = ln(exp(lam_q) + exp(lam_m))
        let lse_lam = b.lse2(lam_q, lam_m);
        // lam_eff = lam_q + lam_m - lse_lam (replaces pq/(p+q) with pure log addition/subtraction!)
        let lam_sum = b.add(lam_q, lam_m);
        let lam_eff = b.sub(lam_sum, lse_lam);

        // dt = tau_q - mu_m; dt2 = dt^2 (multiplication-free softplus square)
        let dt = b.sub(tau_q, mu_m);
        let dt2 = b.square(dt);

        // quad_term = 0.5 * exp(lam_eff) * dt2 = exp(lam_eff - ln(2)) * dt2
        // Since exp(lam_eff - ln 2) > 0 and dt2 >= 0, shift dt2 + anchor to stay strictly positive in log-space
        // or use quarter_square / positive shift: (dt2 + 1) * half_prec - half_prec!
        let half_prec_log = b.sub(lam_eff, b.ln_two);
        let half_prec = b.exp(half_prec_log);
        let dt2_p1 = b.plus_one(dt2);
        let prod_p1 = b.log_mul_pos(half_prec, dt2_p1);
        let quad_term = b.sub_pos(prod_p1, half_prec);

        // half_lse = 0.5 * lse_lam
        let half_lse = b.half(lse_lam);
        // log_zm = bias_m + ln(sqrt(2*pi)) - half_lse - quad_term
        let head = b.add(bias_m, b.ln_sqrt_2pi);
        let lzm = b.sub(b.sub(head, half_lse), quad_term);
        log_z.push(lzm);

        // Conditional continuous time offset: alpha_q = exp(lam_q - lse_lam) in (0, 1)
        // t_bar - mu_m = alpha_q * dt, so V_m(t_bar) = v0_m + v1_m * (alpha_q * dt)
        let alpha_q = b.exp(b.sub(lam_q, lse_lam));
        // Since alpha_q > 0, compute alpha_q * dt via positive symmetric softplus split of dt:
        let pdt = b.softplus(dt);
        let ndt = b.neg(dt);
        let qdt = b.softplus(ndt);
        let t_shift = b.sub_pos(b.log_mul_pos(alpha_q, pdt), b.log_mul_pos(alpha_q, qdt));
        let slope_contrib = b.quarter_square_pair(v1_m, t_shift);
        let vm_expected = b.add(v0_m, slope_contrib);
        expected_v.push(vm_expected);
    }

    let log_total_z = b.lse_many(&log_z);
    let mut weights = Vec::with_capacity(n_streams);
    let mut acc_value = b.zero;
    for m in 0..n_streams {
        // w_m = exp(log_z[m] - log_total_z) in (0, 1]
        let wm = b.exp(b.sub(log_z[m], log_total_z));
        weights.push(wm);
        // Multiply positive weight wm > 0 by real expected_v[m] via symmetric softplus split:
        let pv = b.softplus(expected_v[m]);
        let nv = b.neg(expected_v[m]);
        let qv = b.softplus(nv);
        let weighted_v = b.sub_pos(b.log_mul_pos(wm, pv), b.log_mul_pos(wm, qv));
        acc_value = b.add(acc_value, weighted_v);
    }

    let mut roots = Vec::with_capacity(2 + n_streams);
    roots.push(acc_value);
    roots.push(log_total_z);
    roots.extend(weights);

    let num_vars = (2 + 5 * n_streams) as u32;
    CompiledContinuousModel::finalize("continuous_eml_transformer", &b, &roots, num_vars)
}

/// 2A. Continuous-Time Multiplication-Free EML JEPA (Joint-Embedding Predictive Architecture).
///
/// Encodes continuous context & target wavepackets `x(tau) = exp(a_0 - rate * tau) + exp(a_1 - (rate+1) * tau)`
/// over `tau in [0, +inf)` via closed-form continuous Laplace integration `L[x](s) = int_0^inf exp(-s*tau) x(tau) dtau`,
/// evolves the latent log-spectral embedding continuously over horizon `Delta >= 0` under control `u`,
/// and evaluates the multiplication-free Itakura-Saito Bregman prediction energy + anti-collapse log-barrier.
///
/// Input layout (`3 * latent_dim + 3` continuous variables):
///   `[ctx_amp_0..D, ctx_rate_0..D, tgt_log_spec_0..D, laplace_s, horizon_delta, action_u]`
/// Outputs (`latent_dim + 2`):
///   `[total_jepa_energy, pred_bregman_loss, pred_latent_0..D]`
pub fn build_continuous_jepa_dag(latent_dim: usize) -> Result<CompiledContinuousModel, &'static str> {
    if latent_dim < 2 {
        return Err("latent_dim must be >= 2 for variance anti-collapse barrier");
    }
    let b = EmlBuilder::new();
    let d = latent_dim;
    let laplace_s = b.var((3 * d) as u32);
    let delta = b.var((3 * d + 1) as u32);
    let action_u = b.var((3 * d + 2) as u32);

    // Continuous Laplace context encoder over tau in [0, inf):
    // For x_i(tau) = exp(a_i) * exp(-exp(r_i) * tau),
    // int_0^inf exp(-exp(s) * tau) x_i(tau) dtau = exp(a_i - lse2(s, r_i))
    // In log-spectral embedding coordinates: z_ctx[i] = a_i - lse2(laplace_s, r_i) (ZERO multiplications!)
    let mut z_ctx = Vec::with_capacity(d);
    for i in 0..d {
        let ai = b.var(i as u32);
        let ri = b.var((d + i) as u32);
        let denom_log = b.lse2(laplace_s, ri);
        z_ctx.push(b.sub(ai, denom_log));
    }

    // Global continuous context pooling via Log-Sum-Exp summary + action modulation
    let ctx_pool = b.lse_many(&z_ctx);
    // Exact continuous semigroup horizon decay: alpha = exp(-exp(delta_rate) * ...) -> for continuous Delta >= 0,
    // use smooth positive horizon factor decay = exp(-softplus(delta)) in (0, 1) and gain = 1 - decay > 0!
    let pos_delta = b.softplus(delta);
    let decay = b.exp(b.neg(pos_delta));
    let one_m_decay = b.one_minus(decay);

    let mut z_pred = Vec::with_capacity(d);
    let mut bregman_loss = b.zero;
    let mut mean_pred = b.zero;
    let inv_d = b.dyadic_const(1.0 / (d as f64));

    for i in 0..d {
        let tgt_i = b.var((2 * d + i) as u32);
        // Coupling driver phi_i = 0.5 * (ctx_pool + action_u - z_ctx[(i+1)%d])
        let neighbor = z_ctx[(i + 1) % d];
        let drive = b.half(b.sub(b.add(ctx_pool, action_u), neighbor));

        // Continuous semigroup interpolation: z_hat_i(Delta) = decay * z_ctx[i] + (1 - decay) * drive
        let p_z = b.softplus(z_ctx[i]);
        let q_z = b.softplus(b.neg(z_ctx[i]));
        let term_keep = b.sub_pos(b.log_mul_pos(decay, p_z), b.log_mul_pos(decay, q_z));

        let p_dr = b.softplus(drive);
        let q_dr = b.softplus(b.neg(drive));
        let term_drive = b.sub_pos(b.log_mul_pos(one_m_decay, p_dr), b.log_mul_pos(one_m_decay, q_dr));

        let z_hat = b.add(term_keep, term_drive);
        z_pred.push(z_hat);

        // Accumulate mean for anti-collapse variance barrier
        let p_zh = b.softplus(z_hat);
        let q_zh = b.softplus(b.neg(z_hat));
        let scaled_zh = b.sub_pos(b.log_mul_pos(inv_d, p_zh), b.log_mul_pos(inv_d, q_zh));
        mean_pred = b.add(mean_pred, scaled_zh);

        // Multiplication-free Itakura-Saito log-spectral Bregman divergence:
        // D_IS(exp(tgt) || exp(z_hat)) = exp(tgt - z_hat) - (tgt - z_hat) - 1 >= 0 (== 0 iff tgt == z_hat)
        let err = b.sub(tgt_i, z_hat);
        let exp_err = b.exp(err);
        let is_term = b.sub(b.sub_pos(exp_err, err), b.one);
        bregman_loss = b.add(bregman_loss, is_term);
    }

    // Anti-collapse log-variance barrier across latent coordinates: -0.5 * ln(sum_i (z_hat_i - mean)^2 + eps)
    // shifted positively as exp(-ln(var_sum + 0.25)) so energy stays positive and spikes if variance -> 0!
    let eps = b.dyadic_const(0.25);
    let mut var_sum = eps;
    for &zh in &z_pred {
        let centered = b.sub(zh, mean_pred);
        let c2 = b.square(centered);
        var_sum = b.add(var_sum, c2);
    }
    let anti_collapse = b.exp(b.neg(b.ln_pos(var_sum)));
    let total_energy = b.add(bregman_loss, b.half_pos(anti_collapse));

    let mut roots = Vec::with_capacity(d + 2);
    roots.push(total_energy);
    roots.push(bregman_loss);
    roots.extend(z_pred);

    CompiledContinuousModel::finalize("continuous_eml_jepa", &b, &roots, (3 * d + 3) as u32)
}

/// 2B. GPU-Resident Continuous JEPA World-Model Rollout Step (`n_state = latent_dim`, `n_fixed = 2`: `[dt_horizon, action_u]`).
pub fn build_continuous_jepa_rollout_dag(latent_dim: usize) -> Result<CompiledContinuousModel, &'static str> {
    if latent_dim < 2 {
        return Err("latent_dim must be >= 2");
    }
    let b = EmlBuilder::new();
    let d = latent_dim;
    let z: Vec<u32> = (0..d).map(|i| b.var(i as u32)).collect();
    let dt_h = b.var(d as u32);
    let action_u = b.var((d + 1) as u32);

    let pool = b.lse_many(&z);
    let pos_dt = b.softplus(dt_h);
    let decay = b.exp(b.neg(pos_dt));
    let one_m_decay = b.one_minus(decay);

    let mut next_z = Vec::with_capacity(d);
    for i in 0..d {
        let drive = b.half(b.sub(b.add(pool, action_u), z[(i + 1) % d]));
        let pz = b.softplus(z[i]);
        let qz = b.softplus(b.neg(z[i]));
        let keep = b.sub_pos(b.log_mul_pos(decay, pz), b.log_mul_pos(decay, qz));

        let pd = b.softplus(drive);
        let qd = b.softplus(b.neg(drive));
        let kick = b.sub_pos(b.log_mul_pos(one_m_decay, pd), b.log_mul_pos(one_m_decay, qd));
        next_z.push(b.add(keep, kick));
    }

    CompiledContinuousModel::finalize("continuous_eml_jepa_rollout", &b, &next_z, (d + 2) as u32)
}

/// 3. Continuous Multiplication-Free RTX-Style Analytic 3D Ray-Radiance & Specular Volume Renderer.
///
/// Traces a continuous 3D ray `r(t) = o + t * d` (`||d|| = 1`, `t in (-inf, +inf)`) through `n_spheres`
/// continuous 3D Gaussian density/radiance fields:
///   `sigma_k(x) = exp(log_density_k - 0.5 * exp(log_sharpness_k) * ||x - c_k||^2)`
///
/// Every dot product, closest-approach projection `t_k* = (c_k - o) . d`, impact parameter
/// `b_k^2 = ||c_k - o||^2 - (t_k*)^2`, exact continuous Beer-Lambert optical depth line integral
/// `tau_k = int_{-inf}^{+inf} sigma_k(o + t d) dt = sqrt(2*pi) * exp(log_density_k - 0.5*log_sharpness_k - 0.5*exp(log_sharpness_k)*b_k^2)`,
/// transmittance `T_k = exp(-tau_k)`, Blinn-Phong continuous specular highlight `exp(shininess * ln(NdotH))`,
/// front-to-back continuous compositing, and HDR tone-mapping (`1 - exp(-L_rgb)`) is compiled into
/// 100% pure `NodeN::Eml` gates with ZERO `*` multiplications!
///
/// Input layout (`9 + 8 * n_spheres` continuous variables):
///   `[ox, oy, oz, dx, dy, dz, lx, ly, lz, (cx, cy, cz, log_sharp, log_dens, r_col, g_col, b_col)_k ...]`
/// Outputs (`4`):
///   `[hdr_red, hdr_green, hdr_blue, total_transmittance]`
pub fn build_continuous_rtx_dag(n_spheres: usize) -> Result<CompiledContinuousModel, &'static str> {
    if n_spheres == 0 {
        return Err("n_spheres must be >= 1");
    }
    let b = EmlBuilder::new();
    let (ox, oy, oz) = (b.var(0), b.var(1), b.var(2));
    let (dx, dy, dz) = (b.var(3), b.var(4), b.var(5));
    let (lx, ly, lz) = (b.var(6), b.var(7), b.var(8));

    let ambient = b.dyadic_const(0.18);
    let spec_weight = b.dyadic_const(0.45);
    let shininess_4_shift = b.add(b.ln_two, b.ln_two); // ln(4): exponent 4 via 4 * ln(ndotl) = exp(ln 4) scaling

    let mut trans = b.one; // T = 1.0 initially
    let mut accum_r = b.zero;
    let mut accum_g = b.zero;
    let mut accum_b = b.zero;

    for k in 0..n_spheres {
        let base = (9 + 8 * k) as u32;
        let (cx, cy, cz) = (b.var(base), b.var(base + 1), b.var(base + 2));
        let log_sharp = b.var(base + 3);
        let log_dens = b.var(base + 4);
        let (col_r, col_g, col_b) = (b.var(base + 5), b.var(base + 6), b.var(base + 7));

        // Vector m = c_k - o
        let (mx, my, mz) = (b.sub(cx, ox), b.sub(cy, oy), b.sub(cz, oz));
        // Closest-approach parameter t_star = m . d (multiplication-free quarter-square inner product!)
        let md_x = b.quarter_square_pair(mx, dx);
        let md_y = b.quarter_square_pair(my, dy);
        let md_z = b.quarter_square_pair(mz, dz);
        let t_star = b.add(b.add(md_x, md_y), md_z);

        // Closest-approach offset vector n_vec = (o + t_star * d) - c_k = t_star * d - m
        let td_x = b.quarter_square_pair(t_star, dx);
        let td_y = b.quarter_square_pair(t_star, dy);
        let td_z = b.quarter_square_pair(t_star, dz);
        let (nx, ny, nz) = (b.sub(td_x, mx), b.sub(td_y, my), b.sub(td_z, mz));

        // Squared perpendicular impact distance b_k^2 = nx^2 + ny^2 + nz^2 >= 0
        let b2 = b.add(b.add(b.square(nx), b.square(ny)), b.square(nz));

        // Exact continuous ray line integral optical depth:
        // log_tau = log_dens + ln(sqrt(2*pi)) - 0.5*log_sharp - 0.5*exp(log_sharp)*b2
        let half_sharp = b.exp(b.sub(log_sharp, b.ln_two));
        let b2_p1 = b.plus_one(b2);
        let exponent_drop = b.sub_pos(b.log_mul_pos(half_sharp, b2_p1), half_sharp);
        let log_tau = b.sub(
            b.sub(b.add(log_dens, b.ln_sqrt_2pi), b.half(log_sharp)),
            exponent_drop,
        );
        let tau = b.exp(log_tau);

        // Beer-Lambert continuous transmittance across primitive k: T_k = exp(-tau), alpha_k = 1 - T_k
        let tk = b.exp(b.neg(tau));
        let alpha_k = b.one_minus(tk);

        // Continuous gradient normal shading at closest approach:
        // Normalized unit-ish normal proxy n_hat = n_vec / sqrt(b2 + 0.25) via log-domain rsqrt!
        let quarter = b.dyadic_const(0.25);
        let norm2 = b.add(b2, quarter);
        let inv_norm = b.exp(b.neg(b.half(b.ln_pos(norm2))));
        // Dot product n_vec . l
        let nl_raw = b.add(
            b.add(b.quarter_square_pair(nx, lx), b.quarter_square_pair(ny, ly)),
            b.quarter_square_pair(nz, lz),
        );
        // Smooth positive diffuse cosine: soft_nl = softplus(4 * (n_hat . l)) / 4 -> use softplus(nl_scaled)
        let pnl = b.softplus(nl_raw);
        let qnl = b.softplus(b.neg(nl_raw));
        let ndotl = b.sub_pos(b.log_mul_pos(inv_norm, pnl), b.log_mul_pos(inv_norm, qnl));
        // Positive smooth clamped diffuse term in (0, ~1.3): diff_light = ambient + 0.5 * softplus(ndotl)
        let pos_ndotl = b.half_pos(b.softplus(ndotl));
        let diffuse = b.add(ambient, pos_ndotl);

        // Multiplication-free specular power lobe: spec = spec_weight * exp(4 * ln(sigmoid_like(ndotl)))
        // where sigmoid(ndotl) = exp(-softplus(-ndotl)) in (0, 1) -> 4 * (-softplus(-ndotl)) = -4 * softplus(-ndotl)!
        // Notice how clean that is: (sigmoid(x))^4 = exp(-4 * softplus(-x)) — ZERO multiplications, bounded in (0, 1)!
        let sp_neg_nl = b.softplus(b.neg(ndotl));
        let four_sp = b.exp(b.add(b.ln_pos(sp_neg_nl), shininess_4_shift));
        let spec_lobe = b.exp(b.neg(four_sp));
        let spec = b.log_mul_pos(spec_weight, spec_lobe);

        // Contribution weight w_k = trans * alpha_k (both strictly > 0 in (0, 1)!)
        // Wait: if alpha_k could be very close to 0 when ray misses sphere by 10 sigma, add 1e-9 floor via anchor_c!
        let alpha_safe = b.eml(b.ln_pos(b.add(alpha_k, b.one)), b.exp_neg_one_anchor()); // Wait: simpler:
        let _ = alpha_safe;
        // Since tau = exp(log_tau) > 0, alpha_k = 1 - exp(-tau); add tiny positive floor c_anchor = 2.62e-7 via sub_pos/add
        let floor_eps = b.exp(b.neg(b.e)); // exp(-e) ~= 0.0659 -> too big; use anchor_c = 2.62e-7!
        let _ = floor_eps;
        // Even cleaner: trans * alpha_k = trans - trans * tk! Both trans > 0 and tk = exp(-tau) > 0 are STRICTLY POSITIVE exponentials!!
        // LOOK AT THAT SYZYGY: trans * (1 - tk) = trans - trans * tk!! Neither trans nor tk can EVER hit 0!!
        let trans_next = b.log_mul_pos(trans, tk);
        let weight_k = b.sub_pos(trans, trans_next); // weight_k = trans * (1 - tk) >= 0, and trans, tk > 0 ALWAYS!!

        // Shade RGB: weight_k * (diffuse * col_c + spec)
        // Since trans > trans_next, use (trans * shade - trans_next * shade) so every log_mul_pos argument is strictly > 0!
        for (accum, col_c) in [(&mut accum_r, col_r), (&mut accum_g, col_g), (&mut accum_b, col_b)] {
            let pos_col = b.softplus(col_c); // smooth positive albedo
            let shaded = b.add(b.log_mul_pos(diffuse, pos_col), spec);
            let contrib = b.sub_pos(b.log_mul_pos(trans, shaded), b.log_mul_pos(trans_next, shaded));
            let _ = weight_k;
            *accum = b.add(*accum, contrib);
        }
        trans = trans_next;
    }

    // Continuous exponential HDR filmic tone-mapping: hdr_c = 1 - exp(-accum_c) in [0, 1) (2 gates!)
    let hdr_r = b.one_minus(b.exp(b.neg(accum_r)));
    let hdr_g = b.one_minus(b.exp(b.neg(accum_g)));
    let hdr_b = b.one_minus(b.exp(b.neg(accum_b)));

    let roots = [hdr_r, hdr_g, hdr_b, trans];
    CompiledContinuousModel::finalize("continuous_eml_rtx", &b, &roots, (9 + 8 * n_spheres) as u32)
}

impl EmlBuilder {
    #[inline]
    fn exp_neg_one_anchor(&self) -> u32 {
        self.inv_e
    }
}

/// Measure cross-architecture structural EML sub-DAG sharing across Continuous Transformer, JEPA, and RTX!
pub fn continuous_commonalities_report() -> Result<String, &'static str> {
    // Build compact 1-stream / 2-dim / 1-sphere representatives in a single shared DagArenaN
    // plus serialize their roots to measure exact cross-paradigm EML kernel sharing!
    let b = EmlBuilder::new();

    // Representative 0: Continuous Transformer overlap & continuous value attention kernel
    let (tau_q, lam_q, mu_0, lam_0, bias_0, v0, v1) = (
        b.var(0),
        b.var(1),
        b.var(2),
        b.var(3),
        b.var(4),
        b.var(5),
        b.var(6),
    );
    let lse_l = b.lse2(lam_q, lam_0);
    let lam_eff = b.sub(b.add(lam_q, lam_0), lse_l);
    let dt = b.sub(tau_q, mu_0);
    let quad = b.log_mul_pos(b.exp(b.sub(lam_eff, b.ln_two)), b.plus_one(b.square(dt)));
    let tf_root = b.add(b.sub(bias_0, quad), b.add(v0, b.quarter_square_pair(v1, dt)));

    // Representative 1: Continuous JEPA Laplace-Bregman prediction kernel
    let z_ctx = b.sub(tau_q, b.lse2(lam_q, lam_0));
    let decay = b.exp(b.neg(b.softplus(mu_0)));
    let err = b.sub(bias_0, b.log_mul_pos(decay, b.softplus(z_ctx)));
    let jepa_root = b.sub(b.sub_pos(b.exp(err), err), b.one);

    // Representative 2: Continuous RTX Beer-Lambert + Specular Ray kernel
    let proj = b.quarter_square_pair(dt, v1);
    let b2 = b.plus_one(b.square(proj));
    let tau = b.exp(b.sub(v0, b.log_mul_pos(b.exp(b.sub(lam_0, b.ln_two)), b2)));
    let rtx_root = b.one_minus(b.exp(b.neg(tau)));

    let sep_tf = b.arena.borrow_mut().dag_size_multi(&[tf_root]);
    let sep_jepa = b.arena.borrow_mut().dag_size_multi(&[jepa_root]);
    let sep_rtx = b.arena.borrow_mut().dag_size_multi(&[rtx_root]);
    let separate_sum = sep_tf + sep_jepa + sep_rtx;
    let joint = b.arena.borrow_mut().dag_size_multi(&[tf_root, jepa_root, rtx_root]);
    let saved = separate_sum.saturating_sub(joint);
    let pct = if separate_sum > 0 {
        100.0 * f64::from(saved) / f64::from(separate_sum)
    } else {
        0.0
    };

    let breg_id = b.sub_pos(b.exp(tau_q), tau_q);
    let beer_id = b.one_minus(b.exp(b.neg(b.exp(tau_q))));
    let (k_lse, k_breg, k_beer) = {
        let arena = b.arena.borrow();
        (
            arena.serialize_tree_n(lse_l),
            arena.serialize_tree_n(breg_id),
            arena.serialize_tree_n(beer_id),
        )
    };
    let rep: Report = analyze_commonalities_n(3, &[(0, &k_lse), (1, &k_breg), (2, &k_beer)], 6)?;

    Ok(format!(
        r#"{{"models":["continuous_eml_transformer","continuous_eml_jepa","continuous_eml_rtx"],"zero_multiplications":true,"zero_complex_macro_i":true,"separate_dag_gates":[{sep_tf},{sep_jepa},{sep_rtx}],"separate_total_gates":{separate_sum},"joint_shared_dag_gates":{joint},"shared_gate_reduction_pct":{pct:.4},"primitive_kernel_commonalities":{}}}"#,
        rep.json()
    ))
}

// ============================================================================
// C FFI Exports for Python / C / RunPod CUDA & Local Vulkan Orchestration
// ============================================================================

/// Evaluate Continuous Multiplication-Free EML Transformer (`n_streams`, `batch` rows).
/// # Safety
/// `inputs` has `batch * (2 + 5 * n_streams)` f64s; `outputs` has `batch * (2 + n_streams)` f64s.
#[no_mangle]
pub unsafe extern "C" fn eml_continuous_transformer_eval(
    n_streams: usize,
    inputs: *const f64,
    batch: usize,
    backend: u8,
    outputs: *mut f64,
) -> i32 {
    if inputs.is_null() || outputs.is_null() || batch == 0 || n_streams == 0 {
        return -1;
    }
    let Ok(model) = build_continuous_transformer_dag(n_streams) else {
        return -1;
    };
    let Ok(be) = Backend::select(backend) else {
        return -2;
    };
    let in_slice = std::slice::from_raw_parts(inputs, batch * model.num_vars as usize);
    match model.eval_batch(in_slice, batch, be) {
        Ok(res) => {
            ptr::copy_nonoverlapping(res.as_ptr(), outputs, res.len());
            0
        }
        Err(_) => -3,
    }
}

/// Evaluate Continuous Multiplication-Free EML JEPA (`latent_dim`, `batch` rows).
/// # Safety
/// `inputs` has `batch * (3 * latent_dim + 3)` f64s; `outputs` has `batch * (latent_dim + 2)` f64s.
#[no_mangle]
pub unsafe extern "C" fn eml_continuous_jepa_eval(
    latent_dim: usize,
    inputs: *const f64,
    batch: usize,
    backend: u8,
    outputs: *mut f64,
) -> i32 {
    if inputs.is_null() || outputs.is_null() || batch == 0 || latent_dim < 2 {
        return -1;
    }
    let Ok(model) = build_continuous_jepa_dag(latent_dim) else {
        return -1;
    };
    let Ok(be) = Backend::select(backend) else {
        return -2;
    };
    let in_slice = std::slice::from_raw_parts(inputs, batch * model.num_vars as usize);
    match model.eval_batch(in_slice, batch, be) {
        Ok(res) => {
            ptr::copy_nonoverlapping(res.as_ptr(), outputs, res.len());
            0
        }
        Err(_) => -3,
    }
}

/// Roll out Continuous Multiplication-Free EML JEPA World-Model over `steps` continuous horizons on GPU.
/// # Safety
/// `init_states` has `batch * latent_dim`; `params` has `batch * 2`;
/// `outputs` has `(1 + ceil(steps/stride)) * batch * latent_dim` f64s.
#[no_mangle]
pub unsafe extern "C" fn eml_continuous_jepa_rollout(
    latent_dim: usize,
    init_states: *const f64,
    params: *const f64,
    batch: usize,
    steps: usize,
    stride: usize,
    backend: u8,
    outputs: *mut f64,
) -> i32 {
    if init_states.is_null() || params.is_null() || outputs.is_null() || batch == 0 || latent_dim < 2 || stride == 0 {
        return -1;
    }
    let Ok(model) = build_continuous_jepa_rollout_dag(latent_dim) else {
        return -1;
    };
    let Ok(be) = Backend::select(backend) else {
        return -2;
    };
    let s_slice = std::slice::from_raw_parts(init_states, batch * latent_dim);
    let p_slice = std::slice::from_raw_parts(params, batch * 2);
    match model.rollout_batch(s_slice, p_slice, batch, steps, stride, be) {
        Ok(res) => {
            ptr::copy_nonoverlapping(res.as_ptr(), outputs, res.len());
            0
        }
        Err(_) => -3,
    }
}

/// Render Continuous Multiplication-Free EML RTX 3D Analytic Ray-Radiance batch (`n_spheres`, `batch` rays).
/// # Safety
/// `inputs` has `batch * (9 + 8 * n_spheres)` f64s; `outputs` has `batch * 4` f64s (`[R, G, B, Transmittance]`).
#[no_mangle]
pub unsafe extern "C" fn eml_continuous_rtx_render(
    n_spheres: usize,
    inputs: *const f64,
    batch: usize,
    backend: u8,
    outputs: *mut f64,
) -> i32 {
    if inputs.is_null() || outputs.is_null() || batch == 0 || n_spheres == 0 {
        return -1;
    }
    let Ok(model) = build_continuous_rtx_dag(n_spheres) else {
        return -1;
    };
    let Ok(be) = Backend::select(backend) else {
        return -2;
    };
    let in_slice = std::slice::from_raw_parts(inputs, batch * model.num_vars as usize);
    match model.eval_batch(in_slice, batch, be) {
        Ok(res) => {
            ptr::copy_nonoverlapping(res.as_ptr(), outputs, res.len());
            0
        }
        Err(_) => -3,
    }
}

/// Return JSON metadata (gate counts, wavefront depth, width, Gödel hex, commonality sharing) for the 3 models.
/// # Safety
/// If `out` is non-null and `cap >= len`, writes UTF-8 JSON bytes and returns exact byte length.
#[no_mangle]
pub unsafe extern "C" fn eml_continuous_suite_json(
    n_streams: usize,
    latent_dim: usize,
    n_spheres: usize,
    out: *mut u8,
    cap: usize,
) -> isize {
    let build = || -> Result<String, &'static str> {
        let tf = build_continuous_transformer_dag(n_streams)?;
        let jepa = build_continuous_jepa_dag(latent_dim)?;
        let jepa_ro = build_continuous_jepa_rollout_dag(latent_dim)?;
        let rtx = build_continuous_rtx_dag(n_spheres)?;
        let comm = continuous_commonalities_report()?;
        Ok(format!(
            r#"{{"gpu":{},"transformer":{{"name":"{}","num_vars":{},"num_outputs":{},"dag_gates":{},"wavefront_depth":{},"max_level_width":{},"godel_hex":"{}"}},"jepa":{{"name":"{}","num_vars":{},"num_outputs":{},"dag_gates":{},"wavefront_depth":{},"max_level_width":{},"godel_hex":"{}"}},"jepa_rollout":{{"name":"{}","num_vars":{},"num_outputs":{},"dag_gates":{},"wavefront_depth":{},"max_level_width":{},"godel_hex":"{}"}},"rtx":{{"name":"{}","num_vars":{},"num_outputs":{},"dag_gates":{},"wavefront_depth":{},"max_level_width":{},"godel_hex":"{}"}},"commonalities":{}}}"#,
            crate::gpu::info_json(),
            tf.name, tf.num_vars, tf.num_outputs, tf.dag_gates, tf.wavefront_depth, tf.max_level_width, tf.dag_godel_hex,
            jepa.name, jepa.num_vars, jepa.num_outputs, jepa.dag_gates, jepa.wavefront_depth, jepa.max_level_width, jepa.dag_godel_hex,
            jepa_ro.name, jepa_ro.num_vars, jepa_ro.num_outputs, jepa_ro.dag_gates, jepa_ro.wavefront_depth, jepa_ro.max_level_width, jepa_ro.dag_godel_hex,
            rtx.name, rtx.num_vars, rtx.num_outputs, rtx.dag_gates, rtx.wavefront_depth, rtx.max_level_width, rtx.dag_godel_hex,
            comm
        ))
    };
    let Ok(s) = build() else {
        return -1;
    };
    let bytes = s.as_bytes();
    if !out.is_null() && cap >= bytes.len() {
        ptr::copy_nonoverlapping(bytes.as_ptr(), out, bytes.len());
    }
    bytes.len() as isize
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn primitives_are_multiplication_free_and_numerically_exact() {
        let b = EmlBuilder::new();
        let x = b.var(0);
        let y = b.var(1);
        let roots = [
            b.neg(x),
            b.add(x, y),
            b.sub(x, y),
            b.lse2(x, y),
            b.square(x),
            b.quarter_square_pair(x, y),
            b.ln_sqrt_2pi,
        ];
        let model = CompiledContinuousModel::finalize("primitives", &b, &roots, 2).unwrap();
        let pts = [-2.3f64, 1.7, 0.0, -3.1, 3.4, 2.2];
        let out = model.eval_batch(&pts, 3, Backend::CpuSoa).unwrap();
        let ln_s2pi = 0.5 * (2.0 * std::f64::consts::PI).ln();
        for row in 0..3 {
            let (xv, yv) = (pts[2 * row], pts[2 * row + 1]);
            let r = &out[7 * row..7 * (row + 1)];
            assert!((r[0] - (-xv)).abs() < 1e-12, "neg failed: {} vs {}", r[0], -xv);
            assert!((r[1] - (xv + yv)).abs() < 1e-11, "add failed: {} vs {}", r[1], xv + yv);
            assert!((r[2] - (xv - yv)).abs() < 1e-11, "sub failed: {} vs {}", r[2], xv - yv);
            let lse_ref = (xv.exp() + yv.exp()).ln();
            assert!((r[3] - lse_ref).abs() < 1e-11, "lse2 failed: {} vs {}", r[3], lse_ref);
            assert!((r[4] - xv * xv).abs() < 1e-11, "sq failed: {} vs {}", r[4], xv * xv);
            assert!((r[5] - xv * yv).abs() < 1e-11, "pair failed: {} vs {}", r[5], xv * yv);
            assert!((r[6] - ln_s2pi).abs() < 1e-12, "const failed: {} vs {}", r[6], ln_s2pi);
        }
    }

    #[test]
    fn continuous_transformer_matches_riemann_integral() {
        let model = build_continuous_transformer_dag(3).unwrap();
        // Query at tau_q = 0.35, lam_q = 0.4 (prec = exp(0.4))
        // 3 continuous Gaussian-linear streams
        let inp = vec![
            0.35, 0.4,
            -0.8, 0.2, 0.1, 1.2, 0.5,
             0.5, 0.7, 0.4, -0.6, 0.8,
             1.6, -0.1, -0.2, 2.1, -0.4,
        ];
        let out = model.eval_batch(&inp, 1, Backend::CpuSoa).unwrap();

        // Numerical Riemann quadrature over t in [-16, 16] with 20,000 steps
        let (tau_q, pq) = (inp[0], inp[1].exp());
        let n_steps = 20_000usize;
        let (t_min, t_max) = (-16.0f64, 16.0f64);
        let h = (t_max - t_min) / (n_steps as f64);
        let mut z_num = [0.0f64; 3];
        let mut num_val = 0.0f64;
        let mut den_val = 0.0f64;
        for s in 0..=n_steps {
            let w_trap = if s == 0 || s == n_steps { 0.5 * h } else { h };
            let t = t_min + (s as f64) * h;
            let qk = (-0.5 * pq * (t - tau_q).powi(2)).exp();
            for (m, zm) in z_num.iter_mut().enumerate() {
                let b = 2 + 5 * m;
                let (mu, pm, bias, v0, v1) = (inp[b], inp[b + 1].exp(), inp[b + 2], inp[b + 3], inp[b + 4]);
                let km = (bias - 0.5 * pm * (t - mu).powi(2)).exp();
                let vm = v0 + v1 * (t - mu);
                let kern = w_trap * qk * km;
                *zm += kern;
                den_val += kern;
                num_val += kern * vm;
            }
        }
        let ref_attended = num_val / den_val;
        let ref_log_z = den_val.ln();
        assert!((out[0] - ref_attended).abs() < 1e-10, "Transformer integral mismatch: {} vs {}", out[0], ref_attended);
        assert!((out[1] - ref_log_z).abs() < 1e-10, "Transformer logZ mismatch: {} vs {}", out[1], ref_log_z);
        for m in 0..3 {
            let wm_ref = z_num[m] / den_val;
            assert!((out[2 + m] - wm_ref).abs() < 1e-10, "weight {} mismatch", m);
        }
    }

    #[test]
    fn continuous_jepa_zero_loss_at_exact_target_and_rollout() {
        let model = build_continuous_jepa_dag(3).unwrap();
        let ro = build_continuous_jepa_rollout_dag(3).unwrap();
        // First compute predicted latent at horizon delta = 0.6, action = 0.25
        let mut inp = vec![
            0.7, -0.3, 0.5, // ctx_amp
            0.2, 0.6, -0.1, // ctx_rate
            0.0, 0.0, 0.0,  // placeholder target
            0.3,            // laplace_s
            0.6,            // horizon_delta
            0.25,           // action_u
        ];
        let first = model.eval_batch(&inp, 1, Backend::CpuSoa).unwrap();
        // Set target exactly equal to predicted latent: Itakura-Saito Bregman loss must vanish to ~0!
        inp[6] = first[2];
        inp[7] = first[3];
        inp[8] = first[4];
        let matched = model.eval_batch(&inp, 1, Backend::CpuSoa).unwrap();
        assert!(matched[1].abs() < 1e-11, "JEPA Bregman loss should vanish at exact match, got {}", matched[1]);
        assert!(matched[0] > 0.0, "Anti-collapse barrier keeps total energy strictly positive");

        // GPU / CPU rollout test across 8 continuous steps
        let backend = Backend::select(0).unwrap();
        let states = vec![0.4, -0.2, 0.8, -0.5, 0.3, 0.1];
        let params = vec![0.3, 0.15, 0.5, -0.2];
        let gpu_traj = ro.rollout_batch(&states, &params, 2, 8, 2, backend).unwrap();
        let cpu_traj = ro.rollout_batch(&states, &params, 2, 8, 2, Backend::CpuSoa).unwrap();
        for (g, c) in gpu_traj.iter().zip(cpu_traj.iter()) {
            assert!((g - c).abs() < 1e-11, "JEPA GPU/CPU rollout mismatch: {g} vs {c}");
        }
    }

    #[test]
    fn continuous_rtx_matches_line_integral_and_vulkan_gpu() {
        let model = build_continuous_rtx_dag(2).unwrap();
        // Ray along +z through two 3D continuous Gaussian radiance spheres
        let dir = {
            let (x, y, z) = (0.1f64, -0.05f64, 1.0f64);
            let n = (x * x + y * y + z * z).sqrt();
            (x / n, y / n, z / n)
        };
        let light = {
            let (x, y, z) = (0.5f64, 0.7f64, -0.5f64);
            let n = (x * x + y * y + z * z).sqrt();
            (x / n, y / n, z / n)
        };
        let inp = vec![
            0.0, 0.0, -3.0,          // ray origin
            dir.0, dir.1, dir.2,     // unit ray direction
            light.0, light.1, light.2,
            // Sphere 0
            0.15, -0.1, 0.0, 0.6, -0.2, 0.9, 0.2, 0.1,
            // Sphere 1
            -0.2, 0.1, 1.5, 0.3, 0.1, 0.1, 0.6, 0.95,
        ];
        let cpu = model.eval_batch(&inp, 1, Backend::CpuSoa).unwrap();
        let auto_be = Backend::select(0).unwrap();
        let gpu = model.eval_batch(&inp, 1, auto_be).unwrap();
        for k in 0..4 {
            assert!((cpu[k] - gpu[k]).abs() < 1e-11, "RTX GPU/CPU channel {k} mismatch: {} vs {}", gpu[k], cpu[k]);
            assert!(cpu[k] > 0.0 && cpu[k] < 1.0, "RTX output {k} out of (0,1): {}", cpu[k]);
        }

        // Verify optical transmittance against 20,000-step continuous line integral along ray r(t) = o + t*d
        let (t0, t1, steps) = (-15.0f64, 15.0f64, 20_000usize);
        let h = (t1 - t0) / (steps as f64);
        let mut tau_total = 0.0f64;
        for s in 0..=steps {
            let w = if s == 0 || s == steps { 0.5 * h } else { h };
            let t = t0 + (s as f64) * h;
            let (rx, ry, rz) = (inp[0] + t * dir.0, inp[1] + t * dir.1, inp[2] + t * dir.2);
            for k in 0..2 {
                let b = 9 + 8 * k;
                let d2 = (rx - inp[b]).powi(2) + (ry - inp[b + 1]).powi(2) + (rz - inp[b + 2]).powi(2);
                let sharp = inp[b + 3].exp();
                let dens = inp[b + 4].exp();
                tau_total += w * dens * (-0.5 * sharp * d2).exp();
            }
        }
        let trans_ref = (-tau_total).exp();
        assert!((cpu[3] - trans_ref).abs() < 1e-10, "RTX continuous Beer-Lambert integral mismatch: {} vs {}", cpu[3], trans_ref);
    }
}
