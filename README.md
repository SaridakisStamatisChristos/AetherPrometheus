# AetherPrometheus · v0.9

[![Discovery](https://github.com/SaridakisStamatisChristos/AetherPrometheus/actions/workflows/check.yml/badge.svg)](https://github.com/SaridakisStamatisChristos/AetherPrometheus/actions/workflows/check.yml)

**Does learning what to keep make a scientist better at prediction?**

Two simulated schools build small mathematical dictionaries. They can
learn procedures, revise their selection rules and trade with each other.
The benchmark measures both compression and exact prediction because
success on one task need not transfer to the other.

## Run or resume

Use stable Rust and Python 3.10+ with its standard library. The project is
CPU-only and offline. No external Python packages or crates are required.

```sh
cargo build --release --locked --offline --example civilization
python3 experiments/checks.py
python3 experiments/run.py results
python3 experiments/continue_run.py results/market-1.json next.json --rounds 64
```

Choose a new results directory. It contains scores.csv and JSON snapshots
for every policy, seed and measurement age. Without a directory argument
the harness uses temporary storage. Resuming a snapshot continues learning
without rerunning the benchmark. The default Rust executable retains the
v0.2 journal interface.

## Design

1. **Numerical primitives.** From two 13-entry tables, the schools infer
   short rules of the form floor((a x + b) / d), clipped to tank capacity.
   The search varies integer coefficients and selects the cheapest exact
   fit. One school starts with A, the other with B. Both also know five
   basic tank operations. The rule family and arithmetic semantics are
   supplied. The rules and their compositions execute on different domains.
2. **Abstraction.** Each round supplies ten five-action lessons per school.
   Recurrent subsequences compete for dictionary positions. Dynamic
   programming computes the minimum number of calls needed to describe
   a procedure. The maximum dictionary size is 16 including the six
   original instruments.
3. **Evolving fitness.** Five one-weight mutations compete with the incumbent.
   The weights score effect distance, compression gain, number of distinct
   outputs and description length. The winner's proposed operator saves
   the most calls on a second ten-lesson batch. This outer objective is
   fixed. The weights governing candidate selection evolve.
4. **Stagnation.** Exploratory sampling starts at 8% and increases by
   17 percentage points per consecutive zero-gain round, capped at 85%.
   Four such rounds with a full library cause random macro eviction.
   Other evictions favor retaining frequently used macros.
5. **Economy.** The market condition adds two-credit grants to the school
   that best compresses the joint batch, with ties going to the first
   school. Each school can spend two credits for a missing procedure.
   The seller retains the source. Initial balances are 20 per school.
   The harness checks the total after every checkpoint.
6. **Adversary.** A separate [generator](experiments/universes.py) produces
   48 ordinary procedures and 24 variants that alter one input response.
   It never reads the learned dictionaries. The same ordinary procedures
   are evaluated at capacities 12 and 20 (13 and 21 states). The separate
   simulator checks every exported operator at both capacities.
7. **Prediction.** The [Rust evaluator](examples/civilization.rs) tests
   individual operators and ordered pairs. Each question minimizes the
   worst remaining class, preferring uncovered inputs on ties. Even a
   singleton is challenged until five readings have been taken. Empty or
   ambiguous pools abstain. A hit requires equality at every state.

## Controls

[The campaign](experiments/run.py) starts 12 paired seeds per policy.
Each population has two schools. The four checkpoints are generations 0,
8, 32 and 64. Random and novelty use the same candidate source and storage
limit as evolved fitness. Novelty maximizes minimum Hamming distance from
the current library. This differs from v0.8's one-step expansion score.
The market condition combines grants and trade, so their separate effects
cannot be identified here.

The learning layer is [standard-library Python](experiments/civilization.py).
The Rust evaluator receives frozen tables. The ordinary programs use even
lengths absent from the lesson generator, although effects can coincide.
Repeated evaluations share procedures. They are not independent samples
of new physical systems.

## Results · generation 64

[Reference run](https://github.com/SaridakisStamatisChristos/AetherPrometheus/actions/runs/51804782153)
covered 55,296 predictions including abstentions across all four ages.

| Policy | Description calls ↓ | Exact ordinary | Wrong ordinary | Abstained ordinary | Wrong adversarial |
| --- | ---: | ---: | ---: | ---: | ---: |
| Random | 877 | 143 | 218 | 1,943 | 159 |
| Novelty | 925 | 156 | 189 | 1,959 | 137 |
| Evolved | 738 | 145 | 164 | 1,995 | 148 |
| Market | 750 | 194 | 171 | 1,939 | 169 |

Each row covers 2,304 ordinary evaluations and 1,152 adversarial ones.
No policy recovered a complete adversarial response table. All remaining
adversarial cases were abstentions. Description calls count the encoding
of 240 procedures sampled from the lesson distribution. They exclude the
cost of storing the dictionary. The initial count was 1,200.

| Generation | Evolved calls | Evolved exact | Market calls | Market exact |
| --- | ---: | ---: | ---: | ---: |
| 0 | 1,200 | 96 | 1,200 | 96 |
| 8 | 878 | 144 | 899 | 160 |
| 32 | 756 | 152 | 777 | 183 |
| 64 | 738 | 145 | 750 | 194 |

The evolved schools changed weights 347 times and used 38.5% fewer
description calls than at initialization. Their exact recovery count
fell between generations 32 and 64 despite better compression. The market
schools exchanged 1,486 licenses and scored 97 exact matches at each tank
size, with 125 errors on the smaller domain and 46 on the larger one.
They also made the most adversarial errors. This run supports a distinction
between compression, prediction and robustness.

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
| [v0.8 · Mathematical cultures](docs/genesis.md) | `cargo build --release --example genesis && python3 tests/genesis.py` |
