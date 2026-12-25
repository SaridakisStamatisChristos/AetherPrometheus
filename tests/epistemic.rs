use aether_prometheus::laboratory::{History, Outcome, epistemic::Scientist};

fn signal(_: usize, h: History) -> i64 { h[2]*h[2]+1 }

#[test]
fn old_claim_can_lose_its_support_and_disable_composition() {
    let mut a = Scientist::default();
    let r = a.investigate(2, 32, true, signal, signal);
    assert_eq!(a.accepted(), 2);
    assert_eq!(a.lab.vocabulary().len(), 1);
    assert_eq!(a.revisit(|round,i,h| {
        assert_eq!(round, 0);
        assert!(r.result.experiments.iter().all(|&(j,p,_)| j != i || h != p));
        signal(i,h)+1
    }), Some(true));
    assert_eq!(a.accepted(), 1);
    assert!(a.lab.vocabulary().is_empty());
    assert_eq!(a.revisit(|_,i,h| signal(i,h)), Some(false));
    assert_eq!(a.revisit(|_,_,_| unreachable!()), None);
}

#[test]
fn replication_failures_never_survive() {
    let mut a = Scientist::default();
    let r = a.investigate(3, 48, true, signal, |i,h| signal(i,h)+1);
    assert_eq!(r.retractions, 3);
    assert!(r.result.outcomes.iter().all(|o| *o == Outcome::Refuted));
    assert_eq!(a.accepted(), 0);
    assert!(a.lab.vocabulary().is_empty());
}

#[test]
fn no_unpaid_measurements_even_at_tiny_budgets() {
    for budget in 0..36 {
        let calls = std::cell::Cell::new(0);
        let read = |i,h| { calls.set(calls.get()+1); signal(i,h) };
        let r = Scientist::default().investigate(8,budget,true,read,read);
        assert_eq!(r.result.experiments.len(), calls.get());
        assert!(calls.get() <= budget);
    }
}

#[test]
fn confidence_adjusts_verification_cost() {
    let mut a = Scientist::default();
    let first = a.investigate(1, 16, true, signal, signal);
    assert_eq!(first.confidence, [Some(0.5)]);
    assert_eq!(first.extra_checks, 2);
    for _ in 0..24 {
        a.investigate(1, 16, true, signal, signal);
    }
    let late = a.investigate(1, 16, true, signal, signal);
    assert!(late.confidence[0].unwrap() > 0.95);
    assert_eq!(late.replications, 1);
}
