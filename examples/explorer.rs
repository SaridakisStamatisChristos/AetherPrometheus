use aether_prometheus::explorer::{explore, Mode, Status};

fn main() {
    for mode in [Mode::Fixed, Mode::Solo, Mode::Pooled, Mode::Exchange] {
        let mut totals = [0usize; 9];
        for side in [-1_i64,0,1] {
            for edge in 3..=10 {
                for power in 1..=3 {
                    for scale in [-2,-1,1,2] {
                        let world = |x: i64, previous: i64| {
                            let input = match side { -1 => -x, 0 => x.abs(), _ => x };
                            let mut extra = scale;
                            for _ in 0..power { extra *= (input-edge).max(0); }
                            x*x+1-previous+extra
                        };
                        let r = explore(mode, 21, |x| world(x,0));
                        assert!(r.readings.iter().all(|(x,_)| x.abs() <= 10));
                        assert!(r.readings.len() <= 21);
                        totals[3] += r.readings.len();
                        totals[4] += r.challenges;
                        totals[5] += r.refutations;
                        totals[6] += r.actuator_steps;
                        totals[7] += r.expansions;
                        match r.status {
                            Status::Identified => {
                                let ok = (-16_i64..=16).filter(|x| x.abs()>10).all(|x|
                                    [-5,0,5].into_iter().all(|p| {
                                        let predictions = r.counterfactual(x,p);
                                        predictions.len()==1 && predictions.contains(&world(x,p))
                                    }));
                                totals[usize::from(!ok)] += 1;
                            }
                            Status::Indistinguishable => totals[2] += 1,
                            Status::Unsupported => totals[8] += 1,
                            Status::Budget => panic!("budget exhausted"),
                        }
                    }
                }
            }
        }
        println!("EXPLORER {mode:?} correct={} wrong={} ambiguous={} probes={} challenges={} refutations={} steps={} expansions={} unsupported={}",
            totals[0],totals[1],totals[2],totals[3],totals[4],totals[5],totals[6],totals[7],totals[8]);
    }
}
