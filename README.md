# AetherPrometheus · v0.8

[![Discovery](https://github.com/SaridakisStamatisChristos/AetherPrometheus/actions/workflows/check.yml/badge.svg)](https://github.com/SaridakisStamatisChristos/AetherPrometheus/actions/workflows/check.yml)

**Can two researchers develop different mathematical vocabularies and still understand each other?**

In a simulated tank, one control adds a unit of liquid and another removes
one. Add then remove looks like an identity until the tank starts full.
Prometheus proposes equations from partial evidence and searches the
whole finite domain for exceptions.

## Run locally

Use stable Rust and Python 3.10+ with its standard library. The engine is
CPU-only, offline and free of external crates.

```sh
cargo test --release --offline --locked
cargo build --release --offline --locked --example genesis
python3 tests/genesis.py genesis.trace
```

Choose a new trace filename or omit it to print the summary alone. Each
lineage exports named operations, their definitions and effects, conjectures,
counterexamples, translations and predictions. The default executable
continues to run the v0.2 journal experiment.

## How a vocabulary develops

1. **Representation.** The [generator](tests/genesis.py) gives each culture
   an independently shuffled alphabet and an unordered collection of directed
   neighbor pairs. The [research engine](src/genesis.rs) identifies the
   unique source and assigns integer distances along the chain. This
   supplies a common coordinate system without matching raw labels.
2. **Operations.** Five control tables per culture seed the vocabulary.
   A can add or remove one unit. B can add or remove three. Both can
   complement, halve with rounding down, and double with saturation.
   The order of controls is shuffled. A dot means perform the left action
   first, then the right.
3. **Selection.** Each generation forms all distinct unrecorded two-action
   effects, samples two tournaments of up to eight contenders and names
   the winners. Fitness counts additional effects reachable with one
   further action. Repeating this process creates the next curriculum.
   It can run until the finite frontier is empty. The experiment stops
   after eight generations. The random control ignores fitness.
4. **Conjecture and check.** Two programs agreeing at levels 0, 4, 8
   and 12 suggest an identity. Compare all 13 levels and return either
   the first differing input or sentinel 13 for a verified identity.
   The Python verifier reconstructs each definition independently.
5. **Communication.** Match symbols by equality of all 13 outputs in
   inferred coordinates. Import unmatched operations under local names.
   The matched local control continues evolving until its dictionary
   is as large as the shared dictionary.
6. **Test.** Freeze each dictionary. Candidates are individual actions
   and their pairwise compositions. Select inputs minimizing the largest
   surviving class. The observer has at most five measurements per task.
   The scorer checks all 13 outputs, including unobserved inputs.

The [runner](examples/genesis.rs) receives target tables for simulation.
Only a query callback reaches the identification routine. No target is
used for operator selection.

## What counts as new?

Novelty here means a distinct 13-entry effect table absent from the seven
supplied controls. Two different programs with the same effect count once.
Across 16 paired lineages the cultures produced **303 distinct additional
effects**. The verifier confirmed 1,482 candidate equalities and refuted
5,584 with a witness. The confirmed equalities involved 558 distinct
result tables. The cultures found 54 exact symbol matches, including
the three shared controls in every pair.

These are finite-domain discoveries. The controls, directed order,
composition rule and naming convention are human-supplied. Researchers
choose what receives a symbol, rather than inventing the syntax. No claim
of historical mathematical novelty follows from the count.

## Evaluation design

Each lineage faces the same 161 targets. Sixty-four use compositions of
A's controls, 64 use the mixed alphabet, and 33 use clipped quadratic
responses with integer rounding. The first two suites exclude the primitive
controls and A's depth-two baseline. They are new relative to that baseline
by construction. Composed effects may already be expressible in a learned
dictionary. The nonlinear suite probes a change of mechanism. Repeated
lineages do not create 2,576 independent physical laws.

The checked variant keeps the shared dictionary and uses spare measurements
after a singleton to challenge its prediction at an input maximally distant
from the ones already measured. A failed challenge leads to abstention.
All variants have the same maximum of five readings, although they may
consume different numbers of readings.

## Results

[Reference run](https://github.com/SaridakisStamatisChristos/AetherPrometheus/actions/runs/51780949593)

| Dictionary and strategy | Exact | Wrong | Abstained |
| --- | ---: | ---: | ---: |
| Five initial controls | 0 | 1,392 | 1,184 |
| Random local | 357 | 1,082 | 1,137 |
| Novelty-selected local | 249 | 1,097 | 1,230 |
| Size-matched local | 411 | 1,073 | 1,092 |
| Random shared | 745 | 1,038 | 793 |
| Novelty-selected shared | 603 | 996 | 977 |
| Novelty-selected shared with challenges | 603 | 443 | 1,530 |

**Exchange helped.** The selected shared dictionary recovered 192 more
effects than the size-matched local control. The difference was especially
large on mixed compositions (303 versus 158). Exchange imports both
learned effects and controls unavailable to the receiving culture.

**Novelty was a poor proxy for prediction.** Random selection recovered
more effects in both local and shared conditions. In the shared condition,
the two selection methods can yield different numbers of overlapping symbols.

**Extra checks caught 553 wrong predictions** without discarding any exact
match. The random shared and checked variants were added after an initial
run on these tasks, so treat these comparisons as exploratory.

**Transfer remains limited.** Out of 528 nonlinear evaluations, the
checked observer recovered zero, made 122 incorrect predictions and
abstained on 406. The random shared dictionary recovered two. The next
experiment needs a new mechanism and fresh evaluation targets.

## Earlier experiments

| Study | Command |
| --- | --- |
| [v0.1 · Active discovery](docs/baseline.md) | `cargo run --release --example baseline` |
| [v0.2 · Revision](docs/revision.md) | `cargo run --release -- lab.memory` |
| [v0.3 · Operator induction](docs/invention.md) | `cargo run --release --example invent` |
| [v0.4 · Autonomous campaigns](docs/autonomy.md) | `cargo run --release --example campaign` |
| [v0.5 · Replication](docs/skeptic.md) | `cargo run --release --example skeptic` |
| [v0.6 · Exploration](docs/explorer.md) | `cargo run --release --example explorer` |
| [v0.7 · Inheritance](docs/academy.md) | `cargo build --release --example academy && python3 tests/academy.py` |
