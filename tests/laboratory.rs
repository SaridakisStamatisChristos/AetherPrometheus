use aether_prometheus::laboratory::{Laboratory, Outcome, Policy};

#[test]
fn respects_budget_and_distinguishes_abstention() {
    let lab = Laboratory::default();
    let mut calls = 0;
    for budget in 0..4 {
        let r = lab.run(5, budget, Policy::Active, |_, h| { calls += 1; h[2] });
        assert_eq!(r.experiments.len(), budget);
        assert!(r.outcomes.iter().all(|o| *o == Outcome::Unfinished));
    }
    assert_eq!(calls, 6);
    let r = lab.run(1, 25, Policy::Active, |_, _| 4000);
    assert_eq!(r.outcomes, [Outcome::Refuted]);
}

#[test]
fn learns_lag_and_reloads_executable_vocabulary() {
    let mut lab = Laboratory::default();
    let f = |x: i64| x*x+1;
    let r = lab.run(3, 60, Policy::Active, |i,h| {
        f(h[2]) + if i == 0 { 0 } else { -2*h[2-i] }
    });
    for (i, &o) in r.outcomes.iter().enumerate() {
        let Outcome::Accepted(law) = o else { panic!("failed to identify lag") };
        assert_eq!(law.lag, i);
    }
    lab.advance(&r, true);
    assert_eq!(lab.vocabulary().len(), 1);
    let path = std::env::temp_dir().join(format!("v4-{}.memory", std::process::id()));
    lab.save(&path).unwrap();
    let loaded = Laboratory::load(&path).unwrap();
    assert_eq!(loaded.round(), 1);
    assert_eq!(lab.vocabulary(), loaded.vocabulary());
    let r = loaded.run(1, 25, Policy::Active, |_, h| f(f(h[2])) + h[0]);
    let Outcome::Accepted(law) = r.outcomes[0] else { panic!("transfer failed") };
    assert!(law.composed);
    assert_eq!(loaded.predict(law, [7,1,10]), f(f(10))+7);
    std::fs::write(&path, "lab4 1\n30 invented\n").unwrap();
    assert!(Laboratory::load(&path).is_err());
    std::fs::remove_file(path).unwrap();
}

#[test]
fn strict_checks_full_response_and_both_delays() {
    let lab = Laboratory::default();
    let r = lab.run(1, 32, Policy::Strict, |_, h| h[2]*h[2]+1+h[1]);
    assert!(matches!(r.outcomes[0], Outcome::Accepted(_)));
    for history in (-3..=3).map(|x| [0,0,x]).chain([[1,0,0],[0,1,0]]) {
        assert!(r.experiments.iter().any(|e| e.1 == history));
    }
    for phase in 0..5 {
        let r = lab.run(1, 32, Policy::Strict, |_,h| (h[2]+phase).rem_euclid(5)-2+h[0]);
        assert_eq!(r.outcomes, [Outcome::Refuted]);
    }
}
