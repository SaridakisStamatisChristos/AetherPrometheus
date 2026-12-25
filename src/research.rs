//! An experimenter sees one measurement at a time. Only the evaluator sees labels.
use super::{point, Library, Point};
use std::collections::BTreeMap;
use std::io::{self, ErrorKind};
use std::path::Path;

pub fn domain() -> impl Iterator<Item = Point> {
    (-7..=7).flat_map(|x| (-7..=7).map(move |y| (x, y)))
}

#[derive(Clone, Copy, PartialEq, Eq, Debug)]
struct Feature {
    axis: usize,
    threshold: i64,
    power: u32,
}

impl Feature {
    fn value(self, (x, y): Point) -> i64 {
        let v = [x, -x, y, -y, x.abs(), y.abs()][self.axis];
        (v - self.threshold).max(0).pow(self.power)
    }

    fn name(self) -> String {
        let v = ["x", "-x", "y", "-y", "abs(x)", "abs(y)"][self.axis];
        format!("max(0, {v} - {})^{}", self.threshold, self.power)
    }
}

#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub struct Theory {
    base: usize,
    term: Option<(Feature, i64)>,
}

#[derive(Clone, Debug)]
pub struct Trial {
    pub point: Point,
    pub observed: i64,
    pub expected: Option<i64>,
}

#[derive(Clone, Debug)]
pub struct Report {
    pub theory: Option<Theory>,
    pub trials: Vec<Trial>,
    pub recognized: bool,
    pub reused_feature: bool,
    pub initial: String,
}

pub struct Scientist {
    lib: Library,
    archive: Vec<Theory>,
    vocabulary: Vec<Feature>,
    history: String,
}

impl Default for Scientist {
    fn default() -> Self {
        Self {
            lib: Library::new(7),
            archive: Vec::new(),
            vocabulary: Vec::new(),
            history: "prometheus-2\n".into(),
        }
    }
}

impl Scientist {
    pub fn knowledge(&self) -> (usize, usize) {
        (self.archive.len(), self.vocabulary.len())
    }

    pub fn predict(&self, t: Theory, p: Point) -> i64 {
        assert!((-10..=10).contains(&p.0) && (-10..=10).contains(&p.1));
        self.lib.evaluate(t.base, p) + t.term.map_or(0, |(f, scale)| scale * f.value(p))
    }

    pub fn formula(&self, t: Theory) -> String {
        let mut text = self.lib.render(t.base);
        if let Some((f, scale)) = t.term {
            text.push_str(&format!(" + {scale} * {}", f.name()));
        }
        text
    }

    // Construct competing extensions which vanish on the central square.
    // Previously learned subexpressions are tried before freshly composed ones.
    fn extensions(&self, base: usize) -> Vec<Theory> {
        let mut features = self.vocabulary.clone();
        for axis in 0..6 {
            for threshold in 3..=5 {
                for power in 1..=2 {
                    let f = Feature { axis, threshold, power };
                    if !features.contains(&f) {
                        features.push(f);
                    }
                }
            }
        }
        let mut pool = vec![Theory { base, term: None }];
        for f in features {
            for scale in [1, -1, 2, -2] {
                pool.push(Theory { base, term: Some((f, scale)) });
            }
        }
        for &t in &self.archive {
            if t.base == base && !pool.contains(&t) {
                pool.push(t);
            }
        }
        pool.sort_by_key(|t| !self.archive.contains(t));
        pool
    }

    // A promoted feature is a basis function with a free integer coefficient.
    // Once a probe activates it, the residual fixes that coefficient uniquely.
    fn fit_memory(&self, base: usize, trials: &[Trial], pool: &mut Vec<Theory>) {
        let last = trials.last().unwrap();
        let delta = i128::from(last.observed) - i128::from(self.lib.evaluate(base, last.point));
        for &f in &self.vocabulary {
            let v = i128::from(f.value(last.point));
            if v == 0 || delta == 0 || delta % v != 0 {
                continue;
            }
            let Ok(scale) = i32::try_from(delta / v) else { continue; };
            let t = Theory { base, term: Some((f, i64::from(scale))) };
            if !pool.contains(&t) && trials.iter().all(|r| self.predict(t, r.point) == r.observed) {
                pool.push(t);
            }
        }
    }

    // Prefer a probe that could disprove the current explanation in as many
    // alternatives as possible. Break ties by worst remaining class size.
    fn challenge(&self, pool: &[Theory]) -> Point {
        domain().max_by_key(|&p| {
            let prediction = self.predict(pool[0], p);
            let mut bins = BTreeMap::new();
            for &t in pool {
                *bins.entry(self.predict(t, p)).or_insert(0usize) += 1;
            }
            (pool.len() - bins[&prediction], pool.len() - bins.values().max().unwrap())
        }).unwrap()
    }

    pub fn discover(&mut self, mut measure: impl FnMut(Point) -> i64) -> Report {
        let mut trials = Vec::new();
        let mut mind = self.lib.observer();
        while let Some(i) = mind.propose() {
            let p = point(i);
            let observed = measure(p);
            trials.push(Trial { point: p, observed, expected: None });
            mind.observe(i, observed);
        }
        let mut pool = match mind.live.as_slice() {
            [base] => self.extensions(*base),
            _ => Vec::new(),
        };
        let initial = pool.first().map(|&t| self.formula(t)).unwrap_or_default();
        while pool.len() > 1 {
            let p = self.challenge(&pool);
            let expected = Some(self.predict(pool[0], p));
            let observed = measure(p);
            trials.push(Trial { point: p, observed, expected });
            let base = pool[0].base;
            pool.retain(|&t| self.predict(t, p) == observed);
            self.fit_memory(base, &trials, &mut pool);
        }
        let theory = pool.first().copied();
        let mut recognized = false;
        let mut reused_feature = false;
        if let Some(t) = theory {
            recognized = self.archive.contains(&t);
            if !recognized {
                self.archive.push(t);
            }
            if let Some((f, _)) = t.term {
                reused_feature = self.vocabulary.contains(&f);
                if !reused_feature {
                    self.vocabulary.push(f);
                }
            }
        }
        for trial in &trials {
            let (x, y) = trial.point;
            self.history.push_str(&format!("{x} {y} {}\n", trial.observed));
        }
        self.history.push_str(".\n");
        Report { theory, trials, recognized, reused_feature, initial }
    }

    /// Check a live stream. A mismatch invalidates the current regime.
    pub fn monitor(&self, t: Theory, p: Point, observed: i64) -> bool {
        self.predict(t, p) != observed
    }

    pub fn save(&self, path: &Path) -> io::Result<()> {
        let tmp = path.with_file_name(format!(".prometheus-{}.tmp", std::process::id()));
        let mut file = std::fs::OpenOptions::new().write(true).create_new(true).open(&tmp)?;
        use std::io::Write;
        let result = (|| {
            file.write_all(self.history.as_bytes())?;
            file.sync_all()?;
            drop(file);
            std::fs::rename(&tmp, path)
        })();
        if result.is_err() {
            let _ = std::fs::remove_file(tmp);
        }
        result
    }

    /// Rebuild knowledge from observations, never trusting serialized model IDs.
    pub fn load(path: &Path) -> io::Result<Self> {
        let raw = std::fs::read_to_string(path)?;
        let invalid = || io::Error::new(ErrorKind::InvalidData, "invalid experiment journal");
        let body = raw.strip_prefix("prometheus-2\n").ok_or_else(invalid)?;
        if !body.is_empty() && !body.ends_with(".\n") {
            return Err(invalid());
        }
        let mut scientist = Self::default();
        let mut previous = None;
        for episode in body.split_terminator(".\n") {
            let mut lines = episode.lines();
            if episode.starts_with("! ") {
                let t = previous.ok_or_else(invalid)?;
                let line = lines.next().ok_or_else(invalid)?;
                let nums: Vec<i64> = line[2..].split_whitespace()
                    .map(str::parse).collect::<Result<_, _>>().map_err(|_| invalid())?;
                let [x, y, value] = nums[..] else { return Err(invalid()); };
                if !(-7..=7).contains(&x) || !(-7..=7).contains(&y)
                    || !scientist.monitor(t, (x, y), value) {
                    return Err(invalid());
                }
                scientist.history.push_str(&format!("! {x} {y} {value}\n"));
            }
            let mut bad = false;
            previous = scientist.discover(|_| {
                let mut fields = lines.next().unwrap_or("").split_whitespace();
                let value = fields.nth(2).and_then(|v| v.parse::<i64>().ok());
                bad |= value.is_none();
                value.unwrap_or_default()
            }).theory;
            if bad || lines.next().is_some() {
                return Err(invalid());
            }
        }
        if raw != scientist.history {
            return Err(invalid());
        }
        Ok(scientist)
    }
}

/// The caller supplies an instrument, never a regime boundary or world ID.
#[derive(Default)]
pub struct Tracker {
    pub active: Option<Theory>,
    pub changes: usize,
    pub checks: usize,
}

impl Tracker {
    pub fn tick(&mut self, agent: &mut Scientist, mut read: impl FnMut(Point) -> i64) -> Option<Report> {
        if let Some(t) = self.active {
            let i = self.checks % 225;
            let p = ((i / 15) as i64 - 7, (i % 15) as i64 - 7);
            self.checks += 1;
            let observed = read(p);
            if !agent.monitor(t, p, observed) {
                return None;
            }
            self.changes += 1;
            agent.history.push_str(&format!("! {} {} {observed}\n", p.0, p.1));
        }
        let report = agent.discover(read);
        self.active = report.theory;
        Some(report)
    }
}
