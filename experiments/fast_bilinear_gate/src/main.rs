#[allow(dead_code)]
#[path = "../../../EML-based Products/eml-fast-bilinear/zk/arkworks/eml_fast_bilinear.rs"]
mod catalog;
use ark_bn254::{Bn254, Fr};
use ark_groth16::{prepare_verifying_key, Groth16};
use ark_r1cs_std::{fields::fp::FpVar, prelude::*};
use ark_relations::r1cs::{
    ConstraintSynthesizer, ConstraintSystem, ConstraintSystemRef, SynthesisError,
};
use sha2::{Digest, Sha256};
use std::time::Instant;

type V = FpVar<Fr>;
type G = Groth16<Bn254>;
fn reference(a: &[V; 4], b: &[V; 4]) -> [V; 4] {
    [
        &a[0] * &b[0] - &a[1] * &b[1] - &a[2] * &b[2] - &a[3] * &b[3],
        &a[0] * &b[1] + &a[1] * &b[0] + &a[2] * &b[3] - &a[3] * &b[2],
        &a[0] * &b[2] - &a[1] * &b[3] + &a[2] * &b[0] + &a[3] * &b[1],
        &a[0] * &b[3] + &a[1] * &b[2] - &a[2] * &b[1] + &a[3] * &b[0],
    ]
}
#[derive(Clone, Copy)]
struct Batch(bool);
impl ConstraintSynthesizer<Fr> for Batch {
    fn generate_constraints(self, cs: ConstraintSystemRef<Fr>) -> Result<(), SynthesisError> {
        for j in 0..32 {
            let inputs: [V; 8] = std::array::from_fn(|i| {
                let x = ((8 * j + i + 19) * 7919) % 65536;
                let bits: Vec<_> = (0..16)
                    .map(|k| Boolean::new_witness(cs.clone(), || Ok((x >> k) & 1 == 1)).unwrap())
                    .collect();
                Boolean::le_bits_to_fp(&bits).unwrap() - Fr::from(32768u64)
            });
            let a = inputs[..4].try_into().unwrap();
            let b = inputs[4..].try_into().unwrap();
            let out = if self.0 {
                catalog::quat_8mult(a, b)
            } else {
                reference(a, b)
            };
            for v in out {
                v.enforce_equal(&V::new_input(cs.clone(), || v.value())?)?;
            }
        }
        Ok(())
    }
}
fn main() {
    let mut rng = ark_std::test_rng();
    let keys = [false, true]
        .map(|f| G::generate_random_parameters_with_reduction(Batch(f), &mut rng).unwrap());
    let mut baseline = vec![];
    for i in 0..10 {
        for n in [i % 2, 1 - i % 2] {
            println!("ROUND {i} {n}");
            let c = Batch(n == 1);
            let start = Instant::now();
            let cs = ConstraintSystem::new_ref();
            c.generate_constraints(cs.clone()).unwrap();
            cs.finalize();
            let witness = start.elapsed().as_nanos();
            assert!(cs.is_satisfied().unwrap());
            let checked = start.elapsed().as_nanos();
            let public = cs.borrow().unwrap().instance_assignment[1..].to_vec();
            if baseline.is_empty() {
                baseline = public.clone();
            }
            assert_eq!(baseline, public);
            let start = Instant::now();
            let proof = G::create_random_proof_with_reduction(c, &keys[n], &mut rng).unwrap();
            let prove = start.elapsed().as_nanos();
            assert!(G::verify_proof(&prepare_verifying_key(&keys[n].vk), &proof, &public).unwrap());
            let start = Instant::now();
            std::hint::black_box(Sha256::digest(
                public
                    .iter()
                    .flat_map(|x| x.0 .0.iter().flat_map(|v| v.to_le_bytes()))
                    .collect::<Vec<_>>(),
            ));
            println!(
                "DATA {} {} {} {} {}",
                cs.num_constraints(),
                witness,
                checked - witness,
                prove,
                start.elapsed().as_nanos()
            );
        }
    }
}
