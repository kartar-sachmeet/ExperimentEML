//! Union-find + hash-consed e-graph and the saturation loop of
//! `eml.ruler._saturate` (flat semantics), kept step-for-step identical:
//! same match order, same union order, same budget accounting.

use crate::guard::{self, Abs, N_STRATA};
use crate::value::{close, full_close, step, Pt, Val};
use std::collections::{HashMap, HashSet};
use std::hash::{BuildHasherDefault, Hasher};
use std::time::Instant;

/// Small multiplicative hasher (integer keys only).
#[derive(Default)]
pub struct Fx(u64);
impl Hasher for Fx {
    fn finish(&self) -> u64 {
        self.0 ^ self.0 >> 29
    }
    fn write(&mut self, b: &[u8]) {
        for c in b.chunks(8) {
            let mut w = [0; 8];
            w[..c.len()].copy_from_slice(c);
            self.write_u64(u64::from_le_bytes(w));
        }
    }
    fn write_u8(&mut self, x: u8) {
        self.write_u64(x as u64);
    }
    fn write_u32(&mut self, x: u32) {
        self.write_u64(x as u64);
    }
    fn write_u64(&mut self, x: u64) {
        self.0 = (self.0.rotate_left(5) ^ x).wrapping_mul(0x517c_c1b7_2722_0a95);
    }
    fn write_usize(&mut self, x: usize) {
        self.write_u64(x as u64);
    }
}
type B = BuildHasherDefault<Fx>;
type Map<K, V> = HashMap<K, V, B>;
type Set<K> = HashSet<K, B>;

pub const NONE: u32 = u32::MAX;

#[derive(Clone, Debug, PartialEq)]
pub enum Tree {
    /// Leaf id as in `eml.tree`: 0 is the constant 1, 1..3 are x, y, z, 8 is i.
    Leaf(u32),
    Eml(Box<Tree>, Box<Tree>),
}

impl Tree {
    /// Prefix form: `E` for a node, a digit for a leaf.
    pub fn parse(s: &str) -> Tree {
        fn go(it: &mut std::str::Chars) -> Tree {
            match it.next().expect("truncated tree") {
                'E' => {
                    let l = go(it);
                    Tree::Eml(Box::new(l), Box::new(go(it)))
                }
                c => Tree::Leaf(c.to_digit(10).expect("leaf digit")),
            }
        }
        let mut it = s.chars();
        let t = go(&mut it);
        assert!(it.next().is_none(), "trailing input in {s}");
        t
    }
    pub fn internals(&self) -> u64 {
        match self {
            Tree::Leaf(_) => 0,
            Tree::Eml(a, b) => 1 + a.internals() + b.internals(),
        }
    }
}

fn is_var(id: u32) -> bool {
    (1..=3).contains(&id)
}

/// Hash-consed pattern node; children always precede parents.
#[derive(Clone, Copy, PartialEq, Eq, Hash, Debug)]
pub enum Pat {
    Const(u32),
    Var(u32),
    Eml(u32, u32),
}

#[derive(Default)]
pub struct Patterns {
    pub nodes: Vec<Pat>,
    pub depth: Vec<usize>,
    /// Bit `v - 1` is set when variable `v` occurs.
    pub vars: Vec<u8>,
    ids: HashMap<Pat, u32>,
}

impl Patterns {
    pub fn intern(&mut self, t: &Tree) -> u32 {
        let key = match t {
            Tree::Leaf(i) if is_var(*i) => Pat::Var(*i),
            Tree::Leaf(i) => Pat::Const(*i),
            Tree::Eml(a, b) => Pat::Eml(self.intern(a), self.intern(b)),
        };
        if let Some(&p) = self.ids.get(&key) {
            return p;
        }
        let p = self.nodes.len() as u32;
        self.depth.push(match key {
            Pat::Eml(a, b) => 1 + self.depth[a as usize].max(self.depth[b as usize]),
            _ => 0,
        });
        self.vars.push(match key {
            Pat::Const(_) => 0,
            Pat::Var(v) => 1 << (v - 1),
            Pat::Eml(a, b) => self.vars[a as usize] | self.vars[b as usize],
        });
        self.nodes.push(key);
        self.ids.insert(key, p);
        p
    }
}

pub struct Lean {
    /// Tree variable id -> conditions.
    pub regions: Vec<(u32, Vec<String>)>,
    /// Groups of tree variable ids sharing one real sign.
    pub joint: Vec<Vec<u32>>,
}

pub struct Rule {
    pub name: String,
    pub size: u64,
    pub lhs: Tree,
    pub rhs: Tree,
    pub profile: u8,
    pub scope: u8,
    pub free: bool,
    pub projected: bool,
    pub flat_sites: Vec<Tree>,
    pub unwinding: bool,
    pub sound: bool,
    pub lean: Option<Lean>,
    pub dirs: Vec<(u32, Tree)>,
}

#[derive(Clone, Copy)]
pub struct Budget {
    pub iterations: usize,
    pub nodes: usize,
    pub work: usize,
    pub slack: u64,
    pub seconds: f64,
    /// Stop as saturated only after a pass over the *whole* graph changes
    /// nothing.  `ruler.py` stops after an incremental pass, which does not
    /// retry a guard- or probe-blocked match whose classes improved elsewhere.
    pub strict: bool,
}

#[derive(Clone, Debug, Default)]
pub struct Stats {
    pub iterations: usize,
    pub stop: &'static str,
    pub guard: usize,
    pub numeric: usize,
    pub size: usize,
    pub applied: usize,
    pub applied_lean: usize,
    pub work: usize,
}

/// Binding of x, y, z (index = leaf id - 1); `NONE` when absent.  For one
/// pattern the bound positions are fixed, so array order is Python's order.
type Bind = [u32; 3];
type Node = (u32, u32); // leaf: (NONE, leaf id)
type Key = (u32, u32, u32, Bind); // rule, direction, class, binding

#[derive(Clone, Copy)]
struct Match {
    rule: u32,
    dir: u32,
    class: u32,
    bind: Bind,
}

pub struct EGraph<'a> {
    pts: [&'a [Pt]; 3],
    context: u8,
    pub cap: u64,
    pub node_base: usize,
    pub work_base: usize,
    parent: Vec<u32>,
    projection: Vec<u32>,
    pub roots: [u32; 2],
    memo: Map<Node, u32>,
    nodes: Vec<Vec<Node>>, // empty for a non-root
    val: Vec<Val>,
    cost: Vec<u64>,
    n_nodes: usize,
    abs: Map<(u32, u8, u8), Abs>,
    touched: Set<u32>,
    clean: usize,
    retry: Vec<Match>,
    retry_keys: Set<Key>,
    pub unsound_merges: usize,
}

impl<'a> EGraph<'a> {
    pub fn new(pts: [&'a [Pt]; 3], context: u8) -> Self {
        EGraph {
            pts,
            context,
            cap: u64::MAX,
            node_base: 0,
            work_base: 0,
            parent: vec![],
            projection: vec![],
            roots: [NONE; 2],
            memo: Map::default(),
            nodes: vec![],
            val: vec![],
            cost: vec![],
            n_nodes: 0,
            abs: Map::default(),
            touched: Set::default(),
            clean: 0,
            retry: vec![],
            retry_keys: Set::default(),
            unsound_merges: 0,
        }
    }

    pub fn find(&self, mut a: u32) -> u32 {
        while self.parent[a as usize] != a {
            a = self.parent[a as usize];
        }
        a
    }

    // Only the left edge and the goal observe this coarser partition.
    // Full unions refine it, never the reverse.
    pub fn project(&self, mut c: u32) -> u32 {
        while self.projection[c as usize] != c {
            c = self.projection[c as usize]
        }
        c
    }

    fn link_projection(&mut self, a: u32, b: u32) -> bool {
        let (x, y) = (self.project(a), self.project(b));
        if x == y {
            return false;
        }
        if !close(&self.val[x as usize], &self.val[y as usize]) {
            self.unsound_merges += 1;
            panic!("probe conflict before projection merge {x} {y}");
        }
        self.projection[x.max(y) as usize] = x.min(y);
        self.touched.extend([a, b]);
        true
    }

    fn permitted(&self, c: u32) -> bool {
        let k = self.project(c);
        self.roots
            .iter()
            .any(|&r| r != NONE && self.project(r) == k)
            || self
                .nodes
                .iter()
                .flatten()
                .any(|&(l, _)| l != NONE && self.project(l) == k)
    }

    pub fn size(&self) -> usize {
        self.n_nodes
    }

    pub fn classes(&self) -> usize {
        self.nodes.iter().filter(|n| !n.is_empty()).count()
    }

    fn canon(&self, n: Node) -> Node {
        if n.0 == NONE {
            n
        } else {
            (self.project(n.0), self.find(n.1))
        }
    }

    fn leaf_val(&self, id: u32) -> Val {
        if self.pts[0][0].stair && id == 0 {
            return vec![Pt::lifted(0., 0., true); self.pts[0].len()].into();
        }
        match id {
            0 => vec![Pt::leaf(1.0, 0.0); self.pts[0].len()].into(),
            8 => vec![Pt::leaf(0.0, 1.0); self.pts[0].len()].into(),
            v => self.pts[v as usize - 1].into(),
        }
    }

    fn add_node(&mut self, n: Node) -> u32 {
        let n = self.canon(n);
        if let Some(&c) = self.memo.get(&n) {
            return self.find(c);
        }
        let c = self.parent.len() as u32;
        let (v, cost) = if n.0 == NONE {
            (self.leaf_val(n.1), 0)
        } else {
            let (a, b) = (n.0 as usize, n.1 as usize);
            (
                step(&self.val[a], &self.val[b]),
                1 + self.cost[a] + self.cost[b],
            )
        };
        self.parent.push(c);
        self.projection.push(c);
        self.memo.insert(n, c);
        self.nodes.push(vec![n]);
        self.val.push(v);
        self.cost.push(cost);
        self.n_nodes += 1;
        self.touched.insert(c);
        c
    }

    pub fn add_tree(&mut self, t: &Tree, s: Option<&Bind>) -> u32 {
        match t {
            Tree::Leaf(i) => match s {
                Some(s) if is_var(*i) => self.find(s[*i as usize - 1]),
                _ => self.add_node((NONE, *i)),
            },
            Tree::Eml(a, b) => {
                let l = self.add_tree(a, s);
                let r = self.add_tree(b, s);
                self.add_node((l, r))
            }
        }
    }

    fn union(&mut self, a: u32, b: u32) -> bool {
        let (a, b) = (self.find(a), self.find(b));
        if a == b {
            return false;
        }
        let (a, b) = (a.min(b), a.max(b));
        let (ai, bi) = (a as usize, b as usize);
        if !full_close(&self.val[ai], &self.val[bi]) {
            self.unsound_merges += 1;
            panic!("probe conflict before full merge {a} {b}");
        }
        self.link_projection(a, b);
        self.parent[bi] = a;
        let moved = std::mem::take(&mut self.nodes[bi]);
        self.nodes[ai].extend(moved);
        let vb = std::mem::take(&mut self.val[bi]);
        for (p, q) in self.val[ai].iter_mut().zip(vb.iter()) {
            if !p.good() && q.good() {
                *p = *q;
            }
        }
        self.cost[ai] = self.cost[ai].min(self.cost[bi]);
        self.touched.insert(a);
        true
    }

    fn rebuild(&mut self) {
        // full path compression: ids only ever point downwards
        for i in 0..self.parent.len() {
            self.parent[i] = self.parent[self.parent[i] as usize];
        }
        loop {
            let mut memo: Map<Node, u32> = Map::default();
            let mut merges = vec![];
            for c in 0..self.nodes.len() {
                for &n in &self.nodes[c] {
                    let n = self.canon(n);
                    if let Some(m) = memo.insert(n, c as u32) {
                        if m != c as u32 {
                            merges.push((m, c as u32));
                        }
                    }
                }
            }
            if merges.is_empty() {
                break;
            }
            for (a, b) in merges {
                self.union(a, b);
            }
        }
        self.memo.clear();
        self.n_nodes = 0;
        for c in 0..self.nodes.len() {
            if self.nodes[c].is_empty() {
                continue;
            }
            let old = std::mem::take(&mut self.nodes[c]);
            let mut uniq = Vec::with_capacity(old.len());
            for n in old {
                let n = self.canon(n);
                if !self.memo.contains_key(&n) {
                    self.memo.insert(n, c as u32);
                    uniq.push(n);
                }
            }
            self.n_nodes += uniq.len();
            self.nodes[c] = uniq;
        }
    }

    /// Classes in `touched` and every class within `depth` parent steps above.
    fn ancestors(&self, depth: usize) -> Vec<bool> {
        let n = self.nodes.len();
        let mut par: Vec<Vec<u32>> = vec![vec![]; n];
        for (c, ns) in self.nodes.iter().enumerate() {
            for &(l, r) in ns {
                if l != NONE {
                    par[self.find(l) as usize].push(c as u32);
                    par[self.find(r) as usize].push(c as u32);
                }
            }
        }
        let mut out = vec![false; n];
        let mut frontier = vec![];
        for &c in &self.touched {
            let c = self.find(c);
            if !std::mem::replace(&mut out[c as usize], true) {
                frontier.push(c);
            }
        }
        for _ in 0..depth {
            let mut next = vec![];
            for c in frontier {
                for &p in &par[c as usize] {
                    if !std::mem::replace(&mut out[p as usize], true) {
                        next.push(p);
                    }
                }
            }
            if next.is_empty() {
                break;
            }
            frontier = next;
        }
        out
    }

    // -- instances

    fn lookup(&self, p: &Tree, s: &Bind) -> Option<u32> {
        match p {
            Tree::Leaf(i) if is_var(*i) => Some(self.find(s[*i as usize - 1])),
            Tree::Leaf(i) => self.memo.get(&(NONE, *i)).map(|&c| self.find(c)),
            Tree::Eml(a, b) => {
                let k = (self.project(self.lookup(a, s)?), self.lookup(b, s)?);
                self.memo.get(&k).map(|&c| self.find(c))
            }
        }
    }

    fn pattern_cost(&self, p: &Tree, s: &Bind) -> u64 {
        match p {
            Tree::Leaf(i) if is_var(*i) => self.cost[self.find(s[*i as usize - 1]) as usize],
            Tree::Leaf(_) => 0,
            Tree::Eml(a, b) => 1 + self.pattern_cost(a, s) + self.pattern_cost(b, s),
        }
    }

    fn pattern_value(&self, p: &Tree, s: &Bind) -> std::borrow::Cow<'_, [Pt]> {
        if let Some(c) = self.lookup(p, s) {
            return std::borrow::Cow::Borrowed(&self.val[c as usize]);
        }
        std::borrow::Cow::Owned(match p {
            Tree::Leaf(i) => self.leaf_val(*i).into_vec(),
            Tree::Eml(a, b) => {
                step(&self.pattern_value(a, s), &self.pattern_value(b, s)).into_vec()
            }
        })
    }

    // -- guard

    fn abstract_(&mut self, c: u32, stratum: usize, depth: u8) -> Abs {
        let c = self.find(c);
        let key = (c, stratum as u8, depth);
        if let Some(a) = self.abs.get(&key) {
            return *a;
        }
        let mut out = guard::TOP;
        for i in 0..self.nodes[c as usize].len() {
            let (l, r) = self.nodes[c as usize][i];
            if l == NONE {
                out = guard::meet(&out, &guard::leaf(r, stratum, self.context));
            } else if depth > 0 {
                let a = self.abstract_(l, stratum, depth - 1);
                let b = self.abstract_(r, stratum, depth - 1);
                out = guard::meet(&out, &guard::eml(&a, &b));
            }
        }
        self.abs.insert(key, out);
        out
    }

    fn proves(&mut self, s: &Bind, scope: u8) -> bool {
        for st in (0..N_STRATA)
            .filter(|&s| guard::has(self.context, s))
            .collect::<Vec<_>>()
        {
            let abss: Vec<Abs> = s
                .iter()
                .filter(|&&c| c != NONE)
                .map(|&c| self.abstract_(c, st, 6))
                .collect();
            if !guard::proves_joint(&abss, scope) {
                return false;
            }
        }
        self.context != 0
    }

    fn proves_lean(&mut self, s: &Bind, lean: &Lean) -> bool {
        let bound = |v: u32| s[v as usize - 1] != NONE;
        if self.context == 0
            || !lean.regions.iter().all(|r| bound(r.0))
            || !lean.joint.iter().flatten().all(|&v| bound(v))
        {
            return false;
        }
        for st in 0..N_STRATA {
            if !guard::has(self.context, st) {
                continue;
            }
            for (v, conds) in &lean.regions {
                let a = self.abstract_(s[*v as usize - 1], st, 6);
                if !conds.iter().all(|c| guard::lean_cond(&a, c)) {
                    return false;
                }
            }
            for g in &lean.joint {
                let abss: Vec<Abs> = g
                    .iter()
                    .map(|&v| self.abstract_(s[v as usize - 1], st, 6))
                    .collect();
                if !(abss.iter().all(Abs::positive) || abss.iter().all(Abs::negative)) {
                    return false;
                }
            }
        }
        true
    }

    // -- saturation

    /// `rules` must extend the list this graph was last saturated under.
    pub fn saturate(&mut self, pats: &Patterns, rules: &[&Rule], budget: &Budget) -> Stats {
        let mut st = Stats::default();
        let t0 = Instant::now();
        let k = std::mem::take(&mut self.clean);
        let all: Vec<u32> = rules
            .iter()
            .flat_map(|r| r.dirs.iter().map(|d| d.0))
            .collect();
        let depth = all
            .iter()
            .map(|&p| pats.depth[p as usize])
            .max()
            .unwrap_or(0);
        let mut done: Set<Key> = Set::default();
        let mut dirty: Option<Vec<bool>> = None;
        for it in 0..budget.iterations {
            self.abs.clear();
            st.iterations = it + 1;
            let first = if it == 0 { k } else { 0 };
            let mut matches: Vec<Match> = vec![];
            let pids: Vec<u32> = rules[first..]
                .iter()
                .flat_map(|r| r.dirs.iter().map(|d| d.0))
                .collect();
            let found = match_all(self, pats, &pids);
            for (ri, r) in rules.iter().enumerate().skip(first) {
                for (di, (pid, _)) in r.dirs.iter().enumerate() {
                    let ms = &found[*pid as usize];
                    if matches!(ms, Matches::Empty) {
                        continue;
                    }
                    for c in 0..self.nodes.len() as u32 {
                        if self.nodes[c as usize].is_empty()
                            || dirty.as_ref().is_some_and(|d| !d[c as usize])
                        {
                            continue;
                        }
                        for &bind in ms.at(c, &mut [NONE; 3]) {
                            matches.push(Match {
                                rule: ri as u32,
                                dir: di as u32,
                                class: c,
                                bind,
                            });
                        }
                    }
                }
            }
            if t0.elapsed().as_secs_f64() > budget.seconds {
                st.stop = "seconds";
                return st;
            }
            let use_retry = it > 0 || k == 0;
            let n_new = matches.len();
            if use_retry {
                matches.append(&mut self.retry);
            }
            st.work += matches.len();
            if st.work > budget.work + self.work_base {
                if use_retry {
                    self.retry = matches.split_off(n_new);
                }
                st.stop = "work";
                return st;
            }
            if use_retry {
                self.retry_keys.clear();
            }
            let mut changed = false;
            self.touched.clear();
            done = done
                .iter()
                .map(|&(r, d, c, b)| (r, d, self.find(c), self.canon_bind(&b)))
                .collect();
            for m in matches {
                let r = rules[m.rule as usize];
                let b = &r.dirs[m.dir as usize].1;
                let target = self.find(m.class);
                let key = (m.rule, m.dir, target, self.canon_bind(&m.bind));
                if done.contains(&key) {
                    continue;
                }
                let s = &m.bind;
                let found = self.lookup(b, s);
                if r.projected && !self.permitted(target) {
                    continue;
                }
                if found == Some(target)
                    || (r.projected
                        && found.is_some_and(|d| self.project(d) == self.project(target)))
                {
                    done.insert(key);
                    continue;
                }
                if found.is_none() && self.pattern_cost(b, s) > self.cap {
                    st.size += 1;
                    if self.retry_keys.insert(key) {
                        self.retry.push(m);
                    }
                    continue;
                }
                let lean_ok = match &r.lean {
                    Some(l) => self.proves_lean(s, l),
                    None => false,
                };
                if !lean_ok && (r.sound || (!r.free && !self.proves(s, r.scope))) {
                    st.guard += 1;
                    continue;
                }
                if r.flat_sites.iter().any(|v| {
                    let val = self.pattern_value(v, s);
                    !val.iter().any(Pt::good)
                        || val.iter().any(|p| p.good() && p.re.hypot(p.im) <= 1e-12)
                }) {
                    st.guard += 1;
                    continue;
                }
                let compare = if r.projected {
                    close
                } else {
                    crate::value::rewrite_close
                };
                if !compare(&self.val[target as usize], &self.pattern_value(b, s)) {
                    st.numeric += 1;
                    continue;
                }
                let d = self.add_tree(b, Some(s));
                let merged = if r.projected {
                    self.link_projection(target, d)
                } else {
                    self.union(target, d)
                };
                if merged {
                    changed = true;
                    st.applied += 1;
                    st.applied_lean += lean_ok as usize;
                }
                done.insert(key);
                if self.size() > budget.nodes + self.node_base {
                    break;
                }
            }
            self.rebuild();
            if !changed && budget.strict && dirty.is_some() {
                dirty = None;
                continue;
            }
            if !changed {
                st.stop = "saturated";
                self.clean = rules.len();
                return st;
            }
            if self.size() > budget.nodes + self.node_base {
                st.stop = "enodes";
                return st;
            }
            if t0.elapsed().as_secs_f64() > budget.seconds {
                st.stop = "seconds";
                return st;
            }
            dirty = if self.pts[0][0].stair {
                None
            } else {
                Some(self.ancestors(depth))
            };
        }
        st.stop = "iterations";
        st
    }

    fn canon_bind(&self, b: &Bind) -> Bind {
        b.map(|c| if c == NONE { NONE } else { self.find(c) })
    }
}

/// Bindings of one pattern at every class.  `Matches::Table` keeps the sorted,
/// distinct lists of class `c` at `binds[start[c]..start[c + 1]]`.
enum Matches {
    /// Not needed, or matches nowhere.
    Empty,
    Const(u32),
    Var(usize),
    Table {
        start: Vec<u32>,
        binds: Vec<Bind>,
    },
}

impl Matches {
    fn at<'x>(&'x self, c: u32, tmp: &'x mut Bind) -> &'x [Bind] {
        match self {
            Matches::Empty => &[],
            Matches::Const(k) => {
                if *k == c {
                    std::slice::from_ref(tmp)
                } else {
                    &[]
                }
            }
            Matches::Var(i) => {
                tmp[*i] = c;
                std::slice::from_ref(tmp)
            }
            Matches::Table { start, binds } => {
                &binds[start[c as usize] as usize..start[c as usize + 1] as usize]
            }
        }
    }
    fn len_at(&self, c: u32) -> usize {
        match self {
            Matches::Empty => 0,
            Matches::Const(k) => (*k == c) as usize,
            Matches::Var(_) => 1,
            Matches::Table { start, .. } => (start[c as usize + 1] - start[c as usize]) as usize,
        }
    }
}

/// Joins smaller than this are done by nested loops.
const INDEX_JOIN: usize = 32;

fn project(b: &Bind, vars: u8) -> Bind {
    std::array::from_fn(|i| if vars >> i & 1 == 1 { b[i] } else { NONE })
}

fn merge(a: &Bind, b: &Bind) -> Option<Bind> {
    let mut out = *a;
    for (o, &q) in out.iter_mut().zip(b) {
        if *o == NONE {
            *o = q;
        } else if q != NONE && *o != q {
            return None;
        }
    }
    Some(out)
}

/// E-matching for one read phase, bottom-up over the shared subpatterns
/// (`EGraph.matcher` finds the same lists top-down with a memo table).
fn match_all(eg: &EGraph, pats: &Patterns, pids: &[u32]) -> Vec<Matches> {
    let mut need = vec![false; pats.nodes.len()];
    let mut stack = pids.to_vec();
    while let Some(q) = stack.pop() {
        if std::mem::replace(&mut need[q as usize], true) {
            continue;
        }
        if let Pat::Eml(a, b) = pats.nodes[q as usize] {
            stack.extend([a, b]);
        }
    }
    let n = eg.nodes.len();
    // (left, right, class) of every node, grouped by class
    let mut edges: Vec<(u32, u32, u32)> = vec![];
    // A projection match may choose any full representative on the left.
    // Right slots and repeated-variable joins retain full class IDs.
    let mut alternatives: Map<u32, Vec<u32>> = Map::default();
    if eg.pts[0][0].stair {
        for c in 0..n as u32 {
            if eg.find(c) == c {
                alternatives.entry(eg.project(c)).or_default().push(c)
            }
        }
    }
    for (c, ns) in eg.nodes.iter().enumerate() {
        if !alternatives.is_empty() {
            for &(l, r) in ns {
                if l != NONE {
                    for &a in &alternatives[&eg.project(l)] {
                        edges.push((a, eg.find(r), c as u32))
                    }
                }
            }
            continue;
        }
        edges.extend(
            ns.iter()
                .filter(|x| x.0 != NONE)
                .map(|x| (eg.find(x.0), eg.find(x.1), c as u32)),
        );
    }
    let mut out: Vec<Matches> = Vec::with_capacity(pats.nodes.len());
    let mut index: Map<(u32, u32, u8), Map<Bind, Vec<Bind>>> = Map::default();
    let mut hits: Vec<(u32, u32, u32)> = vec![];
    for q in 0..pats.nodes.len() {
        if !need[q] {
            out.push(Matches::Empty);
            continue;
        }
        let (pl, pr) = match pats.nodes[q] {
            Pat::Const(i) => {
                out.push(
                    eg.memo
                        .get(&(NONE, i))
                        .map_or(Matches::Empty, |&c| Matches::Const(eg.find(c))),
                );
                continue;
            }
            Pat::Var(v) => {
                out.push(Matches::Var(v as usize - 1));
                continue;
            }
            Pat::Eml(l, r) => (l, r),
        };
        let (ml, mr) = (&out[pl as usize], &out[pr as usize]);
        hits.clear();
        if !matches!(ml, Matches::Empty) && !matches!(mr, Matches::Empty) {
            hits.extend(
                edges
                    .iter()
                    .filter(|e| ml.len_at(e.0) > 0 && mr.len_at(e.1) > 0),
            );
        }
        let shared = pats.vars[pl as usize] & pats.vars[pr as usize];
        let mut binds: Vec<Bind> = vec![];
        let mut ends: Vec<(u32, u32)> = vec![];
        for group in hits.chunk_by(|x, y| x.2 == y.2) {
            let first = binds.len();
            for &(l, r, _) in group {
                let (mut ta, mut tb) = ([NONE; 3], [NONE; 3]);
                let (a, b) = (ml.at(l, &mut ta), mr.at(r, &mut tb));
                if shared != 0 && a.len() * b.len() > INDEX_JOIN {
                    let ix = index.entry((pr, r, shared)).or_insert_with(|| {
                        let mut m: Map<Bind, Vec<Bind>> = Map::default();
                        for y in b {
                            m.entry(project(y, shared)).or_default().push(*y);
                        }
                        m
                    });
                    for x in a {
                        if let Some(ys) = ix.get(&project(x, shared)) {
                            binds.extend(ys.iter().filter_map(|y| merge(x, y)));
                        }
                    }
                } else {
                    for y in b {
                        binds.extend(a.iter().filter_map(|x| merge(x, y)));
                    }
                }
            }
            if binds.len() > first {
                binds[first..].sort_unstable();
                let mut w = first + 1;
                for i in first + 1..binds.len() {
                    if binds[i] != binds[w - 1] {
                        binds[w] = binds[i];
                        w += 1;
                    }
                }
                binds.truncate(w);
                ends.push((group[0].2, w as u32));
            }
        }
        out.push(if binds.is_empty() {
            Matches::Empty
        } else {
            let mut start = vec![0; n + 1];
            let (mut k, mut at) = (0, 0);
            for c in 0..n {
                if k < ends.len() && ends[k].0 as usize == c {
                    at = ends[k].1;
                    k += 1;
                }
                start[c + 1] = at;
            }
            Matches::Table { start, binds }
        });
    }
    out
}
