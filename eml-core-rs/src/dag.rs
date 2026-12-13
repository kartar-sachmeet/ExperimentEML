use std::collections::{HashMap, HashSet};
pub type NodeId = u32;
#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash)]
pub enum Node {
    Leaf(u8),
    Eml(NodeId, NodeId),
}
#[derive(Clone, Copy, Debug)]
pub struct Metadata {
    pub depth: u32,
    pub tree_nodes: u64,
    pub tree_internals: u64,
    pub leaf_count: u64,
    pub has_macro: bool,
}
#[derive(Default)]
pub struct DagArena {
    nodes: Vec<(Node, Metadata)>,
    index: HashMap<Node, u32>,
}
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct CanonicalDag {
    pub steps: Vec<(u32, u32)>,
    pub root_reg: u32,
}
impl DagArena {
    pub fn new() -> Self {
        Self::default()
    }
    pub fn node(&self, id: u32) -> Node {
        self.nodes[id as usize].0
    }
    pub fn metadata(&self, id: u32) -> Metadata {
        self.nodes[id as usize].1
    }
    pub fn intern(&mut self, node: Node) -> u32 {
        if let Some(&id) = self.index.get(&node) {
            return id;
        }
        let m = match node {
            Node::Leaf(k) => {
                assert!(k <= 8);
                Metadata {
                    depth: 0,
                    tree_nodes: 1,
                    tree_internals: 0,
                    leaf_count: 1,
                    has_macro: k == 8,
                }
            }
            Node::Eml(l, r) => {
                let (a, b) = (self.metadata(l), self.metadata(r));
                Metadata {
                    depth: 1 + a.depth.max(b.depth),
                    tree_nodes: a.tree_nodes.saturating_add(b.tree_nodes).saturating_add(1),
                    tree_internals: a
                        .tree_internals
                        .saturating_add(b.tree_internals)
                        .saturating_add(1),
                    leaf_count: a.leaf_count.saturating_add(b.leaf_count),
                    has_macro: a.has_macro || b.has_macro,
                }
            }
        };
        let id = self.nodes.len().try_into().expect("arena full");
        self.nodes.push((node, m));
        self.index.insert(node, id);
        id
    }
    pub fn leaf(&mut self, k: u8) -> u32 {
        self.intern(Node::Leaf(k))
    }
    pub fn eml(&mut self, l: u32, r: u32) -> u32 {
        self.intern(Node::Eml(l, r))
    }
    pub fn postorder(&self, root: u32) -> Vec<u32> {
        let mut stack = vec![(root, false)];
        let mut seen = HashSet::new();
        let mut order = vec![];
        while let Some((id, done)) = stack.pop() {
            if done {
                order.push(id)
            } else if seen.insert(id) {
                stack.push((id, true));
                if let Node::Eml(l, r) = self.node(id) {
                    stack.push((r, false));
                    stack.push((l, false))
                }
            }
        }
        order
    }
    pub fn expand_macros(&mut self, root: u32) -> u32 {
        if !self.metadata(root).has_macro {
            return root;
        }
        let mut map = HashMap::new();
        for id in self.postorder(root) {
            let v = match self.node(id) {
                Node::Leaf(8) => self.i_compact_tree(),
                Node::Leaf(_) => id,
                Node::Eml(l, r) => self.eml(map[&l], map[&r]),
            };
            map.insert(id, v);
        }
        map[&root]
    }
    pub fn serialize_tree(&self, root: u32) -> Vec<u8> {
        let mut out = vec![];
        let mut stack = vec![root];
        while let Some(id) = stack.pop() {
            match self.node(id) {
                Node::Leaf(k) => out.push(k),
                Node::Eml(l, r) => {
                    out.push(255);
                    stack.push(r);
                    stack.push(l)
                }
            }
        }
        out
    }
    pub fn deserialize_tree(&mut self, b: &[u8]) -> Result<u32, &'static str> {
        let mut nodes = vec![];
        for &k in b.iter().rev() {
            let id = match k {
                0..=8 => self.leaf(k),
                255 => {
                    let l = nodes.pop().ok_or("missing left")?;
                    let r = nodes.pop().ok_or("missing right")?;
                    self.eml(l, r)
                }
                _ => return Err("invalid leaf"),
            };
            nodes.push(id)
        }
        match nodes[..] {
            [id] => Ok(id),
            _ => Err("invalid tree length"),
        }
    }
    pub fn canonical_dag(&self, root: u32) -> CanonicalDag {
        let mut regs = HashMap::new();
        let mut steps = vec![];
        for id in self.postorder(root) {
            let reg = match self.node(id) {
                Node::Leaf(k) => {
                    assert!(k < 8);
                    k as u32
                }
                Node::Eml(l, r) => {
                    steps.push((regs[&l], regs[&r]));
                    7 + steps.len() as u32
                }
            };
            regs.insert(id, reg);
        }
        CanonicalDag {
            steps,
            root_reg: regs[&root],
        }
    }
    pub fn dag_size(&self, root: u32) -> u32 {
        self.postorder(root)
            .into_iter()
            .filter(|&id| matches!(self.node(id), Node::Eml(..)))
            .count() as u32
    }
    pub fn serialize_dag(&self, root: u32) -> Vec<u8> {
        let d = self.canonical_dag(root);
        let mut out = vec![];
        let mut write = |mut x: u32| {
            while x >= 128 {
                out.push(x as u8 | 128);
                x >>= 7
            }
            out.push(x as u8)
        };
        write(d.root_reg);
        for (l, r) in d.steps {
            write(l);
            write(r)
        }
        out
    }
    pub fn rebuild(&mut self, d: &CanonicalDag) -> Result<u32, &'static str> {
        let mut regs: Vec<_> = (0..8).map(|k| self.leaf(k)).collect();
        for &(l, r) in &d.steps {
            regs.push(self.eml(
                *regs.get(l as usize).ok_or("invalid register")?,
                *regs.get(r as usize).ok_or("invalid register")?,
            ))
        }
        let root = *regs.get(d.root_reg as usize).ok_or("invalid root")?;
        if self.canonical_dag(root) != *d {
            return Err("noncanonical DAG");
        }
        Ok(root)
    }
    pub fn deserialize_dag(&mut self, mut b: &[u8]) -> Result<u32, &'static str> {
        fn read(b: &mut &[u8]) -> Result<u32, &'static str> {
            let mut v = 0;
            for i in 0..5 {
                let (&x, tail) = b.split_first().ok_or("short varint")?;
                *b = tail;
                if (i == 4 && x > 15) || (i > 0 && x == 0) {
                    return Err("invalid varint");
                }
                v |= ((x & 127) as u32) << (7 * i);
                if x < 128 {
                    return Ok(v);
                }
            }
            Err("invalid varint")
        }
        let root_reg = read(&mut b)?;
        let mut steps = vec![];
        for _ in 0..root_reg.saturating_sub(7) {
            steps.push((read(&mut b)?, read(&mut b)?))
        }
        if !b.is_empty() {
            return Err("trailing bytes");
        }
        self.rebuild(&CanonicalDag { root_reg, steps })
    }
    pub fn e_minus_tree(&mut self, k: u32) -> u32 {
        let e = self.e_tree();
        if k == 0 {
            return e;
        }
        let one = self.leaf(0);
        let mut t = self.eml(one, e);
        for _ in 1..k {
            let log = self.log_template(t);
            t = self.eml(log, e)
        }
        t
    }
    pub fn log_template(&mut self, t: u32) -> u32 {
        let one = self.leaf(0);
        let shifted = self.eml(one, t);
        let exp = self.eml(shifted, one);
        self.eml(one, exp)
    }
    pub fn e_tree(&mut self) -> u32 {
        let one = self.leaf(0);
        self.eml(one, one)
    }
    pub fn ee_tree(&mut self) -> u32 {
        let e = self.e_tree();
        let one = self.leaf(0);
        self.eml(e, one)
    }
    pub fn neg_log_tree(&mut self, t: u32) -> u32 {
        let one = self.leaf(0);
        let shifted = self.eml(one, t);
        let log = self.log_template(shifted);
        let ee = self.ee_tree();
        self.eml(log, ee)
    }
    pub fn neg_one_tree(&mut self) -> u32 {
        let e = self.e_tree();
        self.neg_log_tree(e)
    }
    pub fn two_nine_tree(&mut self) -> u32 {
        let one = self.leaf(0);
        let e = self.e_tree();
        let shifted = self.eml(one, e);
        let log = self.log_template(shifted);
        let e_minus_two = self.eml(log, e);
        let exp = self.eml(e_minus_two, one);
        self.eml(one, exp)
    }
    pub fn div_tree(&mut self, a: u32, b: u32) -> u32 {
        let one = self.leaf(0);
        let shifted_b = self.eml(one, b);
        let log_b = self.log_template(shifted_b);
        let shifted_a = self.eml(one, a);
        let exp_a = self.eml(shifted_a, one);
        let difference = self.eml(log_b, exp_a);
        self.eml(difference, one)
    }
    pub fn neg_nat_tree(&mut self, k: u32) -> u32 {
        let shifted = self.e_minus_tree(k);
        let log = self.log_template(shifted);
        let ee = self.ee_tree();
        self.eml(log, ee)
    }
    pub fn neg_pi_i_tree(&mut self) -> u32 {
        let minus_one = self.neg_one_tree();
        self.log_template(minus_one)
    }
    pub fn neg_i_tree(&mut self) -> u32 {
        let angle = self.neg_pi_i_tree();
        let two = self.two_nine_tree();
        let half = self.div_tree(angle, two);
        let one = self.leaf(0);
        self.eml(half, one)
    }
    pub fn i_compact_tree(&mut self) -> u32 {
        let angle = self.neg_pi_i_tree();
        let minus_two = self.neg_nat_tree(2);
        let half = self.div_tree(angle, minus_two);
        let one = self.leaf(0);
        self.eml(half, one)
    }
    pub fn pi_compact_tree(&mut self) -> u32 {
        let numerator = self.neg_pi_i_tree();
        let denominator = self.neg_i_tree();
        self.div_tree(numerator, denominator)
    }
}
#[test]
fn malformed_and_shared() {
    let mut arena = DagArena::new();
    for b in [&[][..], &[9], &[0, 1], &[255, 0]] {
        assert!(arena.deserialize_tree(b).is_err())
    }
    for b in [
        &[][..],
        &[8],
        &[8, 8, 0],
        &[9, 0, 0, 0, 0],
        &[9, 0, 0, 1, 1],
        &[128, 0],
        &[0, 0],
    ] {
        assert!(arena.deserialize_dag(b).is_err())
    }
    let mut id = arena.leaf(1);
    for _ in 0..70 {
        id = arena.eml(id, id)
    }
    let m = arena.metadata(id);
    assert_eq!(
        (m.depth, m.tree_internals, m.tree_nodes, m.leaf_count),
        (70, u64::MAX, u64::MAX, u64::MAX)
    );
    assert_eq!(arena.dag_size(id), 70);
    assert_eq!(arena.deserialize_dag(&arena.serialize_dag(id)), Ok(id));
}
