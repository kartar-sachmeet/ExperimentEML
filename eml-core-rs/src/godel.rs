use crate::{
    bigint::{pair, unpair, BigUint},
    dag::{CanonicalDag, DagArena, Node},
};
pub fn tree_godel_encode(a: &mut DagArena, root: u32) -> Result<BigUint, &'static str> {
    let root = a.expand_macros(root);
    let d = a.canonical_dag(root);
    let mut regs: Vec<_> = (0..8)
        .map(|k| (BigUint::zero(), BigUint::from_u64(k), 1usize))
        .collect();
    for (l, r) in d.steps {
        let (sl, vl, nl) = &regs[l as usize];
        let (sr, vr, nr) = &regs[r as usize];
        let v = if vl.is_zero() {
            vr.clone()
        } else {
            vl.shl_bits(nr.checked_mul(3).ok_or("label length overflow")?)
                .add(vr)
        };
        regs.push((pair(sl, sr).add_u64(1), v, nl.saturating_add(*nr)))
    }
    let (s, v, _) = &regs[d.root_reg as usize];
    Ok(pair(v, s))
}
pub fn tree_godel_decode(a: &mut DagArena, n: &BigUint) -> Result<u32, &'static str> {
    let (mut labels, shape) = unpair(n);
    fn build(a: &mut DagArena, s: BigUint, v: &mut BigUint) -> u32 {
        if s.is_zero() {
            let k = v.low() & 7;
            *v = v.shr_bits(3);
            return a.leaf(k as u8);
        }
        let (l, r) = unpair(&s.sub(&BigUint::from_u64(1)));
        let right = build(a, r, v);
        let left = build(a, l, v);
        a.eml(left, right)
    }
    let root = build(a, shape, &mut labels);
    if labels.is_zero() {
        Ok(root)
    } else {
        Err("labels exceed leaf count")
    }
}
pub fn dag_godel_encode(a: &mut DagArena, root: u32) -> Result<BigUint, &'static str> {
    let root = a.expand_macros(root);
    if let Node::Leaf(k) = a.node(root) {
        return Ok(BigUint::from_u64(k as u64));
    }
    let mut offset = BigUint::from_u64(8);
    let mut block = BigUint::from_u64(1);
    let mut code = BigUint::zero();
    for (k, (l, r)) in a.canonical_dag(root).steps.into_iter().enumerate() {
        let base = 8 + k as u64;
        if k > 0 {
            offset = offset.add(&block)
        }
        block = block.mul_u64(base * base);
        code = code
            .mul_u64(base * base)
            .add_u64(l as u64 * base + r as u64)
    }
    Ok(offset.add(&code))
}
pub fn dag_godel_decode(a: &mut DagArena, n: &BigUint) -> Result<u32, &'static str> {
    let eight = BigUint::from_u64(8);
    if n < &eight {
        return Ok(a.leaf(n.low() as u8));
    }
    let mut rem = n.sub(&eight);
    let mut base = 8u64;
    let mut block = BigUint::from_u64(64);
    while rem >= block {
        rem = rem.sub(&block);
        base += 1;
        block = block.mul_u64(base.checked_mul(base).ok_or("register overflow")?)
    }
    let root_reg = base as u32;
    let mut steps = vec![];
    for b in (8..=base).rev() {
        let (q, p) = rem.div_rem_u64(b * b);
        steps.push(((p / b) as u32, (p % b) as u32));
        rem = q
    }
    steps.reverse();
    a.rebuild(&CanonicalDag { root_reg, steps })
}
#[cfg(test)]
mod tests {
    use super::*;
    use crate::exact_eval::*;
    #[test]
    fn gadgets() {
        let mut a = DagArena::new();
        let i = a.i_compact_tree();
        let pi = a.pi_compact_tree();
        let neg = a.neg_pi_i_tree();
        let ni = a.neg_i_tree();
        assert_eq!(a.metadata(ni).tree_internals, 29);
        assert_eq!(a.metadata(neg).tree_internals, 11);
        for (id, count, re, im) in [
            (i, 33, 0., 1.),
            (pi, 48, std::f64::consts::PI, 0.),
            (neg, 11, 0., -std::f64::consts::PI),
        ] {
            assert_eq!(a.metadata(id).tree_internals, count);
            let p = [Complex(0., 0.)];
            let v = eval_dag_exact(&a, id, &p, &p, None)[0];
            assert!(
                !v.amb && !v.bad && (v.re - re).abs() < 1e-12 && (v.im - im).abs() < 1e-12,
                "{v:?}"
            );
            if id == neg {
                assert_eq!(v.k, -1)
            }
            let t = tree_godel_encode(&mut a, id).unwrap();
            let d = dag_godel_encode(&mut a, id).unwrap();
            if id == i {
                assert_eq!(a.dag_size(id), 24);
                assert_eq!(t.bit_len(), 79400);
                assert_eq!(d.bit_len(), 193)
            }
            if id == pi {
                assert_eq!(a.dag_size(id), 28);
                assert_eq!(d.bit_len(), 233);
                assert_eq!(t.bit_len(), 1270375)
            }
            assert_eq!(tree_godel_decode(&mut a, &t), Ok(id));
            assert_eq!(dag_godel_decode(&mut a, &d), Ok(id));
            let bytes = a.serialize_dag(id);
            assert_eq!(a.deserialize_dag(&bytes), Ok(id))
        }
    }
    #[test]
    fn small() {
        let mut a = DagArena::new();
        for (b, n) in [
            (&[0][..], 0),
            (&[1], 1),
            (&[7], 28),
            (&[255, 0, 0], 2),
            (&[255, 1, 0], 46),
        ] {
            let id = a.deserialize_tree(b).unwrap();
            assert_eq!(tree_godel_encode(&mut a, id).unwrap(), BigUint::from_u64(n))
        }
        let mut pool: Vec<_> = (0..9).map(|k| a.leaf(k)).collect();
        let mut state = 37usize;
        for _ in 0..300 {
            let mut pick = || {
                state = state.wrapping_mul(1664525).wrapping_add(1013904223);
                pool[state % pool.len()]
            };
            let id = a.eml(pick(), pick());
            pool.push(id);
            let d = dag_godel_encode(&mut a, id).unwrap();
            assert_eq!(dag_godel_decode(&mut a, &d), Ok(a.expand_macros(id)))
        }
    }
}
