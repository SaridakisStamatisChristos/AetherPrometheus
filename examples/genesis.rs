use aether_prometheus::genesis::{coordinates,identify,normalize,Culture,Effect,N};
use std::io::{self, Read};

fn parse(line: &str) -> Effect {
    line.split_whitespace().map(|x| x.parse().unwrap()).collect::<Vec<_>>().try_into().unwrap()
}

fn encode(v: Effect) -> String {
    v.map(|x| x.to_string()).join(",")
}

fn uncovered(used: &[usize]) -> usize {
    (0..N).filter(|x| !used.contains(x)).max_by_key(|x|
        used.iter().map(|y| x.abs_diff(*y)).min().unwrap_or(N)
    ).unwrap()
}

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();
    let mut lines = input.lines();
    let seed: u64 = lines.next().unwrap().parse().unwrap();
    let mut cultures = Vec::new();
    for prefix in ["A","B"] {
        let edges: Vec<_> = (1..N).map(|_| {
            let (x,y) = lines.next().unwrap().split_once(' ').unwrap();
            (x.parse().unwrap(),y.parse().unwrap())
        }).collect();
        let rank = coordinates(&edges).expect("invalid order");
        let actions: Vec<_> = (0..5).map(|_| normalize(rank,parse(lines.next().unwrap()))).collect();
        cultures.push(Culture::new(prefix,&actions));
    }
    let worlds: Vec<_> = lines.map(parse).collect();
    let train = |mut c: Culture, mut rng, selection, rounds| {
        for _ in 0..rounds { c.evolve(&mut rng,selection); }
        c
    };
    let base = cultures.remove(0);
    let mut random_b = train(cultures[0].clone(),seed ^ 0xabcdef,false,8);
    let b = train(cultures.remove(0),seed ^ 0xabcdef,true,8);
    let a = train(base.clone(),seed,true,8);
    let random = train(base.clone(),seed,false,8);
    for c in [&a,&b] {
        for s in &c.symbols {
            println!("symbol {} {} {}",s.name,s.definition,encode(s.effect));
        }
        for claim in c.conjectures() {
            println!("claim {} {} {}",claim.left,claim.right,claim.counterexample.unwrap_or(N));
        }
    }
    for s in &a.symbols {
        if let Some(target) = b.translate(s.effect) {
            println!("translate {} {target}",s.name);
        }
    }
    random_b.exchange(&random);
    let mut shared = a.clone();
    shared.exchange(&b);
    let mut matched = a.clone();
    let mut rng = seed ^ 987654;
    while matched.symbols.len()<shared.symbols.len() {
        if matched.evolve(&mut rng,true)==0 { break; }
    }
    matched.symbols.truncate(shared.symbols.len());
    for (name,c) in [("base",base),("random",random),("selected",a),("matched",matched),("random_shared",random_b),("shared",shared.clone()),("checked",shared)] {
        let pool = c.hypotheses();
        println!("size {name} {} {}",c.symbols.len(),pool.len());
        for v in &worlds {
            let mut used = Vec::new();
            let mut answer = identify(&pool,5,|x| {used.push(x); v[x]});
            if name == "checked" {
                if let Some(prediction) = answer {
                    while used.len() < 5 {
                        let x = uncovered(&used);
                        used.push(x);
                        if prediction[x] != v[x] {
                            answer = None;
                            break;
                        }
                    }
                }
            }
            let reads = used.len();
            println!("forecast {name} {reads} {}",answer.map(encode).unwrap_or_else(|| "?".into()));
        }
    }
}
