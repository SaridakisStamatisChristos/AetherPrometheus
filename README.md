# AetherPrometheus · v0.4

[![Discovery](https://github.com/SaridakisStamatisChristos/AetherPrometheus/actions/workflows/check.yml/badge.svg)](https://github.com/SaridakisStamatisChristos/AetherPrometheus/actions/workflows/check.yml)

**Which experiment deserves the next measurement?**

A CPU-only Rust laboratory for studying symbolic discovery. In v0.4 the
researcher faces 32 unlabeled instruments at once. There are only 112
interventions to spend across the entire batch. Some instruments react to
the current input. Others remember an earlier one. Some obey rules outside
the observer's language.

## Run locally

Use stable Rust with Cargo. There are no external Rust crates. Python 3 is
needed only for the comparison harness and independent checks.

```sh
cargo run --release --offline --locked --example campaign -- 64 42
cargo test --release --offline --locked
cargo build --release --offline --locked --example campaign
python3 tests/autonomy.py
```

The example accepts a round count, a seed and optionally a directory. To
continue a campaign in a second process, reuse the directory and seed.

```sh
cargo run --release --example campaign -- 8 42 lab-state
cargo run --release --example campaign -- 56 42 lab-state
```

Each policy saves its next round and support counts by mathematical expression
at the end of its run. A single process should own the directory. Saves are
atomic per policy, not across the four policies. Check the printed start
rounds match before comparing recovered runs. Without a directory every run
starts empty. The default executable still runs the v0.2 journal experiment.

## Research protocol

1. **Generate worlds.** The [instrument generator](examples/campaign.rs)
   uses a seeded sequence to draw the mechanism, delay and gain. Each reset
   accepts three inputs, oldest first, and returns only the final reading.
   Generation is separate from the [observer](src/laboratory.rs). No labels,
   internal state or validation answers enter its callback.
2. **Form theories.** A primitive tree search through six nodes supplies
   unary functions f. Candidates combine f(x) or a learned f(f(x)) with
   an optional delayed input multiplied by −2, −1, 1 or 2. Delays of one
   and two compete with an instantaneous explanation. Equivalent central
   signatures share one representative.
3. **Choose a question.** Survey each instrument once. Then prioritize
   confirming single survivors. Among other problems, choose the one with
   the largest guaranteed fractional elimination, breaking ties by pool
   size then index. Within an instrument choose the unused history whose
   largest prediction class is smallest. The rotation control changes
   the instrument schedule only.
4. **Try to falsify.** The standard policy requires two more
   consistent interventions after one candidate remains. Strict mode instead
   requires all seven inputs with zero history plus two isolated memory
   impulses at current input zero. Empty pools mean the current library cannot
   explain those observations. A budget cutoff leaves an unfinished
   question. Neither outcome is counted as a discovery.
5. **Update the library.** After a batch, two accepted uses of a base
   expression unlock its self-composition in later rounds. This happens
   before scoring. A mistaken acceptance could therefore propagate.
   The fresh control discards all such evidence.
6. **Score independently.** A candidate must identify the correct delay
   and predict every reading on a continuous 64-step sequence with input
   magnitudes 4–10. Training inputs have magnitudes 0–3. Each mode faces
   the same worlds and the same per-world validation sequence. Evaluation
   calls are separate from discovery costs.

## Scope

World generation samples six base mechanisms, their compositions and
five phases of a modular response outside the grammar. The generated
episodes can repeat. The temporal state is a short delay line. The agent
infers which past input matters within a supplied family of explanations.
The campaign does not discover arbitrary latent state or invent its own
scientific objectives. It autonomously chooses which uncertainty to resolve
within that family. The v0.4 library is a separate experiment that reuses
the primitive enumerator and promotes whole unary expressions.

## Earlier experiments

| Study | Command |
| --- | --- |
| [v0.1 · Active discovery](docs/baseline.md) | `cargo run --release --example baseline` |
| [v0.2 · Revision and persistent memory](docs/revision.md) | `cargo run --release -- lab.memory` |
| [v0.3 · Operator induction](docs/invention.md) | `cargo run --release --example invent` |

## Results · 0.4.0

[Reference run](https://github.com/SaridakisStamatisChristos/AetherPrometheus/actions/runs/51767457986)
· [Reproduction and restart checks](tests/autonomy.py)

Eight seeds × 64 rounds × 32 instruments gave 16,384 paired episodes per
policy. The cap was 57,344 interventions per policy. The fresh control often
exhausted its hypotheses early. One intervention costs three input steps.

| Policy | Spent | Solved | False acceptances | Refuted | Unfinished |
| --- | ---: | ---: | ---: | ---: | ---: |
| Active with memory | 57,212 | 11,868 | 169 | 1,473 | 2,874 |
| Active without memory | 50,178 | 8,171 | 187 | 7,969 | 57 |
| Rotation with memory | 57,202 | 8,280 | 2 | 1,519 | 6,583 |
| Strict with memory | 57,344 | 3,898 | 0 | 2,882 | 9,604 |

The active observer solved 72.44% of episodes, including 5,143 composed
systems and 7,363 systems with delayed effects. The groups overlap. It
solved 20.74 episodes per 100 interventions against 16.28 without memory.
It rejected 1,348 of 1,663 modular worlds. Other rejections can include
compositions the current vocabulary cannot express yet.

Strict mode was added after examining the provisional policy's failures and
retested on the same seeds. Its zero observed false acceptances came at a
cost of 7,970 fewer solutions. It left most episodes unfinished. This is
an exploratory comparison, not a guarantee of reliability on other worlds.

### Solved episodes by seed

| Seed | Active | Fresh | Rotation | Strict |
| --- | ---: | ---: | ---: | ---: |
| 7 | 1496 | 960 | 1083 | 510 |
| 42 | 1483 | 1074 | 989 | 467 |
| 97 | 1496 | 1055 | 1051 | 487 |
| 251 | 1486 | 1012 | 1035 | 476 |
| 809 | 1490 | 970 | 1073 | 513 |
| 2026 | 1474 | 1048 | 1017 | 493 |
| 8128 | 1478 | 1017 | 1039 | 459 |
| 65537 | 1465 | 1035 | 993 | 493 |

Every run restarted from disk after eight rounds. For seed 7 the harness
also checked that all aggregate counts matched an uninterrupted run.
