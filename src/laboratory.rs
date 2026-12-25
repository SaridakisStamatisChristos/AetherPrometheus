//! Budgeted system identification from resettable, three-step input histories.
//! World generation and validation belong to the caller.
use super::Library;
use std::collections::{BTreeMap, BTreeSet};
use std::io::{self, ErrorKind};
use std::path::Path;

pub type History = [i64; 3];

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub struct Law {
    root: usize,
    pub composed: bool,
    pub lag: usize,
    pub gain: i64,
}

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum Outcome {
    Accepted(Law),
    Refuted,
    Unfinished,
}

pub struct ResultSet {
    pub outcomes: Vec<Outcome>,
    pub experiments: Vec<(usize, History, i64)>,
}

pub struct Laboratory {
    lib: Library,
    roots: Vec<usize>,
    support: BTreeMap<usize, u64>,
    round: u64,
}

impl Default for Laboratory {
    fn default() -> Self {
        let lib = Library::new(6);
        let roots = (0..lib.count()).filter(|&i| {
            let text = lib.render(i);
            text.contains('x') && !text.contains('y')
        }).collect();
        Self { lib, roots, support: BTreeMap::new(), round: 0 }
    }
}

impl Laboratory {
    pub fn round(&self) -> u64 { self.round }

    pub fn vocabulary(&self) -> Vec<String> {
        self.support.iter().filter(|(_, n)| **n >= 2)
            .map(|(&id, _)| self.lib.render(id)).collect()
    }

    pub fn predict(&self, law: Law, h: History) -> i64 {
        assert!(h.iter().all(|v| (-10..=10).contains(v)));
        let f = |x| self.lib.evaluate(law.root, (x, 0));
        let v = f(h[2]);
        (if law.composed { f(v) } else { v }) + law.gain * h[2 - law.lag]
    }

    fn theories(&self) -> Vec<Law> {
        let mut pool = Vec::new();
        let mut seen = BTreeSet::new();
        for composed in [false, true] {
            for &root in &self.roots {
                if composed && self.support.get(&root).copied().unwrap_or(0) < 2 {
                    continue;
                }
                let mut law = Law { root, composed, lag: 0, gain: 0 };
                let signature: [i64; 7] = std::array::from_fn(|i| self.predict(law, [0,0,i as i64-3]));
                if !seen.insert(signature) { continue; }
                pool.push(law);
                for lag in 1..=2 {
                    for gain in [-2, -1, 1, 2] {
                        law.lag = lag;
                        law.gain = gain;
                        pool.push(law);
                    }
                }
            }
        }
        pool
    }

    /// The budget counts complete interventions. Each resets the hidden state,
    /// applies three inputs and reads the last output only.
    pub fn run(&self, count: usize, budget: usize, policy: Policy,
               mut instrument: impl FnMut(usize, History) -> i64) -> ResultSet {
        let laws = self.theories();
        let questions = questions();
        let values: Vec<Vec<_>> = questions.iter().map(|&h| {
            laws.iter().map(|&law| self.predict(law, h)).collect()
        }).collect();
        let mut tasks: Vec<_> = (0..count).map(|_| Task::new(laws.len(), matches!(policy, Policy::Strict))).collect();
        let mut experiments = Vec::new();
        let mut cursor = 0;
        for _ in 0..budget {
            let selected = match policy {
                Policy::Active | Policy::Strict => (0..count).filter(|&i| tasks[i].open())
                    .max_by_key(|&i| tasks[i].priority()),
                Policy::Rotation => (0..count).map(|i| (cursor+i)%count).find(|&i| tasks[i].open()),
            };
            let Some(i) = selected else { break; };
            cursor = (i+1)%count;
            let task = &mut tasks[i];
            let q = task.next;
            let value = instrument(i, questions[q]);
            experiments.push((i, questions[q], value));
            task.update(q, value, &values);
        }
        let outcomes = tasks.iter().map(|t| match &t.live[..] {
            [] => Outcome::Refuted,
            [id] if !t.open() => Outcome::Accepted(laws[*id]),
            _ => Outcome::Unfinished,
        }).collect();
        ResultSet { outcomes, experiments }
    }

    /// Commit once at the batch boundary. No evaluation labels are consumed.
    pub fn advance(&mut self, result: &ResultSet, retain: bool) {
        if retain {
            for outcome in &result.outcomes {
                if let Outcome::Accepted(law) = outcome {
                    *self.support.entry(law.root).or_default() += 1;
                }
            }
        }
        self.round += 1;
    }

    pub fn save(&self, path: &Path) -> io::Result<()> {
        use std::io::Write;
        let tmp = path.with_file_name(format!(".lab-{}.tmp", std::process::id()));
        let mut f = std::fs::OpenOptions::new().write(true).create_new(true).open(&tmp)?;
        let result = (|| {
            writeln!(f, "lab4 {}", self.round)?;
            for (&id, n) in &self.support {
                writeln!(f, "{n} {}", self.lib.render(id))?;
            }
            f.sync_all()?;
            drop(f);
            std::fs::rename(&tmp, path)
        })();
        if result.is_err() { let _ = std::fs::remove_file(tmp); }
        result
    }

    pub fn load(path: &Path) -> io::Result<Self> {
        let raw = std::fs::read_to_string(path)?;
        let bad = || io::Error::new(ErrorKind::InvalidData, "invalid laboratory memory");
        if !raw.ends_with('\n') { return Err(bad()); }
        let mut lines = raw.lines();
        let round = lines.next().and_then(|s| s.strip_prefix("lab4 "))
            .and_then(|s| s.parse().ok()).ok_or_else(bad)?;
        let mut lab = Self { round, ..Self::default() };
        for line in lines {
            let (n, name) = line.split_once(' ').ok_or_else(bad)?;
            let n = n.parse::<u64>().map_err(|_| bad())?;
            let id = lab.roots.iter().copied().find(|&i| lab.lib.render(i) == name).ok_or_else(bad)?;
            if n == 0 || lab.support.insert(id, n).is_some() { return Err(bad()); }
        }
        Ok(lab)
    }
}

#[derive(Clone, Copy)]
pub enum Policy { Active, Rotation, Strict }

fn questions() -> Vec<History> {
    let mut list = vec![[2,-3,3], [-3,1,-2], [1,-2,0], [3,0,-3]];
    for x in -3..=3 {
        for h in [[0,0,x], [1,0,x], [0,1,x], [-2,3,x]] {
            if !list.contains(&h) { list.push(h); }
        }
    }
    list
}

struct Task {
    live: Vec<usize>,
    used: BTreeSet<usize>,
    next: usize,
    worst: usize,
    confirmations: usize,
    strict: bool,
}

impl Task {
    fn new(n: usize, strict: bool) -> Self {
        Self { strict, live: (0..n).collect(), used: BTreeSet::new(), next: 0, worst: 0, confirmations: 0 }
    }

    // Seven zero-history readings isolate the input response. The two
    // impulses at x=0 separately test both possible memory positions.
    fn outstanding(&self) -> Option<usize> {
        [4, 8, 12, 16, 20, 24, 28, 17, 18].into_iter().find(|i| !self.used.contains(i))
    }

    fn open(&self) -> bool {
        !self.live.is_empty() && (self.live.len() > 1 || if self.strict {
            self.outstanding().is_some()
        } else {
            self.confirmations < 2
        })
    }

    fn priority(&self) -> (bool, usize, usize) {
        // Finish a falsification check first. Otherwise prefer the largest
        // guaranteed fractional reduction in the number of viable hypotheses.
        let n = self.live.len();
        (n == 1, (n-self.worst)*10000/n, n)
    }

    fn update(&mut self, q: usize, observed: i64, values: &[Vec<i64>]) {
        self.used.insert(q);
        if self.live.len() == 1 { self.confirmations += 1; }
        self.live.retain(|&id| values[q][id] == observed);
        if !self.open() { return; }
        let available = (0..values.len()).filter(|i| !self.used.contains(i));
        if self.live.len() == 1 {
            self.next = if self.strict { self.outstanding().unwrap() } else { available.min().unwrap() };
            self.worst = 1;
            return;
        }
        let (worst, next) = available.map(|i| {
            let mut bins = BTreeMap::new();
            for &id in &self.live {
                *bins.entry(values[i][id]).or_insert(0usize) += 1;
            }
            (*bins.values().max().unwrap(), i)
        }).min().unwrap();
        self.worst = worst;
        self.next = next;
    }
}
pub mod epistemic;
