//! Branch-exact probe values: port of `eml.lawlib.step` and
//! `eml.exact_eval.eml_exact` (primary branch only, as `step` uses).

pub const UNK: i8 = 99;
const CUT_TOL: f64 = 1e-10;
const MAX_ABS: f64 = 1e10;
const ZERO: f64 = 1e-10;
const EXP_LO: f64 = -460.0;
const EXP_HI: f64 = 700.0;
const REL: f64 = 1e-8;
const MIN_EVAL: usize = 3;

/// Value at one probe: complex number, exact phase `k` (`Im = k*pi`), flags.
#[derive(Clone, Copy, Debug)]
pub struct Pt {
    pub re: f64,
    pub im: f64,
    pub k: i8,
    pub bad: bool,
    pub amb: bool,
}

impl Pt {
    pub fn leaf(re: f64, im: f64) -> Pt {
        Pt { re, im, k: if im == 0.0 { 0 } else { UNK }, bad: false, amb: false }
    }
    pub fn good(&self) -> bool {
        !(self.bad || self.amb)
    }
}

pub type Val = Box<[Pt]>;

fn step1(a: &Pt, b: &Pt) -> Pt {
    let mut bad = a.bad || b.bad || a.re < EXP_LO || a.re > EXP_HI || b.re.hypot(b.im) < ZERO;
    // exp(a), exactly real when Im(a) = k*pi is known
    let real = a.k != UNK;
    let m = a.re.exp();
    let (er, ei) = if real {
        (if a.k % 2 == 0 { m } else { -m }, 0.0)
    } else {
        let (s, c) = a.im.sin_cos();
        (m * c, m * s)
    };
    // Log(b)
    let pi = std::f64::consts::PI;
    let neg = b.re < 0.0;
    let mut kg = UNK;
    let mut amb = false;
    let (lr, li) = if b.k == 0 {
        kg = neg as i8;
        (b.re.abs().ln(), if neg { pi } else { 0.0 })
    } else {
        let abs = b.re.hypot(b.im);
        amb = b.k == UNK && neg && b.im.abs() <= CUT_TOL * abs;
        (abs.ln(), if amb { pi } else { b.im.atan2(b.re) })
    };
    let (re, mut im, mut k) = (er - lr, ei - li, UNK);
    if real && kg != UNK {
        k = -kg;
        im = pi * k as f64;
    }
    // NaN fails `<=`, so non-finite values are flagged here too
    bad |= !(re.is_finite() && im.is_finite()) || re.hypot(im) > MAX_ABS;
    Pt { re, im, k, bad, amb: a.amb || b.amb || amb }
}

pub fn step(a: &[Pt], b: &[Pt]) -> Val {
    a.iter().zip(b).map(|(p, q)| step1(p, q)).collect()
}

/// `ruler._close`: agree at every probe where both are evaluable, with at
/// least `MIN_EVAL` and half of the probes evaluable.
pub fn close(u: &[Pt], w: &[Pt]) -> bool {
    let mut n = 0;
    let mut ok = true;
    for (a, b) in u.iter().zip(w) {
        if a.good() && b.good() {
            n += 1;
            ok &= (a.re - b.re).hypot(a.im - b.im) <= REL * (1.0 + b.re.hypot(b.im));
        }
    }
    n >= MIN_EVAL.max((u.len() + 1) / 2) && ok
}
