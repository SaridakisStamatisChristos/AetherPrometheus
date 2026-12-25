//! An online skeptic. Only intervention outcomes enter this module.
use super::{questions, History, Laboratory, Law, Outcome, ResultSet, Task};
use std::collections::BTreeMap;

#[derive(Default, Clone, Copy)]
struct Record {
    attempts: usize,
    failures: usize,
}

impl Record {
    fn observe(&mut self, failed: bool) {
        self.attempts += 1;
        self.failures += usize::from(failed);
    }

    fn confidence(self) -> f64 {
        (self.attempts - self.failures + 1) as f64 / (self.attempts + 2) as f64
    }

    fn score(self, total: usize) -> f64 {
        if self.attempts == 0 { return f64::INFINITY; }
        1.0 - self.confidence() + (2.0 * (total as f64).ln() / self.attempts as f64).sqrt()
    }
}

#[derive(Default)]
pub struct Scientist {
    pub lab: Laboratory,
    pub boundary_probe: bool,
    records: BTreeMap<(usize, bool), Record>,
    arms: [Record; 3],
    doubts: BTreeMap<usize, usize>,
    archive: BTreeMap<(u64, usize), (Law, Vec<History>)>,
    audited: std::collections::BTreeSet<(u64, usize)>,
}

pub struct Review {
    pub result: ResultSet,
    pub confidence: Vec<Option<f64>>,
    pub replications: usize,
    pub retractions: usize,
    pub extra_checks: usize,
    pub demotions: usize,
    pub choices: [usize; 4],
}

impl Scientist {
    fn confidence(&self, law: Law) -> f64 {
        self.records.get(&(law.root, law.composed)).copied().unwrap_or_default().confidence()
    }

    fn strategy(&self) -> usize {
        let total = self.arms.iter().map(|r| r.attempts).sum::<usize>().max(1);
        (0..3).max_by(|&a, &b| self.arms[a].score(total).total_cmp(&self.arms[b].score(total))).unwrap()
    }

    fn withdraw(&mut self, law: Law) -> bool {
        let count = self.lab.support.get_mut(&law.root).expect("registered claim");
        *count -= 1;
        let demoted = *count == 1;
        if *count == 0 { self.lab.support.remove(&law.root); }
        *self.doubts.entry(law.root).or_default() += 1;
        demoted
    }

    /// Reopen an earlier acceptance once. The caller must charge this read
    /// and supply the original instrument, identified by (round, slot).
    pub fn revisit(&mut self, mut measure: impl FnMut(u64, usize, History) -> i64) -> Option<bool> {
        let (&key, (law, used)) = self.archive.iter()
            .filter(|(k, _)| !self.audited.contains(*k))
            .min_by(|(_, (a, _)), (_, (b, _))| self.confidence(*a).total_cmp(&self.confidence(*b)))?;
        let law = *law;
        let h = challenge(self.strategy(), used);
        let failed = measure(key.0, key.1, h) != self.lab.predict(law, h);
        self.audited.insert(key);
        if failed {
            self.archive.remove(&key);
            self.withdraw(law);
        }
        Some(failed)
    }

    pub fn accepted(&self) -> usize { self.archive.len() }

    /// The caller provides a primary and an independently reset replication channel.
    /// Both draw from the same hard intervention budget. Evaluation is external.
    pub fn investigate(&mut self, count: usize, budget: usize, adaptive: bool,
                       mut primary: impl FnMut(usize, History) -> i64,
                       mut replicate: impl FnMut(usize, History) -> i64) -> Review {
        let laws = self.lab.theories();
        let questions = questions();
        let values: Vec<Vec<_>> = questions.iter().map(|&h| {
            laws.iter().map(|&law| self.lab.predict(law, h)).collect()
        }).collect();
        let mut tasks: Vec<_> = (0..count).map(|_| Task::new(laws.len(), false)).collect();
        let mut review = Review {
            result: ResultSet { outcomes: vec![Outcome::Unfinished; count], experiments: Vec::new() },
            confidence: vec![None; count], replications: 0, retractions: 0,
            extra_checks: 0, demotions: 0, choices: [0; 4],
        };
        let mut pending = Vec::new();
        let mut reserved = 0;
        // Keep one replication credit per provisional claim. Prioritize a nearly
        // solved question, then minimax elimination and previously disputed roots.
        while review.result.experiments.len() + pending.len() + reserved < budget {
            let selected = (0..count).filter(|&i| tasks[i].live.len() > 1)
                .max_by_key(|&i| {
                    let t = &tasks[i];
                    let disputed = t.live.len() <= 8 && t.live.iter()
                        .any(|&id| self.doubts.contains_key(&laws[id].root));
                    (t.used.is_empty(), disputed, t.priority(), t.used.len())
                });
            let Some(i) = selected else { break; };
            let task = &mut tasks[i];
            let q = task.next;
            let value = primary(i, questions[q]);
            review.result.experiments.push((i, questions[q], value));
            task.update(q, value, &values);
            if task.live.is_empty() {
                review.result.outcomes[i] = Outcome::Refuted;
            } else if let [id] = task.live[..] {
                if review.result.experiments.len() + pending.len() < budget {
                    let law = laws[id];
                    *self.lab.support.entry(law.root).or_default() += 1;
                    let prior = self.confidence(law);
                    pending.push((i, law, prior));
                    if adaptive && prior < 0.95 {
                        reserved += if prior < 0.8 { 2 } else { 1 };
                    }
                }
            }
        }
        pending.sort_by(|a, b| a.2.total_cmp(&b.2));
        let mut spare = budget - review.result.experiments.len() - pending.len();
        for (i, law, prior) in pending {
            let task = &tasks[i];
            let mut used: Vec<_> = task.used.iter().map(|&q| questions[q]).collect();
            let mut failed = false;
            let extra = if adaptive && prior < 0.95 { spare.min(if prior < 0.8 { 2 } else { 1 }) } else { 0 };
            for check in 0..=extra {
                let arm = if adaptive { self.strategy() } else { 0 };
                let h = if check == 0 && self.boundary_probe {
                    [2,-1,if (i + self.lab.round() as usize) & 1 == 0 { 4 } else { -4 }]
                } else { challenge(arm, &used) };
                used.push(h);
                let actual = replicate(i, h);
                review.result.experiments.push((i, h, actual));
                review.replications += 1;
                review.choices[if self.boundary_probe && check == 0 { 3 } else { arm }] += 1;
                if check > 0 {
                    spare -= 1;
                    review.extra_checks += 1;
                }
                failed = actual != self.lab.predict(law, h);
                if !self.boundary_probe || check != 0 { self.arms[arm].observe(failed); }
                if failed { break; }
            }
            self.records.entry((law.root, law.composed)).or_default().observe(failed);
            review.confidence[i] = Some(prior);
            if failed {
                review.demotions += usize::from(self.withdraw(law));
                review.retractions += 1;
                review.result.outcomes[i] = Outcome::Refuted;
            } else {
                review.result.outcomes[i] = Outcome::Accepted(law);
                self.archive.insert((self.lab.round, i), (law, used));

            }
        }
        self.lab.round += 1;
        review
    }
}

// Vary the current input, separate memory effects, or maximize geometric distance.
fn challenge(arm: usize, used: &[History]) -> History {
    let mut best = None;
    for x in -3_i64..=3 {
        for (a,b) in [(0,0), (3,-2), (-3,2), (1,0), (0,1)] {
            let h = [a,b,x];
            if used.contains(&h) { continue; }
            let gap = used.iter().map(|p| (p[2]-x).abs()).min().unwrap();
            let distance = used.iter().map(|p| (p[0]-a).abs()+(p[1]-b).abs()+(p[2]-x).abs()).min().unwrap();
            let score = match arm {
                0 => (gap, i64::from(a == 0 && b == 0), distance),
                1 => (i64::from(a.abs()+b.abs() == 1), gap, distance),
                _ => (distance, gap, 0),
            };
            best = best.max(Some((score, h)));
        }
    }
    best.unwrap().1
}
