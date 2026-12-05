use eml_core::{
    alpha_vm::eml_eval_alpha_batch,
    eml_enum::{join, Complex, Key},
    flip_graph::search,
};
use std::time::Instant;
fn main() {
    let f: Vec<_> = (0..512).map(|i| Complex(i as f64 / 512., 0.3)).collect();
    let mut keys = vec![Key::default(); 512 * 512];
    let start = Instant::now();
    let count = join(&f, &f, &mut keys, 8);
    println!(
        "{} unique, {:.3} trees/s",
        count,
        keys.len() as f64 / start.elapsed().as_secs_f64()
    );
    for sym in [true, false] {
        let start = Instant::now();
        let (r, a, m, _) = search(sym, 1000000, 8);
        println!(
            "symmetric={sym} rank={r} additions={a} flips={m} {:.3} proposals/s",
            1e6 / start.elapsed().as_secs_f64()
        );
    }
    let mut codes = vec![255; 15 * 1024];
    for row in codes.chunks_mut(15) {
        row[..3].copy_from_slice(&[0, 1, 9]);
    }
    let x = vec![0.5; 7 * 4096];
    let y = vec![0.001; 4096];
    let c = vec![0.0001; 4096];
    let mut out = vec![[0.; 2]; 1024];
    let start = Instant::now();
    assert_eq!(
        unsafe {
            eml_eval_alpha_batch(
                codes.as_ptr(),
                1024,
                x.as_ptr(),
                y.as_ptr(),
                c.as_ptr(),
                c[4095],
                4096,
                8,
                out.as_mut_ptr(),
            )
        },
        0
    );
    println!(
        "{:.3} bar-evals/s",
        4194304. / start.elapsed().as_secs_f64()
    );
}
