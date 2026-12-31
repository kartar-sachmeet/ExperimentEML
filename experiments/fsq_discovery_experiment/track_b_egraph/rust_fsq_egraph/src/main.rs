//! CLI: `eml_egraph <jobs.txt> <mode> [--threads N] [--scale F] [--only i,j,..] ...`
//!
//! Modes (each mirrors a function of `eml/ruler.py`):
//!   loo       every rule against all the others          (`minimise` pre-pass)
//!   below     every rule against rules of smaller size   (`derivable_all`, `below`)
//!   minimise  loo, then drop derivable rules one by one, largest first
//!   select    Ruler selection over the rules as identities, sorted by size
//! Output: one JSON object on stdout.

mod egraph;
mod guard;
mod value;

use egraph::{Budget, EGraph, Lean, Patterns, Rule, Stats, Tree};
use std::collections::BTreeMap;
use std::fmt::Write;
use std::sync::atomic::{AtomicUsize, Ordering};
use std::sync::Mutex;
use std::time::Instant;
use value::Pt;

struct Input {
    /// x, y, z probes, `per` per stratum, strata in order.
    pts: [Vec<Pt>; 3],
    per: usize,
    rules: Vec<Rule>,
    pats: Patterns,
}

fn hex(s: &str) -> f64 {
    f64::from_bits(u64::from_str_radix(s, 16).expect("hex f64"))
}

fn load(path: &str) -> Input {
    let text = std::fs::read_to_string(path).unwrap_or_else(|e| panic!("{path}: {e}"));
    let mut inp = Input {
        pts: Default::default(),
        per: 0,
        rules: vec![],
        pats: Patterns::default(),
    };
    for line in text.lines() {
        let f: Vec<&str> = line.split('\t').collect();
        match f[0] {
            "per" => inp.per = f[1].parse().unwrap(),
            "lift" => {
                for v in 0..3 {
                    inp.pts[v].push(Pt::lifted(
                        hex(f[1 + 3 * v]),
                        hex(f[2 + 3 * v]),
                        f[3 + 3 * v] == "S",
                    ));
                }
            }
            "pt" => {
                for v in 0..3 {
                    inp.pts[v].push(Pt::leaf(hex(f[1 + 2 * v]), hex(f[2 + 2 * v])));
                }
            }
            "rule" => {
                let mut r = Rule {
                    name: f[1].into(),
                    size: f[2].parse().unwrap(),
                    lhs: Tree::parse(f[3]),
                    rhs: Tree::parse(f[4]),
                    profile: f[5].parse().unwrap(),
                    scope: f[6].parse().unwrap(),
                    projected: f[7].contains('p'),
                    flat_sites: f.get(10).map_or(vec![], |s| {
                        s.split(',')
                            .filter(|x| !x.is_empty())
                            .map(Tree::parse)
                            .collect()
                    }),
                    free: f[7].contains('f'),
                    unwinding: f[7].contains('u'),
                    sound: f[7].contains('s'),
                    lean: None,
                    dirs: vec![],
                };
                for d in f[8].split(',').filter(|d| !d.is_empty()) {
                    let (a, b) = d.split_once('>').unwrap();
                    r.dirs
                        .push((inp.pats.intern(&Tree::parse(a)), Tree::parse(b)));
                }
                if f[9] != "-" {
                    let mut l = Lean {
                        regions: vec![],
                        joint: vec![],
                    };
                    for item in f[9].split(';').filter(|x| !x.is_empty()) {
                        if let Some(g) = item.strip_prefix('j') {
                            l.joint
                                .push(g.chars().map(|c| c.to_digit(10).unwrap()).collect());
                        } else {
                            let (v, c) = item.split_once(':').unwrap();
                            l.regions.push((
                                v.parse().unwrap(),
                                c.split('+').map(String::from).collect(),
                            ));
                        }
                    }
                    r.lean = Some(l);
                }
                inp.rules.push(r);
            }
            other => panic!("unknown record {other:?}"),
        }
    }
    if !inp.pts[0][0].stair {
        assert_eq!(inp.pts[0].len(), inp.per * guard::N_STRATA);
    }
    inp
}

struct Outcome {
    ok: bool,
    full: bool,
    st: Stats,
    enodes: usize,
    classes: usize,
    unsound_merges: usize,
    secs: f64,
}

impl Input {
    fn context_points(&self, ctx: u8) -> [Vec<Pt>; 3] {
        if self.pts[0][0].stair {
            return self.pts.clone();
        }
        [0, 1, 2].map(|v| {
            (0..guard::N_STRATA)
                .filter(|&s| guard::has(ctx, s))
                .flat_map(|s| {
                    self.pts[v][s * self.per..(s + 1) * self.per]
                        .iter()
                        .copied()
                })
                .collect()
        })
    }

    /// `ruler.derivable` for rule `i` from the rules indexed by `from`.
    fn derivable(&self, i: usize, from: &[usize], b: &Budget) -> Outcome {
        let t0 = Instant::now();
        let r = &self.rules[i];
        let p = self.context_points(r.profile);
        let mut eg = EGraph::new([&p[0], &p[1], &p[2]], r.profile);
        eg.cap = r.lhs.internals().max(r.rhs.internals()) + b.slack;
        let x = eg.add_tree(&r.lhs, None);
        let y = eg.add_tree(&r.rhs, None);
        eg.roots = [x, y];
        let rules: Vec<&Rule> = from.iter().map(|&j| &self.rules[j]).collect();
        let st = eg.saturate(&self.pats, &rules, b);
        Outcome {
            full: eg.find(x) == eg.find(y),
            ok: eg.project(x) == eg.project(y),
            st,
            enodes: eg.size(),
            classes: eg.classes(),
            unsound_merges: eg.unsound_merges,
            secs: t0.elapsed().as_secs_f64(),
        }
    }
}

fn parallel<T: Send>(n: usize, threads: usize, f: impl Fn(usize) -> T + Sync) -> Vec<T> {
    let next = AtomicUsize::new(0);
    let out: Mutex<Vec<Option<T>>> = Mutex::new((0..n).map(|_| None).collect());
    std::thread::scope(|s| {
        for _ in 0..threads.min(n.max(1)) {
            s.spawn(|| loop {
                let i = next.fetch_add(1, Ordering::Relaxed);
                if i >= n {
                    break;
                }
                let r = f(i);
                out.lock().unwrap()[i] = Some(r);
            });
        }
    });
    out.into_inner()
        .unwrap()
        .into_iter()
        .map(Option::unwrap)
        .collect()
}

fn job_json(name: &str, o: &Outcome) -> String {
    format!(
        "{{\"name\":\"{name}\",\"full\":{},\"derived\":{},\"stop\":\"{}\",\"iterations\":{},\"applied\":{},\
         \"applied_lean\":{},\"work\":{},\"blocked_size\":{},\"blocked_guard\":{},\
         \"blocked_numeric\":{},\"enodes\":{},\"classes\":{},\"unsound_merges\":{},\"secs\":{:.6}}}",
        o.full,o.ok, o.st.stop, o.st.iterations, o.st.applied, o.st.applied_lean, o.st.work, o.st.size,
        o.st.guard, o.st.numeric, o.enodes, o.classes, o.unsound_merges, o.secs)
}

/// Ruler selection (`ruler.select`), without the final minimisation.
fn select(
    inp: &Input,
    b: &Budget,
    chunk: usize,
    threads: usize,
) -> (Vec<usize>, usize, BTreeMap<&'static str, usize>) {
    let mut basis: Vec<usize> = vec![];
    let mut derived = 0;
    let mut stops: BTreeMap<&'static str, usize> = BTreeMap::new();
    let mut sizes: Vec<u64> = inp.rules.iter().map(|r| r.size).collect();
    sizes.sort_unstable();
    sizes.dedup();
    for n in sizes {
        let mut by: BTreeMap<u8, Vec<usize>> = BTreeMap::new();
        for (i, r) in inp.rules.iter().enumerate().filter(|(_, r)| r.size == n) {
            by.entry(r.profile).or_default().push(i);
        }
        let mut ctxs: Vec<u8> = by.keys().copied().collect();
        let strata = |c: u8| {
            (0..guard::N_STRATA)
                .filter(|&s| guard::has(c, s))
                .collect::<Vec<_>>()
        };
        ctxs.sort_by_key(|&c| (std::cmp::Reverse(c.count_ones()), strata(c)));
        for ctx in ctxs {
            let mut group = by.remove(&ctx).unwrap();
            let p = inp.context_points(ctx);
            let graph = |g: &[usize]| {
                let mut eg = EGraph::new([&p[0], &p[1], &p[2]], ctx);
                eg.cap = n + b.slack;
                let sides: Vec<(u32, u32)> = g
                    .iter()
                    .map(|&i| {
                        let l = eg.add_tree(&inp.rules[i].lhs, None);
                        (l, eg.add_tree(&inp.rules[i].rhs, None))
                    })
                    .collect();
                eg.node_base = eg.size();
                eg.work_base = b.work * (g.len() - 1);
                (eg, sides)
            };
            if chunk > 0 && !basis.is_empty() && group.len() > chunk {
                let parts: Vec<&[usize]> = group.chunks(chunk).collect();
                let rs: Vec<&Rule> = basis.iter().map(|&j| &inp.rules[j]).collect();
                let res = parallel(parts.len(), threads, |k| {
                    let (mut eg, sides) = graph(parts[k]);
                    let st = eg.saturate(&inp.pats, &rs, b);
                    (
                        st.stop,
                        sides
                            .iter()
                            .map(|&(x, y)| eg.find(x) == eg.find(y))
                            .collect::<Vec<_>>(),
                    )
                });
                let mut flags = vec![];
                for (stop, f) in res {
                    *stops.entry(stop).or_default() += 1;
                    flags.extend(f);
                }
                derived += flags.iter().filter(|f| **f).count();
                group = group
                    .iter()
                    .zip(&flags)
                    .filter(|(_, f)| !**f)
                    .map(|(&i, _)| i)
                    .collect();
                if group.is_empty() {
                    continue;
                }
            }
            let (mut eg, sides) = graph(&group);
            let mut pending: Vec<usize> = (0..group.len()).collect();
            loop {
                let rs: Vec<&Rule> = basis.iter().map(|&j| &inp.rules[j]).collect();
                *stops
                    .entry(eg.saturate(&inp.pats, &rs, b).stop)
                    .or_default() += 1;
                let before = pending.len();
                pending.retain(|&j| eg.find(sides[j].0) != eg.find(sides[j].1));
                derived += before - pending.len();
                if pending.is_empty() {
                    break;
                }
                basis.push(group[pending.remove(0)]);
                if pending.is_empty() {
                    break;
                }
            }
            eprintln!(
                "size {n} ctx {:?}: basis {}, derived {derived}, stops {stops:?}",
                strata(ctx),
                basis.len()
            );
        }
    }
    (basis, derived, stops)
}

fn main() {
    let args: Vec<String> = std::env::args().skip(1).collect();
    assert!(
        args.len() >= 2,
        "usage: eml_egraph JOBS (loo|below|minimise|select) [--flag value]..."
    );
    let mut opt: BTreeMap<&str, &str> = BTreeMap::new();
    for kv in args[2..].chunks(2) {
        assert!(
            kv.len() == 2 && kv[0].starts_with("--"),
            "bad option {kv:?}"
        );
        opt.insert(&kv[0][2..], &kv[1]);
    }
    fn num<T: std::str::FromStr>(o: &BTreeMap<&str, &str>, k: &str, d: T) -> T {
        o.get(k)
            .map_or(d, |v| v.parse().unwrap_or_else(|_| panic!("bad --{k} {v}")))
    }
    let budget = Budget {
        iterations: num(&opt, "iterations", 8),
        nodes: num(&opt, "nodes", 20_000),
        work: num(&opt, "work", 300_000),
        slack: num(&opt, "slack", 1),
        seconds: num(&opt, "seconds", f64::INFINITY),
        strict: num(&opt, "strict", 0) != 0,
    };
    let threads = num(
        &opt,
        "threads",
        std::thread::available_parallelism().map_or(1, |n| n.get()),
    );
    let inp = load(&args[0]);
    let n = inp.rules.len();
    let t0 = Instant::now();
    let mut out = String::from("{");
    match args[1].as_str() {
        mode @ ("loo" | "below" | "minimise") => {
            let which: Vec<usize> = match opt.get("only") {
                Some(s) => s.split(',').map(|x| x.parse().unwrap()).collect(),
                None => (0..n).collect(),
            };
            let res = parallel(which.len(), threads, |k| {
                let i = which[k];
                let from: Vec<usize> = (0..n)
                    .filter(|&j| {
                        if mode == "below" {
                            inp.rules[j].lhs.internals() < inp.rules[i].size
                        } else {
                            j != i
                        }
                    })
                    .collect();
                inp.derivable(i, &from, &budget)
            });
            let jobs: Vec<String> = which
                .iter()
                .zip(&res)
                .map(|(&i, o)| job_json(&inp.rules[i].name, o))
                .collect();
            write!(out, "\"jobs\":[{}]", jobs.join(",")).unwrap();
            if mode == "minimise" {
                assert!(!opt.contains_key("only"), "minimise needs every rule");
                // `ruler.minimise`, repeated until no kept rule is derivable
                // from the other kept rules.
                let mut kept = vec![true; n];
                let others = |kept: &[bool], i: usize| {
                    (0..n).filter(|&j| j != i && kept[j]).collect::<Vec<_>>()
                };
                let mut flagged: Vec<usize> = (0..n).filter(|&i| res[i].ok).collect();
                let mut rounds = 0;
                let audit = loop {
                    rounds += 1;
                    flagged.sort_by_key(|&i| {
                        (
                            std::cmp::Reverse(inp.rules[i].lhs.internals()),
                            std::cmp::Reverse(i),
                        )
                    });
                    for &i in &flagged {
                        kept[i] = !inp.derivable(i, &others(&kept, i), &budget).ok;
                    }
                    let basis: Vec<usize> = (0..n).filter(|&i| kept[i]).collect();
                    let audit = parallel(basis.len(), threads, |k| {
                        inp.derivable(basis[k], &others(&kept, basis[k]), &budget)
                    });
                    flagged = basis
                        .iter()
                        .zip(&audit)
                        .filter(|(_, o)| o.ok)
                        .map(|(&i, _)| i)
                        .collect();
                    let names: Vec<&str> = flagged
                        .iter()
                        .map(|&i| inp.rules[i].name.as_str())
                        .collect();
                    eprintln!(
                        "round {rounds}: basis {}, still derivable {names:?}",
                        basis.len()
                    );
                    if flagged.is_empty() {
                        break basis.into_iter().zip(audit).collect::<Vec<_>>();
                    }
                };
                let audit: Vec<String> = audit
                    .iter()
                    .map(|(i, o)| job_json(&inp.rules[*i].name, o))
                    .collect();
                write!(out, ",\"rounds\":{rounds},\"audit\":[{}]", audit.join(",")).unwrap();
            }
        }
        "select" => {
            let (basis, derived, stops) = select(&inp, &budget, num(&opt, "chunk", 0), threads);
            let names: Vec<String> = basis
                .iter()
                .map(|&i| format!("\"{}\"", inp.rules[i].name))
                .collect();
            let stops: Vec<String> = stops.iter().map(|(k, v)| format!("\"{k}\":{v}")).collect();
            write!(
                out,
                "\"basis\":[{}],\"derived\":{derived},\"stops\":{{{}}}",
                names.join(","),
                stops.join(",")
            )
            .unwrap();
        }
        m => panic!("unknown mode {m}"),
    }
    writeln!(
        out,
        ",\"threads\":{threads},\"unwinding_rules\":{},\"wall_secs\":{:.3}}}",
        inp.rules.iter().filter(|r| r.unwinding).count(),
        t0.elapsed().as_secs_f64()
    )
    .unwrap();
    print!("{out}");
}
