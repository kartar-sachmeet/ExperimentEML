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
    use eml_core::{cards::*, dag::DagArena, godel::*};
    let mut arena = DagArena::new();
    for (name, root) in [
        ("i", arena.i_compact_tree()),
        ("pi", arena.pi_compact_tree()),
    ] {
        for (codec, encode) in [
            ("DAG", dag_godel_encode as fn(&mut DagArena, u32) -> _),
            ("tree", tree_godel_encode),
        ] {
            let start = Instant::now();
            let id = encode(&mut arena, root).unwrap();
            println!(
                "{name} {codec}: {} bits in {:?}",
                id.bit_len(),
                start.elapsed()
            );
        }
    }
    let start = Instant::now();
    let deck = GodelCardDeck::build(
        &[0, 1],
        5,
        &f[..8],
        &f[8..16],
        None,
        36,
        1e-10,
        CanonicalMode::DagCanonical,
    )
    .unwrap();
    println!(
        "{} candidates, {} cards in {:?}",
        deck.candidates,
        deck.cards.len(),
        start.elapsed()
    );
    let inputs: Vec<_> = (0..16).map(|m| (m, [255, 8, (m % 7 + 1) as u8])).collect();
    let trees: Vec<_> = inputs.iter().map(|(m, t)| (*m, t.as_slice())).collect();
    let start = Instant::now();
    let report = eml_core::commonalities::mine(16, &trees, 16).unwrap();
    println!(
        "16-model miner: {} unique nodes in {:?}",
        report.joint_dag_size,
        start.elapsed()
    );
    bench_gpu();
    bench_rollout();
}

fn bench_gpu() {
    use eml_core::dag::DagArena;
    use eml_core::gpu::{self, Backend, WavefrontDag};
    println!("GPU discovery {}", gpu::info_json());
    let mut arena = DagArena::new();
    let pi = arena.pi_compact_tree();
    let x = arena.leaf(1);
    let y = arena.leaf(2);
    let one = arena.leaf(0);
    let ratio = arena.div_tree(x, y);
    let e = arena.eml(ratio, one);
    let boltzmann = arena.div_tree(one, e);
    let trees = [
        vec![8],
        arena.serialize_tree(pi),
        arena.serialize_tree(boltzmann),
    ];
    let dag = WavefrontDag::new(&trees.iter().map(Vec::as_slice).collect::<Vec<_>>()).unwrap();
    let probes: Vec<_> = (0..1_000_000)
        .map(|i| Complex((i % 3001) as f64 / 3001. + 0.1, (i % 1024) as f64 / 8192.))
        .collect();
    for (id, name) in [(2, "Vulkan"), (1, "CUDA"), (3, "CPU SoA")] {
        let Ok(backend) = Backend::select(id) else {
            continue;
        };
        let mut latencies = Vec::new();
        for _ in 0..33 {
            let start = Instant::now();
            std::hint::black_box(gpu::keys(&probes[..1], 1, 40, 1e-12, backend).unwrap());
            latencies.push(start.elapsed());
        }
        latencies.sort();
        println!("{name} warm one-row dispatch median {:?}", latencies[16]);
        let start = Instant::now();
        std::hint::black_box(gpu::keys(&probes, 1, 40, 1e-12, backend).unwrap());
        println!("{name} 1,000,000 keys {:?}", start.elapsed());
        let start = Instant::now();
        std::hint::black_box(
            gpu::eval_dag_batch(&dag, &probes[..65536], &probes[100..65636], None, backend)
                .unwrap(),
        );
        println!("{name} 65,536 probes x 3 DAG outputs {:?}", start.elapsed());
        let start = Instant::now();
        std::hint::black_box(
            gpu::join_frontier(&probes[..4096], &probes[100..4196], 8, 40, 1e-12, backend).unwrap(),
        );
        println!("{name} 512 x 512 x 8 frontier {:?}", start.elapsed());
    }
}

fn bench_rollout() {
    use eml_core::{
        dagn::WavefrontPlanN,
        gpu::{run_dagn, Backend, ForStep},
    };
    // Four independent quarter-turn phase-space oscillators: (q,p) -> (p,-q).
    let mut arena = eml_core::dag::DagArena::new();
    let one = arena.leaf(0);
    let x = arena.leaf(1);
    let exp = arena.eml(x, one);
    let neg = arena.neg_log_tree(exp);
    let template = arena.serialize_tree(neg);
    let var = |i: u8| if i < 3 { vec![i + 1] } else { vec![254, i] };
    let mut roots = vec![];
    for q in [0, 2, 4, 6] {
        roots.push(var(q + 1));
        roots.push(
            template
                .iter()
                .flat_map(|&t| if t == 1 { var(q) } else { vec![t] })
                .collect(),
        );
    }
    let plan =
        WavefrontPlanN::new(&roots.iter().map(Vec::as_slice).collect::<Vec<_>>(), 8).unwrap();
    let initial: Vec<_> = (0..8192)
        .map(|i| Complex(0.1 + (i % 59) as f64 / 100., 0.))
        .collect();
    let run = ForStep {
        states: &initial,
        params: &[],
        batch: 1024,
        n_state: 8,
        steps: 200,
        stride: 200,
    };
    for (name, id) in [("Vulkan", 2), ("CUDA", 1), ("CpuSoa", 3)] {
        let Ok(b) = Backend::select(id) else { continue };
        let start = Instant::now();
        let out = run_dagn(&plan, &run, true, b).unwrap();
        let error = out[8192..]
            .iter()
            .zip(&initial)
            .map(|(a, b)| (a.0 - b.0).hypot(a.1 - b.1))
            .fold(0., f64::max);
        println!("{name} 200 steps x 1024 trajectories x 8 variables in {:?}, max period-return error {error:e}",start.elapsed());
        assert!(error < 1e-11);
    }
}
