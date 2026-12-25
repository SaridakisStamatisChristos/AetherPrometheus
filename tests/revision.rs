use aether_prometheus::research::{domain, Scientist, Tracker};
use aether_prometheus::Point;
use std::collections::HashSet;

fn alias((x, y): Point) -> i64 {
    x + y + (x.abs() - 3).max(0)
}

fn transfer((x, y): Point) -> i64 {
    x * y + 3 * (x.abs() - 3).max(0)
}

#[test]
fn falsifies_then_transfers_to_a_different_base() {
    let mut agent = Scientist::default();
    let cold = agent.discover(transfer);
    assert!(cold.theory.is_none());
    assert_eq!(agent.knowledge(), (0, 0));
    let report = agent.discover(alias);
    assert_eq!(report.initial, "(x + y)");
    assert!(report.trials.iter().any(|t| t.expected.is_some_and(|v| v != t.observed)));
    let learned = agent.discover(transfer);
    assert!(learned.reused_feature && !learned.recognized);
    assert_eq!(agent.knowledge(), (2, 1));
    for x in -10..=10 {
        for y in -10..=10 {
            assert_eq!(agent.predict(learned.theory.unwrap(), (x, y)), transfer((x, y)));
        }
    }
}

#[test]
fn every_cold_extension_is_identifiable_without_holdout_access() {
    let mut count = 0;
    for axis in 0..6 {
        for threshold in 3..=5 {
            for power in 1..=2 {
                for scale in [-2, -1, 1, 2] {
                    let law = |(x, y): Point| {
                        let z = [x, -x, y, -y, x.abs(), y.abs()][axis];
                        x - y + scale * (z - threshold).max(0).pow(power)
                    };
                    let mut agent = Scientist::default();
                    let mut queried = HashSet::new();
                    let report = agent.discover(|p| {
                        assert!(domain().any(|q| p == q));
                        assert!(queried.insert(p));
                        law(p)
                    });
                    let t = report.theory.unwrap();
                    for x in -10..=10 {
                        for y in -10..=10 {
                            assert_eq!(agent.predict(t, (x, y)), law((x, y)));
                        }
                    }
                    count += 1;
                }
            }
        }
    }
    assert_eq!(count, 144);
}

#[test]
fn stable_stream_then_two_unannounced_switches() {
    let mut a = Scientist::default();
    let mut tracker = Tracker::default();
    tracker.tick(&mut a, alias).unwrap();
    for _ in 0..450 {
        assert!(tracker.tick(&mut a, alias).is_none());
    }
    let drift = (0..225).find_map(|_| tracker.tick(&mut a, |(x, y)| x + y)).unwrap();
    assert!(!drift.recognized);
    let back = (0..225).find_map(|_| tracker.tick(&mut a, alias)).unwrap();
    assert!(back.recognized);
    assert_eq!(tracker.changes, 2);
}

#[test]
fn replay_rejects_truncation_and_wrong_coordinates() {
    let path = std::env::temp_dir().join(format!("ap-{}.memory", std::process::id()));
    let mut a = Scientist::default();
    a.discover(alias);
    a.save(&path).unwrap();
    let mut b = Scientist::load(&path).unwrap();
    assert!(b.discover(alias).recognized);
    let raw = std::fs::read_to_string(&path).unwrap();
    for bad in [raw.trim_end().to_owned(), raw.replacen("-3 2", "0 0", 1)] {
        std::fs::write(&path, bad).unwrap();
        assert!(Scientist::load(&path).is_err());
    }
    std::fs::remove_file(path).unwrap();
}

#[test]
fn fits_novel_signed_coefficients_from_measurements() {
    let mut a = Scientist::default();
    a.discover(alias);
    for k in [-901, 37, 1327] {
        let law = |(x, y): Point| y - x + k * (x.abs() - 3).max(0);
        let report = a.discover(law);
        assert!(report.reused_feature && !report.recognized);
        let t = report.theory.unwrap();
        for p in [(-10, 4), (9, -5), (0, 0)] {
            assert_eq!(a.predict(t, p), law(p));
        }
    }
}
