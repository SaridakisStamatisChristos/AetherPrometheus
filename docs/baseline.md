# AetherPrometheus v0.1 baseline

[![Discovery](https://github.com/SaridakisStamatisChristos/AetherPrometheus/actions/workflows/check.yml/badge.svg)](https://github.com/SaridakisStamatisChristos/AetherPrometheus/actions/workflows/check.yml)

**What experiment would you run if 1,101 explanations were still possible?**

A small, offline Rust laboratory. An observer chooses two integer inputs and receives
one integer measurement. It has no access to the world's implementation. It can ask
a new question after every answer. A separate evaluator then tries to falsify its
conclusion outside the experimental region.

## Run

With stable Rust and Cargo (edition 2021, lockfile v4), no external crates or model weights:

```sh
cargo run --example baseline --release --locked --offline
cargo test --release --locked --offline
```

The most interesting pair is **drift** and **alias**. They produce identical evidence.

| Probe | Reading | Explanations left |
| --- | ---: | ---: |
| Before any measurement | | 1,101 |
| (−3, 2) | −1 | 48 |
| (3, −3) | 0 | 4 |
| (1, 3) | 4 | 1 |

The survivor predicts **x + y**. At (−10, −10), drift returns −20.
Alias returns −13. Even checking all 49 training points could never have
distinguished these worlds. The evaluator reports the first counterexample
and counts all errors. The candidate is frozen during evaluation.

## First experiment

Each row starts with a fresh observer. The 392 withheld points are the integer
square [−10, 10]² excluding the entire selectable square [−3, 3]².

| World | Hidden rule | Probes | Withheld errors |
| --- | --- | ---: | ---: |
| Drift | x + y | 3 | 0 |
| Interaction | xy + x | 3 | 0 |
| Radius squared | x² + y² | 2 | 0 |
| Distance | abs(x − y) | 3 | 0 |
| Fold | x abs(y − 1) | 3 | 0 |
| Alias | x + y + max(0, abs(x) − 3) | 3 | 294 |

## How it works

1. [The library](../src/lib.rs) builds expression trees in increasing node count,
   using x, y, 0, 1, absolute value, addition, subtraction and multiplication.
   The demo allows seven nodes. It retains one shortest representative per distinct
   vector of 49 outputs. Equal vectors are interchangeable within this grid under
   every available operator. They can diverge elsewhere.
2. Each probe partitions the remaining candidates by predicted reading. The observer
   minimizes the largest partition, breaking ties by the sum of squared partition
   sizes and then by coordinate order. The second criterion minimizes expected
   survivors under a uniform prior over remaining vectors.
3. Exact measurements eliminate inconsistent candidates. Two different vectors
   must differ somewhere, so a selected probe strictly reduces uncertainty.
   Zero survivors means contradiction. A singleton is a provisional prediction.
4. [The experiment runner](../examples/baseline.rs) evaluates the surviving expression on unseen
   inputs. To try another world, add a function to WORLDS and adjust its array length.
   For an external instrument, use Library::observer, propose, point and observe.

## Does experiment selection help?

The [benchmark](../tests/benchmark.py) places equal weight on every distinct training
vector. It traverses the full decision tree for the active policy and compares it
with 100 shuffled grid orders without replacement (Python Random seed 42).
Both policies stop at one survivor. Shuffled orders can include uninformative probes.

| Policy | Mean probes to identify one vector |
| --- | ---: |
| Shuffled | 5.327 |
| Active | 2.769 |

That is **48.0% fewer probes** in this finite experiment. The Rust test checks
the entire active distribution against the independent Python calculation.

| Probes | 1 | 2 | 3 | 4 | 5 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Vectors | 13 | 373 | 578 | 129 | 8 |

Reproduce the cross-check with Python 3 and its standard library:

```sh
cargo run --example baseline --release --locked --offline > discovery.trace
python3 tests/oracle.py discovery.trace
python3 tests/benchmark.py
```

## Scientific limits

The arithmetic vocabulary, inputs, bounds and deterministic measurement model
are supplied by humans. The observer selects expressions and experiments within
that language. The benchmark measures identification inside the grid. It cannot
establish a unique universal law. The trap demonstrates the difference.

The next research question is whether an observer can expand its language after
a failed prediction. That experiment will need a fresh confirmation set, since
a counterexample used for revision becomes training evidence.
