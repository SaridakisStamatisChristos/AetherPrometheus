//! Independent instrument. The observer receives only a fallible sensor callback.
use aether_prometheus::invention::Inventor;
use aether_prometheus::Point;

fn mechanism(family: usize, z: i64) -> i64 {
    match family {
        0 => (1 - z * z).abs(),
        1 => z * z * z,
        2 => z * z + 1,
        _ => unreachable!(),
    }
}

fn transition(family: usize, variant: usize, (x, y): Point) -> i64 {
    let input = if variant < 4 { x + y } else { x - y };
    let feedback = [x, -x, y, -y][variant % 4];
    mechanism(family, mechanism(family, input)) + feedback
}

fn sensor(mut seed: u64, law: impl Fn(Point) -> i64) -> impl FnMut(Point) -> Option<i64> {
    let mut slot = 0;
    move |p| {
        if slot == 0 {
            seed = seed.wrapping_mul(6364136223846793005).wrapping_add(1);
        }
        let channel = (slot + (seed >> 32) % 6) % 6;
        slot = (slot + 1) % 6;
        match channel {
            0 => None,
            1 => Some(law(p) + 37),
            2 => Some(law(p) - 13),
            _ => Some(law(p)),
        }
    }
}

fn train(family: usize) -> Inventor {
    let mut agent = Inventor::default();
    for axis in 0..2 {
        let lesson = agent.study(sensor(42, |(x, y)| {
            if axis == 0 { mechanism(family, x) + y } else { mechanism(family, y) + x }
        })).unwrap();
        agent.remember(&lesson);
    }
    agent
}

fn main() {
    let cold = Inventor::default();
    let mut cold_solved = 0;
    let mut probes = 0;
    let mut cold_fit = 0;
    let mut unrelated_fit = 0;
    let mut missing = 0;
    for family in 0..3 {
        let agent = train(family);
        let unrelated = train((family + 1) % 3);
        println!("family={family} F(t)={}", agent.operator().unwrap().definition);
        for variant in 0..8 {
            let seed = (100 * family + variant) as u64;
            let law = |p| transition(family, variant, p);
            let fresh = cold.study(sensor(seed, law));
            let learned = agent.study(sensor(seed, law)).expect("transfer failed");
            assert_eq!(agent.compatible(&learned.evidence), 1);
            cold_fit += usize::from(cold.compatible(&learned.evidence) > 0);
            unrelated_fit += usize::from(unrelated.compatible(&learned.evidence) > 0);
            let mut cold_ok = fresh.is_some();
            for x in -10_i64..=10 {
                for y in -10_i64..=10 {
                    if x.abs().max(y.abs()) <= 3 {
                        continue;
                    }
                    let p = (x, y);
                    let actual = law(p);
                    assert_eq!(learned.predict(&agent, p), actual);
                    cold_ok &= fresh.as_ref().is_some_and(|d| d.predict(&cold, p) == actual);
                }
            }
            cold_solved += usize::from(cold_ok);
            assert_eq!(learned.calls, 2);
            probes += learned.probes;
            missing += learned.missing;
            println!("world={family}.{variant} probes={} competitors={} cost={} rule={}",
                learned.probes, learned.alternatives, learned.cost, learned.formula);
            // Controlled state transition on a 21-state ring. Never reset a
            // prediction to ground truth inside a rollout.
            for start in [-9, -4, 5, 10] {
                let (mut real, mut predicted) = (start, start);
                for step in 0..32 {
                    let control = (step * 13 + start + 10) % 21 - 10;
                    real = (law((real, control)) + 10).rem_euclid(21) - 10;
                    predicted = (learned.predict(&agent, (predicted, control)) + 10).rem_euclid(21) - 10;
                    assert_eq!(real, predicted);
                }
            }
        }
    }
    println!("matched evidence: cold_fit={cold_fit} unrelated_fit={unrelated_fit}");
    assert_eq!((cold_solved, cold_fit, unrelated_fit), (0, 0, 0));
    println!("transfer=24/24 cold={cold_solved}/24 holdout=9408 rollouts=3072 probes={probes} missing={missing}");
}
