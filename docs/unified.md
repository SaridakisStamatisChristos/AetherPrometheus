# AetherPrometheus · v9.0 · Unified runtime

[![Discovery](https://github.com/SaridakisStamatisChristos/AetherPrometheus/actions/workflows/check.yml/badge.svg)](https://github.com/SaridakisStamatisChristos/AetherPrometheus/actions/workflows/check.yml)

**One clock, one research budget and one recoverable history.**

A round now connects the Rust observatory, an expanding polynomial frontier,
a blind ring experiment and a population of scientists investigating a binary
instrument. The scientists propose competing laws, challenge disagreements
and revise failures. A contradiction changes the next round's allocation.

## Start the laboratory

From the repository root on Linux with Python 3.10+ and Rust.

```sh
cargo build --offline --locked --release --bin observatory
python3 experiments/runtime.py --guided --db unified.sqlite --rounds 24
python3 experiments/runtime.py --guided --db unified.sqlite --inspect
python3 experiments/runtime.py --guided --db unified.sqlite --inspect 7
python3 experiments/runtime.py --guided --db unified.sqlite --rounds 0
```

The second run resumes the same history. Zero rounds means keep running
until interrupted. Ctrl+C rolls back any unfinished round. Inspection opens
the database read-only and needs no running worker.

For a Python-only run, use a separate database. Portable mode retains the
v1 school market but omits the five Rust domain studies and their claims.

```sh
python3 experiments/runtime.py --portable --db portable.sqlite --rounds 24
```

Seed (42), budget (112), mode and exchange settings are fixed at creation.
Use a fresh file when changing them. Do not reuse a historical engine database.

## What happens in one tick

| Engine | Work and evidence |
| --- | --- |
| [v1 observatory](observatory.md) | Advances two schools, trades programs and audits provisional claims. The Rust operator engine can use the previous verified polynomial's clipped central slice. |
| [v2 frontier](frontier.md) | Builds a new question from the published archive or retries an unresolved study. |
| [v3 blind observer](unknown.md) | Intervenes on a ring in a separate process. The coordinator checks the submitted local rule. |
| [v4 language](language.md) | Attempts to induce a complete law from the scientists' 32 training observations and inherited terms. |
| [v5 inquiry](epistemology.md) | Selects inputs that split competing predictions and eliminates inconsistent candidates. |
| [v6 revision](paradigms.md) | Investigates residual errors and proposes conditional corrections or abstains. |
| [v7 evolution](evolution.md) | Eight languages compete on independent validation readings. Scores, vocabularies, retirements and descendants persist. |
| [v8 society](scientists.md) | Four scientists in two institutes submit joint papers before peer review. Private vocabularies reset every twelve rounds. Their journal survives. |

The [coordinator](../experiments/runtime.py) converts eight responses from
school programs, verified numerical claims, frontier laws and ring tables
into candidate binary operators by thresholding and normalizing polarity.
Only operators that depend on all three input bits qualify. The first
institute receives these terms and the [binary worker](../experiments/language/commons.py)
also fits a separate analogy candidate. The original source tags remain
in the ledger. A transferred term has no guarantee of validity in its new domain.

The binary task follows the v7 change-and-return stream with a v6 regional
change every fourth round. All binary proposals share an instrument.
The polynomial, ring and binary instruments retain distinct semantics.
The scheduler, transfer mapping, researcher roles and turnover rules are
designed into the runtime. They do not emerge from the simulation.

### Budget and persistence

A tick reserves five credits for the observatory and one for the frontier,
including in portable mode. These are fixed prices for composite jobs.
Each ring intervention and each binary observation costs one additional
credit. The ring receives 24 probes, reduced to 12 after a binary
contradiction. The remainder funds 32 training readings, 32 peer checks,
then disagreement and revision probes. Set `--budget` from 96 to 256.
Credits do not measure CPU time or the internal readings of composite jobs.

SQLite commits all engine writes together. The `ticks` table holds evidence
and checkpoints, `studies` the polynomial histories, `generations` the schools
and `events` the Rust request log. Restart reconstructs the frontier, restores
population state and replays Rust requests with reply checks. A stale writer
must reopen before advancing. Original laboratory entry points remain available.

## Reproduce the comparison

```sh
python3 experiments/runtime_checks.py
python3 experiments/runtime_checks.py --full
python3 experiments/runtime_campaign.py --portable
python3 experiments/runtime_campaign.py
```

Each campaign compares exchange enabled with `--no-exchange` on seeds
7, 42 and 97 for 24 ticks each, restarting after tick 11. The control
disables imports from other domains while retaining within-domain memory.
An initial portable test found zero changed joint papers. Adding the
independent analogy candidate changed the first eight follow-up probe
sequences in 45 of 72 pairs. It won once. Both arms recovered 67 binary
laws exactly, with three abstentions and two wrong submissions each.
These exploratory results show influence on experiment selection without
an observed improvement in exact recovery. CI prints both campaign summaries.
