//! Conservation discovery on a finite state lattice.
use super::{point, Library, SIZE};
use std::collections::{BTreeMap, BTreeSet};

pub type Map = [usize; SIZE];
pub type Genome = [i32; 4];

#[derive(Clone)]
pub struct Concept {
    pub name: String,
    pub levels: Map,
    pub parent: Option<usize>,
    diversity: i32,
    sizes: Map,
}

#[derive(Default)]
pub struct Academy {
    pub concepts: Vec<Concept>,
    seen: BTreeSet<Map>,
}

pub struct Finding {
    pub id: Option<usize>,
    pub questions: Vec<usize>,
    pub survivors: usize,
}

impl Academy {
    pub fn primitive() -> Self {
        let lib = Library::new(7);
        let mut a = Self::default();
        for (i,m) in lib.0.iter().enumerate() {
            a.insert(lib.render(i), m.values, None);
        }
        // Piecewise functions beyond arithmetic polynomials.
        for i in 0..lib.count() {
            let left = lib.render(i);
            if left.len() > 7 { continue; }
            for j in 0..i {
                let right = lib.render(j);
                if right.len() > 7 { continue; }
                let v = std::array::from_fn(|k| lib.0[i].values[k].max(lib.0[j].values[k]));
                a.insert(format!("max({left},{right})"), v, None);
            }
        }
        a
    }

    fn insert(&mut self, name: String, values: [i64; SIZE], parent: Option<usize>) {
        let mut ids = BTreeMap::new();
        let levels = values.map(|v| {
            let n = ids.len();
            *ids.entry(v).or_insert(n)
        });
        if ids.len() < 2 || ids.len() == SIZE || !self.seen.insert(levels) { return; }
        let mut counts = [0; SIZE];
        for i in levels { counts[i] += 1; }
        self.concepts.push(Concept { name, levels, parent, diversity: ids.len() as i32,
            sizes: levels.map(|i| counts[i]) });
    }

    /// Compose an inherited level function with a bounded coordinate transform.
    /// Each child is itself eligible for inheritance in a later generation.
    pub fn promote(&mut self, id: usize) {
        let levels = self.concepts[id].levels;
        for axis in 0..2 {
            for sign in [-1,1] {
                for wrap in [false,true] {
                    let values = std::array::from_fn(|i| {
                        let (x,y) = point(i);
                        let mut p = [x,y];
                        let z = p[axis] + sign*p[1-axis];
                        p[axis] = if wrap { (z+3).rem_euclid(7)-3 } else { z.clamp(-3,3) };
                        levels[((p[0]+3)*7+p[1]+3) as usize] as i64
                    });
                    let op = if wrap { "wrap" } else { "clip" };
                    self.insert(format!("{op}(C{id},axis={axis},sign={sign})"), values, Some(id));
                }
            }
        }
    }

    /// Select a state where the surviving partitions disagree over possible
    /// destinations. The sensor is never asked for unselected transitions.
    pub fn inquire(&self, g: Genome, budget: usize, mut sensor: impl FnMut(usize) -> usize) -> Finding {
        let mut live: Vec<_> = (0..self.concepts.len()).collect();
        let mut questions = Vec::new();
        while questions.len() < budget && !live.is_empty() {
            let best = (0..SIZE).filter(|i| !questions.contains(i)).max_by_key(|&i| {
                let (x,y) = point(i);
                let mut split = 0;
                for j in [SIZE-1-i, (i+7)%SIZE, (i+1)%SIZE, (i+17)%SIZE] {
                    let votes = live.iter().take(48).filter(|&&id| {
                        let c = &self.concepts[id];
                        c.levels[i] == c.levels[j]
                    }).count() as i32;
                    split += votes.min(live.len().min(48) as i32-votes);
                }
                let breadth: usize = live.iter().take(48).map(|&id| self.concepts[id].sizes[i]).sum();
                g[0]*split + g[1]*(x.abs()+y.abs()) as i32 + g[2]*(breadth/live.len().min(48)) as i32
            });
            let Some(i) = best else { break; };
            let j = sensor(i);
            questions.push(i);
            live.retain(|&id| self.concepts[id].levels[i] == self.concepts[id].levels[j]);
        }
        let id = live.iter().copied().max_by_key(|&id| {
            let c = &self.concepts[id];
            (g[3]*c.diversity, std::cmp::Reverse(id))
        });
        Finding { id, questions, survivors: live.len() }
    }

    pub fn audit(&self, id: usize, world: &Map) -> Result<(), usize> {
        let c = &self.concepts[id];
        match (0..SIZE).find(|&i| c.levels[i] != c.levels[world[i]]) {
            Some(i) => Err(i),
            None => Ok(()),
        }
    }

    pub fn fitness(&self, g: Genome, worlds: &[Map]) -> i32 {
        worlds.iter().map(|world| {
            let f = self.inquire(g, 7, |i| world[i]);
            match f.id {
                Some(id) if self.audit(id,world).is_ok() => self.concepts[id].diversity,
                Some(_) => -5,
                None => 0,
            }
        }).sum()
    }
}

impl Academy {
    /// Find a pair whose proposed state equivalence is most contested.
    /// Following one full orbit of the first state tests reachability of the second.
    pub fn objective(&self, claims: &BTreeSet<usize>) -> Option<(usize, usize)> {
        if claims.len() < 2 { return None; }
        let mut best = None;
        for i in 0..SIZE {
            for j in 0..i {
                let votes = claims.iter().filter(|&&id| {
                    let c = &self.concepts[id];
                    c.levels[i] == c.levels[j]
                }).count();
                let disagreement = votes.min(claims.len()-votes);
                if disagreement > 0 { best = best.max(Some((disagreement,i,j))); }
            }
        }
        best.map(|(_,i,j)| (i,j))
    }
}
