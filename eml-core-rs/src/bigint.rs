//! Unsigned integers in normalized little-endian base 2^64.
use std::cmp::Ordering;
#[derive(Clone, Debug, Default, PartialEq, Eq, Hash)]
pub struct BigUint(Vec<u64>);
impl Ord for BigUint {
    fn cmp(&self, b: &Self) -> Ordering {
        self.0
            .len()
            .cmp(&b.0.len())
            .then_with(|| self.0.iter().rev().cmp(b.0.iter().rev()))
    }
}
impl PartialOrd for BigUint {
    fn partial_cmp(&self, b: &Self) -> Option<Ordering> {
        Some(self.cmp(b))
    }
}
impl BigUint {
    fn norm(mut v: Vec<u64>) -> Self {
        while v.last() == Some(&0) {
            v.pop();
        }
        Self(v)
    }
    pub fn zero() -> Self {
        Self(Vec::new())
    }
    pub fn from_u64(n: u64) -> Self {
        Self::norm(vec![n])
    }
    pub fn is_zero(&self) -> bool {
        self.0.is_empty()
    }
    pub fn bit_len(&self) -> usize {
        self.0
            .last()
            .map_or(0, |x| 64 * self.0.len() - x.leading_zeros() as usize)
    }
    pub fn from_le_bytes(b: &[u8]) -> Self {
        Self::norm(
            b.chunks(8)
                .map(|s| {
                    let mut a = [0; 8];
                    a[..s.len()].copy_from_slice(s);
                    u64::from_le_bytes(a)
                })
                .collect(),
        )
    }
    pub fn to_le_bytes(&self) -> Vec<u8> {
        let mut v: Vec<_> = self.0.iter().flat_map(|x| x.to_le_bytes()).collect();
        v.truncate(self.bit_len().div_ceil(8));
        if v.is_empty() {
            v.push(0)
        }
        v
    }
    pub fn to_hex(&self) -> String {
        let mut it = self.0.iter().rev();
        let mut s = format!("{:x}", it.next().unwrap_or(&0));
        use std::fmt::Write;
        for x in it {
            write!(s, "{x:016x}").unwrap()
        }
        s
    }
    pub fn from_hex(s: &str) -> Result<Self, &'static str> {
        let s = s.strip_prefix("0x").unwrap_or(s);
        if s.is_empty() || !s.bytes().all(|c| c.is_ascii_hexdigit()) {
            return Err("invalid hex");
        }
        Ok(Self::norm(
            s.as_bytes()
                .rchunks(16)
                .map(|c| u64::from_str_radix(std::str::from_utf8(c).unwrap(), 16).unwrap())
                .collect(),
        ))
    }
    pub fn from_dec_str(s: &str) -> Result<Self, &'static str> {
        if s.is_empty() || !s.bytes().all(|x| x.is_ascii_digit()) {
            return Err("invalid decimal");
        }
        Ok(s.bytes().fold(Self::zero(), |v, c| {
            v.mul_u64(10).add_u64((c - b'0') as u64)
        }))
    }
    pub fn to_dec_string(&self) -> String {
        let mut n = self.clone();
        let mut chunks = vec![];
        while !n.is_zero() {
            let (q, r) = n.div_rem_u64(10u64.pow(19));
            chunks.push(r);
            n = q
        }
        let mut s = chunks.pop().unwrap_or(0).to_string();
        use std::fmt::Write;
        while let Some(r) = chunks.pop() {
            write!(s, "{r:019}").unwrap()
        }
        s
    }
    pub fn low(&self) -> u64 {
        self.0.first().copied().unwrap_or(0)
    }
    pub fn add(&self, b: &Self) -> Self {
        let mut v = vec![];
        let mut c = 0u128;
        for i in 0..self.0.len().max(b.0.len()) {
            c += *self.0.get(i).unwrap_or(&0) as u128 + *b.0.get(i).unwrap_or(&0) as u128;
            v.push(c as u64);
            c >>= 64
        }
        if c != 0 {
            v.push(1)
        }
        Self(v)
    }
    pub fn add_u64(&self, b: u64) -> Self {
        self.add(&Self::from_u64(b))
    }
    pub fn sub(&self, b: &Self) -> Self {
        assert!(self >= b);
        let mut v = self.0.clone();
        let mut borrow = false;
        for (i, x) in v.iter_mut().enumerate() {
            let (y, c) = x.borrowing_sub(*b.0.get(i).unwrap_or(&0), borrow);
            *x = y;
            borrow = c
        }
        Self::norm(v)
    }
    pub fn mul_u64(&self, b: u64) -> Self {
        let mut c = 0u128;
        let mut v = vec![];
        for &x in &self.0 {
            c += x as u128 * b as u128;
            v.push(c as u64);
            c >>= 64
        }
        v.push(c as u64);
        Self::norm(v)
    }
    pub fn mul(&self, b: &Self) -> Self {
        let n = self.0.len().max(b.0.len());
        let k = n / 2;
        if k >= 28 && self.0.len() > k && b.0.len() > k {
            let split = |v: &Self| (Self::norm(v.0[..k].to_vec()), Self(v.0[k..].to_vec()));
            let (a, c) = split(self);
            let (d, e) = split(b);
            let lo = a.mul(&d);
            let hi = c.mul(&e);
            let mid = a.add(&c).mul(&d.add(&e)).sub(&lo).sub(&hi);
            return hi.shl_bits(128 * k).add(&mid.shl_bits(64 * k)).add(&lo);
        }
        let mut v = vec![0; self.0.len() + b.0.len()];
        for (i, &x) in self.0.iter().enumerate() {
            let mut carry = 0;
            for (j, &y) in b.0.iter().enumerate() {
                let t = x as u128 * y as u128 + v[i + j] as u128 + carry;
                v[i + j] = t as u64;
                carry = t >> 64
            }
            if !b.is_zero() {
                v[i + b.0.len()] = carry as u64
            }
        }
        Self::norm(v)
    }
    pub fn shl_bits(&self, k: usize) -> Self {
        if self.is_zero() {
            return Self::zero();
        }
        let r = k % 64;
        let mut v = vec![0; k / 64];
        let mut c = 0;
        for &x in &self.0 {
            v.push(x << r | c);
            if r != 0 {
                c = x >> (64 - r)
            }
        }
        v.push(c);
        Self::norm(v)
    }
    pub fn shr_bits(&self, k: usize) -> Self {
        let r = k % 64;
        Self::norm(
            (k / 64..self.0.len())
                .map(|i| {
                    (self.0[i] >> r)
                        | if r == 0 {
                            0
                        } else {
                            self.0.get(i + 1).copied().unwrap_or(0) << (64 - r)
                        }
                })
                .collect(),
        )
    }
    pub fn shr1(&self) -> Self {
        self.shr_bits(1)
    }
    pub fn div_rem_u64(&self, d: u64) -> (Self, u64) {
        assert!(d > 0);
        let mut v = self.0.clone();
        let mut r = 0u128;
        for x in v.iter_mut().rev() {
            r = (r << 64) | *x as u128;
            *x = (r / d as u128) as u64;
            r %= d as u128
        }
        (Self::norm(v), r as u64)
    }
    pub fn div_rem(&self, d: &Self) -> (Self, Self) {
        assert!(!d.is_zero());
        if self < d {
            return (Self::zero(), self.clone());
        }
        if d.0.len() == 1 {
            let (q, r) = self.div_rem_u64(d.low());
            return (q, Self::from_u64(r));
        }
        // Normalizing the divisor bounds the overestimate of each quotient limb by two.
        let shift = d.0.last().unwrap().leading_zeros() as usize;
        let v = d.shl_bits(shift);
        let n = v.0.len();
        let mut u = self.shl_bits(shift).0;
        u.push(0);
        let mut q = vec![0; u.len() - n];
        for j in (0..q.len()).rev() {
            let top = ((u[j + n] as u128) << 64) | u[j + n - 1] as u128;
            let mut digit = (top / v.0[n - 1] as u128).min(u64::MAX as u128) as u64;
            let mut carry = 0u128;
            for (i, &x) in v.0.iter().enumerate() {
                let t = x as u128 * digit as u128 + carry;
                let (y, c) = u[j + i].overflowing_sub(t as u64);
                u[j + i] = y;
                carry = (t >> 64) + c as u128
            }
            let (mut high, mut negative) = u[j + n].overflowing_sub(carry as u64);
            while negative {
                digit -= 1;
                let mut c = false;
                for (i, &x) in v.0.iter().enumerate() {
                    (u[j + i], c) = u[j + i].carrying_add(x, c)
                }
                let (h, overflow) = high.overflowing_add(c as u64);
                high = h;
                negative = !overflow
            }
            u[j + n] = high;
            q[j] = digit
        }
        (Self::norm(q), Self::norm(u).shr_bits(shift))
    }
    pub fn isqrt(&self) -> Self {
        let bits = self.bit_len();
        if bits <= 64 {
            return Self::from_u64(self.low().isqrt());
        }
        // A recursively computed high half gives a tight upper bound for Newton iteration.
        let shift = bits / 4;
        let mut x = self.shr_bits(2 * shift).isqrt().add_u64(1).shl_bits(shift);
        loop {
            let y = x.add(&self.div_rem(&x).0).shr1();
            if y >= x {
                return x;
            }
            x = y
        }
    }
}
pub fn pair(a: &BigUint, b: &BigUint) -> BigUint {
    let s = a.add(b);
    s.mul(&s.add_u64(1)).shr1().add(b)
}
pub fn unpair(z: &BigUint) -> (BigUint, BigUint) {
    let w = z
        .shl_bits(3)
        .add_u64(1)
        .isqrt()
        .sub(&BigUint::from_u64(1))
        .shr1();
    let b = z.sub(&w.mul(&w.add_u64(1)).shr1());
    (w.sub(&b), b)
}
#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn roundtrips() {
        for i in 0..10000 {
            let z = BigUint::from_u64(i);
            let (a, b) = unpair(&z);
            assert_eq!(pair(&a, &b), z)
        }
        let a = BigUint::from_le_bytes(&[0xab; 12500]);
        let b = a.add_u64(12345);
        assert_eq!(unpair(&pair(&a, &b)), (a, b));
    }
}
#[test]
fn arithmetic_invariants() {
    let mut state = 17u64;
    let mut sample = |n| {
        BigUint::norm(
            (0..n)
                .map(|_| {
                    state = state.wrapping_mul(6364136223846793005).wrapping_add(1);
                    state
                })
                .collect(),
        )
    };
    for i in 1..80 {
        let n = sample(i);
        let divisor = sample(i / 2 + 1);
        let (q, r) = n.div_rem(&divisor);
        assert!(r < divisor);
        assert_eq!(q.mul(&divisor).add(&r), n);
        let root = n.isqrt();
        assert!(root.mul(&root) <= n);
        let next = root.add_u64(1);
        assert!(next.mul(&next) > n);
        assert_eq!(BigUint::from_hex(&n.to_hex()), Ok(n.clone()));
        assert_eq!(BigUint::from_dec_str(&n.to_dec_string()), Ok(n.clone()));
        assert_eq!(BigUint::from_le_bytes(&n.to_le_bytes()), n);
    }
}
