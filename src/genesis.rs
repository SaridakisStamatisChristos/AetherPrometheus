//! Finite mathematical cultures. A symbol denotes a tested action on ordered states.
use std::collections::{BTreeMap, BTreeSet};

pub const N: usize = 13;
pub type Effect = [usize; N];

/// Recover directed distance from the unique source of a chain.
pub fn coordinates(edges: &[(usize,usize)]) -> Option<Effect> {
    let mut next = [None; N];
    let mut incoming = [false; N];
    for &(a,b) in edges {
        if a >= N || b >= N || incoming[b] || next[a].replace(b).is_some() { return None; }
        incoming[b] = true;
    }
    let mut state = incoming.iter().position(|v| !v)?;
    let mut rank = [N; N];
    for i in 0..N {
        if rank[state] != N { return None; }
        rank[state] = i;
        if i+1 < N { state = next[state]?; }
    }
    next[state].is_none().then_some(rank)
}

pub fn normalize(rank: Effect, local: Effect) -> Effect {
    let mut out = [0; N];
    for i in 0..N { out[rank[i]] = rank[local[i]]; }
    out
}

pub fn compose(first: Effect, second: Effect) -> Effect {
    first.map(|x| second[x])
}

#[derive(Clone)]
pub struct Symbol {
    pub name: String,
    pub effect: Effect,
    pub definition: String,
}

pub struct Claim {
    pub left: String,
    pub right: String,
    pub counterexample: Option<usize>,
}

#[derive(Clone)]
pub struct Culture {
    prefix: String,
    pub symbols: Vec<Symbol>,
    pub generation: usize,
}

impl Culture {
    pub fn new(prefix: &str, primitives: &[Effect]) -> Self {
        let symbols = primitives.iter().enumerate().map(|(i,&effect)| {
            assert!(effect.iter().all(|&x| x<N));
            Symbol { name: format!("{prefix}{i}"), effect, definition: "input".into() }
        }).collect();
        Self { prefix: prefix.into(), symbols, generation: 0 }
    }

    pub fn translate(&self, effect: Effect) -> Option<&str> {
        self.symbols.iter().find(|s| s.effect==effect).map(|s| s.name.as_str())
    }

    /// A sparse agreement generates a conjecture. Full enumeration decides it.
    pub fn conjectures(&self) -> Vec<Claim> {
        let mut representatives = BTreeMap::new();
        let mut claims = Vec::new();
        for (i,a) in self.symbols.iter().enumerate() {
            for (j,b) in self.symbols.iter().enumerate() {
                let v = compose(a.effect,b.effect);
                let key = [v[0],v[4],v[8],v[12]];
                let &(p,q,w) = representatives.entry(key).or_insert((i,j,v));
                if (p,q) != (i,j) {
                    claims.push(Claim {
                        left: format!("{}.{}",a.name,b.name),
                        right: format!("{}.{}",self.symbols[p].name,self.symbols[q].name),
                        counterexample: (0..N).find(|&x| v[x]!=w[x]),
                    });
                }
            }
        }
        claims
    }

    /// Generate a curriculum from the current frontier. Prefer operations
    /// that open previously unreachable effects in one more composition.
    pub fn evolve(&mut self, seed: &mut u64, selected: bool) -> usize {
        let mut known: BTreeSet<_> = self.symbols.iter().map(|s| s.effect).collect();
        let mut frontier = Vec::new();
        for a in &self.symbols {
            for b in &self.symbols {
                let effect = compose(a.effect,b.effect);
                if known.insert(effect) {
                    frontier.push((effect,format!("{}.{}",a.name,b.name)));
                }
            }
        }
        let mut survivors = Vec::new();
        for _ in 0..2 {
            if frontier.is_empty() { break; }
            let mut candidates = Vec::new();
            for _ in 0..8.min(frontier.len()) {
                *seed = seed.wrapping_mul(6364136223846793005).wrapping_add(1);
                let index = (*seed >> 32) as usize % frontier.len();
                let (v,def) = frontier.swap_remove(index);
                let score = if selected {
                    self.symbols.iter().flat_map(|s| [compose(v,s.effect),compose(s.effect,v)])
                        .filter(|w| !known.contains(w)).collect::<BTreeSet<_>>().len()
                } else { 0 };
                candidates.push((score,v,def));
            }
            let (_,effect,definition) = candidates.into_iter().max_by_key(|c| c.0).unwrap();
            let name = format!("{}{}", self.prefix,self.symbols.len()+survivors.len());
            survivors.push(Symbol {name,effect,definition});
        }
        self.generation += 1;
        let n = survivors.len();
        self.symbols.extend(survivors);
        n
    }

    pub fn exchange(&mut self, other: &Self) -> usize {
        let before = self.symbols.len();
        for s in &other.symbols {
            if self.translate(s.effect).is_none() {
                self.symbols.push(Symbol {name: format!("{}{}",self.prefix,self.symbols.len()),
                    effect:s.effect,definition:format!("import:{}",s.name)});
            }
        }
        self.symbols.len()-before
    }

    pub fn hypotheses(&self) -> BTreeSet<Effect> {
        let mut out = BTreeSet::new();
        for a in &self.symbols {
            out.insert(a.effect);
            for b in &self.symbols { out.insert(compose(a.effect,b.effect)); }
        }
        out
    }
}

pub fn identify(pool: &BTreeSet<Effect>, budget: usize, mut read: impl FnMut(usize)->usize) -> Option<Effect> {
    let mut live: Vec<_> = pool.iter().collect();
    for _ in 0..budget {
        if live.len()<=1 { break; }
        let x = (0..N).min_by_key(|&i| {
            let mut bins = [0usize; N];
            for v in &live { bins[v[i]]+=1; }
            bins.into_iter().max().unwrap()
        })?;
        let y = read(x);
        live.retain(|v| v[x]==y);
    }
    match live.as_slice() { [v] => Some(**v), _ => None }
}
