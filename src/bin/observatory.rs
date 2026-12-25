//! Long-lived algorithm worker. The coordinator persists the request stream.
use aether_prometheus::{academy::Academy, explorer, genesis, invention::Inventor,
    laboratory::{epistemic, Laboratory, Outcome, Policy}, point, research, Library};
use std::io::{self, BufRead, Write};

fn emit(name: &str, values: impl Iterator<Item=i64>) {
    let v: Vec<_> = values.map(|x| x.to_string()).collect();
    println!("{name}\t{}",v.join(" "));
}

fn main() {
    let base = Library::new(7);
    let mut revision = research::Scientist::default();
    let mut inventor = Inventor::default();
    let mut lab = Laboratory::default();
    let mut skeptic = epistemic::Scientist::default();
    let mut academy = Academy::primitive();
    let mut promoted = std::collections::BTreeSet::new();
    for line in io::stdin().lock().lines() {
        let line = line.unwrap();
        let data: Vec<i64> = line.split_whitespace().map(|s| s.parse().unwrap()).collect();
        let (engine,seed) = (data[0],data[1] as u64);
        let v = &data[2..];
        let read = |(x,y): (i64,i64)| v[((x+7)*15+y+7) as usize];
        let grid = || (-10_i64..=10).flat_map(|x| [-9,0,9].map(|y| (x,y)));
        match engine {
            1 => {
                let mut m = base.observer();
                while let Some(i) = m.propose() { m.observe(i,read(point(i))); }
                if let Some(name) = m.formula() {
                    emit(&name,grid().map(|p|m.predict(p).unwrap()));
                } else { println!("?"); }
            }
            2 => {
                if let Some(t) = revision.discover(read).theory {
                    emit(&revision.formula(t),grid().map(|p|revision.predict(t,p)));
                } else { println!("?"); }
            }
            3 => {
                if let Some(d) = inventor.study(|p| Some(read(p))) {
                    emit(&d.formula,grid().map(|p|d.predict(&inventor,p)));
                    inventor.remember(&d);
                } else { println!("?"); }
            }
            4 | 5 => {
                let sense = |_:usize,[a,b,x]:[i64;3]| v[((a+3)*49+(b+3)*7+x+3) as usize];
                let r = if engine==4 {
                    let r = lab.run(1,12,Policy::Active,sense);
                    lab.advance(&r,true);
                    r
                } else {
                    skeptic.investigate(1,12,true,sense,sense).result
                };
                if let Outcome::Accepted(t) = r.outcomes[0] {
                    let l = if engine==4 { &lab } else { &skeptic.lab };
                    emit(&format!("lag {} gain {}",t.lag,t.gain),(-10..=10).flat_map(|x|
                        [[-7,1,x],[2,-5,x],[0,0,x]]).map(|p| l.predict(t,p)));
                } else { println!("?"); }
            }
            6 => {
                let r = explorer::explore(explorer::Mode::Exchange,21,|x| v[(x+10) as usize]);
                if r.status==explorer::Status::Identified {
                    emit("threshold correction",grid().map(|(x,y)| *r.counterfactual(x,y).first().unwrap()));
                } else { println!("?"); }
            }
            7 => {
                let map = std::array::from_fn(|i| v[i] as usize);
                let weights = if seed & 1 == 0 { [1,1,1,1] } else { [2,3,1,1] };
                let f = academy.inquire(weights,7,|i|map[i]);
                if let Some(id) = f.id {
                    let c = &academy.concepts[id];
                    emit(&c.name,c.levels.iter().map(|&x| x as i64));
                    if academy.audit(id,&map).is_ok() && promoted.insert(id) { academy.promote(id); }
                } else { println!("?"); }
            }
            8 | 9 => {
                let actions: Vec<genesis::Effect> = v[13..].as_chunks::<13>().0.iter()
                    .map(|w|std::array::from_fn(|i|w[i] as usize)).collect();
                let mut c = genesis::Culture::new("K",&actions);
                let mut rng = seed;
                if engine==8 { for _ in 0..3 { c.evolve(&mut rng,true); } }
                let pool = c.hypotheses();
                let answer = if engine==8 {
                    genesis::identify(&pool,5,|i| v[i] as usize).map(|a| a.to_vec())
                } else {
                    let dictionary = pool.iter().map(|a| a.to_vec()).collect();
                    aether_prometheus::civilization::identify(&dictionary,13,|i|v[i] as usize)
                };
                if let Some(t) = answer {
                    emit(&format!("{} operators",c.symbols.len()),t.iter().map(|&x|x as i64));
                } else { println!("?"); }
            }
            _ => panic!("unknown engine"),
        }
        io::stdout().flush().unwrap();
    }
}
