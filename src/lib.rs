//! Exact, finite-domain symbolic discovery. The observer never receives a world.
use std::collections::{HashMap, HashSet};

pub type Point = (i64, i64);
pub const WIDTH: usize = 7;
pub const SIZE: usize = WIDTH * WIDTH;
type Signature = [i64; SIZE];

pub fn point(index: usize) -> Point {
    assert!(index < SIZE);
    ((index / WIDTH) as i64 - 3, (index % WIDTH) as i64 - 3)
}

#[derive(Clone, Copy)]
enum Expr {
    X,
    Y,
    Zero,
    One,
    Abs(usize),
    Binary(char, usize, usize),
}

struct Model {
    expr: Expr,
    values: Signature,
}

/// Each arena index refers only to earlier nodes. At nine nodes or fewer,
/// all intermediate values on [-10,10]^2 fit comfortably in i64.
pub struct Library(Vec<Model>);

impl Library {
    pub fn new(limit: usize) -> Self {
        assert!((1..=9).contains(&limit));
        let mut models = Vec::new();
        let mut seen = HashSet::new();
        let mut layers: Vec<std::ops::Range<usize>> = vec![0..0; limit + 1];
        for cost in 1..=limit {
            let start = models.len();
            let mut add = |expr, values, arena: &mut Vec<Model>| {
                if seen.insert(values) {
                    arena.push(Model { expr, values });
                }
            };
            if cost == 1 {
                add(Expr::X, std::array::from_fn(|i| point(i).0), &mut models);
                add(Expr::Y, std::array::from_fn(|i| point(i).1), &mut models);
                add(Expr::Zero, [0; SIZE], &mut models);
                add(Expr::One, [1; SIZE], &mut models);
            }
            for a in layers[cost - 1].clone() {
                let values = models[a].values.map(i64::abs);
                add(Expr::Abs(a), values, &mut models);
            }
            for left in 1..cost {
                for a in layers[left].clone() {
                    for b in layers[cost - left - 1].clone() {
                        for op in ['+', '-', '*'] {
                            if op != '-' && b < a {
                                continue;
                            }
                            let values = std::array::from_fn(|i| {
                                combine(op, models[a].values[i], models[b].values[i])
                            });
                            add(Expr::Binary(op, a, b), values, &mut models);
                        }
                    }
                }
            }
            layers[cost] = start..models.len();
        }
        Self(models)
    }

    pub fn count(&self) -> usize {
        self.0.len()
    }

    fn evaluate(&self, id: usize, p: Point) -> i64 {
        match self.0[id].expr {
            Expr::X => p.0,
            Expr::Y => p.1,
            Expr::Zero => 0,
            Expr::One => 1,
            Expr::Abs(a) => self.evaluate(a, p).abs(),
            Expr::Binary(op, a, b) => combine(op, self.evaluate(a, p), self.evaluate(b, p)),
        }
    }

    fn render(&self, id: usize) -> String {
        match self.0[id].expr {
            Expr::X => "x".into(),
            Expr::Y => "y".into(),
            Expr::Zero => "0".into(),
            Expr::One => "1".into(),
            Expr::Abs(a) => format!("abs({})", self.render(a)),
            Expr::Binary(op, a, b) => format!("({} {} {})", self.render(a), op, self.render(b)),
        }
    }

    pub fn observer(&self) -> Observer<'_> {
        Observer {
            library: self,
            live: (0..self.count()).collect(),
        }
    }
}

fn combine(op: char, a: i64, b: i64) -> i64 {
    match op {
        '+' => a + b,
        '-' => a - b,
        '*' => a * b,
        _ => unreachable!(),
    }
}

pub struct Observer<'a> {
    library: &'a Library,
    live: Vec<usize>,
}

impl Observer<'_> {
    pub fn remaining(&self) -> usize {
        self.live.len()
    }

    /// Minimize the maximum number of survivors, breaking ties by the
    /// expected number under a uniform prior, then by grid order.
    pub fn propose(&self) -> Option<usize> {
        if self.remaining() < 2 {
            return None;
        }
        let mut bins = HashMap::new();
        (0..SIZE).min_by_key(|&i| {
            bins.clear();
            let (mut worst, mut sum) = (0, 0);
            for &id in &self.live {
                let n = bins.entry(self.library.0[id].values[i]).or_insert(0_u64);
                sum += 2 * *n + 1;
                *n += 1;
                worst = worst.max(*n);
            }
            (worst, sum, i)
        })
    }

    pub fn observe(&mut self, i: usize, value: i64) {
        assert!(i < SIZE);
        self.live.retain(|&id| self.library.0[id].values[i] == value);
    }

    pub fn formula(&self) -> Option<String> {
        match self.live.as_slice() {
            [id] => Some(self.library.render(*id)),
            _ => None,
        }
    }

    pub fn predict(&self, p: Point) -> Option<i64> {
        assert!((-10..=10).contains(&p.0) && (-10..=10).contains(&p.1));
        match self.live.as_slice() {
            [id] => Some(self.library.evaluate(*id, p)),
            _ => None,
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn identify_every_signature_and_match_independent_probe_counts() {
        let lib = Library::new(7);
        let mut histogram = [0; 6];
        for (id, model) in lib.0.iter().enumerate() {
            let mut observer = lib.observer();
            let mut probes = 0;
            while let Some(i) = observer.propose() {
                let before = observer.remaining();
                observer.observe(i, model.values[i]);
                assert!(observer.remaining() < before);
                probes += 1;
            }
            assert_eq!(observer.live, [id]);
            histogram[probes] += 1;
        }
        assert_eq!(histogram, [0, 13, 373, 578, 129, 8]);
    }
}
pub mod research;
pub mod invention;
pub mod laboratory;
pub mod explorer;
pub mod academy;
pub mod genesis;
pub mod civilization;
