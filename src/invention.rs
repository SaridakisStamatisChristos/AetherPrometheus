//! Learn a unary operator from recurrent subtrees, then search with that operator.
use super::{point, Expr, Library, Point, Signature, SIZE};
use std::collections::{BTreeMap, BTreeSet};

#[derive(Clone, Debug)]
pub struct Operator {
    body: usize,
    pub definition: String,
}

#[derive(Clone, Debug)]
struct Candidate {
    root: usize,
    depth: usize,
    tail: Option<(char, usize)>,
    cost: usize,
    values: Signature,
}

pub struct Inventor {
    library: Library,
    costs: Vec<usize>,
    occurrences: BTreeMap<String, (usize, usize)>,
    operator: Option<Operator>,
}

#[derive(Debug)]
pub struct Discovery {
    pub formula: String,
    pub cost: usize,
    pub probes: usize,
    pub missing: usize,
    pub alternatives: usize,
    pub calls: usize,
    pub evidence: Vec<(Point, i64)>,
    candidate: Candidate,
    operator: Option<Operator>,
}

impl Discovery {
    /// Evaluate with the vocabulary frozen at discovery time.
    pub fn predict(&self, agent: &Inventor, p: Point) -> i64 {
        assert!((-10..=10).contains(&p.0) && (-10..=10).contains(&p.1));
        agent.eval(&self.candidate, self.operator.as_ref(), p)
    }
}

impl Default for Inventor {
    fn default() -> Self {
        let library = Library::new(8);
        let mut costs = Vec::new();
        for m in &library.0 {
            costs.push(match m.expr {
                Expr::Abs(a) => 1 + costs[a],
                Expr::Binary(_, a, b) => 1 + costs[a] + costs[b],
                _ => 1,
            });
        }
        Self { library, costs, occurrences: BTreeMap::new(), operator: None }
    }
}

impl Inventor {
    pub fn operator(&self) -> Option<&Operator> {
        self.operator.as_ref()
    }

    fn collect(&self, id: usize, found: &mut BTreeMap<String, usize>) {
        let text = self.library.render(id);
        if (3..=6).contains(&self.costs[id]) && (text.contains('x') ^ text.contains('y')) {
            found.insert(text.replace(['x', 'y'], "t"), id);
        }
        match self.library.0[id].expr {
            Expr::Abs(a) => self.collect(a, found),
            Expr::Binary(_, a, b) => {
                self.collect(a, found);
                self.collect(b, found);
            }
            _ => {}
        }
    }

    /// Count a subtree at most once per accepted episode. Prefer the largest
    /// cumulative reduction when replacing an expanded subtree by a call.
    pub fn remember(&mut self, d: &Discovery) {
        let mut found = BTreeMap::new();
        self.collect(d.candidate.root, &mut found);
        for (text, id) in found {
            self.occurrences.entry(text).or_insert((id, 0)).1 += 1;
        }
        self.operator = self.occurrences.iter()
            .filter(|(_, (_, n))| *n >= 2)
            .max_by_key(|(_, (id, n))| (self.costs[*id] - 2) * n)
            .map(|(name, &(body, _))| Operator { body, definition: name.clone() });
    }

    fn eval(&self, c: &Candidate, op: Option<&Operator>, p: Point) -> i64 {
        let mut v = self.library.evaluate(c.root, p);
        for _ in 0..c.depth {
            v = self.library.evaluate(op.unwrap().body, (v, v));
        }
        if let Some((sign, axis)) = c.tail {
            v = super::combine(sign, v, self.library.evaluate(axis, p));
        }
        v
    }

    fn candidates(&self) -> Vec<Candidate> {
        let mut all = Vec::new();
        let mut seen = BTreeSet::new();
        for (root, m) in self.library.0.iter().enumerate() {
            let cost = self.costs[root];
            // Two applications to a small input tree keep expanded arithmetic bounded.
            all.push(Candidate { root, depth: 0, tail: None, cost, values: m.values });
        }
        if let Some(op) = &self.operator {
            for root in 0..self.library.count() {
                for depth in 1..=2 {
                    for tail in [None, Some(('+', 0)), Some(('-', 0)), Some(('+', 1)), Some(('-', 1))] {
                        let cost = self.costs[root] + depth + 2 * usize::from(tail.is_some());
                        if cost > 8 || self.costs[root] > 4 || self.costs[op.body] > 6 {
                            continue;
                        }
                        let mut c = Candidate { root, depth, tail, cost, values: [0; SIZE] };
                        c.values = std::array::from_fn(|i| self.eval(&c, Some(op), point(i)));
                        all.push(c);
                    }
                }
            }
        }
        all.sort_by_key(|c| c.cost);
        all.retain(|c| seen.insert(c.values));
        all
    }

    /// Give a control observer exactly the same denoised interventions.
    pub fn compatible(&self, evidence: &[(Point, i64)]) -> usize {
        let indexed: Vec<_> = evidence.iter().map(|&(p, v)| {
            let i = (0..SIZE).find(|&i| point(i) == p).expect("intervention outside grid");
            (i, v)
        }).collect();
        self.candidates().iter().filter(|c| {
            indexed.iter().all(|&(i, v)| c.values[i] == v)
        }).count()
    }

    /// Five usable samples per intervention, at most nine attempts. A median
    /// tolerates two arbitrarily corrupted readings per five usable samples.
    pub fn study(&self, mut sense: impl FnMut(Point) -> Option<i64>) -> Option<Discovery> {
        let mut pool = self.candidates();
        let mut used = BTreeSet::new();
        let mut missing = 0;
        let mut evidence = Vec::new();
        let mut alternatives = 0;
        loop {
            let i = if used.is_empty() {
                0
            } else if pool.len() > 1 {
                (0..SIZE).filter(|i| !used.contains(i)).min_by_key(|&i| {
                    let mut bins = BTreeMap::new();
                    for c in &pool {
                        *bins.entry(c.values[i]).or_insert(0usize) += 1;
                    }
                    (*bins.values().max().unwrap(), i)
                })?
            } else if used.len() < 7 {
                [48, 6, 42, 24, 11, 33, 17].into_iter().find(|i| !used.contains(i))?
            } else {
                break;
            };
            used.insert(i);
            let mut readings = Vec::new();
            for _ in 0..9 {
                match sense(point(i)) {
                    Some(v) => readings.push(v),
                    None => missing += 1,
                }
                if readings.len() == 5 {
                    break;
                }
            }
            if readings.len() != 5 {
                return None;
            }
            readings.sort_unstable();
            evidence.push((point(i), readings[2]));
            pool.retain(|c| c.values[i] == readings[2]);
            if pool.is_empty() {
                return None;
            }
            if used.len() == 1 {
                alternatives = pool.len();
            }
        }
        let c = pool.pop()?;
        let mut formula = self.library.render(c.root);
        for _ in 0..c.depth {
            formula = format!("F({formula})");
        }
        if let Some((sign, axis)) = c.tail {
            formula = format!("({formula} {sign} {})", self.library.render(axis));
        }
        Some(Discovery {
            formula, cost: c.cost, probes: used.len(), missing, alternatives,
            calls: c.depth, evidence, candidate: c, operator: self.operator.clone(),
        })
    }
}
