# AetherPrometheus · v0.6

[![Discovery](https://github.com/SaridakisStamatisChristos/AetherPrometheus/actions/workflows/check.yml/badge.svg)](https://github.com/SaridakisStamatisChristos/AetherPrometheus/actions/workflows/check.yml)

**When does a scientist need a better instrument?**

In [v0.5](docs/skeptic.md), a familiar law survived every test inside the
lab and failed outside it. The new observer distinguishes an exhausted
budget, a contradiction, a unique explanation and a set of explanations
that no permitted experiment can separate.

## Run

Stable Rust, CPU only, no external crates. Python 3.10+ is used by earlier
campaign audits in CI.

```sh
cargo run --release --offline --locked --example explorer
cargo test --release --offline --locked --test explorer
```

The [experiment](examples/explorer.rs) supplies a scalar sensor. The
[observer](src/explorer.rs) sees the response at previous input zero.
The known reference is x² + 1 − previous. Only its correction is unknown.

## How exploration works

- Start at radius three. If reachable measurements cannot distinguish
  surviving laws, expand the range until a distinguishing experiment
  becomes possible or the instrument reaches ten.
- Synthesize a shortest actuator program by breadth-first search over
  shifts of at most three units and doubling. Every intermediate position
  stays inside the current range. Count actuator operations separately
  from sensor reads. This is simulated instrument design from supplied
  components.
- Begin with linear corrections. Form the positive part of z − k and
  multiply it by itself to build quadratic and cubic alternatives when
  evidence contradicts the current language or before declaring a result.
  Replay previous evidence against every new expression.
- In exchange mode one observer uses z = abs(x). Its peer considers z = x
  and z = −x. They maintain separate candidate lists, share readings and
  can request a probe where their leading predictions differ. Otherwise,
  choose a probe minimizing the largest remaining prediction group.
- Freeze the result. A counterfactual query changes x and the previous
  input and returns every distinct predicted value without using a sensor.
  The previous-input effect is supplied by the reference equation.

## The limit of the instrument

At threshold 9 the largest possible excess is one. Its first, second
and third powers coincide. At threshold 10 the excess is always zero,
so even the unmodified reference is possible. For an absolute correction
with threshold 9 and unit scale, the possible responses at x = 12 and
previous input zero are **148, 154 and 172**. Reporting a single value
would conceal the uncertainty.

The [complete-grid check](tests/explorer.rs) independently enumerates the
288 corrections plus the unmodified reference. It groups rows by every
reading from −10 through 10 and compares the observer's surviving counts
and prediction sets with those groups. The search space is finite and
human-designed. Uniqueness is conditional on that space.

## Results

The campaign crosses three directions, eight thresholds (3–10), three
powers and four nonzero scales (±1, ±2). The 288 simulated worlds each
receive up to 21 readings. A correct identification must predict all 36
held-out combinations of magnitudes 11–16, both signs and previous inputs
−5, 0 and 5.

| Observer | Correct | Wrong | Ambiguous | Unsupported | Sensor reads |
| --- | ---: | ---: | ---: | ---: | ---: |
| Fixed radius 3, full vocabulary | 0 | 0 | 288 | 0 | 864 |
| Expanding, symmetric only | 72 | 0 | 144 | 72 | 2,904 |
| Expanding, pooled vocabulary | 216 | 0 | 72 | 0 | 4,320 |
| Expanding, two scientists | 216 | 0 | 72 | 0 | 4,320 |

The expanding full-vocabulary observers reached the complete-grid result
with 15 readings per world on average, versus 21 for a full sweep. The
two scientists logged 168 challenges and 168 rejected leading proposals.
They used the same number of readings and actuator operations (9,360)
as the pooled observer. The experiment supports a benefit from broader
hypotheses and experimental reach. It shows no incremental benefit from
splitting the hypotheses between researchers.

[The initial run](https://github.com/SaridakisStamatisChristos/AetherPrometheus/actions/runs/51770474571)
made 24 incorrect identifications in exchange mode. A linear candidate
could survive before higher powers entered the search. The final algorithm
checks for these alternatives before accepting or declaring ambiguity.

## Earlier experiments

| Study | Command |
| --- | --- |
| [v0.1 · Active discovery](docs/baseline.md) | `cargo run --release --example baseline` |
| [v0.2 · Revision and persistent memory](docs/revision.md) | `cargo run --release -- lab.memory` |
| [v0.3 · Operator induction](docs/invention.md) | `cargo run --release --example invent` |
| [v0.4 · Autonomous campaigns](docs/autonomy.md) | `cargo run --release --example campaign` |
| [v0.5 · Replication and skepticism](docs/skeptic.md) | `cargo run --release --example skeptic` |

The default binary remains the v0.2 journal runner. The explorer is a
separate in-memory experiment and leaves existing journals unchanged.
