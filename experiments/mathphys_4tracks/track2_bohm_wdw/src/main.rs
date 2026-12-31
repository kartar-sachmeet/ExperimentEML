use std::collections::{HashMap, HashSet};
use std::fs::File;
use std::io::Write;
use std::time::Instant;

// 2D 2nd-order jet on Wheeler-DeWitt superspace (alpha, phi), where a = exp(alpha):
// (v, fa, fp, faa, fap, fpp)
#[derive(Clone, Copy)]
struct Jet2 {
    v: f64,
    fa: f64,
    fp: f64,
    faa: f64,
    fap: f64,
    fpp: f64,
}

impl Jet2 {
    fn constant(v: f64) -> Self {
        Self { v, fa: 0.0, fp: 0.0, faa: 0.0, fap: 0.0, fpp: 0.0 }
    }
    fn var_a(v: f64) -> Self {
        Self { v, fa: 1.0, fp: 0.0, faa: 0.0, fap: 0.0, fpp: 0.0 }
    }
    fn var_p(v: f64) -> Self {
        Self { v, fa: 0.0, fp: 1.0, faa: 0.0, fap: 0.0, fpp: 0.0 }
    }
    fn is_finite(&self) -> bool {
        self.v.is_finite()
            && self.fa.is_finite()
            && self.fp.is_finite()
            && self.faa.is_finite()
            && self.fap.is_finite()
            && self.fpp.is_finite()
            && self.v.abs() < 1e9
            && self.faa.abs() < 1e12
            && self.fpp.abs() < 1e12
    }
    fn add(self, o: Self) -> Self {
        Self {
            v: self.v + o.v,
            fa: self.fa + o.fa,
            fp: self.fp + o.fp,
            faa: self.faa + o.faa,
            fap: self.fap + o.fap,
            fpp: self.fpp + o.fpp,
        }
    }
    fn sub(self, o: Self) -> Self {
        Self {
            v: self.v - o.v,
            fa: self.fa - o.fa,
            fp: self.fp - o.fp,
            faa: self.faa - o.faa,
            fap: self.fap - o.fap,
            fpp: self.fpp - o.fpp,
        }
    }
    fn mul(self, o: Self) -> Self {
        Self {
            v: self.v * o.v,
            fa: self.fa * o.v + self.v * o.fa,
            fp: self.fp * o.v + self.v * o.fp,
            faa: self.faa * o.v + 2.0 * self.fa * o.fa + self.v * o.faa,
            fap: self.fap * o.v + self.fa * o.fp + self.fp * o.fa + self.v * o.fap,
            fpp: self.fpp * o.v + 2.0 * self.fp * o.fp + self.v * o.fpp,
        }
    }
    fn chain(self, g: f64, gp: f64, gpp: f64) -> Option<Self> {
        let r = Self {
            v: g,
            fa: gp * self.fa,
            fp: gp * self.fp,
            faa: gpp * self.fa * self.fa + gp * self.faa,
            fap: gpp * self.fa * self.fp + gp * self.fap,
            fpp: gpp * self.fp * self.fp + gp * self.fpp,
        };
        if r.is_finite() { Some(r) } else { None }
    }
    fn inv(self) -> Option<Self> {
        if self.v.abs() < 1e-8 { return None; }
        let inv = 1.0 / self.v;
        let inv2 = inv * inv;
        self.chain(inv, -inv2, 2.0 * inv2 * inv)
    }
    fn div(self, o: Self) -> Option<Self> {
        o.inv().map(|oi| self.mul(oi))
    }
    fn exp(self) -> Option<Self> {
        if self.v.abs() > 12.0 { return None; }
        let e = self.v.exp();
        self.chain(e, e, e)
    }
    fn sinh(self) -> Option<Self> {
        if self.v.abs() > 12.0 { return None; }
        let s = self.v.sinh();
        let c = self.v.cosh();
        self.chain(s, c, s)
    }
    fn cosh(self) -> Option<Self> {
        if self.v.abs() > 12.0 { return None; }
        let c = self.v.cosh();
        let s = self.v.sinh();
        self.chain(c, s, c)
    }
    fn tanh(self) -> Option<Self> {
        let th = self.v.tanh();
        let s2 = 1.0 - th * th;
        self.chain(th, s2, -2.0 * th * s2)
    }
    fn sech(self) -> Option<Self> {
        if self.v.abs() > 12.0 { return None; }
        let se = 1.0 / self.v.cosh();
        let th = self.v.tanh();
        self.chain(se, -se * th, se * (2.0 * th * th - 1.0))
    }
    fn sq(self) -> Self {
        self.mul(self)
    }
}

fn fit_linear(cols: &[&[f64]], y: &[f64]) -> Option<(Vec<f64>, f64)> {
    let k = cols.len();
    let n = y.len();
    let y_norm = y.iter().map(|v| v * v).sum::<f64>().sqrt();
    if !y_norm.is_finite() || y_norm < 1e-9 {
        return None;
    }
    let mut a = vec![vec![0.0f64; k + 1]; k];
    for i in 0..k {
        for j in 0..k {
            let mut s = 0.0;
            for r in 0..n { s += cols[i][r] * cols[j][r]; }
            a[i][j] = s;
        }
        let mut sy = 0.0;
        for r in 0..n { sy += cols[i][r] * y[r]; }
        a[i][k] = sy;
    }
    for p in 0..k {
        let mut max_row = p;
        let mut max_val = a[p][p].abs();
        for r in (p + 1)..k {
            if a[r][p].abs() > max_val {
                max_val = a[r][p].abs();
                max_row = r;
            }
        }
        if max_val < 1e-12 { return None; }
        a.swap(p, max_row);
        let piv = a[p][p];
        for c in p..=k { a[p][c] /= piv; }
        for r in 0..k {
            if r == p { continue; }
            let f = a[r][p];
            for c in p..=k { a[r][c] -= f * a[p][c]; }
        }
    }
    let coeffs: Vec<f64> = (0..k).map(|i| a[i][k]).collect();
    if coeffs.iter().any(|c| !c.is_finite() || c.abs() > 1e6) {
        return None;
    }
    let mut err2 = 0.0;
    for r in 0..n {
        let mut pred = 0.0;
        for i in 0..k { pred += coeffs[i] * cols[i][r]; }
        let d = y[r] - pred;
        err2 += d * d;
    }
    Some((coeffs, err2.sqrt() / y_norm))
}

const PROBES: [(f64, f64); 10] = [
    (-0.73, 0.41), (-0.41, -0.89), (-0.19, 1.13), (0.17, -0.53), (0.37, 0.79),
    (0.61, -0.31), (0.83, 1.27), (1.09, -0.67), (-0.57, 0.97), (0.47, 0.23),
];

struct Node {
    expr: String,
    jets: [Jet2; 10],
    size: usize,
}

fn eval_unary(op: &str, a: &[Jet2; 10]) -> Option<[Jet2; 10]> {
    let mut out = [Jet2::constant(0.0); 10];
    for i in 0..10 {
        out[i] = match op {
            "exp" => a[i].exp()?,
            "sinh" => a[i].sinh()?,
            "cosh" => a[i].cosh()?,
            "tanh" => a[i].tanh()?,
            "sech" => a[i].sech()?,
            "sq" => a[i].sq(),
            "inv" => a[i].inv()?,
            _ => unreachable!(),
        };
        if !out[i].is_finite() { return None; }
    }
    Some(out)
}

fn eval_binary(op: &str, a: &[Jet2; 10], b: &[Jet2; 10]) -> Option<[Jet2; 10]> {
    let mut out = [Jet2::constant(0.0); 10];
    for i in 0..10 {
        out[i] = match op {
            "+" => a[i].add(b[i]),
            "-" => a[i].sub(b[i]),
            "*" => a[i].mul(b[i]),
            "/" => a[i].div(b[i])?,
            _ => unreachable!(),
        };
        if !out[i].is_finite() { return None; }
    }
    Some(out)
}

fn sig(jets: &[Jet2; 10]) -> [i64; 10] {
    let mut out = [0i64; 10];
    for i in 0..10 {
        out[i] = (jets[i].v * 1e6).round() as i64;
    }
    out
}

fn main() {
    let t0 = Instant::now();
    let mut nodes: Vec<Node> = Vec::new();
    let mut by_size: Vec<Vec<usize>> = vec![Vec::new(); 6];
    let mut seen: HashSet<[i64; 10]> = HashSet::new();

    let try_add = |expr: String, jets: [Jet2; 10], size: usize, nodes: &mut Vec<Node>, by_size: &mut Vec<Vec<usize>>, seen: &mut HashSet<[i64; 10]>| {
        if jets.iter().any(|j| !j.v.is_finite() || j.v.abs() > 1e5) {
            return;
        }
        let h = sig(&jets);
        if seen.insert(h) {
            let idx = nodes.len();
            nodes.push(Node { expr, jets, size });
            by_size[size].push(idx);
        }
    };

    let mut aj = [Jet2::constant(0.0); 10];
    let mut pj = [Jet2::constant(0.0); 10];
    let onej = [Jet2::constant(1.0); 10];
    let twoj = [Jet2::constant(2.0); 10];
    let threej = [Jet2::constant(3.0); 10];
    for i in 0..10 {
        aj[i] = Jet2::var_a(PROBES[i].0);
        pj[i] = Jet2::var_p(PROBES[i].1);
    }
    try_add("a".into(), aj, 1, &mut nodes, &mut by_size, &mut seen);
    try_add("p".into(), pj, 1, &mut nodes, &mut by_size, &mut seen);
    try_add("1".into(), onej, 1, &mut nodes, &mut by_size, &mut seen);
    try_add("2".into(), twoj, 1, &mut nodes, &mut by_size, &mut seen);
    try_add("3".into(), threej, 1, &mut nodes, &mut by_size, &mut seen);

    let unaries = ["exp", "sinh", "cosh", "tanh", "sech", "sq", "inv"];
    let binaries = ["+", "-", "*", "/"];

    for sz in 2..=4usize {
        let prev = by_size[sz - 1].clone();
        for &idx in &prev {
            if nodes[idx].jets[0].fa.abs() < 1e-12 && nodes[idx].jets[0].fp.abs() < 1e-12 {
                continue;
            }
            for &op in &unaries {
                if let Some(j) = eval_unary(op, &nodes[idx].jets) {
                    let e = format!("{}({})", op, nodes[idx].expr);
                    try_add(e, j, sz, &mut nodes, &mut by_size, &mut seen);
                }
            }
        }
        for a_sz in 1..sz {
            let b_sz = sz - a_sz;
            let la = by_size[a_sz].clone();
            let lb = by_size[b_sz].clone();
            for &ia in &la {
                for &ib in &lb {
                    let ca = nodes[ia].jets[0].fa.abs() < 1e-12 && nodes[ia].jets[0].fp.abs() < 1e-12;
                    let cb = nodes[ib].jets[0].fa.abs() < 1e-12 && nodes[ib].jets[0].fp.abs() < 1e-12;
                    if ca && cb { continue; }
                    for &op in &binaries {
                        if (op == "+" || op == "*") && ia > ib { continue; }
                        if (op == "-" || op == "/") && ia == ib { continue; }
                        if let Some(j) = eval_binary(op, &nodes[ia].jets, &nodes[ib].jets) {
                            let e = format!("({} {} {})", nodes[ia].expr, op, nodes[ib].expr);
                            try_add(e, j, sz, &mut nodes, &mut by_size, &mut seen);
                        }
                    }
                }
            }
        }
        eprintln!("[WDW] size {}: total unique = {} ({:.2}s)", sz, nodes.len(), t0.elapsed().as_secs_f64());
    }

    // Precompute Wheeler-DeWitt potential basis vectors at the 10 superspace probes (alpha, phi):
    // Standard WDW equation: Psi_aa - Psi_pp + U(a, p) * Psi = 0
    //   => Q_WDW(Psi) := (Psi_aa - Psi_pp) / Psi = -U(a, p)
    // Physically relevant U(a, p) = 2 e^{6a} V(p) - 6 k e^{4a}:
    //   - Spatial curvature k:  e^{4a}
    //   - Cosmological const:   e^{6a}
    //   - Massive inflaton:     e^{6a} * p^2
    //   - Higgs phi^4:          e^{6a} * p^4
    //   - Exponential quintessence / dilaton: e^{6a + c*p} for c in {+-1, +-2, +-3, +-4, +-6}
    //   - Also test log-amplitude u = log R directly: Q_WDW[e^u] = (u_aa - u_pp) + (u_a^2 - u_p^2)!
    let mut e4a = [0.0f64; 10];
    let mut e6a = [0.0f64; 10];
    let mut e6a_p2 = [0.0f64; 10];
    let mut e6a_p4 = [0.0f64; 10];
    let mut e6a_ep2 = [0.0f64; 10];
    let mut e6a_em2 = [0.0f64; 10];
    let mut e6a_ep4 = [0.0f64; 10];
    let mut e6a_cosh2p = [0.0f64; 10];
    let mut e6a_sinh2p = [0.0f64; 10];
    let mut ones = [1.0f64; 10];
    for i in 0..10 {
        let (a, p) = PROBES[i];
        e4a[i] = (4.0 * a).exp();
        e6a[i] = (6.0 * a).exp();
        e6a_p2[i] = e6a[i] * p * p;
        e6a_p4[i] = e6a_p2[i] * p * p;
        e6a_ep2[i] = (6.0 * a + 2.0 * p).exp();
        e6a_em2[i] = (6.0 * a - 2.0 * p).exp();
        e6a_ep4[i] = (6.0 * a + 4.0 * p).exp();
        e6a_cosh2p[i] = e6a[i] * (2.0 * p).cosh();
        e6a_sinh2p[i] = e6a[i] * (2.0 * p).sinh();
        ones[i] = 1.0;
    }

    let mut out = File::create("../track2_bohm_wdw_hits.tsv").expect("create tsv");
    let mut counts: HashMap<String, usize> = HashMap::new();

    // Test BOTH:
    //  Mode 1: node IS Psi(a, p), Q = (Psi_aa - Psi_pp) / Psi
    //  Mode 2: node IS log-amplitude u(a, p) (so R = exp(u)), Q = (u_aa - u_pp) + (u_a^2 - u_p^2)!
    for node in &nodes {
        let has_a = node.jets.iter().any(|j| j.fa.abs() > 1e-6);
        let has_p = node.jets.iter().any(|j| j.fp.abs() > 1e-6);
        if !has_a { continue; }

        // Mode 1: Q_psi = (Psi_aa - Psi_pp) / Psi
        if node.jets.iter().all(|j| j.v.abs() > 1e-7) {
            let mut q = [0.0f64; 10];
            let mut r2 = [0.0f64; 10];
            let mut r4 = [0.0f64; 10];
            let mut ok = true;
            for i in 0..10 {
                let j = node.jets[i];
                q[i] = (j.faa - j.fpp) / j.v;
                r2[i] = j.v * j.v;
                r4[i] = r2[i] * r2[i];
                if !q[i].is_finite() || q[i].abs() > 1e9 || r4[i].abs() > 1e10 { ok = false; }
            }
            if ok && has_p {
                // Check WDW Higgs + curvature: Q in span{e^{4a}, e^{6a}, e^{6a} p^2, e^{6a} p^4}
                if let Some((c, rel)) = fit_linear(&[&e4a, &e6a, &e6a_p2, &e6a_p4], &q) {
                    if rel < 1e-10 {
                        let key = "wdw_psi_higgs_flrw".to_string();
                        let cnt = counts.entry(key.clone()).or_insert(0);
                        *cnt += 1;
                        if *cnt <= 30 {
                            writeln!(out, "{}\tsize={}\texpr={}\tcoeffs=[{:.4},{:.4},{:.4},{:.4}]\trel={:.2e}",
                                key, node.size, node.expr, c[0], c[1], c[2], c[3], rel).unwrap();
                        }
                    }
                }
                // Check WDW exponential / cosh / sinh scalar cosmology: Q in span{e^{4a}, e^{6a}, e^{6a} cosh(2p), e^{6a} sinh(2p)}
                if let Some((c, rel)) = fit_linear(&[&e4a, &e6a, &e6a_cosh2p, &e6a_sinh2p], &q) {
                    if rel < 1e-10 && (c[2].abs() > 1e-4 || c[3].abs() > 1e-4) {
                        let key = "wdw_psi_exp_scalar_flrw".to_string();
                        let cnt = counts.entry(key.clone()).or_insert(0);
                        *cnt += 1;
                        if *cnt <= 30 {
                            writeln!(out, "{}\tsize={}\texpr={}\tcoeffs=[{:.4},{:.4},{:.4},{:.4}]\trel={:.2e}",
                                key, node.size, node.expr, c[0], c[1], c[2], c[3], rel).unwrap();
                        }
                    }
                }
                // Check Self-Generating Bohm-Higgs Quantum Potential: Q[R] = c0 + c2 R^2 + c4 R^4 (with c2 or c4 != 0!)
                if let Some((c, rel)) = fit_linear(&[&ones, &r2, &r4], &q) {
                    if rel < 1e-10 && (c[1].abs() > 1e-4 || c[2].abs() > 1e-4) {
                        let key = "bohm_self_generating_higgs_Q".to_string();
                        let cnt = counts.entry(key.clone()).or_insert(0);
                        *cnt += 1;
                        if *cnt <= 30 {
                            writeln!(out, "{}\tsize={}\texpr={}\tQ={:.4}+{:.4}R^2+{:.4}R^4\trel={:.2e}",
                                key, node.size, node.expr, c[0], c[1], c[2], rel).unwrap();
                        }
                    }
                }
            }
        }

        // Mode 2: Flat-Spiral Log-Amplitude u = log R => Q[e^u] = (u_aa - u_pp) + (u_a^2 - u_p^2)
        // This searches DEEP exponential wavefunctions Psi = exp(u(a, p))!!
        {
            let mut q = [0.0f64; 10];
            let mut ok = true;
            for i in 0..10 {
                let j = node.jets[i];
                q[i] = (j.faa - j.fpp) + (j.fa * j.fa - j.fp * j.fp);
                if !q[i].is_finite() || q[i].abs() > 1e9 { ok = false; }
            }
            if ok {
                // Check WDW curvature + Lambda + Higgs in exp(u):
                if let Some((c, rel)) = fit_linear(&[&e4a, &e6a, &e6a_p2, &e6a_p4], &q) {
                    if rel < 1e-10 {
                        let key = if has_p { "wdw_exp_u_higgs_flrw" } else { "wdw_exp_u_lambda_k_only" }.to_string();
                        let cnt = counts.entry(key.clone()).or_insert(0);
                        *cnt += 1;
                        if *cnt <= 30 {
                            writeln!(out, "{}\tsize={}\tu={}\tcoeffs=[{:.4},{:.4},{:.4},{:.4}]\trel={:.2e}",
                                key, node.size, node.expr, c[0], c[1], c[2], c[3], rel).unwrap();
                        }
                    }
                }
                if has_p {
                    if let Some((c, rel)) = fit_linear(&[&e4a, &e6a, &e6a_cosh2p, &e6a_sinh2p], &q) {
                        if rel < 1e-10 && (c[2].abs() > 1e-4 || c[3].abs() > 1e-4) {
                            let key = "wdw_exp_u_exp_scalar_flrw".to_string();
                            let cnt = counts.entry(key.clone()).or_insert(0);
                            *cnt += 1;
                            if *cnt <= 30 {
                                writeln!(out, "{}\tsize={}\tu={}\tcoeffs=[{:.4},{:.4},{:.4},{:.4}]\trel={:.2e}",
                                    key, node.size, node.expr, c[0], c[1], c[2], c[3], rel).unwrap();
                            }
                        }
                    }
                    // Also check general exponential potential e^{6a + 4p} (dilaton/string cosmology!)
                    if let Some((c, rel)) = fit_linear(&[&e4a, &e6a, &e6a_ep2, &e6a_ep4], &q) {
                        if rel < 1e-10 && c[3].abs() > 1e-4 {
                            let key = "wdw_exp_u_dilaton_e6a_4p".to_string();
                            let cnt = counts.entry(key.clone()).or_insert(0);
                            *cnt += 1;
                            if *cnt <= 30 {
                                writeln!(out, "{}\tsize={}\tu={}\tcoeffs=[{:.4},{:.4},{:.4},{:.4}]\trel={:.2e}",
                                    key, node.size, node.expr, c[0], c[1], c[2], c[3], rel).unwrap();
                            }
                        }
                    }
                }
            }
        }
    }

    eprintln!("[Track 2 Summary] Total unique superspace trees: {} ({:.2}s)", nodes.len(), t0.elapsed().as_secs_f64());
    let mut keys: Vec<_> = counts.keys().cloned().collect();
    keys.sort();
    for k in keys {
        eprintln!("  {:32} -> {} hits", k, counts[&k]);
    }
}
