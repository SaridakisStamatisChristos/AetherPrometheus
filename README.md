# AetherPrometheus · v0.3

[![Discovery](https://github.com/SaridakisStamatisChristos/AetherPrometheus/actions/workflows/check.yml/badge.svg)](https://github.com/SaridakisStamatisChristos/AetherPrometheus/actions/workflows/check.yml)

**Can an observer turn part of an old explanation into a mathematical tool?**

Two instruments follow different rules. One returns |1 − x²| + y, the other
|1 − y²| + x. The observer can discover both with primitive arithmetic. It
finds a repeated subtree, replaces its input with a parameter and calls
the resulting operator F. A later system requires F(F(x − y)) + x.
The compressed expression costs seven nodes. Expanding it directly would
exceed the eight-node search budget.

## Reproduce the experiments

Stable Rust, CPU only, no external crates. Run these commands from the repository root.

```sh
cargo run --release --locked --offline --example invent
cargo test --release --locked --offline
```

| Experiment | Entry point |
| --- | --- |
| [v0.1 · Active discovery](docs/baseline.md) | `cargo run --release --example baseline` |
| [v0.2 · Revision and persistent memory](docs/revision.md) | `cargo run --release -- lab.memory` |
| [v0.3 · Operator induction](examples/invent.rs) | `cargo run --release --example invent` |

The default binary retains the v0.2 journal interface. The v0.3 experiment
learns its operator in memory from two lessons on every invocation. It does
not change existing journals.

## From measurement to prediction

- **Measurement.** The observer first sees (−3, −3). It then sets the state
  and control independently on a 7 × 7 grid, minimizing the largest remaining
  group of competing predictions. After a singleton it checks additional
  points until it has at least seven interventions.
- **Sensor failures.** The instrument rotates a six-slot sequence with one
  missing reading, two outliers (+37 and −13) and three correct readings.
  The observer takes the median of five available readings, allowing nine
  attempts. It abstains on insufficient data or an empty candidate set.
  This design tests sparse gross errors. Continuous bias can defeat it.
- **Induction.** The [inventor](src/invention.rs) collects unary subtrees
  of size 3–6, normalizes variable names and counts lesson submissions in
  which each occurs. After two occurrences it selects the largest estimated
  saving, occurrence count times nodes saved per call. This heuristic
  excludes the cost of storing the operator definition.
- **Composition.** Primitive expressions have at most eight nodes. Learned
  calls can wrap an input of up to four nodes once or twice, optionally
  followed by adding or subtracting x or y. Calls cost one node. For identical
  grid predictions the shortest candidate wins. The two observers have
  the same compressed cost ceiling. A learned operator enlarges the search
  space and permits greater expanded complexity.
- **Dynamics.** The [instrument](examples/invent.rs) generates three
  mechanism families with eight input and feedback combinations each.
  State updates wrap to the integers −10 through 10. During a rollout the
  observer feeds its own last prediction into the next transition under
  the same external control as the real system. Each world starts four
  trajectories of 32 steps each.

## What this tests

The target formulas are hidden from the observer, but the benchmark designer
chose systems that admit repeated composition. The observer learns the body
of F. Humans supplied the primitives, the calling convention, the intervention
interface and the target family. This experiment measures transfer inside that
design. It does not establish unrestricted operator invention or identification
of causal structure from passive data.

## Results

[Reference campaign](https://github.com/SaridakisStamatisChristos/AetherPrometheus/actions/runs/51766620633)

The three learned operators were |1 − t²|, t³ and 1 + t². Across the 24
target systems, the trained observers made 168 distinct within-world
interventions in total. Obtaining 840 usable readings required 1,001
sensor calls including 161 dropouts. These counts exclude lessons and evaluation.

| Vocabulary | Worlds with a candidate consistent with the same seven measurements |
| --- | ---: |
| Primitive arithmetic only | 0/24 |
| Operator learned from a different family | 0/24 |
| Operator learned from the matching family | 24/24 |

For each world the trained observer chose the interventions. The two controls
received the identical denoised evidence for the comparison above. The fresh
observer also ran its own search and solved zero worlds. No trained prediction
failed on the 392 points per world outside the training grid (9,408 checks).
All 96 controlled trajectories matched for 32 steps (3,072 state comparisons).
These counts include correlated predictions, not independent statistical trials.

CI reruns the three campaigns, the cross-process journal audit, the original
Python oracle and benchmark, the Rust tests and Clippy on every push.
