use aether_prometheus::{point, Library, Point, SIZE};

type World = fn(Point) -> i64;
const WORLDS: [(&str, World); 6] = [
    ("drift", |(x, y)| x + y),
    ("interaction", |(x, y)| x * y + x),
    ("radius", |(x, y)| x * x + y * y),
    ("distance", |(x, y)| (x - y).abs()),
    ("fold", |(x, y)| x * (y - 1).abs()),
    ("alias", |(x, y)| x + y + (x.abs() - 3).max(0)),
];

fn main() {
    let lib = Library::new(7);
    println!(
        "AetherPrometheus | {} distinct predictions on 49 probes",
        lib.count()
    );
    for (name, world) in WORLDS {
        let mut mind = lib.observer();
        println!("\n{name}");
        while let Some(i) = mind.propose() {
            let p = point(i);
            let value = world(p);
            mind.observe(i, value);
            println!("  {p:?} -> {value} | {} left", mind.remaining());
        }
        let Some(formula) = mind.formula() else {
            println!("  rejected entire library");
            continue;
        };
        println!("  candidate {formula}");
        let mut errors = 0;
        for x in -10_i64..=10 {
            for y in -10_i64..=10 {
                if x.abs().max(y.abs()) <= 3 {
                    continue;
                }
                let prediction = mind.predict((x, y)).unwrap();
                let actual = world((x, y));
                if prediction != actual {
                    if errors == 0 {
                        println!("  counterexample ({x}, {y}) predicted {prediction}, saw {actual}");
                    }
                    errors += 1;
                }
            }
        }
        println!("  {errors} errors on {} withheld probes", 441 - SIZE);
    }
}
