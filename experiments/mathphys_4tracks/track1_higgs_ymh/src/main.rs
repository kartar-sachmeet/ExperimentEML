use std::collections::{HashMap, HashSet};
use std::fs::File;
use std::io::Write;
use std::time::Instant;

// ---------------------------------------------------------------------------
// 1. Exact 1D 4th-order Taylor jet: f(x0 + h) = c0 + c1 h + c2 h^2 + c3 h^3 + c4 h^4
//    (Stored as Taylor coefficients c[k] = f^(k)(x0) / k! for super clean algebra!)
// ---------------------------------------------------------------------------
#[derive(Clone, Copy)]
struct Jet4 {
    c: [f64; 5],
}

impl Jet4 {
    #[inline]
    fn constant(v: f64) -> Self {
        Self { c: [v, 0.0, 0.0, 0.0, 0.0] }
    }
    #[inline]
    fn var(v: f64) -> Self {
        Self { c: [v, 1.0, 0.0, 0.0, 0.0] }
    }
    #[inline]
    fn is_finite(&self) -> bool {
        self.c.iter().all(|x| x.is_finite() && x.abs() < 1e12)
    }
    #[inline]
    fn add(self, o: Self) -> Self {
        Self {
            c: [
                self.c[0] + o.c[0],
                self.c[1] + o.c[1],
                self.c[2] + o.c[2],
                self.c[3] + o.c[3],
                self.c[4] + o.c[4],
            ],
        }
    }
    #[inline]
    fn sub(self, o: Self) -> Self {
        Self {
            c: [
                self.c[0] - o.c[0],
                self.c[1] - o.c[1],
                self.c[2] - o.c[2],
                self.c[3] - o.c[3],
                self.c[4] - o.c[4],
            ],
        }
    }
    #[inline]
    fn neg(self) -> Self {
        Self { c: [-self.c[0], -self.c[1], -self.c[2], -self.c[3], -self.c[4]] }
    }
    #[inline]
    fn mul(self, o: Self) -> Self {
        let a = self.c;
        let b = o.c;
        Self {
            c: [
                a[0] * b[0],
                a[0] * b[1] + a[1] * b[0],
                a[0] * b[2] + a[1] * b[1] + a[2] * b[0],
                a[0] * b[3] + a[1] * b[2] + a[2] * b[1] + a[3] * b[0],
                a[0] * b[4] + a[1] * b[3] + a[2] * b[2] + a[3] * b[1] + a[4] * b[0],
            ],
        }
    }
    #[inline]
    fn inv(self) -> Option<Self> {
        let a = self.c;
        if a[0].abs() < 1e-8 {
            return None;
        }
        let b0 = 1.0 / a[0];
        let b1 = -b0 * (a[1] * b0);
        let b2 = -b0 * (a[1] * b1 + a[2] * b0);
        let b3 = -b0 * (a[1] * b2 + a[2] * b1 + a[3] * b0);
        let b4 = -b0 * (a[1] * b3 + a[2] * b2 + a[3] * b1 + a[4] * b0);
        let r = Self { c: [b0, b1, b2, b3, b4] };
        if r.is_finite() { Some(r) } else { None }
    }
    #[inline]
    fn div(self, o: Self) -> Option<Self> {
        o.inv().map(|oi| self.mul(oi))
    }
    #[inline]
    fn exp(self) -> Option<Self> {
        let a = self.c;
        if a[0].abs() > 14.0 {
            return None;
        }
        let e0 = a[0].exp();
        // e' = e * a' => k * e_k = sum_{j=1}^k j * a_j * e_{k-j}
        let e1 = e0 * a[1];
        let e2 = 0.5 * (a[1] * e1 + 2.0 * a[2] * e0);
        let e3 = (a[1] * e2 + 2.0 * a[2] * e1 + 3.0 * a[3] * e0) / 3.0;
        let e4 = 0.25 * (a[1] * e3 + 2.0 * a[2] * e2 + 3.0 * a[3] * e1 + 4.0 * a[4] * e0);
        let r = Self { c: [e0, e1, e2, e3, e4] };
        if r.is_finite() { Some(r) } else { None }
    }
    #[inline]
    fn log(self) -> Option<Self> {
        let a = self.c;
        if a[0] <= 1e-8 {
            return None;
        }
        // l' = a' / a
        let l0 = a[0].ln();
        let inv0 = 1.0 / a[0];
        let l1 = a[1] * inv0;
        let l2 = (2.0 * a[2] - a[1] * l1) * (0.5 * inv0);
        let l3 = (3.0 * a[3] - 2.0 * a[1] * l2 - a[2] * l1) * (inv0 / 3.0);
        let l4 = (4.0 * a[4] - 3.0 * a[1] * l3 - 2.0 * a[2] * l2 - a[3] * l1) * (0.25 * inv0);
        let r = Self { c: [l0, l1, l2, l3, l4] };
        if r.is_finite() { Some(r) } else { None }
    }
    #[inline]
    fn sqrt(self) -> Option<Self> {
        let a = self.c;
        if a[0] <= 1e-8 {
            return None;
        }
        let s0 = a[0].sqrt();
        let inv2 = 0.5 / s0;
        let s1 = a[1] * inv2;
        let s2 = (a[2] - s1 * s1) * inv2;
        let s3 = (a[3] - 2.0 * s1 * s2) * inv2;
        let s4 = (a[4] - 2.0 * s1 * s3 - s2 * s2) * inv2;
        let r = Self { c: [s0, s1, s2, s3, s4] };
        if r.is_finite() { Some(r) } else { None }
    }
    #[inline]
    fn sinh(self) -> Option<Self> {
        let ep = self.exp()?;
        let em = self.neg().exp()?;
        let d = ep.sub(em);
        Some(Self { c: [0.5 * d.c[0], 0.5 * d.c[1], 0.5 * d.c[2], 0.5 * d.c[3], 0.5 * d.c[4]] })
    }
    #[inline]
    fn cosh(self) -> Option<Self> {
        let ep = self.exp()?;
        let em = self.neg().exp()?;
        let s = ep.add(em);
        Some(Self { c: [0.5 * s.c[0], 0.5 * s.c[1], 0.5 * s.c[2], 0.5 * s.c[3], 0.5 * s.c[4]] })
    }
    #[inline]
    fn tanh(self) -> Option<Self> {
        let s = self.sinh()?;
        let c = self.cosh()?;
        s.div(c)
    }
    #[inline]
    fn sech(self) -> Option<Self> {
        self.cosh()?.inv()
    }
    #[inline]
    fn deriv2_jet(self) -> (f64, f64, f64) {
        // Returns (f, f', f'')
        (self.c[0], self.c[1], 2.0 * self.c[2])
    }
}

// ---------------------------------------------------------------------------
// 2. Exact 2D 2nd-order jet for (t, r): (v, ft, fr, ftt, ftr, frr)
// ---------------------------------------------------------------------------
#[derive(Clone, Copy)]
struct Jet2D {
    v: f64,
    ft: f64,
    fr: f64,
    ftt: f64,
    ftr: f64,
    frr: f64,
}

impl Jet2D {
    fn constant(v: f64) -> Self {
        Self { v, ft: 0.0, fr: 0.0, ftt: 0.0, ftr: 0.0, frr: 0.0 }
    }
    fn var_t(v: f64) -> Self {
        Self { v, ft: 1.0, fr: 0.0, ftt: 0.0, ftr: 0.0, frr: 0.0 }
    }
    fn var_r(v: f64) -> Self {
        Self { v, ft: 0.0, fr: 1.0, ftt: 0.0, ftr: 0.0, frr: 0.0 }
    }
    fn is_finite(&self) -> bool {
        self.v.is_finite()
            && self.ft.is_finite()
            && self.fr.is_finite()
            && self.ftt.is_finite()
            && self.ftr.is_finite()
            && self.frr.is_finite()
            && self.v.abs() < 1e9
            && self.ftt.abs() < 1e12
            && self.frr.abs() < 1e12
    }
    fn add(self, o: Self) -> Self {
        Self {
            v: self.v + o.v,
            ft: self.ft + o.ft,
            fr: self.fr + o.fr,
            ftt: self.ftt + o.ftt,
            ftr: self.ftr + o.ftr,
            frr: self.frr + o.frr,
        }
    }
    fn sub(self, o: Self) -> Self {
        Self {
            v: self.v - o.v,
            ft: self.ft - o.ft,
            fr: self.fr - o.fr,
            ftt: self.ftt - o.ftt,
            ftr: self.ftr - o.ftr,
            frr: self.frr - o.frr,
        }
    }
    fn mul(self, o: Self) -> Self {
        Self {
            v: self.v * o.v,
            ft: self.ft * o.v + self.v * o.ft,
            fr: self.fr * o.v + self.v * o.fr,
            ftt: self.ftt * o.v + 2.0 * self.ft * o.ft + self.v * o.ftt,
            ftr: self.ftr * o.v + self.ft * o.fr + self.fr * o.ft + self.v * o.ftr,
            frr: self.frr * o.v + 2.0 * self.fr * o.fr + self.v * o.frr,
        }
    }
    fn chain(self, g: f64, gp: f64, gpp: f64) -> Option<Self> {
        let r = Self {
            v: g,
            ft: gp * self.ft,
            fr: gp * self.fr,
            ftt: gpp * self.ft * self.ft + gp * self.ftt,
            ftr: gpp * self.ft * self.fr + gp * self.ftr,
            frr: gpp * self.fr * self.fr + gp * self.frr,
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
        if self.v.abs() > 14.0 { return None; }
        let e = self.v.exp();
        self.chain(e, e, e)
    }
    fn tanh(self) -> Option<Self> {
        let th = self.v.tanh();
        let s2 = 1.0 - th * th;
        self.chain(th, s2, -2.0 * th * s2)
    }
    fn sech(self) -> Option<Self> {
        if self.v.abs() > 14.0 { return None; }
        let ch = self.v.cosh();
        let se = 1.0 / ch;
        let th = self.v.tanh();
        self.chain(se, -se * th, se * (2.0 * th * th - 1.0))
    }
    fn sqrt(self) -> Option<Self> {
        if self.v <= 1e-8 { return None; }
        let s = self.v.sqrt();
        self.chain(s, 0.5 / s, -0.25 / (s * self.v))
    }
    fn sq(self) -> Self {
        self.mul(self)
    }
}

// ---------------------------------------------------------------------------
// 3. Small dense Gaussian elimination least-squares solver (k <= 4 columns, n = 8 rows)
//    Checks if y ≈ sum_j c_j X[i][j] across all rows, returning (coeffs, rel_resid).
// ---------------------------------------------------------------------------
fn fit_linear(cols: &[&[f64]], y: &[f64]) -> Option<(Vec<f64>, f64)> {
    let k = cols.len();
    let n = y.len();
    let y_norm = y.iter().map(|v| v * v).sum::<f64>().sqrt();
    if !y_norm.is_finite() || y_norm < 1e-9 {
        return None;
    }
    // Normal equations A = X^T X, b = X^T y
    let mut a = vec![vec![0.0f64; k + 1]; k];
    for i in 0..k {
        for j in 0..k {
            let mut s = 0.0;
            for r in 0..n {
                s += cols[i][r] * cols[j][r];
            }
            a[i][j] = s;
        }
        let mut sy = 0.0;
        for r in 0..n {
            sy += cols[i][r] * y[r];
        }
        a[i][k] = sy;
    }
    // Gaussian elimination with partial pivoting
    for p in 0..k {
        let mut max_row = p;
        let mut max_val = a[p][p].abs();
        for r in (p + 1)..k {
            if a[r][p].abs() > max_val {
                max_val = a[r][p].abs();
                max_row = r;
            }
        }
        if max_val < 1e-12 {
            return None; // collinear basis columns
        }
        a.swap(p, max_row);
        let piv = a[p][p];
        for c in p..=k {
            a[p][c] /= piv;
        }
        for r in 0..k {
            if r == p { continue; }
            let f = a[r][p];
            for c in p..=k {
                a[r][c] -= f * a[p][c];
            }
        }
    }
    let coeffs: Vec<f64> = (0..k).map(|i| a[i][k]).collect();
    if coeffs.iter().any(|c| !c.is_finite() || c.abs() > 1e6) {
        return None;
    }
    let mut err2 = 0.0;
    for r in 0..n {
        let mut pred = 0.0;
        for i in 0..k {
            pred += coeffs[i] * cols[i][r];
        }
        let d = y[r] - pred;
        err2 += d * d;
    }
    let rel = err2.sqrt() / y_norm;
    Some((coeffs, rel))
}

#[inline]
fn sig_hash_1d(vals: &[f64; 8]) -> [i64; 8] {
    let mut out = [0i64; 8];
    for i in 0..8 {
        out[i] = (vals[i] * 1e7).round() as i64;
    }
    out
}

// ---------------------------------------------------------------------------
// 4. Track 1A & 1B: 1D Radial Expression Enumeration with 4th-order Jets
// ---------------------------------------------------------------------------
const PROBES_1D: [f64; 8] = [0.37, 0.59, 0.83, 1.13, 1.47, 1.89, 2.31, 2.83];

struct Node1D {
    expr: String,
    jets: [Jet4; 8],
    size: usize,
}

fn eval_unary_1d(op: &str, a: &[Jet4; 8]) -> Option<[Jet4; 8]> {
    let mut out = [Jet4::constant(0.0); 8];
    for i in 0..8 {
        out[i] = match op {
            "inv" => a[i].inv()?,
            "sq" => a[i].mul(a[i]),
            "sqrt" => a[i].sqrt()?,
            "exp" => a[i].exp()?,
            "log" => a[i].log()?,
            "sinh" => a[i].sinh()?,
            "cosh" => a[i].cosh()?,
            "tanh" => a[i].tanh()?,
            "sech" => a[i].sech()?,
            _ => unreachable!(),
        };
        if !out[i].is_finite() {
            return None;
        }
    }
    Some(out)
}

fn eval_binary_1d(op: &str, a: &[Jet4; 8], b: &[Jet4; 8]) -> Option<[Jet4; 8]> {
    let mut out = [Jet4::constant(0.0); 8];
    for i in 0..8 {
        out[i] = match op {
            "+" => a[i].add(b[i]),
            "-" => a[i].sub(b[i]),
            "*" => a[i].mul(b[i]),
            "/" => a[i].div(b[i])?,
            _ => unreachable!(),
        };
        if !out[i].is_finite() {
            return None;
        }
    }
    Some(out)
}

fn run_track1_1d(out_file: &mut File) -> (usize, usize) {
    let t0 = Instant::now();
    let mut nodes: Vec<Node1D> = Vec::new();
    let mut by_size: Vec<Vec<usize>> = vec![Vec::new(); 7];
    let mut seen: HashSet<[i64; 8]> = HashSet::new();

    let mut try_add = |expr: String, jets: [Jet4; 8], size: usize, nodes: &mut Vec<Node1D>, by_size: &mut Vec<Vec<usize>>, seen: &mut HashSet<[i64; 8]>| {
        let mut vals = [0.0f64; 8];
        for i in 0..8 {
            vals[i] = jets[i].c[0];
            if !vals[i].is_finite() || vals[i].abs() > 1e6 {
                return;
            }
        }
        // Normalize sign for deduplication? No, keep sign since odd/even matters, just skip constants after leaves
        let h = sig_hash_1d(&vals);
        if seen.insert(h) {
            let idx = nodes.len();
            nodes.push(Node1D { expr, jets, size });
            by_size[size].push(idx);
        }
    };

    // Size 1 leaves: r, 1, 2
    let mut r_j = [Jet4::constant(0.0); 8];
    let mut one_j = [Jet4::constant(1.0); 8];
    let mut two_j = [Jet4::constant(2.0); 8];
    for i in 0..8 {
        r_j[i] = Jet4::var(PROBES_1D[i]);
        one_j[i] = Jet4::constant(1.0);
        two_j[i] = Jet4::constant(2.0);
    }
    try_add("r".into(), r_j, 1, &mut nodes, &mut by_size, &mut seen);
    try_add("1".into(), one_j, 1, &mut nodes, &mut by_size, &mut seen);
    try_add("2".into(), two_j, 1, &mut nodes, &mut by_size, &mut seen);

    let unaries = ["inv", "sq", "sqrt", "exp", "log", "sinh", "cosh", "tanh", "sech"];
    let binaries = ["+", "-", "*", "/"];

    // Build up to size 5 (rich nonlinear expressions like r/sinh(r), sech(r)^2, 1/(1+r^2), tanh(r)/r, etc.)
    let max_size = 5usize;
    for sz in 2..=max_size {
        // Unary of sz - 1
        let prev = by_size[sz - 1].clone();
        for &idx in &prev {
            // Skip unary on constants
            if nodes[idx].jets[0].c[1].abs() < 1e-12 && nodes[idx].jets[3].c[1].abs() < 1e-12 {
                continue;
            }
            for &op in &unaries {
                if let Some(j) = eval_unary_1d(op, &nodes[idx].jets) {
                    let e = format!("{}({})", op, nodes[idx].expr);
                    try_add(e, j, sz, &mut nodes, &mut by_size, &mut seen);
                }
            }
        }
        // Binary of (a_sz, b_sz) with a_sz + b_sz = sz
        for a_sz in 1..sz {
            let b_sz = sz - a_sz;
            let la = by_size[a_sz].clone();
            let lb = by_size[b_sz].clone();
            for &ia in &la {
                for &ib in &lb {
                    // Commutative ops: require ia <= ib
                    for &op in &binaries {
                        if (op == "+" || op == "*") && ia > ib {
                            continue;
                        }
                        if (op == "-" || op == "/") && ia == ib {
                            continue;
                        }
                        // Skip pure constant arithmetic
                        let ca = nodes[ia].jets[0].c[1].abs() < 1e-12 && nodes[ia].jets[3].c[1].abs() < 1e-12;
                        let cb = nodes[ib].jets[0].c[1].abs() < 1e-12 && nodes[ib].jets[3].c[1].abs() < 1e-12;
                        if ca && cb {
                            continue;
                        }
                        if let Some(j) = eval_binary_1d(op, &nodes[ia].jets, &nodes[ib].jets) {
                            let e = format!("({} {} {})", nodes[ia].expr, op, nodes[ib].expr);
                            try_add(e, j, sz, &mut nodes, &mut by_size, &mut seen);
                        }
                    }
                }
            }
        }
        eprintln!("[1D] size {}: total unique = {} ({:.2}s)", sz, nodes.len(), t0.elapsed().as_secs_f64());
    }

    // -----------------------------------------------------------------------
    // Evaluate all 1D nodes against:
    //  (A) Higgs phi^4 and SMEFT phi^6 in dimensions d = 1, 2, 3, 4
    //  (B) Pure Yang-Mills radial instanton / meron in d = 3, 4
    //  (C) Track 1B: Exact & Inverse Non-BPS SU(2) Yang-Mills-Higgs (4th-order jet!)
    // -----------------------------------------------------------------------
    let mut higgs_hits = 0usize;
    let mut ymh_hits = 0usize;
    let mut hit_counts: HashMap<String, usize> = HashMap::new();

    for node in &nodes {
        // Must be genuinely non-constant
        let mut min_v = f64::INFINITY;
        let mut max_v = f64::NEG_INFINITY;
        let mut f = [0.0f64; 8];
        let mut f1 = [0.0f64; 8];
        let mut f2 = [0.0f64; 8];
        let mut f3 = [0.0f64; 8];
        let mut f5 = [0.0f64; 8];
        let mut f7 = [0.0f64; 8];
        let mut ok = true;
        for i in 0..8 {
            let (v, d1, d2) = node.jets[i].deriv2_jet();
            f[i] = v;
            f1[i] = d1;
            f2[i] = d2;
            f3[i] = v * v * v;
            f5[i] = f3[i] * v * v;
            f7[i] = f5[i] * v * v;
            if !f5[i].is_finite() || f5[i].abs() > 1e10 {
                ok = false;
            }
            if v < min_v { min_v = v; }
            if v > max_v { max_v = v; }
        }
        if !ok || (max_v - min_v) < 1e-4 {
            continue;
        }

        // (A) Radial Higgs phi^4 & SMEFT phi^6 in d = 1, 2, 3, 4
        for &d in &[1usize, 2, 3, 4] {
            let mut lap = [0.0f64; 8];
            for i in 0..8 {
                lap[i] = f2[i] + ((d - 1) as f64) * f1[i] / PROBES_1D[i];
            }
            // Check phi^4: lap = a*f + b*f^3, requiring nonlinear b != 0
            if let Some((c, rel)) = fit_linear(&[&f, &f3], &lap) {
                if rel < 1e-10 && c[1].abs() > 1e-4 {
                    let key = format!("higgs_phi4_d{}", d);
                    let cnt = hit_counts.entry(key.clone()).or_insert(0);
                    *cnt += 1;
                    higgs_hits += 1;
                    if *cnt <= 30 {
                        writeln!(
                            out_file,
                            "{}\tsize={}\texpr={}\tcoeffs=[{:.6},{:.6}]\trel={:.2e}",
                            key, node.size, node.expr, c[0], c[1], rel
                        ).unwrap();
                    }
                    continue; // don't double-report phi^4 inside phi^6
                }
            }
            // Check SMEFT phi^6: lap = a*f + b*f^3 + c6*f^5, requiring c6 != 0
            if let Some((c, rel)) = fit_linear(&[&f, &f3, &f5], &lap) {
                if rel < 1e-10 && c[2].abs() > 1e-4 {
                    let key = format!("smeft_phi6_d{}", d);
                    let cnt = hit_counts.entry(key.clone()).or_insert(0);
                    *cnt += 1;
                    higgs_hits += 1;
                    if *cnt <= 30 {
                        writeln!(
                            out_file,
                            "{}\tsize={}\texpr={}\tcoeffs=[{:.6},{:.6},{:.6}]\trel={:.2e}",
                            key, node.size, node.expr, c[0], c[1], c[2], rel
                        ).unwrap();
                    }
                }
            }
        }

        // (B) Pure SU(2) Yang-Mills radial: r^2 w'' + (d-3) r w' = c * w(w^2 - 1)
        for &d in &[3usize, 4] {
            let mut max_err = 0.0f64;
            let mut scale = 0.0f64;
            for i in 0..8 {
                let r = PROBES_1D[i];
                let lhs = r * r * f2[i] + ((d as f64) - 3.0) * r * f1[i];
                let rhs = f[i] * (f[i] * f[i] - 1.0);
                max_err = max_err.max((lhs - rhs).abs());
                scale = scale.max(lhs.abs().max(rhs.abs()));
            }
            if scale > 1e-4 && max_err / scale < 1e-10 {
                let key = format!("pure_ym_d{}", d);
                let cnt = hit_counts.entry(key.clone()).or_insert(0);
                *cnt += 1;
                if *cnt <= 20 {
                    writeln!(out_file, "{}\tsize={}\texpr={}\trel={:.2e}", key, node.size, node.expr, max_err / scale).unwrap();
                }
            }
        }

        // (C) Track 1B: Exact & Inverse Non-BPS SU(2) Yang-Mills-Higgs (4th-order jet!)
        // Given K(r) = node, compute g(r) = h(r)^2 = K''/K + (1 - K^2)/r^2 as a 2nd-order jet!
        let mut h_val = [0.0f64; 8];
        let mut h3 = [0.0f64; 8];
        let mut h5 = [0.0f64; 8];
        let mut h7 = [0.0f64; 8];
        let mut force = [0.0f64; 8];
        let mut ymh_ok = true;
        let mut force_norm = 0.0f64;
        let mut h_min = f64::INFINITY;
        let mut h_max = f64::NEG_INFINITY;

        for i in 0..8 {
            let r = PROBES_1D[i];
            let k = node.jets[i];
            if k.c[0].abs() < 1e-6 {
                ymh_ok = false;
                break;
            }
            // K''(r + eps) = 2*c2 + 6*c3*eps + 12*c4*eps^2 -> Taylor coeffs [2*c2, 6*c3, 12*c4]
            let kpp = Jet4 { c: [2.0 * k.c[2], 6.0 * k.c[3], 12.0 * k.c[4], 0.0, 0.0] };
            let rj = Jet4::var(r);
            let r2 = rj.mul(rj);
            let one = Jet4::constant(1.0);
            let k2 = k.mul(k);
            let term1 = match kpp.div(k) {
                Some(t) => t,
                None => { ymh_ok = false; break; }
            };
            let term2 = match one.sub(k2).div(r2) {
                Some(t) => t,
                None => { ymh_ok = false; break; }
            };
            let g = term1.add(term2); // g = h^2 accurate through c[2]!
            if g.c[0] <= 1e-7 {
                ymh_ok = false;
                break;
            }
            let h = match g.sqrt() {
                Some(s) => s,
                None => { ymh_ok = false; break; }
            };
            let (hv, h1, h2) = h.deriv2_jet();
            let fv = h2 + (2.0 / r) * h1 - (2.0 * k.c[0] * k.c[0] / (r * r)) * hv;
            if !fv.is_finite() || !hv.is_finite() || hv.abs() > 1e4 || fv.abs() > 1e8 {
                ymh_ok = false;
                break;
            }
            h_val[i] = hv;
            h3[i] = hv * hv * hv;
            h5[i] = h3[i] * hv * hv;
            h7[i] = h5[i] * hv * hv;
            force[i] = fv;
            force_norm += fv * fv;
            if hv < h_min { h_min = hv; }
            if hv > h_max { h_max = hv; }
        }

        if !ymh_ok || (h_max - h_min) < 1e-4 {
            continue;
        }
        force_norm = force_norm.sqrt();

        // Check 1: Exact BPS (V'(h) == 0)
        let h_scale: f64 = h_val.iter().map(|x| x * x).sum::<f64>().sqrt();
        if force_norm / (h_scale + 1.0) < 1e-9 {
            let key = "ymh_bps_exact".to_string();
            let cnt = hit_counts.entry(key.clone()).or_insert(0);
            *cnt += 1;
            ymh_hits += 1;
            if *cnt <= 25 {
                writeln!(out_file, "{}\tsize={}\tK={}\tforce_norm={:.2e}", key, node.size, node.expr, force_norm).unwrap();
            }
            continue;
        }

        // Check 2: Exact Non-BPS phi^4 Higgs potential: V'(h) = a*h + b*h^3 (b != 0!)
        if let Some((c, rel)) = fit_linear(&[&h_val, &h3], &force) {
            if rel < 1e-9 && c[1].abs() > 1e-4 {
                let key = "ymh_nonbps_phi4".to_string();
                let cnt = hit_counts.entry(key.clone()).or_insert(0);
                *cnt += 1;
                ymh_hits += 1;
                if *cnt <= 30 {
                    writeln!(
                        out_file,
                        "{}\tsize={}\tK={}\tV'(h)={:.6}h + {:.6}h^3\trel={:.2e}",
                        key, node.size, node.expr, c[0], c[1], rel
                    ).unwrap();
                }
                continue;
            }
        }

        // Check 3: Exact Non-BPS SMEFT phi^6 Higgs potential: V'(h) = a*h + b*h^3 + c*h^5 (c != 0!)
        if let Some((c, rel)) = fit_linear(&[&h_val, &h3, &h5], &force) {
            if rel < 1e-9 && c[2].abs() > 1e-4 {
                let key = "ymh_nonbps_smeft_phi6".to_string();
                let cnt = hit_counts.entry(key.clone()).or_insert(0);
                *cnt += 1;
                ymh_hits += 1;
                if *cnt <= 30 {
                    writeln!(
                        out_file,
                        "{}\tsize={}\tK={}\tV'(h)={:.6}h + {:.6}h^3 + {:.6}h^5\trel={:.2e}",
                        key, node.size, node.expr, c[0], c[1], c[2], rel
                    ).unwrap();
                }
                continue;
            }
        }

        // Check 4: Exact Non-BPS phi^8 Higgs potential: V'(h) = a*h + b*h^3 + c*h^5 + d*h^7 (d != 0!)
        if let Some((c, rel)) = fit_linear(&[&h_val, &h3, &h5, &h7], &force) {
            if rel < 1e-9 && c[3].abs() > 1e-4 {
                let key = "ymh_nonbps_phi8".to_string();
                let cnt = hit_counts.entry(key.clone()).or_insert(0);
                *cnt += 1;
                ymh_hits += 1;
                if *cnt <= 30 {
                    writeln!(
                        out_file,
                        "{}\tsize={}\tK={}\tV'(h)={:.6}h + {:.6}h^3 + {:.6}h^5 + {:.6}h^7\trel={:.2e}",
                        key, node.size, node.expr, c[0], c[1], c[2], c[3], rel
                    ).unwrap();
                }
            }
        }
    }

    eprintln!("[1D Summary] Total unique K/phi trees: {} ({:.2}s)", nodes.len(), t0.elapsed().as_secs_f64());
    let mut keys: Vec<_> = hit_counts.keys().cloned().collect();
    keys.sort();
    for k in keys {
        eprintln!("  {:28} -> {} hits", k, hit_counts[&k]);
    }
    (higgs_hits, ymh_hits)
}

// ---------------------------------------------------------------------------
// 5. Track 1C: 3+1D Minkowski (t, r) Nonlinear Higgs phi^4/phi^6 & 3+1D Yang-Mills Wave Miner
// ---------------------------------------------------------------------------
const PROBES_2D: [(f64, f64); 8] = [
    (0.41, 0.73), (0.67, 1.19), (0.93, 0.61), (1.29, 1.53),
    (1.61, 0.89), (1.97, 2.11), (2.23, 1.37), (2.71, 1.83),
];

struct Node2D {
    expr: String,
    jets: [Jet2D; 8],
    size: usize,
}

fn eval_unary_2d(op: &str, a: &[Jet2D; 8]) -> Option<[Jet2D; 8]> {
    let mut out = [Jet2D::constant(0.0); 8];
    for i in 0..8 {
        out[i] = match op {
            "inv" => a[i].inv()?,
            "sq" => a[i].sq(),
            "sqrt" => a[i].sqrt()?,
            "exp" => a[i].exp()?,
            "tanh" => a[i].tanh()?,
            "sech" => a[i].sech()?,
            _ => unreachable!(),
        };
        if !out[i].is_finite() { return None; }
    }
    Some(out)
}

fn eval_binary_2d(op: &str, a: &[Jet2D; 8], b: &[Jet2D; 8]) -> Option<[Jet2D; 8]> {
    let mut out = [Jet2D::constant(0.0); 8];
    for i in 0..8 {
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

fn run_track1_2d(out_file: &mut File) {
    let t0 = Instant::now();
    let mut nodes: Vec<Node2D> = Vec::new();
    let mut by_size: Vec<Vec<usize>> = vec![Vec::new(); 6];
    let mut seen: HashSet<[i64; 8]> = HashSet::new();

    let mut try_add = |expr: String, jets: [Jet2D; 8], size: usize, nodes: &mut Vec<Node2D>, by_size: &mut Vec<Vec<usize>>, seen: &mut HashSet<[i64; 8]>| {
        let mut vals = [0.0f64; 8];
        for i in 0..8 {
            vals[i] = jets[i].v;
            if !vals[i].is_finite() || vals[i].abs() > 1e6 { return; }
        }
        let h = sig_hash_1d(&vals);
        if seen.insert(h) {
            let idx = nodes.len();
            nodes.push(Node2D { expr, jets, size });
            by_size[size].push(idx);
        }
    };

    let mut tj = [Jet2D::constant(0.0); 8];
    let mut rj = [Jet2D::constant(0.0); 8];
    let onej = [Jet2D::constant(1.0); 8];
    for i in 0..8 {
        tj[i] = Jet2D::var_t(PROBES_2D[i].0);
        rj[i] = Jet2D::var_r(PROBES_2D[i].1);
    }
    try_add("t".into(), tj, 1, &mut nodes, &mut by_size, &mut seen);
    try_add("r".into(), rj, 1, &mut nodes, &mut by_size, &mut seen);
    try_add("1".into(), onej, 1, &mut nodes, &mut by_size, &mut seen);

    let unaries = ["inv", "sq", "sqrt", "exp", "tanh", "sech"];
    let binaries = ["+", "-", "*", "/"];

    for sz in 2..=4usize {
        let prev = by_size[sz - 1].clone();
        for &idx in &prev {
            if nodes[idx].jets[0].ft.abs() < 1e-12 && nodes[idx].jets[0].fr.abs() < 1e-12 {
                continue;
            }
            for &op in &unaries {
                if let Some(j) = eval_unary_2d(op, &nodes[idx].jets) {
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
                    for &op in &binaries {
                        if (op == "+" || op == "*") && ia > ib { continue; }
                        if (op == "-" || op == "/") && ia == ib { continue; }
                        if let Some(j) = eval_binary_2d(op, &nodes[ia].jets, &nodes[ib].jets) {
                            let e = format!("({} {} {})", nodes[ia].expr, op, nodes[ib].expr);
                            try_add(e, j, sz, &mut nodes, &mut by_size, &mut seen);
                        }
                    }
                }
            }
        }
        eprintln!("[2D] size {}: total unique = {} ({:.2}s)", sz, nodes.len(), t0.elapsed().as_secs_f64());
    }

    let mut hit_counts: HashMap<String, usize> = HashMap::new();
    for node in &nodes {
        // Require genuinely time- AND space-dependent (ft != 0 and fr != 0)
        let has_t = node.jets.iter().any(|j| j.ft.abs() > 1e-6);
        let has_r = node.jets.iter().any(|j| j.fr.abs() > 1e-6);
        if !has_t || !has_r {
            continue;
        }
        let mut f = [0.0f64; 8];
        let mut f3 = [0.0f64; 8];
        let mut f5 = [0.0f64; 8];
        let mut box31 = [0.0f64; 8];
        let mut ok = true;
        for i in 0..8 {
            let j = node.jets[i];
            let r = PROBES_2D[i].1;
            f[i] = j.v;
            f3[i] = j.v * j.v * j.v;
            f5[i] = f3[i] * j.v * j.v;
            box31[i] = j.ftt - j.frr - (2.0 / r) * j.fr;
            if !f5[i].is_finite() || !box31[i].is_finite() || f5[i].abs() > 1e10 {
                ok = false;
            }
        }
        if !ok { continue; }

        // 3+1D Minkowski Higgs phi^4
        if let Some((c, rel)) = fit_linear(&[&f, &f3], &box31) {
            if rel < 1e-10 && c[1].abs() > 1e-4 {
                let key = "minkowski_3plus1_higgs_phi4".to_string();
                let cnt = hit_counts.entry(key.clone()).or_insert(0);
                *cnt += 1;
                if *cnt <= 30 {
                    writeln!(out_file, "{}\tsize={}\texpr={}\tcoeffs=[{:.6},{:.6}]\trel={:.2e}", key, node.size, node.expr, c[0], c[1], rel).unwrap();
                }
                continue;
            }
        }
        // 3+1D Minkowski SMEFT phi^6
        if let Some((c, rel)) = fit_linear(&[&f, &f3, &f5], &box31) {
            if rel < 1e-10 && c[2].abs() > 1e-4 {
                let key = "minkowski_3plus1_smeft_phi6".to_string();
                let cnt = hit_counts.entry(key.clone()).or_insert(0);
                *cnt += 1;
                if *cnt <= 30 {
                    writeln!(out_file, "{}\tsize={}\texpr={}\tcoeffs=[{:.6},{:.6},{:.6}]\trel={:.2e}", key, node.size, node.expr, c[0], c[1], c[2], rel).unwrap();
                }
            }
        }

        // 3+1D Minkowski SU(2) Yang-Mills wave: w_tt - w_rr + w(w^2 - 1)/r^2 = 0 (or - sign)
        for &(sgn, name) in &[(1.0f64, "minkowski_3plus1_ym_wave_plus"), (-1.0f64, "minkowski_3plus1_ym_wave_minus")] {
            let mut err = 0.0f64;
            let mut sc = 0.0f64;
            for i in 0..8 {
                let j = node.jets[i];
                let r = PROBES_2D[i].1;
                let lhs = j.ftt - j.frr;
                let rhs = -sgn * j.v * (j.v * j.v - 1.0) / (r * r);
                err = err.max((lhs - rhs).abs());
                sc = sc.max(lhs.abs().max(rhs.abs()));
            }
            if sc > 1e-4 && err / sc < 1e-10 {
                let key = name.to_string();
                let cnt = hit_counts.entry(key.clone()).or_insert(0);
                *cnt += 1;
                if *cnt <= 30 {
                    writeln!(out_file, "{}\tsize={}\texpr={}\trel={:.2e}", key, node.size, node.expr, err / sc).unwrap();
                }
            }
        }
    }

    eprintln!("[2D Summary] Total unique (t,r) trees: {} ({:.2}s)", nodes.len(), t0.elapsed().as_secs_f64());
    let mut keys: Vec<_> = hit_counts.keys().cloned().collect();
    keys.sort();
    for k in keys {
        eprintln!("  {:32} -> {} hits", k, hit_counts[&k]);
    }
}

fn main() {
    let mut out = File::create("../track1_higgs_ymh_hits.tsv").expect("create tsv");
    let (h, y) = run_track1_1d(&mut out);
    run_track1_2d(&mut out);
    eprintln!("DONE Track 1: 1D Higgs/SMEFT hits = {}, YMH hits = {}", h, y);
}
