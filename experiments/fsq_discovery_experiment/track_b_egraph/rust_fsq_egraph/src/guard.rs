//! Abstract stratum guard: port of `ruler.Abs`, `abstract_eml`,
//! `proves_joint` and `proves_lean_region`.

pub const GENERIC: usize = 0;
pub const STRIP: usize = 1;
pub const RIGHT_HALF: usize = 2;
pub const POS: usize = 3;
pub const NEG: usize = 4;
pub const IMAG: usize = 5;
pub const N_STRATA: usize = 6;
pub const ALL: u8 = 0b11_1111;
const INF: f64 = f64::INFINITY;

pub fn has(mask: u8, s: usize) -> bool {
    mask >> s & 1 == 1
}

#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Abs {
    pub real: bool,
    pub lo: f64,
    pub hi: f64,
    pub lo_open: bool,
    pub hi_open: bool,
    pub imag: bool,
    pub strip: bool,
    pub rhalf: bool,
    pub nnr: bool,
    pub npr: bool,
    pub nim: bool,
}

pub const TOP: Abs = Abs {
    real: false,
    lo: -INF,
    hi: INF,
    lo_open: true,
    hi_open: true,
    imag: false,
    strip: false,
    rhalf: false,
    nnr: false,
    npr: false,
    nim: false,
};

impl Abs {
    pub fn positive(&self) -> bool {
        self.real && (self.lo > 0.0 || (self.lo == 0.0 && self.lo_open))
    }
    pub fn negative(&self) -> bool {
        self.real && (self.hi < 0.0 || (self.hi == 0.0 && self.hi_open))
    }
}

fn norm(a: Abs) -> Abs {
    let nnr = a.nnr || a.imag || a.rhalf || (a.real && a.lo >= 0.0);
    let npr = a.npr || a.imag || (a.real && a.hi <= 0.0);
    let nim = a.nim || a.rhalf || a.real;
    if !a.real {
        return Abs {
            real: false,
            lo: -INF,
            hi: INF,
            lo_open: true,
            hi_open: true,
            nnr,
            npr,
            nim,
            ..a
        };
    }
    Abs {
        strip: true,
        rhalf: a.rhalf || a.positive(),
        nnr,
        npr,
        nim,
        ..a
    }
}

fn real(lo: f64, hi: f64, lo_open: bool, hi_open: bool) -> Abs {
    norm(Abs {
        real: true,
        lo,
        hi,
        lo_open,
        hi_open,
        ..TOP
    })
}

pub fn meet(a: &Abs, b: &Abs) -> Abs {
    let flags = Abs {
        imag: a.imag || b.imag,
        strip: a.strip || b.strip,
        rhalf: a.rhalf || b.rhalf,
        nnr: a.nnr || b.nnr,
        npr: a.npr || b.npr,
        nim: a.nim || b.nim,
        ..TOP
    };
    if a.real && b.real {
        let (lo, lo_open) = if a.lo == b.lo {
            (a.lo, a.lo_open || b.lo_open)
        } else {
            let q = if a.lo > b.lo { a } else { b };
            (q.lo, q.lo_open)
        };
        let (hi, hi_open) = if a.hi == b.hi {
            (a.hi, a.hi_open || b.hi_open)
        } else {
            let q = if a.hi < b.hi { a } else { b };
            (q.hi, q.hi_open)
        };
        return norm(Abs {
            real: true,
            lo,
            hi,
            lo_open,
            hi_open,
            ..flags
        });
    }
    let q = if a.real {
        a
    } else if b.real {
        b
    } else {
        return flags;
    };
    norm(Abs {
        real: true,
        lo: q.lo,
        hi: q.hi,
        lo_open: q.lo_open,
        hi_open: q.hi_open,
        ..flags
    })
}

/// `abstract_leaf(sym, (stratum,), context)`; `sym` 0 is the constant 1.
pub fn leaf(sym: u32, stratum: usize, context: u8) -> Abs {
    if sym == 0 {
        return real(1.0, 1.0, false, false);
    }
    if sym == 8 {
        return norm(Abs {
            imag: true,
            strip: true,
            ..TOP
        });
    }
    let mut a = match stratum {
        GENERIC => TOP,
        STRIP => Abs { strip: true, ..TOP },
        RIGHT_HALF => norm(Abs { rhalf: true, ..TOP }),
        POS => real(0.0, INF, true, true),
        NEG => real(-INF, 0.0, true, true),
        _ => norm(Abs { imag: true, ..TOP }),
    };
    if stratum <= RIGHT_HALF {
        for (line, flag) in [
            (POS, Abs { npr: true, ..TOP }),
            (NEG, Abs { nnr: true, ..TOP }),
            (IMAG, Abs { nim: true, ..TOP }),
        ] {
            if !has(context, line) {
                a = norm(meet(&a, &flag));
            }
        }
    }
    a
}

fn out(v: f64, up: bool) -> f64 {
    if !v.is_finite() {
        return v;
    }
    let d = 1e-9 * (1.0 + v.abs());
    if up {
        v + d
    } else {
        v - d
    }
}

pub fn eml(a: &Abs, b: &Abs) -> Abs {
    if !(a.real && b.positive()) {
        if b.real && b.lo == 1.0 && b.hi == 1.0 && a.strip {
            return norm(Abs { nnr: true, ..TOP });
        }
        if a.real && b.nnr {
            return Abs { strip: true, ..TOP };
        }
        return TOP;
    }
    let lb_lo = if b.lo <= 0.0 { -INF } else { b.lo.ln() };
    let mut lo = a.lo.exp() - b.hi.ln();
    let mut hi = a.hi.exp() - lb_lo;
    if lo.is_nan() || hi.is_nan() || lo == INF || hi == -INF {
        return TOP;
    }
    let lo_open = if (a.lo == -INF || a.lo == 0.0) && (b.hi == 1.0 || b.hi == INF) {
        a.lo_open || b.hi_open || a.lo == -INF || b.hi == INF
    } else {
        lo = out(lo, false);
        false
    };
    let hi_open = if (a.hi == 0.0 || a.hi == INF) && (b.lo == 0.0 || b.lo == 1.0) {
        a.hi_open || b.lo_open || a.hi == INF || b.lo == 0.0
    } else {
        hi = out(hi, true);
        false
    };
    real(lo, hi, lo_open, hi_open)
}

fn avoids(a: &Abs, s: usize) -> bool {
    match s {
        POS => a.npr,
        NEG => a.nnr,
        IMAG => a.nim,
        RIGHT_HALF => a.npr && (a.imag || (a.real && a.hi <= 0.0)),
        _ => false,
    }
}

fn member(a: &Abs, s: usize, scope: u8) -> bool {
    let inside = match s {
        POS => return a.positive(),
        NEG => return a.negative(),
        IMAG => return a.imag,
        STRIP => a.strip,
        _ => a.rhalf,
    };
    inside
        && [POS, NEG, IMAG]
            .iter()
            .all(|&l| has(scope, l) || avoids(a, l))
}

pub fn proves_joint(abss: &[Abs], scope: u8) -> bool {
    if scope == ALL {
        return true;
    }
    if has(scope, GENERIC) {
        return abss
            .iter()
            .all(|a| (0..N_STRATA).all(|s| has(scope, s) || avoids(a, s)));
    }
    (0..N_STRATA).any(|s| has(scope, s) && abss.iter().all(|a| member(a, s, scope)))
}

/// Conditions of a Lean guard region (`ruler._LEAN_COND`).
pub fn lean_cond(a: &Abs, cond: &str) -> bool {
    match cond {
        "real" => a.real,
        "rhalf" => a.rhalf,
        "lhalf" => a.negative(),
        "strip" => a.strip,
        "offpos" => a.imag || a.negative(),
        "offneg" => a.imag || a.positive() || a.rhalf,
        "reNZ" => a.positive() || a.negative() || a.rhalf,
        "imNZ" | "re0" => a.imag,
        _ => panic!("unknown Lean condition {cond}"),
    }
}
