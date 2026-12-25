use aether_prometheus::academy::{Academy, Genome, Map};
use std::io::{self, Read};

fn worlds() -> Vec<Map> {
    let mut raw = String::new();
    io::stdin().read_to_string(&mut raw).unwrap();
    raw.lines().map(|line| {
        let v: Vec<usize> = line.split_whitespace().map(|s| s.parse().unwrap()).collect();
        v.try_into().unwrap()
    }).collect()
}

const BASE: Genome = [1,1,1,1];

fn main() {
    let args: Vec<_> = std::env::args().collect();
    let path = &args[2];
    let maps = worlds();
    let mut a = Academy::primitive();
    if args[1] == "train" {
        let mut graph = String::from("academy7\n");
        let mut population = vec![BASE, [0,-5,2,1], [4,0,0,-1], [-1,3,1,1]];
        let mut rng = 43_u64;
        let mut support = std::collections::BTreeMap::new();
        for (generation, batch) in maps.chunks(12).enumerate() {
            let mut ranked: Vec<_> = population.iter().enumerate()
                .map(|(i,&g)| (a.fitness(g,batch), i, g)).collect();
            ranked.sort_by_key(|r| std::cmp::Reverse(r.0));
            let (score, winner, g) = ranked[0];
            println!("GEN {generation} score={score} baseline={} strategy={g:?} concepts={}", a.fitness(BASE,batch), a.concepts.len());
            graph.push_str(&format!("winner {generation} {winner} {} {} {} {}\n",g[0],g[1],g[2],g[3]));
            for (i,strategy) in population.iter().enumerate() {
                graph.push_str(&format!("school G{generation}S{i} {strategy:?}\n"));
            }
            let mut promote = Vec::new();
            for (slot,world) in batch.iter().enumerate() {
                let mut claims = std::collections::BTreeSet::new();
                for (school, &strategy) in population.iter().enumerate() {
                    let f = a.inquire(strategy,7,|i|world[i]);
                    if let Some(id) = f.id {
                        graph.push_str(&format!("claims G{generation}S{school} W{generation}.{slot} C{id}\n"));
                        claims.insert(id);
                    }
                }
                if let Some((i,j)) = a.objective(&claims) {
                    let mut current = i;
                    let mut reached = false;
                    for _ in 0..world.len() {
                        current = world[current];
                        if current == j { reached = true; break; }
                        if current == i { break; }
                    }
                    graph.push_str(&format!("question W{generation}.{slot} {i} {j} {reached}\n"));
                    for &id in &claims {
                        let c = &a.concepts[id];
                        if reached != (c.levels[i] == c.levels[j]) {
                            graph.push_str(&format!("disagrees W{generation}.{slot} C{id} {i} {j}\n"));
                        }
                    }
                }
                for id in claims {
                    match a.audit(id,world) {
                        Err(i) => graph.push_str(&format!("refutes W{generation}.{slot} C{id} {i} {}\n",world[i])),
                        Ok(()) => {
                            graph.push_str(&format!("supports W{generation}.{slot} C{id}\n"));
                            let n = support.entry(id).or_insert(0);
                            *n += 1;
                            if *n == 2 { promote.push(id); }
                        }
                    }
                }
            }
            for id in promote {
                graph.push_str(&format!("promote {id}\n"));
                a.promote(id);
            }
            population.clear();
            for i in 0..6 {
                let parent = ranked[i%2];
                let mut child = parent.2;
                if i >= 2 {
                    rng = rng.wrapping_mul(6364136223846793005).wrapping_add(1);
                    let axis = (rng >> 32) as usize % 4;
                    child[axis] = ((rng >> 40)%11) as i32-5;
                }
                graph.push_str(&format!("inherits G{}S{i} G{generation}S{}\n",generation+1,parent.1));
                population.push(child);
            }
        }
        for (id,c) in a.concepts.iter().enumerate() {
            graph.push_str(&format!("concept C{id} {}\n",c.name));
            if let Some(p) = c.parent { graph.push_str(&format!("derived C{id} C{p}\n")); }
        }
        std::fs::write(path,graph).unwrap();
    } else {
        let raw = std::fs::read_to_string(path).unwrap();
        assert_eq!(raw.lines().next(),Some("academy7"));
        let mut g = BASE;
        for line in raw.lines() {
            if let Some(s) = line.strip_prefix("promote ") { a.promote(s.parse().unwrap()); }
            if line.starts_with("winner ") {
                g = line.split_whitespace().skip(3).map(|s| s.parse().unwrap()).collect::<Vec<_>>().try_into().unwrap();
            }
            if let Some(s) = line.strip_prefix("concept C") {
                let (id, name) = s.split_once(' ').unwrap();
                assert_eq!(a.concepts[id.parse::<usize>().unwrap()].name,name);
            }
        }
        let fresh = Academy::primitive();
        for (name,school,strategy) in [("base",&fresh,BASE),("strategy",&fresh,g),("memory",&a,BASE),("both",&a,g)] {
            for world in &maps {
                let f = school.inquire(strategy,7,|i|world[i]);
                let signature = f.id.map(|id| school.concepts[id].levels.map(|n| n.to_string()).join(",")).unwrap_or_default();
                println!("{name} {} {signature}",f.questions.len());
            }
        }
    }
}
