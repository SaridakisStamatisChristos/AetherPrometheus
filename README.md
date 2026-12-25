# AetherPrometheus · v1.0

[![Discovery](https://github.com/SaridakisStamatisChristos/AetherPrometheus/actions/workflows/check.yml/badge.svg)](https://github.com/SaridakisStamatisChristos/AetherPrometheus/actions/workflows/check.yml)

**Do discoveries accumulate faster than errors?**

A local scientific simulation with nine discovery strategies, five
experimental domains and a live research record. Each generation runs
five studies, reviews the preceding generation and passes its evidence
and mathematical vocabulary forward.

## Start the observatory

Run from the repository root with stable Rust, Cargo and Python 3.10+.
There are no external crates, Python packages, model weights or API keys.

```sh
cargo build --release --offline --locked --bin observatory
python3 experiments/observatory.py --live --rounds 128
```

Open [the local dashboard](http://127.0.0.1:8765). Select a claim to
inspect its engine, graph connections and any disagreement between
prediction and measurement. Filter by status or pause the display.
The simulation continues while the display is paused. After the last
generation the server stays open until Ctrl+C.

Run the same command again to append generations. Use `--rounds 0 --live`
to inspect a saved run. Omit `--live` for full-speed batch execution.
Use `--db another.sqlite --seed 97` to start another lineage. A database
belongs to one seed and policy. Use one writer per file. Keep the SQLite
WAL with the database while live. Stop the writer before copying it.

## What is connected

A [Python coordinator](experiments/observatory.py) drives a [persistent
Rust worker](src/bin/observatory.rs). The worker keeps specialized models
and receives sensor tables through a local process pipe. The models select
measurements through callbacks. The coordinator handles external scoring,
routing, the mathematical economy and SQLite.

| Study | Competing discovery strategies | Review |
| --- | --- | --- |
| Equations | v0.1 symbolic, v0.2 revision, v0.3 operator induction | 63 input pairs |
| Frontier | v0.1 symbolic, v0.2 revision, v0.6 range expansion | 63 counterfactual responses |
| Dynamics | v0.4 delayed response, v0.5 skeptical replication | 63 histories |
| Invariants | v0.7 academy with alternating research policies | Exact partition of 49 states |
| Operators | v0.8 composition, v0.9 portable evaluator | Complete 13-level table |

The v0.9 economy advances two schools every generation. They induce
operators, optimize descriptions and trade procedures. Their dictionaries
feed both operator strategies. The coordinator also offers up to three
distinct response tables drawn from the 12 most recent verified equation
and frontier studies. It samples the zero-history slice at −6 through 6
and clips outputs to tank levels 0 through 12. An offer records availability,
not proof that the winning formula needed it.

### Institutions, review and inheritance

- The coordinator creates a group on the first study of a domain. A
  retraction founds a replication group for that domain. Its later reviews
  sample nine outputs instead of three. These are simulated institutional
  roles with programmed rules.
- A separate reference calculation or generator label supplies the expected
  outputs. A failed sample rejects the submission. A passing result is
  provisional until the next generation checks its full scoring vector.
  A mismatch retracts it and records the first differing index.
- Only fully verified responses enter the cross-domain dictionary. The
  individual historical algorithms still keep their own experimental state.
  A retraction does not automatically undo every internal update.
- The router tries all eligible engines, then scores their domain-specific
  histories using an exploration bonus. Verified results earn one point,
  rejection costs one and retraction costs two. Pending claims and
  abstentions earn zero. The controls rotate strategies or disable transfer.
- The graph records institutions, claims, experiments, strategy choices,
  review outcomes, vocabulary definitions, school ancestry and transfers.
  At restart, the coordinator restores the economic population and
  reconstructs the worker by replaying previous requests. It stops on
  any response discrepancy. Replay time grows with the history.

### Reproduce the comparison

```sh
cargo test --release --offline --locked
cargo build --release --offline --locked --bin observatory
python3 experiments/integrated.py
```

[The harness](experiments/integrated.py) runs four paired seeds per policy.
It stops after 32 generations, restarts and runs 96 more. For seed 7 it
also compares every event against an uninterrupted run. All three
policies see the same seeded tasks. Each policy submits 2,560 studies.
Engine-specific measurement costs differ. This is a fixed study-count
comparison. The full CI suite also runs the earlier experiments.

## Results · 1.0.0

[Reference run](https://github.com/SaridakisStamatisChristos/AetherPrometheus/actions/runs/51817738285)

| Policy | Verified | Rejected | Retracted | Abstained | Provisional | Distinct verified |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Fixed rotation | 1,854 | 416 | 91 | 182 | 17 | 219 |
| Adaptive without transfers | 2,159 | 105 | 24 | 253 | 19 | 215 |
| Adaptive with transfers | 2,190 | 124 | 24 | 203 | 19 | 223 |

The adaptive policy verified 336 more submissions than rotation and
retracted 67 fewer. Compared with adaptive routing alone, offering
cross-domain operators added 31 verified submissions and 19 initial
rejections. An abstention can turn into either outcome.

| Adaptive submissions | First 32 generations | All 128 generations |
| --- | ---: | ---: |
| Verified | 538 | 2,190 |
| Distinct verified | 193 | 223 |
| Rejected during review | 32 | 124 |
| Retracted after review | 13 | 24 |

Distinct counts deduplicate by domain and reference response vector within
each seed, then sum across seeds. Early counts use final statuses for
submissions in the first 32 generations. Pending final-generation claims
are excluded from verified totals. Over the remaining 96 generations the
adaptive policy added 30 distinct results and 11 retractions, while initial
review caught 92 additional errors. Most later confirmations repeated
known results. The experiment demonstrates better screening and limited
new coverage on a finite task bank. It does not show open-ended growth.

## Earlier experiments

[Version 0.9 and the archive of previous engines](docs/civilization.md)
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
