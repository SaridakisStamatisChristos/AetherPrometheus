# AetherPrometheus · v0.5

[![Discovery](https://github.com/SaridakisStamatisChristos/AetherPrometheus/actions/workflows/check.yml/badge.svg)](https://github.com/SaridakisStamatisChristos/AetherPrometheus/actions/workflows/check.yml)

**When should an artificial scientist doubt its own explanation?**

Prometheus is an offline, CPU-only Rust laboratory. Version 0.5 studies
how to divide a fixed measurement budget between discovery, replication
and reopening accepted claims.

## Reproduce

Use stable Rust and Cargo. The engine has no external crates. Python 3.10+
with its standard library aggregates and checks the paired experiments.

```sh
cargo test --release --locked --offline
cargo build --release --locked --offline --example skeptic
python3 tests/skeptic.py
```

Run `cargo run --release --example skeptic` to see per-seed rows. The
[column names](tests/skeptic.py) follow the seed, mode and phase. The
default executable remains the v0.2 journal runner.

## Decision procedure

The [observer](src/laboratory/epistemic.rs) has 112 interventions for 32
instruments in each round. Each intervention resets the system and supplies
three inputs. Only the final reading is visible.

1. Survey the instruments. Prefer unresolved small pools involving disputed
   expressions, then prioritize worst-case hypothesis elimination.
2. When one explanation survives, reserve a new intervention on an unused
   history. A separate replication callback lets the caller supply a second
   instrument. The benchmark uses a second implementation of the same deterministic
   simulator. There is no independent physical laboratory.
3. Forecast the probability of passing replication from earlier successes
   and failures for that base expression and composition flag. The estimate
   is (passes + 1)/(trials + 2). Below 95% reserve one additional check.
   Below 80% reserve two. Lower-confidence claims receive spare credits first.
   These thresholds are design choices.
4. An upper-confidence-bound bandit explores three challenges. It can cover
   gaps in the current input, separate memory effects with impulses, or
   maximize distance from earlier histories. A contradiction earns one
   reward. It learns which supplied strategy to use, not new strategy code.
5. A failed replication retracts provisional support. Adaptive policies
   spend up to two credits per later round revisiting prior accepted claims,
   starting with low confidence. Each archived claim is eligible once.
   A contradiction withdraws its vote, flags the root as disputed and
   disables composition when support falls below two. Existing descendants
   do not undergo automatic recursive invalidation.
6. Score each acceptance at decision time on 64 unseen steps. Retractions
   never rewrite those scores. No scoring answers enter learning. The
   v0.5 archive, bandit and confidence records live for one seed and mode
   across all three phases, in memory only.

## Campaign design

Each policy receives eight paired seeds, 48 rounds per seed and 32 worlds
per round. Each 16-round phase contains 4,096 episodes per policy. Early
and late phases sample the v0.4 mechanisms on new seeds. The final phase
switches to six new instrument rules, including clipping, interaction
between past inputs and two laws that change beyond different thresholds.
Learning continues during this shift. These are repeated synthetic families.

| Mode | Verification policy |
| --- | --- |
| Active | v0.4, two confirmations |
| Strict | v0.4, full central response and two memory impulses |
| Fixed | One additional input-gap challenge per provisional claim |
| Adaptive | Learned challenge selection, extra checks and archive review |
| Boundary | Adaptive with the first check at current input +4 or −4 |

All ordinary discovery inputs lie in −3 through 3. Boundary has a wider
experimental range at the same per-probe cost. All policies are scored on
inputs of magnitude 5–10. This comparison separates the value of a wider
instrument from the value of skepticism within the same range.

## Results · 0.5.0

[Reference campaign](https://github.com/SaridakisStamatisChristos/AetherPrometheus/actions/runs/51768596461)
· [Instruments and scoring](examples/skeptic.rs) · [Budget checks](tests/skeptic.py)

Each cell lists **correct acceptances / incorrect acceptances**. Remaining
episodes were rejected or left unresolved. Accuracy among accepted claims
and the number accepted both matter.

| Strategy | Early | Late | New mechanisms |
| --- | ---: | ---: | ---: |
| Active | 2,939 / 48 | 2,998 / 51 | 791 / 1,395 |
| Strict | 949 / 0 | 1,006 / 0 | 2 / 687 |
| Fixed | 3,585 / 43 | 3,679 / 53 | 1,349 / 1,395 |
| Adaptive | 3,089 / 0 | 3,674 / 0 | 1,267 / 1,395 |
| Boundary | 3,085 / 0 | 3,674 / 0 | 664 / 716 |

### What changed over time

Adaptive extra checks fell from 2,188 to 101 between the familiar blocks.
The observer retracted 426 provisional claims, crossed below the support
threshold 46 times and revisited 496 accepted claims, withdrawing one.
An acceptance can pass the outer test sequence but fail a later interior
check. Passing the test sequence is a limited operational definition of success.

The Brier score for forecasting **replication success** fell from 0.03642
to 0.00353. The corresponding ten-bin absolute calibration gap fell from
0.10069 to 0.03094. Bin gaps are computed within seed and phase, then
weighted by the number of forecasts. Confidence estimates predict the
local replication event, not correctness beyond the probe range.

### Why the new mechanisms matter

Two instruments respond as x² + 1 − b plus max(0, |x| − k), where b
is the previous input and k is 3 or 5. For |x| ≤ 3 no experiment can
distinguish them from the simpler law. Both passed local replication.
The adaptive observer's replication Brier score was still only 0.00809
while it made 1,395 incorrect extrapolations. Testing at magnitude 4
exposed the first threshold but missed the second. The wider probe also
reduced the number of correct discoveries. No single policy dominated.

The wider policy was motivated by a separate pilot on different seeds.
The final comparison used fresh seeds and included the second threshold.
The current replication channel uses a separately coded closed-form
instrument with the same underlying world parameters. Diagnostic readings
for simulator agreement are excluded from research budgets and never shown
to the observer.

## Earlier experiments

| Study | Command |
| --- | --- |
| [v0.1 · Active discovery](docs/baseline.md) | `cargo run --release --example baseline` |
| [v0.2 · Revision and persistent memory](docs/revision.md) | `cargo run --release -- lab.memory` |
| [v0.3 · Operator induction](docs/invention.md) | `cargo run --release --example invent` |
| [v0.4 · Autonomous campaigns](docs/autonomy.md) | `cargo run --release --example campaign` |
