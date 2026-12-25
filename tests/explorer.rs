use aether_prometheus::explorer::{explore, Instrument, Mode, Status};

#[test]
fn actuator_obeys_limits() {
    for x in -10..=10 {
        let p = Instrument::synthesize(x,10).unwrap();
        assert_eq!(p.execute(), x);
        assert!(p.program.len() <= 4);
    }
    assert!(Instrument::synthesize(4,3).is_none());
}

#[test]
fn recovers_both_prior_thresholds() {
    for k in [3,5] {
        let law = |x: i64| x*x+1+(x.abs()-k).max(0);
        let blind = explore(Mode::Fixed,21,law);
        assert_eq!(blind.status,Status::Indistinguishable);
        assert!(blind.counterfactual(12,1).len()>1);
        let r = explore(Mode::Exchange,21,law);
        assert_eq!(r.status,Status::Identified);
        assert_eq!(r.counterfactual(12,1),[law(12)-1].into());
    }
}

#[test]
fn admits_ignorance_and_accounts_for_every_read() {
    let mut n = 0;
    let r = explore(Mode::Exchange,2,|x| { n+=1; x*x+1 });
    assert_eq!((n,r.status),(2,Status::Budget));
    let r = explore(Mode::Exchange,21,|x| x*x+1);
    assert_eq!(r.status,Status::Indistinguishable);
    assert!(r.counterfactual(14,0).len()>1);
    let r = explore(Mode::Exchange,21,|_| 9999);
    assert_eq!(r.status,Status::Unsupported);
    assert!(r.counterfactual(14,0).is_empty());
}
