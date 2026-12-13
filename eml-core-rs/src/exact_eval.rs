use crate::dag::{DagArena, Node};
pub use crate::eml_enum::Complex;
use std::{collections::HashMap, f64::consts::PI, hash::Hasher};
pub const UNK_K: i8 = 99;
pub const CUT_TOL: f64 = 1e-10;
pub const EXP_LO: f64 = -460.;
pub const EXP_HI: f64 = 700.;
pub const ZERO_TOL: f64 = 1e-10;
pub const MAX_ABS: f64 = 1e10;
#[derive(Clone, Copy, Debug)]
pub struct ExactVal {
    pub re: f64,
    pub im: f64,
    pub k: i8,
    pub bad: bool,
    pub amb: bool,
}
pub fn leaf_exact(re: f64, im: f64) -> ExactVal {
    ExactVal {
        re,
        im,
        k: if im == 0. { 0 } else { UNK_K },
        bad: !re.is_finite() || !im.is_finite(),
        amb: false,
    }
}
pub fn eml_exact_step(a: ExactVal, b: ExactVal) -> ExactVal {
    let r = b.re.hypot(b.im);
    let exp = a.re.exp();
    let (er, ei) = if a.k != UNK_K {
        (if a.k.rem_euclid(2) == 0 { exp } else { -exp }, 0.)
    } else {
        let (s, c) = a.im.sin_cos();
        (exp * c, exp * s)
    };
    let near = b.k != 0 && b.re < 0. && b.im.abs() <= CUT_TOL * r;
    let (gr, gi, kg) = if b.k == 0 {
        let neg = i8::from(b.re < 0.);
        (b.re.abs().ln(), neg as f64 * PI, neg)
    } else {
        (
            r.ln(),
            if near || (b.im == 0. && b.re < 0.) {
                PI
            } else {
                b.im.atan2(b.re)
            },
            UNK_K,
        )
    };
    let k = if a.k != UNK_K && kg != UNK_K {
        -kg
    } else {
        UNK_K
    };
    let re = er - gr;
    let im = if k == UNK_K { ei - gi } else { k as f64 * PI };
    let bad = a.bad
        || b.bad
        || ![a.re, a.im, b.re, b.im, re, im]
            .into_iter()
            .all(f64::is_finite)
        || !(EXP_LO..=EXP_HI).contains(&a.re)
        || r < ZERO_TOL
        || re.hypot(im) > MAX_ABS;
    ExactVal {
        re,
        im,
        k,
        bad,
        amb: a.amb || b.amb || near,
    }
}
pub fn eval_dag_exact(
    a: &DagArena,
    root: u32,
    x: &[Complex],
    y: &[Complex],
    z: Option<&[Complex]>,
) -> Vec<ExactVal> {
    let mut rows: HashMap<u32, Vec<ExactVal>> = HashMap::new();
    for id in a.postorder(root) {
        let row = match a.node(id) {
            Node::Leaf(k) => (0..x.len())
                .map(|i| {
                    let c = match k {
                        0 => Complex(1., 0.),
                        1 => x[i],
                        2 => y[i],
                        3 => z.map_or(Complex(f64::NAN, 0.), |v| v[i]),
                        8 => Complex(0., 1.),
                        _ => Complex(f64::NAN, 0.),
                    };
                    leaf_exact(c.0, c.1)
                })
                .collect(),
            Node::Eml(l, r) => rows[&l]
                .iter()
                .zip(&rows[&r])
                .map(|(&v, &w)| eml_exact_step(v, w))
                .collect(),
        };
        rows.insert(id, row);
    }
    rows.remove(&root).unwrap()
}
const C1: u64 = 0xbf58476d1ce4e5b9;
const C2: u64 = 0x94d049bb133111eb;
const GOLD: u64 = 0x9e3779b97f4a7c15;
fn mix(mut x: u64) -> u64 {
    x = (x ^ (x >> 30)).wrapping_mul(C1);
    x = (x ^ (x >> 27)).wrapping_mul(C2);
    x ^ (x >> 31)
}
fn quant(c: Complex, bits: u32, tiny: f64) -> (i64, i64, i64) {
    let e = c.0.abs().max(c.1.abs()).max(tiny).log2().floor();
    let step = (e - bits as f64).exp2();
    (
        (c.0 / step).round_ties_even() as i64,
        (c.1 / step).round_ties_even() as i64,
        e as i64,
    )
}
pub fn quantized_payload(row: &[Complex], bits: u32, tiny: f64) -> Vec<(i64, i64, i64)> {
    row.iter().map(|&c| quant(c, bits, tiny)).collect()
}
pub fn value_key(row: &[Complex], bits: u32, tiny: f64) -> u64 {
    let mut h = 0x2545f4914f6cdd1d;
    for &c in row {
        let (r, i, e) = quant(c, bits, tiny);
        for (v, s) in [(r, GOLD), (i, C2), (e, C1)] {
            h = mix(h ^ mix((v as u64).wrapping_add(s)))
        }
    }
    h
}
#[derive(Default)]
pub struct IdentityHasher(u64);
impl Hasher for IdentityHasher {
    fn finish(&self) -> u64 {
        self.0
    }
    fn write_u64(&mut self, v: u64) {
        self.0 = v
    }
    fn write(&mut self, b: &[u8]) {
        for &v in b {
            self.0 = mix(self.0 ^ v as u64)
        }
    }
}
#[test]
fn signed_keys() {
    let key = |r, i| value_key(&[Complex(r, i)], 36, 1e-10);
    assert_ne!(key(2., 0.), key(-2., 0.));
    assert_ne!(key(2., 3.), key(-2., -3.));
    assert_ne!(key(2., 3.), key(2., -3.))
}
