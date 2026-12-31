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
    pub stair: bool,
    pub sheet: bool,
    pub lr: f64,
    pub li: f64,
}

impl Pt {
    pub fn leaf(re: f64, im: f64) -> Pt {
        Pt {
            re,
            im,
            k: if im == 0.0 { 0 } else { UNK },
            bad: false,
            amb: false,
            stair: false,
            sheet: false,
            lr: 0.,
            li: 0.,
        }
    }
    pub fn good(&self) -> bool {
        !(self.bad || self.amb)
    }
}

pub type Val = Box<[Pt]>;

fn step1(a: &Pt, b: &Pt) -> Pt {
    if a.stair {
        return staircase(a, b);
    }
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
    Pt {
        re,
        im,
        k,
        bad,
        amb: a.amb || b.amb || amb,
        stair: false,
        sheet: false,
        lr: 0.,
        li: 0.,
    }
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

// Tree.evalR: retain the lifted logarithm, including whole turns. A flat
// zero has a projection but cannot be consumed by a logarithm.
impl Pt {
    fn flat_zero(&self) -> bool {
        !self.sheet && self.re.hypot(self.im) <= 1e-12
    }
    pub fn lifted(x: f64, y: f64, sheet: bool) -> Self {
        let (re, im, lr, li) = if sheet {
            let (s, c) = y.sin_cos();
            (x.exp() * c, x.exp() * s, x, y)
        } else {
            (
                x,
                y,
                x.hypot(y).ln(),
                if y == 0. && x < 0. {
                    std::f64::consts::PI
                } else {
                    y.atan2(x)
                },
            )
        };
        Self {
            stair: true,
            sheet,
            lr,
            li,
            bad: !(re.hypot(im) <= MAX_ABS),
            ..Self::leaf(re, im)
        }
    }
}
fn staircase(a: &Pt, b: &Pt) -> Pt {
    if a.bad || b.bad || b.flat_zero() {
        return Pt { bad: true, ..*a };
    }
    if b.sheet && b.lr == 0. && b.li == 0. {
        return Pt::lifted(a.re, a.im, true);
    }
    let (s, c) = a.im.sin_cos();
    Pt::lifted(a.re.exp() * c - b.lr, a.re.exp() * s - b.li, false)
}

pub fn full_close(a: &[Pt], b: &[Pt]) -> bool {
    if !close(a, b) {
        return false;
    }
    a.iter().zip(b).all(|(p, q)| {
        if !p.stair || !p.good() || !q.good() {
            return true;
        }
        if p.flat_zero() || q.flat_zero() {
            return p.flat_zero() && q.flat_zero();
        }
        (p.lr - q.lr).hypot(p.li - q.li) <= REL * (1. + q.lr.hypot(q.li))
    })
}

// At a pole require exact zeros on both sides for a direct rewrite. In rebuild
// identical parents may have two equally undefined logs (flat zeros).
pub fn rewrite_close(a: &[Pt], b: &[Pt]) -> bool {
    full_close(a, b)
        && a.iter().zip(b).all(|(p, q)| {
            !p.stair
                || !p.good()
                || !q.good()
                || (!p.flat_zero() && !q.flat_zero())
                || (p.lr == f64::NEG_INFINITY && q.lr == f64::NEG_INFINITY)
        })
}
