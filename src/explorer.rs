//! Finite-domain inquiry with explicit, irreducible ambiguity.
use std::collections::{BTreeMap, BTreeSet};

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum Mode { Fixed, Solo, Pooled, Exchange }

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum Status { Identified, Indistinguishable, Budget, Unsupported }

#[derive(Clone, Copy, Debug)]
struct Law {
    side: i64,
    edge: i64,
    power: u32,
    scale: i64,
}

impl Law {
    fn residual(self, x: i64) -> i64 {
        let v = if self.side == 0 { x.abs() } else { self.side*x };
        self.scale * (v-self.edge).max(0).pow(self.power)
    }
}

/// A program for a resettable actuator. A raw command moves at most three
/// units. The compiler builds shortest programs from shifts and doubling.
#[derive(Clone, Copy, Debug)]
pub enum Step { Shift(i64), Double }

#[derive(Clone, Debug)]
pub struct Instrument {
    pub program: Vec<Step>,
}

impl Instrument {
    pub fn execute(&self) -> i64 {
        self.program.iter().fold(0, |v, step| match step {
            Step::Shift(d) => v+d,
            Step::Double => 2*v,
        })
    }

    pub fn synthesize(target: i64, reach: i64) -> Option<Self> {
        if !(3..=10).contains(&reach) || !(-reach..=reach).contains(&target) { return None; }
        let mut queue = std::collections::VecDeque::from([Self { program: vec![] }]);
        let mut seen = BTreeSet::new();
        while let Some(p) = queue.pop_front() {
            let v = p.execute();
            if v.abs() > reach || !seen.insert(v) { continue; }
            if v == target { return Some(p); }
            for step in std::iter::once(Step::Double).chain((-3..=3).map(Step::Shift)) {
                let mut next = p.clone();
                next.program.push(step);
                queue.push_back(next);
            }
        }
        None
    }
}

pub struct Report {
    pub status: Status,
    pub readings: Vec<(i64, i64)>,
    pub reach: i64,
    pub expansions: usize,
    pub challenges: usize,
    pub refutations: usize,
    pub actuator_steps: usize,
    pub degree: u32,
    laws: Vec<Law>,
}

impl Report {
    pub fn remaining(&self) -> usize { self.laws.len() }

    /// Change the current input and previous input, holding the mechanism fixed.
    /// No reading is made. Empty and ambiguous sets are distinct.
    pub fn counterfactual(&self, x: i64, previous: i64) -> BTreeSet<i64> {
        assert!((-16..=16).contains(&x) && (-16..=16).contains(&previous));
        self.laws.iter().map(|l| x*x+1-previous+l.residual(x)).collect()
    }
}

struct Researcher {
    sides: Vec<i64>,
    laws: Vec<Law>,
    evidence: Vec<(i64,i64)>,
    degree: u32,
}

impl Researcher {
    fn new(sides: Vec<i64>) -> Self {
        let mut s = Self { sides, laws: vec![Law { side: 0, edge: 0, power: 1, scale: 0 }],
            evidence: vec![], degree: 0 };
        s.extend();
        s
    }

    // Multiply the positive-part feature by itself one more time only when
    // every current explanation fails. Replay all observations before admission.
    fn extend(&mut self) {
        self.degree += 1;
        for &side in &self.sides {
            for edge in 3..=10 {
                for scale in [-2,-1,1,2] {
                    let law = Law { side, edge, scale, power: self.degree };
                    if self.evidence.iter().all(|&(x,y)| law.residual(x) == y) {
                        self.laws.push(law);
                    }
                }
            }
        }
    }

    // Ask for a witness against the other scientist's leading proposal.
    fn challenge(&self, rival: &Self, reach: i64, seen: &BTreeSet<i64>) -> Option<i64> {
        let own = self.laws.first()?;
        let other = rival.laws.first()?;
        (-reach..=reach).filter(|x| !seen.contains(x))
            .max_by_key(|&x| (own.residual(x)-other.residual(x)).abs())
            .filter(|&x| own.residual(x) != other.residual(x))
    }

    fn observe(&mut self, x: i64, y: i64) {
        self.evidence.push((x,y));
        self.laws.retain(|l| l.residual(x) == y);
        while self.laws.is_empty() && self.degree < 3 { self.extend(); }
    }
}

fn split(laws: &[Law], reach: i64, seen: &BTreeSet<i64>) -> Option<i64> {
    (-reach..=reach).filter(|x| !seen.contains(x)).filter_map(|x| {
        let mut bins = BTreeMap::new();
        for law in laws { *bins.entry(law.residual(x)).or_insert(0usize) += 1; }
        (bins.len() > 1).then(|| (*bins.values().max().unwrap(), x.abs(), x))
    }).min().map(|(_,_,x)| x)
}

/// The sensor reports the response at previous input zero. The known
/// reference is x² + 1 - previous. Only its correction is unknown.
pub fn explore(mode: Mode, budget: usize, mut sensor: impl FnMut(i64) -> i64) -> Report {
    let mut a = Researcher::new(if matches!(mode, Mode::Pooled | Mode::Fixed) { vec![0,1,-1] } else { vec![0] });
    let mut b = Researcher::new(vec![1,-1]);
    let mut seen = BTreeSet::new();
    let mut r = Report { status: Status::Budget, readings: vec![], reach: 3, expansions: 0,
        challenges: 0, refutations: 0, actuator_steps: 0, degree: 1, laws: vec![] };
    loop {
        r.laws.clone_from(&a.laws);
        r.degree = a.degree;
        if mode == Mode::Exchange {
            r.laws.extend(b.laws.iter().copied().filter(|l| l.scale != 0));
            r.degree = r.degree.max(b.degree);
        }
        if r.laws.is_empty() { r.status = Status::Unsupported; break; }

        let request = if mode == Mode::Exchange {
            if seen.len() & 1 == 0 { a.challenge(&b,r.reach,&seen) }
            else { b.challenge(&a,r.reach,&seen) }
        } else { None };
        let mut contested = false;
        let target = if let Some(&x) = [-3,0,3].get(r.readings.len()) {
            x
        } else if let Some(x) = request.or_else(|| split(&r.laws, r.reach, &seen)) {
            x
        } else if (r.laws.len() == 1 || r.reach == 10 || mode == Mode::Fixed)
            && (a.degree < 3 || (mode == Mode::Exchange && b.degree < 3)) {
            // Search for observational aliases before claiming uniqueness.
            if a.degree < 3 { a.extend(); }
            if mode == Mode::Exchange && b.degree < 3 { b.extend(); }
            continue;
        } else if r.laws.len() > 1 {
            if mode == Mode::Fixed || r.reach == 10 {
                r.status = Status::Indistinguishable;
                break;
            }
            r.reach += 1;
            r.expansions += 1;
            continue;
        } else {
            // A singleton can still be a lower-degree alias. Seek a fresh
            // witness at either extreme before reporting it.
            let cap = if mode == Mode::Fixed { 3 } else { 10 };
            let Some(x) = [-cap,cap,1-cap,cap-1].into_iter().find(|x| !seen.contains(x)) else {
                r.status = Status::Identified;
                break;
            };
            if r.reach < cap { r.reach = cap; r.expansions += 1; }
            x
        };
        if r.readings.len() >= budget { break; }
        if mode == Mode::Exchange {
            if let (Some(left), Some(right)) = (a.laws.first(), b.laws.first()) {
                contested = left.residual(target) != right.residual(target);
            }
        }
        let device = Instrument::synthesize(target, r.reach).unwrap();
        let x = device.execute();
        r.actuator_steps += device.program.len();
        let y = sensor(x);
        let residual = y.checked_sub(x*x+1).unwrap_or(i64::MIN);
        if contested {
            r.challenges += 1;
            r.refutations += usize::from(a.laws[0].residual(x) != residual)
                + usize::from(b.laws[0].residual(x) != residual);
        }
        seen.insert(x);
        r.readings.push((x,y));
        a.observe(x,residual);
        if mode == Mode::Exchange { b.observe(x,residual); }
    }
    r
}
