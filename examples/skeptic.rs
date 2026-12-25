mod common;
use aether_prometheus::laboratory::{History, Outcome, Policy, epistemic::Scientist};
use common::{Random, World};

struct Instrument {
    base: World,
    novelty: usize,
}

impl Instrument {
    fn read(&self, h: History) -> i64 {
        let [a,b,x] = h;
        match self.novelty {
            0 => self.base.read(h),
            1 => x.abs() + 1 + b,
            2 => x.clamp(-2,2) + a,
            3 => x*x + 1 + (x.abs()-3).max(0) - b,
            4 => x + a*b,
            _ => (x-1).abs() + 2*a,
        }
    }
}

#[derive(Default)]
struct Metrics {
    solved: usize,
    wrong: usize,
    calls: usize,
    withdrawn: usize,
    demoted: usize,
    extra: usize,
    choices: [usize; 3],
    brier: f64,
    forecasts: usize,
    bins: [(usize, f64, usize); 10],
    blind: usize,
}

fn main() {
    for seed in [11_u64, 59, 167, 443, 941, 3343, 7853, 17239] {
        for mode in ["active", "strict", "fixed", "adaptive"] {
            let mut agent = Scientist::default();
            for phase in ["early", "late", "novel"] {
                let mut m = Metrics::default();
                for _ in 0..16 {
                    let mut rng = Random(seed ^ agent.lab.round().wrapping_mul(0x9e3779b97f4a7c15));
                    let worlds: Vec<_> = (0..32).map(|_| Instrument {
                        base: World::generate(&mut rng),
                        novelty: if phase == "novel" { 1 + rng.draw(5) } else { 0 },
                    }).collect();
                    let read = |i: usize, h| worlds[i].read(h);
                    let result = if mode == "active" || mode == "strict" {
                        let policy = if mode == "active" { Policy::Active } else { Policy::Strict };
                        let r = agent.lab.run(32,112,policy,read);
                        agent.lab.advance(&r,true);
                        r
                    } else {
                        let audit = agent.investigate(32,112,mode == "adaptive",read,read);
                        m.withdrawn += audit.retractions;
                        m.demoted += audit.demotions;
                        m.extra += audit.extra_checks;
                        for (sum, n) in m.choices.iter_mut().zip(audit.choices) { *sum += n; }
                        for (p, out) in audit.confidence.iter().zip(&audit.result.outcomes) {
                            if let Some(p) = p {
                                let ok = usize::from(matches!(out, Outcome::Accepted(_)));
                                m.brier += (p - ok as f64).powi(2);
                                m.forecasts += 1;
                                let bin = &mut m.bins[((p*10.0) as usize).min(9)];
                                bin.0 += 1;
                                bin.1 += p;
                                bin.2 += ok;
                            }
                        }
                        audit.result
                    };
                    assert!(result.experiments.len() <= 112);
                    m.calls += result.experiments.len();
                    for (i, outcome) in result.outcomes.into_iter().enumerate() {
                        let Outcome::Accepted(law) = outcome else { continue; };
                        let w = &worlds[i];
                        let mut valid = Random(rng.0.wrapping_add(i as u64));
                        let mut h = [0; 3];
                        let mut correct = w.novelty != 0 || w.base.delay == law.lag;
                        for _ in 0..64 {
                            h.rotate_left(1);
                            h[2] = [-10,-9,-8,-7,-6,-5,-4,4,5,6,7,8,9,10][valid.draw(14)];
                            correct &= agent.lab.predict(law,h) == w.read(h);
                        }
                        if correct { m.solved += 1; } else {
                            m.wrong += 1;
                            m.blind += usize::from(w.novelty == 3);
                        }
                    }
                }
                let gap: f64 = m.bins.iter().map(|(_, sum, hits)| (sum - *hits as f64).abs()).sum();
                println!("{seed} {mode} {phase} {} {} {} {} {} {} {} {} {} {} {} {} {}",
                    m.solved,m.wrong,m.calls,m.withdrawn,m.demoted,m.extra,m.choices[0],m.choices[1],
                    m.choices[2],m.forecasts,m.brier,gap,m.blind);
            }
        }
    }
}
