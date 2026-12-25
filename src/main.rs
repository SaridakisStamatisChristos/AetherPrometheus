use aether_prometheus::research::{Scientist, Tracker};
use aether_prometheus::Point;
use std::io;
use std::path::PathBuf;

type World = fn(Point) -> i64;
const STREAM: [(&str, World); 7] = [
    ("alias", |(x, y)| x + y + (x.abs() - 3).max(0)),
    ("drift", |(x, y)| x + y),
    ("radius", |(x, y)| x * x + y * y),
    ("transfer", |(x, y)| x * y + 3 * (x.abs() - 3).max(0)),
    ("asymmetric", |(x, y)| (x - y).abs() - 2 * (-y - 4).max(0).pow(2)),
    ("alias", |(x, y)| x + y + (x.abs() - 3).max(0)),
    ("radius", |(x, y)| x * x + y * y),
];

fn main() -> io::Result<()> {
    let path = std::env::args_os().nth(1).map(PathBuf::from);
    let mut agent = match &path {
        Some(p) if p.try_exists()? => Scientist::load(p)?,
        _ => Scientist::default(),
    };
    let mut tracker = Tracker::default();
    let mut recalls = 0;
    let mut total_errors = 0;
    let mut total_probes = 0;
    println!("initial knowledge {:?}", agent.knowledge());
    for (name, world) in STREAM {
        let mut events = 0;
        for tick in 0..225 {
            if let Some(report) = tracker.tick(&mut agent, world) {
                events += 1;
                total_probes += report.trials.len();
                recalls += usize::from(report.recognized);
                println!("epoch {name} tick={tick} initial={}", report.initial);
                for trial in &report.trials {
                    if let Some(prediction) = trial.expected {
                        if prediction != trial.observed {
                            println!("  refuted at {:?}: predicted {prediction}, saw {}", trial.point, trial.observed);
                        }
                    }
                }
                let t = report.theory.expect("unsupported world in demonstration");
                println!("  {} probes={} recall={} reuse={}", agent.formula(t),
                         report.trials.len(), report.recognized, report.reused_feature);
                if let Some(p) = &path {
                    agent.save(p)?;
                }
            }
        }
        assert_eq!(events, 1);
        let frozen = tracker.active.unwrap();
        let mut errors = 0;
        for x in -10_i64..=10 {
            for y in -10_i64..=10 {
                if x.abs().max(y.abs()) > 7 && agent.predict(frozen, (x, y)) != world((x, y)) {
                    errors += 1;
                }
            }
        }
        total_errors += errors;
        println!("  holdout={errors}/216 knowledge={:?}", agent.knowledge());
    }
    println!("changes={} recalls={recalls} probes={total_probes} checks={} errors={total_errors}/1512",
             tracker.changes, tracker.checks);
    assert_eq!((tracker.changes, total_errors), (6, 0));
    Ok(())
}
