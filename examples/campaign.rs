mod common;
use common::{Random, World};
use aether_prometheus::laboratory::{Laboratory, Outcome, Policy};
use std::io;
use std::path::PathBuf;

const WORLDS: usize = 32;
const BUDGET: usize = 112;

#[derive(Default)]
struct Score {
    solved: usize,
    composed: usize,
    delayed: usize,
    rejected: usize,
    outside_rejected: usize,
    unfinished: usize,
    false_accept: usize,
    probes: usize,
    outside: usize,
}

fn main() -> io::Result<()> {
    let args: Vec<_> = std::env::args().skip(1).collect();
    let rounds = args.first().map_or(16, |s| s.parse::<usize>().expect("round count"));
    let seed = args.get(1).map_or(42, |s| s.parse::<u64>().expect("seed"));
    let dir = args.get(2).map(PathBuf::from);
    if let Some(p) = &dir { std::fs::create_dir_all(p)?; }
    for (name, policy, retain) in [
        ("active", Policy::Active, true),
        ("fresh", Policy::Active, false),
        ("rotation", Policy::Rotation, true),
        ("strict", Policy::Strict, true),
    ] {
        let path = dir.as_ref().map(|p| p.join(format!("{seed}-{name}.memory")));
        let mut lab = match &path {
            Some(p) if p.try_exists()? => Laboratory::load(p)?,
            _ => Laboratory::default(),
        };
        let start = lab.round();
        let initial = lab.vocabulary().len();
        let mut s = Score::default();
        for _ in 0..rounds {
            let mut rng = Random(seed ^ lab.round().wrapping_mul(0x9e3779b97f4a7c15));
            let worlds: Vec<_> = (0..WORLDS).map(|_| World::generate(&mut rng)).collect();
            let result = lab.run(WORLDS, BUDGET, policy, |i,h| worlds[i].read(h));
            assert!(result.experiments.len() <= BUDGET);
            s.probes += result.experiments.len();
            lab.advance(&result, retain);
            for (i, (w, outcome)) in worlds.iter().zip(result.outcomes).enumerate() {
                let mut validation = Random(rng.0.wrapping_add(i as u64));
                s.outside += usize::from(w.kind == 2);
                match outcome {
                    Outcome::Refuted => {
                        s.rejected += 1;
                        s.outside_rejected += usize::from(w.kind == 2);
                    }
                    Outcome::Unfinished => s.unfinished += 1,
                    Outcome::Accepted(law) => {
                        let mut state = [0; 2];
                        let mut history = [0; 3];
                        let mut correct = true;
                        for _ in 0..64 {
                            let x = [-10,-9,-8,-7,-6,-5,-4,4,5,6,7,8,9,10][validation.draw(14)];
                            history.rotate_left(1);
                            history[2] = x;
                            let prediction = lab.predict(law, history);
                            correct &= prediction == w.step(&mut state, x);
                        }
                        if correct && law.lag == w.delay {
                            s.solved += 1;
                            s.composed += usize::from(w.kind == 1);
                            s.delayed += usize::from(w.delay > 0);
                        } else { s.false_accept += 1; }
                    }
                }
            }
        }
        if let Some(p) = &path { lab.save(p)?; }
        println!("LAB seed={seed} mode={name} start={start} rounds={rounds} worlds={} probes={} solved={} composed={} delayed={} rejected={} outside_rejected={} outside={} unfinished={} false_accept={} initial={initial} final={}",
            rounds*WORLDS, s.probes, s.solved, s.composed, s.delayed, s.rejected,
            s.outside_rejected, s.outside, s.unfinished, s.false_accept, lab.vocabulary().len());
    }
    Ok(())
}
