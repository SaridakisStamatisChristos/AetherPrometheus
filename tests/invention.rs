use aether_prometheus::invention::Inventor;
use std::collections::BTreeSet;

#[test]
fn missing_sensor_abstains_in_nine_attempts() {
    let a = Inventor::default();
    let mut attempts = 0;
    assert!(a.study(|_| {
        attempts += 1;
        None
    }).is_none());
    assert_eq!(attempts, 9);
}

#[test]
fn two_bad_readings_and_one_dropout_do_not_change_the_result() {
    let a = Inventor::default();
    let mut points = BTreeSet::new();
    let mut count = 0;
    let d = a.study(|p| {
        points.insert(p);
        count += 1;
        match count % 6 {
            1 => None,
            2 => Some(i64::MAX),
            3 => Some(i64::MIN),
            _ => Some(p.0 + p.1),
        }
    }).unwrap();
    assert_eq!(d.probes, points.len());
    assert_eq!(d.probes, d.missing);
    assert_eq!(d.cost, 3);
    assert!(d.alternatives > 1);
    assert!(points.iter().any(|(x, y)| x != y));
    assert_eq!(d.predict(&a, (8, -4)), 4);
}

#[test]
fn a_repeated_subtree_becomes_a_parameterized_call() {
    let mut a = Inventor::default();
    let one = a.study(|(x, y)| Some((1 - x*x).abs() + y)).unwrap();
    a.remember(&one);
    assert!(a.operator().is_none());
    let two = a.study(|(x, y)| Some((1 - y*y).abs() + x)).unwrap();
    a.remember(&two);
    let definition = a.operator().unwrap().definition.clone();
    assert!(definition.contains("abs") && definition.contains('t'));
    let f = |z: i64| (1 - z*z).abs();
    let composed = a.study(|(x,y)| Some(f(f(x-y)) + x)).unwrap();
    assert_eq!(composed.calls, 2);
    assert_eq!(composed.predict(&a, (10,-10)), f(f(20)) + 10);
    assert_eq!(one.predict(&a, (9,3)), 83);
}
