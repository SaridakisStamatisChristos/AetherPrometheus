# AetherPrometheus · v0.7

[![Discovery](https://github.com/SaridakisStamatisChristos/AetherPrometheus/actions/workflows/check.yml/badge.svg)](https://github.com/SaridakisStamatisChristos/AetherPrometheus/actions/workflows/check.yml)

**Can an artificial scientist pass on a better way to discover conservation laws?**

Six generations of symbolic researchers study unlabeled transitions on a
7 × 7 lattice. Each school can request seven transitions in a test world.
The challenge is to recover which states share the same conserved quantity.
A constant is conserved everywhere and earns no credit.

## Run the academy

Stable Rust, Cargo and Python 3.10+ with its standard library. The engine is
CPU-only with no external crates. Run from the repository root.

```sh
cargo test --release --locked --offline
cargo build --release --locked --offline --example academy
python3 tests/academy.py research.graph
```

The optional graph filename must be new. Omit it for a temporary run.
The [benchmark](tests/academy.py) generates 72 training worlds, starts
a Rust training process, then loads the resulting graph into separate
evaluation processes. The default executable retains the v0.2 interface.

## What the researchers learn

- **Concepts.** The [engine](src/academy.rs) enumerates arithmetic trees
  through seven nodes and adds maxima of short expressions. It merges
  formulas inducing the same partition of all 49 states, excluding constant
  and all-singleton partitions. Two world-level confirmations promote a
  concept into a reusable operator. Promotion composes it with signed
  coordinate shears using clipping or modular wrapping. Later generations
  can promote these compositions again.
- **Methods.** A school has four integer weights for estimated disagreement
  on possible destinations, distance from the center, typical group size
  and preference for finer or coarser partitions. Disagreement and size
  use up to the first 48 surviving concepts. Two elite strategies survive
  each generation. Four descendants each resample a weight. The last
  generation's top strategy represents the evolved method.
- **Research objectives.** When proposals differ, researchers choose a
  pair of states where votes on equivalence are most evenly divided.
  They follow the orbit to test reachability. This diagnostic separates
  competing claims of complete equivalence. A coarser invariant can still
  be conserved even if it merges separate orbits.
- **Audit.** After a training proposal, the evaluator exposes the full
  transition map for fitness and verification. A counterexample costs
  five fitness points. Otherwise a formula earns one point per distinct
  level. Abstention scores zero. The seven-query limit applies to proposing
  a law, not the subsequent training audit. Test scores and labels never
  enter training.

## Reading the graph

The [runner](examples/academy.rs) writes a versioned text edge list.
School and concept nodes link to worlds through claims. A refutation
includes a concrete transition. A disputed equivalence records a pair
of states. Support counts trigger promotion, derived edges track operator
ancestry and inheritance edges identify parents of new strategies. Replay
rebuilds the vocabulary in promotion order and verifies concept names.
It restores the frozen research library and winning policy for inference,
without resuming the mutation generator mid-run.

## Evaluation

An independent Python generator shuffles states into one cycle per level
of a hidden function. The three training mechanisms use squared radius,
Manhattan distance and Chebyshev distance. Half the training worlds use
one wrapped shear. The evaluator compares partitions up to renaming by
canonicalizing labels in grid order. The first number in each output pair
is exact recovery, the second is conservation alone.

| Held-out worlds | Fresh | Strategy only | Library only | Both |
| --- | ---: | ---: | ---: | ---: |
| New cycles, familiar mechanisms (24) | 16 | 21 | 17 | 23 |
| Seven unseen shears (168) | 0 | 0 | 132 | 141 |
| Nested transforms (96) | 0 | 0 | 67 | 80 |
| Unseen product mechanism (16) | 8 | 8 | 8 | 8 |
| **Exact recoveries (304)** | **24** | **29** | **224** | **252** |

The strongest effect is the learned vocabulary. With that library, the
evolved policy adds 28 recoveries. On the product mechanism all four
configurations recover the plain cases and miss the transformed ones.
The benchmark uses a single deterministic evolutionary lineage. Repeated
cycles are related, and the designer supplied the transformation family.
These results measure transfer within synthetic lattice dynamics. They
do not establish general scientific improvement or unique recovery of a
physical equation.

## Earlier experiments

| Study | Command |
| --- | --- |
| [v0.1 · Active discovery](docs/baseline.md) | `cargo run --release --example baseline` |
| [v0.2 · Revision](docs/revision.md) | `cargo run --release -- lab.memory` |
| [v0.3 · Operator induction](docs/invention.md) | `cargo run --release --example invent` |
| [v0.4 · Autonomous campaigns](docs/autonomy.md) | `cargo run --release --example campaign` |
| [v0.5 · Replication](docs/skeptic.md) | `cargo run --release --example skeptic` |
| [v0.6 · Exploration](docs/explorer.md) | `cargo run --release --example explorer` |
