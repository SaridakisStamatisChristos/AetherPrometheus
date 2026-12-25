mod common;
use aether_prometheus::laboratory::{History, Outcome, Policy, epistemic::Scientist};
use common::{Random, World};

struct Instrument {
    base: World,
    novelty: usize,
}

impl Instrument {
    // Independent closed-form instrument for replication. It does not call
    // the primary simulator or the observer's expression evaluator.
    fn replica(&self, [a,b,x]: History) -> i64 {
        match self.novelty {
            1 => x.max(-x) + b + 1,
            2 => a + x.signum() * x.abs().min(2),
            3 | 6 => {
                let edge = if self.novelty == 3 { 3 } else { 5 };
                x.pow(2) - b + 1 + x.abs().saturating_sub(edge).max(0)
            }
            4 => a*b + x,
            5 => 2*a + (1-x).abs(),
            _ => {
                let w = &self.base;
                let transform = |z: i64| match w.shape {
                    0 => 1 + z.pow(2),
                    1 => ((z-1)*(z+1)).abs(),
                    2 => z.pow(3),
                    3 => z*(z-1),
                    4 => z*(z+1),
                    _ => (z-1)*(z+1),
                };
                let y = if w.kind == 2 {
                    let u = x+w.offset;
                    u - 5*u.div_euclid(5) - 2
                } else { (0..=w.kind).fold(x, |v, _| transform(v)) };
                y + [0,b,a][w.delay] * w.gain
            }
        }
    }

    fn read(&self, h: History) -> i64 {
        let [a,b,x] = h;
        match self.novelty {
            0 => self.base.read(h),
            1 => x.abs() + 1 + b,
            2 => x.clamp(-2,2) + a,
            3 => x*x + 1 + (x.abs()-3).max(0) - b,
            4 => x + a*b,
            6 => x*x + 1 + (x.abs()-5).max(0) - b,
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
    choices: [usize; 4],
    brier: f64,
    forecasts: usize,
    bins: [(usize, f64, usize); 10],
    blind: usize,
    revisits: usize,
    revoked: usize,
}

fn main() {
    for seed in [17_u64, 79, 181, 479, 983, 3511, 7993, 17431] {
        for mode in ["active", "strict", "fixed", "adaptive", "boundary"] {
            let mut agent = Scientist::default();
            agent.boundary_probe = mode == "boundary";
            let adaptive = matches!(mode, "adaptive" | "boundary");
            let mut past: Vec<Vec<Instrument>> = Vec::new();
            for phase in ["early", "late", "novel"] {
                let mut m = Metrics::default();
                for _ in 0..16 {
                    let mut rng = Random(seed ^ agent.lab.round().wrapping_mul(0x9e3779b97f4a7c15));
                    let worlds: Vec<_> = (0..32).map(|_| Instrument {
                        base: World::generate(&mut rng),
                        novelty: if phase == "novel" { 1 + rng.draw(6) } else { 0 },
                    }).collect();
                    // Cross-check instrumentation offline on a disjoint diagnostic
                    // history. No answers are returned to either policy.
                    for w in &worlds {
                        let diagnostic = [2,-3,1];
                        assert_eq!(w.read(diagnostic), w.replica(diagnostic));
                    }
                    let read = |i: usize, h| worlds[i].read(h);
                    let mut budget = 112;
                    if adaptive {
                        for _ in 0..2 {
                            if let Some(revoked) = agent.revisit(|round, i, h| past[round as usize][i].replica(h)) {
                                budget -= 1;
                                m.calls += 1;
                                m.revisits += 1;
                                m.revoked += usize::from(revoked);
                            }
                        }
                    }
                    let result = if mode == "active" || mode == "strict" {
                        let policy = if mode == "active" { Policy::Active } else { Policy::Strict };
                        let r = agent.lab.run(32,112,policy,read);
                        agent.lab.advance(&r,true);
                        r
                    } else {
                        let audit = agent.investigate(32,budget,adaptive,read,|i,h| worlds[i].replica(h));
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
                    assert!(result.experiments.len() <= budget);
                    m.calls += result.experiments.len();
                    for (i, outcome) in result.outcomes.into_iter().enumerate() {
                        let Outcome::Accepted(law) = outcome else { continue; };
                        let w = &worlds[i];
                        let mut valid = Random(rng.0.wrapping_add(i as u64));
                        let mut h = [0; 3];
                        let mut correct = w.novelty != 0 || w.base.delay == law.lag;
                        for _ in 0..64 {
                            h.rotate_left(1);
                            h[2] = [-10,-9,-8,-7,-6,-5,5,6,7,8,9,10][valid.draw(12)];
                            correct &= agent.lab.predict(law,h) == w.read(h);
                        }
                        if correct { m.solved += 1; } else {
                            m.wrong += 1;
                            m.blind += usize::from(matches!(w.novelty, 3 | 6));
                        }
                    }
                    past.push(worlds);
                }
                let gap: f64 = m.bins.iter().map(|(_, sum, hits)| (sum - *hits as f64).abs()).sum();
                println!("{seed} {mode} {phase} {} {} {} {} {} {} {} {} {} {} {} {} {} {} {} {}",
                    m.solved,m.wrong,m.calls,m.withdrawn,m.demoted,m.extra,m.choices[0],m.choices[1],
                    m.choices[2],m.forecasts,m.brier,gap,m.blind,m.revisits,m.revoked,m.choices[3]);
            }
        }
    }
}
