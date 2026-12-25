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

#[test]
fn ambiguity_includes_higher_degrees_at_the_frontier() {
    let r = explore(Mode::Exchange,21,|x| x*x+1+(x.abs()-9).max(0));
    assert_eq!(r.status,Status::Indistinguishable);
    assert_eq!(r.remaining(),3);
    assert_eq!(r.counterfactual(12,0),[148,154,172].into());
}

#[test]
fn complete_grid_oracle_checks_every_claim_and_prediction_set() {
    use std::collections::{BTreeMap, BTreeSet};
    // Build complete signatures independently via repeated multiplication.
    let mut classes = BTreeMap::<Vec<i64>,Vec<Vec<i64>>>::new();
    for side in [-1,0,1] {
        for edge in 3..=10 {
            for degree in 1..=3 {
                for scale in [-2,-1,1,2] {
                    let row: Vec<_> = (-16_i64..=16).map(|x| {
                        let z = if side == 0 { x.abs() } else { side*x };
                        let mut v = scale;
                        for _ in 0..degree { v *= (z-edge).max(0); }
                        v+x*x+1
                    }).collect();
                    classes.entry(row[6..=26].to_vec()).or_default().push(row);
                }
            }
        }
    }
    let base: Vec<_> = (-16_i64..=16).map(|x| x*x+1).collect();
    classes.get_mut(&base[6..=26]).unwrap().push(base);
    for (signature, rows) in classes {
        for mode in [Mode::Pooled,Mode::Exchange] {
            let r = explore(mode,21,|x| signature[(x+10) as usize]);
            assert_eq!(r.remaining(),rows.len());
            assert_eq!(r.status,if rows.len()==1 {Status::Identified} else {Status::Indistinguishable});
            for x in -16..=16 {
                let possible: BTreeSet<_> = rows.iter().map(|row| row[(x+16) as usize]-2).collect();
                assert_eq!(r.counterfactual(x,2),possible);
            }
        }
    }
}

#[test]
fn fixed_and_pooled_start_with_the_same_correction_families() {
    let r = explore(Mode::Fixed,21,|x| x*x+1);
    assert_eq!(r.remaining(),289);
    assert_eq!(r.reach,3);
}

#[test]
fn exchange_spends_no_extra_reads_on_the_shared_record() {
    let law = |x: i64| x*x+1-2*(x-5).max(0).pow(3);
    let r = explore(Mode::Exchange,21,law);
    assert_eq!(r.status,Status::Identified);
    assert_eq!(r.counterfactual(13,0),[law(13)].into());
    let xs: std::collections::BTreeSet<_> = r.readings.iter().map(|p| p.0).collect();
    assert_eq!(xs.len(), r.readings.len());
}
