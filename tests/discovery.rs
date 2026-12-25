use aether_prometheus::{point, Library, SIZE};

#[test]
fn learns_from_interventions_then_extrapolates() {
    let lib = Library::new(7);
    let mut mind = lib.observer();
    assert!(mind.predict((1, 2)).is_none());
    let mut probes = Vec::new();
    while let Some(i) = mind.propose() {
        assert!(!probes.contains(&i));
        probes.push(i);
        let before = mind.remaining();
        let (x, y) = point(i);
        mind.observe(i, x * x + y * y);
        assert!(mind.remaining() < before);
    }
    assert!(probes.len() < SIZE);
    for x in -10..=10 {
        for y in -10..=10 {
            assert_eq!(mind.predict((x, y)), Some(x * x + y * y));
        }
    }
}

#[test]
fn contradiction_retracts_a_conclusion() {
    let lib = Library::new(3);
    let mut mind = lib.observer();
    while let Some(i) = mind.propose() {
        mind.observe(i, point(i).0);
    }
    assert_eq!(mind.formula().as_deref(), Some("x"));
    mind.observe(0, 0);
    assert_eq!(mind.remaining(), 0);
    assert!(mind.propose().is_none());
    assert!(mind.formula().is_none());
}

#[test]
fn refuses_an_unrepresentable_world() {
    let lib = Library::new(7);
    let mut mind = lib.observer();
    while let Some(i) = mind.propose() {
        let (x, y) = point(i);
        mind.observe(i, (x + y).rem_euclid(2));
    }
    // A provisional singleton still needs an independent challenge.
    for i in 0..SIZE {
        let (x, y) = point(i);
        mind.observe(i, (x + y).rem_euclid(2));
    }
    assert_eq!(mind.remaining(), 0);
}
